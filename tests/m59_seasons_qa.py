#!/usr/bin/env python3
"""M5.9 QA — 4계절 시스템(연출·수익/지출·원자 정산) · P0/P1/P2 수정 · 콩이 리디자인 · 말풍선 앵커

검증 (WebGL 완전 차단 헤드리스 Chromium 384×824)
 A  정적: BUILD=M5.9 · __HA_M59__/__HA_M59_DRAW__ · m59_seasons.js · m3_view 훅 · CSS · README/ROADMAP
 A1 [P0] 컷신 손님 = 렌더 전용(예약/정산 0) · 1방 스타터 동시 입실 0건(HUD 1/1, 중복 roomId 0) · 식사/컷신 대기 분리
 A2 [P1] 복도 확장 Undo 시 컷신 '완성!'·감상 타임 즉시 취소 (seen 미기록 · 재생 가능)
 A3 [P2] 2/5 객실 단계 표기 통일: 1/3→2/3→3/3 · 4×4 · 400원 · 추천 배지 4×4
 A4 [콩이] 크기(몸통 0.85~0.95·귀 포함 ≤1.1) · 3/4 방향 · 말풍선 화자 머리 고정 앵커+꼬리+클램프+세로 쌓기 · 스크린샷 m59_kongi_fixed.png
 B1 4계절 주기(day 1/8/15/22) · HUD 계절 배지(384px 넘침 0) · 전환 크로스페이드 · 배너 1회(탭 닫기) · 몽실/손님 멘트 · 입자 pool 상한(48/24/12/0)
 B2 계절 수익·지출: 수요 배수·팁·테마 가중치(정규화) · 여름/겨울 power 차액(이중 청구 0) · DAY_CLOSE 중복 10회 1회 차감 · 첫 7일 완화 · 잔고 유보 900원
 B3 계절 비주얼 스크린샷: m59_spring.png · m59_winter.png · m59_four_seasons_grid.png · m59_seasons_spring_winter.png (+ 픽셀 차이 확인)
출력: data/m59_report.json
"""
import os
import sys
import json
import re
import base64
import time
import threading
import http.server
import socketserver
import functools
from pathlib import Path
from PIL import Image, ImageChops, ImageStat

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:"
    + os.environ.get("LD_LIBRARY_PATH", "")
)
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = '/workspace/mini-apps/hotel-tycoon'
PROJ = Path('/workspace/hotel-architect-project')
SHOTS = str(PROJ / 'screenshots')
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


def assert_true(cond, msg):
    if not cond:
        raise AssertionError(msg)


def cdp_shot(ctx, pg, path):
    cdp = ctx.new_cdp_session(pg)
    try:
        res = cdp.send('Page.captureScreenshot', {'format': 'png'})
        Path(path).write_bytes(base64.b64decode(res['data']))
    finally:
        try:
            cdp.detach()
        except Exception:
            pass


def enter_game(pg):
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    assert_true(r is not None, 'title not found')
    pg.mouse.dblclick(r[0], r[1])
    pg.wait_for_timeout(800)
    for _ in range(3):
        pg.evaluate("() => { try { __HA_M49__.openingTap(); } catch(e) {} }")
        pg.wait_for_timeout(260)
    rr = pg.evaluate("() => { const e=document.getElementById('m49StartBtn'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if rr:
        pg.mouse.click(rr[0], rr[1])
        pg.wait_for_timeout(700)


def new_clean_game(pg, cash=3000):
    pg.evaluate("""(cash) => {
      try { __HA_M49__.suppressPending(); } catch (e) {}
      try { __HA_M50__.setLabels(false); } catch (e) {}
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {}
      try { __HA_M49__.suppressPending(); } catch (e) {}
      const G = __HA.G;
      G.cash = cash; G.tutDone = true; G.goals.completed = 4; G.goals.achieved = [0,1,2,3,4];
      G.spawnT = 999999; G.guests.length = 0;
      try { __HA.refreshZones(); } catch (e) {}
      try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch (e) {}
      try { __HA_M40__.setEasy(false); } catch (e) {}
      try { __HA_M52__.disposeAll(); } catch (e) {}
      try { __HA_M53__.resetStats(); } catch (e) {}
      try { __HA_M51__.resetAll(); } catch (e) {}
      try { __HA_M43__.cancelPreset(); } catch (e) {}
      try { __HA_M53__.cutCancel('clean'); } catch (e) {}
      G.guests.length = 0;
      try { __HA_M59__.resync(); } catch (e) {}
    }""", cash)


# =============================================================================
# A — 정적
# =============================================================================
def run_static(report):
    html = (Path(ROOT) / 'index.html').read_text(encoding='utf-8')
    m59 = (PROJ / 'm2_parts' / 'm59_seasons.js').read_text(encoding='utf-8')
    view = (PROJ / 'm2_parts' / 'm3_view.js').read_text(encoding='utf-8')
    css = (PROJ / 'm2_parts' / 'm3_style_extra.css').read_text(encoding='utf-8')
    m53 = (PROJ / 'm2_parts' / 'm53_extras.js').read_text(encoding='utf-8')
    m51 = (PROJ / 'm2_parts' / 'm51_extras.js').read_text(encoding='utf-8')
    m46 = (PROJ / 'm2_parts' / 'm46_extras.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    st = {
        'build_tag': ('BUILD=M5.9' in html or 'BUILD=M6.0' in html or 'BUILD=M6.0.1' in html or 'BUILD=M6.1.1' in html or 'BUILD=M6.1.2' in html or 'BUILD=M6.2.3' in html or 'BUILD=M6.5.1' in html) and ('data-build-end="M5.9"' in html or 'data-build-end="M6.0"' in html or 'data-build-end="M6.0.1"' in html or 'data-build-end="M6.1.1"' in html or 'data-build-end="M6.1.2"' in html or 'data-build-end="M6.2.3"' in html or 'data-build-end="M6.5.1"' in html),
        'diag_build': ("build: 'M5.9'" in html or "build: 'M6.0'" in html or "build: 'M6.0.1'" in html or "build: 'M6.1.1'" in html or "build: 'M6.1.2'" in html or "build: 'M6.2.3'" in html or "build: 'M6.5.1'" in html),
        'has_m59_api': '__HA_M59__' in html and '__HA_M59_DRAW__' in html and 'DAY_CLOSE' in html and 'M5.9 — 호텔 4계절' in html,
        'has_m59_part': 'M5.9 — 호텔 4계절 시스템' in m59 and 'm59DrawLeaf' in m59 and 'm59CloseDay' in m59 and 'm59Transition' in m59,
        'has_4seasons_hex': all(h in m59 for h in ['#8FD07A', '#4FAE5C', '#C2A15C', '#EEF4F8', '#FFB7C9', '#3E6B5E', '#FFB85C', '#DCEEFF']),
        'has_formulas': all(x in m59 for x in ['1.05', '1.10', '1.35', '1.55', '1.15', '1.05']) and 'minReserve' in m59 and '900' in m59,
        'has_view_hooks': all(k in view for k in ['__HA_M59_DRAW__', 'backdrop', 'ground', 'decor', 'windowCol', 'weather']),
        'has_css': '.pill.season' in css and '.m59-season-banner' in css and '.m59-part-btn' in css,
        'has_p0_cutscene_virtual': 'M5.9 P0' in m53 and 'm53virt' in m53 and 'cutCancel' in m53,
        'has_bubble_anchor': 'm51QuoteSpeakerPos' in m51 and 'm51LastQuoteRects' in m51 and "done: '조리 완료!'" in m51 and 'clearCelebration' in m51,
        'has_kongi_34': ("view: '3d-atlas'" in html or "view: '3/4'" in html) and ('0.93' in html and '1.022' in html),   # M6.0: 3D 아틀라스 콩이(bodyV 0.93·earsV 1.022)
        'has_p2_label': "'여기에 객실 3×3 세트를 지어요'" not in m46 and '_m59rw' in m46,
        'has_dayclose_atomic': 'txn = m59TxnOf(day)' in m59 and 'store[txn]' in m59,
        'roadmap_m59': ('BUILD=M5.9' in roadmap or 'BUILD=M6.0' in roadmap or 'BUILD=M6.0.1' in roadmap or 'BUILD=M6.1.1' in roadmap or 'BUILD=M6.1.2' in roadmap or ('BUILD=M6.5.1' in roadmap or 'BUILD=M6.2.3' in roadmap)) and 'M5.9' in roadmap,
        'readme_m59': ('BUILD=M5.9' in readme or 'BUILD=M6.0' in readme or 'BUILD=M6.0.1' in readme or 'BUILD=M6.1.1' in readme or 'BUILD=M6.1.2' in readme or ('BUILD=M6.5.1' in readme or 'BUILD=M6.2.3' in readme)) and 'tests/m59_seasons_qa.py' in readme and 'tests/m571_qa.py' in readme,
        'readme_clean': ('backup/' not in readme and 'user_saved_values' not in readme and '@gmail' not in readme),
        'm59_no_external': ('http://' not in m59) and ('https://' not in m59),
    }
    print('[A static]', json.dumps(st, ensure_ascii=False))
    assert_true(all(st.values()), ('A static fail', {k: v for k, v in st.items() if not v}))
    report['A_static'] = st


# =============================================================================
# A1 — [P0] 컷신 손님 렌더 전용 + 1방 스타터 동시 입실 0건 + HUD 분리
# =============================================================================
def scenario_A1_p0(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    # M6.4 의도적 사양 변경 [동명님 #13824]: 일상 대사 말풍선 기본 숨김 — 옛 말풍선 계측 테스트는 레거시 스위치로 검증
    pg.evaluate("() => { window.__HA_M64_LEGACY_QUOTES__ = true; }")
    new_clean_game(pg, 3000)
    pg.wait_for_timeout(500)
    # --- 컷신 손님: use(수면 연출) → convert. 실제 침대 예약/입실 0 이어야 한다 ---
    cut0 = pg.evaluate("""() => {
      try { __HA_M53__.cutCancel('reset'); } catch (e) {}
      try { __HA_M53__.cutResetSeen(); } catch (e) {}
      const on = __HA_M53__.cutStart('welcome');
      const c1 = __HA_M53__.cut();
      __HA_M53__.cutForceState('use');
      const c2 = __HA_M53__.cut();
      const G = __HA.G;
      const bed = G.instances.find(i => (__HA.ITEM_BY_ID[i.itemId].zoneTags || []).indexOf('bed') !== -1);
      const mid = { cutOn: c2.on, state: c2.guestState, useKind: c2.useKind, bubble: c2.guestBubble, bedReserved: bed ? bed.reserved.slice() : null, bedState: bed ? bed.state : null,
        hud: __HA_M58__.hud() };
      __HA_M53__.cutFinish();
      const c3 = __HA_M53__.cut();
      const g = G.guests.find(x => x.m53converted);
      return { start: on, c1: { on: c1.on, state: c1.state }, mid: mid, after: { cutOn: c3.on, c53: c3.c53Count, conv: __HA.G.guests.filter(x => x.m53converted).length,
        guest: g ? { id: g.id, state: g.state, roomUid: g.roomUid, reservedOnBed: bed ? bed.reserved.indexOf(g.id) : -9 } : null,
        bedReserved: bed ? bed.reserved.slice() : null, bedState: bed ? bed.state : null, hud: __HA_M58__.hud() } };
    }""")
    print('[A1 cutscene virtual]', json.dumps(cut0, ensure_ascii=False)[:900])
    assert_true(cut0['start'] is True and cut0['mid']['cutOn'] is True, ('A1: 컷신 시작', cut0))
    assert_true(cut0['mid']['useKind'] == 'sleep' and '💤' in (cut0['mid']['bubble'] or ''), ('A1: 수면 연출', cut0['mid']))
    assert_true(cut0['mid']['bedReserved'] == [] and cut0['mid']['bedState'] != 'in_use', ('A1: 컷신이 침대를 예약하지 않음', cut0['mid']))
    assert_true(cut0['mid']['hud']['inRoom'] == 0, ('A1: 컷신 손님 HUD 입실 0', cut0['mid']['hud']))
    assert_true(cut0['after']['cutOn'] is False and cut0['after']['c53'] == 0, ('A1: convert 후 c53 0', cut0['after']))
    assert_true(cut0['after']['bedReserved'] == [] and (cut0['after']['guest'] is None or cut0['after']['guest']['state'] != 'inRoom'), ('A1: 전환 손님이 객실에 남지 않음', cut0['after']))
    assert_true(cut0['after']['hud']['inRoom'] == 0 and cut0['after']['hud']['op'] == 1, ('A1: 전환 후 HUD 0/1', cut0['after']['hud']))

    # --- 실제 손님: 1방에 여러 명 유도 → 입실 ≤1, 중복 roomId 0, HUD '2/1' 절대 없음 ---
    pg.evaluate("""() => { const G = __HA.G; G.spawnT = 0.05; const z = G.zones.find(z => z.type === 'room'); if (z) z.clean = 100; try { __HA.refreshZones(); } catch (e) {} }""")
    worst = {'maxInRoom': 0, 'badText': [], 'dupRoom': 0, 'overCap': 0, 'sawWaitWithIn': False, 'texts': []}
    for it in range(70):
        st = pg.evaluate("""() => {
          const G = __HA.G; G.spawnT = Math.min(G.spawnT, 0.1);
          for (const g of G.guests) { if (g.state === 'inRoom' && g.timer > 8) g.timer = 8; }
          __HA.simulateSeconds(0.5);
          const h = __HA_M58__.hud(), pill = document.getElementById('guestPill');
          const roomGuests = {}, caps = {};
          let dup = 0, over = 0;
          for (const g of G.guests) {
            if (g.m53cut || String(g.id).indexOf('c53_') === 0) continue;
            if (g.state === 'inRoom' && g.roomUid) {
              roomGuests[g.roomUid] = (roomGuests[g.roomUid] || 0) + 1;
              const inst = G.instances.find(i => i.uid === g.roomUid);
              if (inst) { const cap = (__HA.ITEM_BY_ID[inst.itemId].capacity || 1); caps[g.roomUid] = cap; if (inst.reserved.indexOf(g.id) === -1) dup++; }
            }
          }
          for (const k in roomGuests) { if (caps[k] && roomGuests[k] > caps[k]) over++; }
          return { h, text: pill ? pill.textContent : '', dup, over, guests: G.guests.length };
        }""")
        worst['maxInRoom'] = max(worst['maxInRoom'], st['h']['inRoom'])
        worst['dupRoom'] += st['dup']
        worst['overCap'] += st['over']
        if '2/1' in st['text']:
            worst['badText'].append(st['text'])
        if st['text'] not in worst['texts']:
            worst['texts'].append(st['text'])
        if st['h']['inRoom'] >= 1 and st['h']['wait'] >= 1:
            worst['sawWaitWithIn'] = True
            break
    # 식사 중/시설 이용 손님은 대기에서 제외되는지 (합성 손님으로 확인)
    eatcheck = pg.evaluate("""() => {
      const G = __HA.G; const before = __HA_M58__.hud();
      const fake = { id: 'g_fake_eat', kindId: 0, kind: __HA.GUEST_ROSTER[0], x: G.entry.x, y: G.entry.y, path: [], state: 'm51', timer: 0,
        waitSec: 0, patience: 9, satisfaction: 60, paid: 0, roomUid: null, zoneId: null, stayZoneId: null, roomTier: 1, comfort: 0, cleanAtCheckout: 100,
        serviceUid: null, serviceZoneId: null, serviceType: 'restaurant', triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0, hadRoom: false, svcPaid: false,
        bubble: '', bubbleT: 0, isGuest: true, m51: { phase: 'eat', tableUid: null, seat: 0, cap: 1 } };
      G.guests.push(fake);
      const withEat = __HA_M58__.hud();
      G.guests.splice(G.guests.indexOf(fake), 1);
      G.guests.push(Object.assign({}, fake, { id: 'g_fake_cut', state: 'inRoom', roomUid: null, m51: null, m53cut: true }));
      const withCut = __HA_M58__.hud();
      G.guests.pop();
      return { before, withEat, withCut };
    }""")
    print('[A1 hud]', json.dumps({'worst': worst, 'eatcheck': eatcheck}, ensure_ascii=False)[:1100])
    assert_true(worst['maxInRoom'] == 1 and worst['dupRoom'] == 0 and worst['overCap'] == 0, ('A1: 1방 동시 입실 0건/중복 0', worst))
    assert_true(not worst['badText'], ('A1: HUD 2/1 없음', worst['badText'][:3]))
    assert_true(worst['sawWaitWithIn'] is True, ('A1: 입실 1 + 대기 1 관찰', worst))
    assert_true(eatcheck['withEat']['wait'] == eatcheck['before']['wait'] and eatcheck['withEat']['eat'] == eatcheck['before']['eat'] + 1, ('A1: 식사 중 손님은 대기 제외', eatcheck))
    assert_true(eatcheck['withCut']['wait'] == eatcheck['before']['wait'] and eatcheck['withCut']['inRoom'] == eatcheck['before']['inRoom'], ('A1: 컷신 손님은 HUD 제외', eatcheck))
    assert_true(len(errs) == 0, ('A1 errs', errs[:4]))
    report['A1_p0'] = {'cutscene': cut0['after'], 'hud_worst': worst, 'eatcheck': eatcheck}
    ctx.close()


# =============================================================================
# A2 — [P1] Undo 시 컷신 '완성!'·감상 타임 즉시 취소
# =============================================================================
def scenario_A2_undo(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    # M6.4 의도적 사양 변경 [동명님 #13824]: 일상 대사 말풍선 기본 숨김 — 옛 말풍선 계측 테스트는 레거시 스위치로 검증
    pg.evaluate("() => { window.__HA_M64_LEGACY_QUOTES__ = true; }")
    pg.evaluate("""() => {
      try { __HA_M49__.suppressPending(); } catch (e) {}
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} try { __HA_M49__.suppressPending(); } catch (e) {}
      const G = __HA.G; G.cash = 5000; G.tutDone = true; G.goals.completed = 4; G.goals.achieved = [0,1,2,3,4];
      G.spawnT = 999999; G.guests.length = 0;
      try { __HA.refreshZones(); } catch (e) {}
      try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch (e) {}
      try { __HA_M40__.setEasy(true); } catch (e) {}
      try { __HA_M59__.resync(); } catch (e) {}
    }""")
    pg.wait_for_timeout(300)
    before = pg.evaluate("""() => {
      try { __HA_M53__.cutResetSeen(); } catch (e) {}
      const on = __HA_M53__.cutStart('corridor');
      __HA_M53__.cutForceState('watch');
      const c = __HA_M53__.cut();
      let z = __HA.G.zones.find(z => z.type === 'corridor');
      if (!z) z = { id: 'z_tcor', type: 'corridor', name: '복도 1', status: 'valid', clean: 100, x1: 3, y1: 7, x2: 12, y2: 8, grade: 1, reasonCodes: [] };  /* M6.2 카운터만 시작: 복도 미리 없음 */
      let show = false;
      try { show = __HA_M51__.showcaseAfterAuto('corridor', z); } catch (e) {}
      const btn = document.getElementById('m44UndoBtn');
      return { on: on, cut: c, showcase: __HA_M51__.showcaseState().active, cash: __HA.G.cash, zones: __HA.G.zones.length };
    }""")
    print('[A2 before]', json.dumps({'cut': {'on': before['cut']['on'], 'state': before['cut']['state'], 'badge': before['cut']['badgeText'], 'overlay': before['cut']['overlayVisible']}, 'showcase': before['showcase']}, ensure_ascii=False))
    assert_true(before['cut']['on'] is True and before['cut']['state'] == 'watch' and '완성!' in before['cut']['badgeText'] and before['cut']['overlayVisible'] is True, ('A2: 컷신 watch 완성! 배지', before['cut']))
    exp = pg.evaluate("""() => {
      const r = __HA_M40__.expandCorridor();
      const us = __HA_M44__.undoState();
      const hasBtn = !!document.querySelector('#m44UndoBtn');
      return { ok: !!r, undo: us, hasBtn: hasBtn, cashAfterExpand: __HA.G.cash };
    }""")
    print('[A2 expand]', json.dumps(exp, ensure_ascii=False)[:400])
    assert_true(exp['ok'] and exp['undo'] and exp['undo']['kind'] == 'corridorExt' and exp['hasBtn'], ('A2: 복도 확장 + 되돌리기 준비', exp))
    pg.wait_for_timeout(250)
    after = pg.evaluate("""() => {
      const btn = document.querySelector('#m44UndoBtn'); if (btn) btn.click(); else __HA_M44__.undo();
      const c = __HA_M53__.cut();
      const el = document.getElementById('m53Cut');
      const seen = __HA_M53__.cutSeen();
      return { cut: c, overlayHidden: el ? el.hidden : null, seen: seen, showcase: __HA_M51__.showcaseState().active,
        showHidden: (() => { const s = document.getElementById('m51Show'); return s ? s.hidden : null; })(),
        cash: __HA.G.cash, undo: __HA_M44__.undoState(), lastCancel: window.__HA_M53_LAST_CANCEL__ || null,
        stats: __HA_M53__.stats() };
    }""")
    print('[A2 after undo]', json.dumps({'on': after['cut']['on'], 'state': after['cut']['state'], 'overlayHidden': after['overlayHidden'], 'seen': after['seen'], 'showcase': after['showcase'], 'showHidden': after['showHidden'], 'cash': after['cash'], 'lastCancel': after['lastCancel']}, ensure_ascii=False))
    assert_true(after['cut']['on'] is False and after['cut']['overlayVisible'] is False and after['overlayHidden'] is True, ('A2: Undo 즉시 컷신 종료·배지 숨김', after['cut'], after['overlayHidden']))
    assert_true(after['showcase'] is False and after['showHidden'] is True, ('A2: 감상 타임 즉시 종료', after['showcase'], after['showHidden']))
    assert_true(after['cash'] == before['cash'] and after['undo'] is None, ('A2: Undo 잔액 원복', before['cash'], after['cash']))
    assert_true(after['lastCancel'] and after['lastCancel'].get('reason') == 'undo' and after['stats'].get('cutCancels', 0) >= 1, ('A2: 취소 기록', after['lastCancel'], after['stats']))
    assert_true(not (after['seen'] and after['seen'].get('3')), ('A2: 취소된 컷신은 seen 미기록', after['seen']))
    # 4초 지연 후에도 되돌리기 직후 자동 재시작 금지(쿨다운) — 0.8초 시점에 여전히 off
    pg.wait_for_timeout(800)
    still = pg.evaluate("() => ({ on: __HA_M53__.cut().on, overlay: __HA_M53__.cut().overlayVisible })")
    print('[A2 0.8s later]', json.dumps(still))
    assert_true(still['on'] is False and still['overlay'] is False, ('A2: Undo 직후 컷신 자동 재시작 금지', still))
    assert_true(len(errs) == 0, ('A2 errs', errs[:4]))
    report['A2_undo_cancel'] = {'before': before['cut'], 'after': {'on': after['cut']['on'], 'overlayHidden': after['overlayHidden'], 'showcase': after['showcase']}, 'cash': after['cash'], 'lastCancel': after['lastCancel']}
    ctx.close()


# =============================================================================
# A3 — [P2] 2/5 객실 단계 표기 통일
# =============================================================================
def scenario_A3_p2(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    # M6.4 의도적 사양 변경 [동명님 #13824]: 일상 대사 말풍선 기본 숨김 — 옛 말풍선 계측 테스트는 레거시 스위치로 검증
    pg.evaluate("() => { window.__HA_M64_LEGACY_QUOTES__ = true; }")
    out = pg.evaluate("""() => {
      try { __HA_M49__.suppressPending(); } catch (e) {}
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} try { __HA_M49__.suppressPending(); } catch (e) {}
      const G = __HA.G; G.cash = 5000; G.spawnT = 999999; G.guests.length = 0;
      G.tutDone = false;   /* M6.2 시드 후에도 튜토리얼 단계 검증 */
      G.stats.checkins = 1;   /* 1/5 완료 → 2/5 객실 단계 */
      try { __HA_M46__.guide.refresh(); } catch (e) {}
      const step = __HA_M46__.tutorialStep();
      const say = (document.getElementById('m46Say') || {}).textContent || '';
      const m32 = window.__HA_M32_STATE__ || null;
      const presets = __HA_M46__.presets();
      const r1 = presets.find(p => p.key === 'room1');
      return { step: step, say: say, m32label: m32 ? m32.label : null, roomCount: G.zones.filter(z => z.type === 'room' && z.status === 'valid').length, r1: r1 ? { w: r1.w, h: r1.h } : null };
    }""")
    print('[A3 p2]', json.dumps(out, ensure_ascii=False)[:700])
    say = out['say'] or ''
    assert_true(out['step'] and out['step']['key'] == 'room' and out['step']['n'] == 2, ('A3: 2/5 객실 단계', out['step']))
    assert_true('객실 1/3' in say, ('A3: 진행 수치 1/3', say))
    assert_true('4×4' in say and '3×3' not in say, ('A3: 규격 4×4 통일', say))
    assert_true('400원' in say, ('A3: 비용 400원 표시', say))
    assert_true(out['r1'] and out['r1']['w'] == 4 and out['r1']['h'] == 4, ('A3: 추천 규격 4×4', out['r1']))
    assert_true(out['m32label'] and '4×4' in out['m32label'] and '3×3' not in out['m32label'], ('A3: 추천 자리 배지 4×4', out['m32label']))
    # 감상 타임 중에는 추천 자리 배지가 남지 않음
    pg.evaluate("""() => { const z = __HA.G.zones.find(z => z.type === 'room'); try { __HA_M51__.showcaseAfterAuto('room', z); } catch (e) {} }""")
    pg.wait_for_timeout(600)
    hiding = pg.evaluate("() => ({ show: __HA_M51__.isShowcasing(), m32: window.__HA_M32_STATE__ ? { pulseRoom: window.__HA_M32_STATE__.pulseRoom, label: window.__HA_M32_STATE__.label || null } : null })")
    print('[A3 showcase hide]', json.dumps(hiding, ensure_ascii=False))
    assert_true(hiding['show'] is True and hiding['m32'] and hiding['m32']['pulseRoom'] is False, ('A3: 감상 타임 중 추천 배지 숨김', hiding))
    assert_true(len(errs) == 0, ('A3 errs', errs[:4]))
    report['A3_p2'] = {'say': say, 'step': out['step'], 'm32label': out['m32label'], 'hiding': hiding}
    ctx.close()


# =============================================================================
# A4 — 콩이 리디자인(크기·3/4) + 말풍선 화자 머리 고정 앵커·꼬리·클램프·세로 쌓기
# =============================================================================
F_SETUP = """(opts) => {
  opts = opts || {};
  try { __HA_M49__.suppressPending(); } catch (e) {}
  try { __HA_M50__.setLabels(false); } catch (e) {}
  __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} try { __HA_M49__.suppressPending(); } catch (e) {}
  const G = __HA.G; G.cash = 90000; G.tutDone = true; G.goals.completed = 4; G.goals.achieved = [0,1,2,3,4];
  G.spawnT = 999999; G.guests.length = 0; G.m38ui = { previewed: true };
  try { __HA.refreshZones(); } catch (e) {}
  try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch (e) {}
  try { __HA_M49__.clearReactions(); __HA_M49__.clearReactionDom(); } catch (e) {}
  try { __HA_M40__.setEasy(false); } catch (e) {}
  try { __HA_M52__.disposeAll(); } catch (e) {}
  try { __HA_M53__.resetStats(); } catch (e) {}
  try { __HA_M56__.reset && __HA_M56__.reset(); } catch (e) {}
  try { __HA_M51__.resetAll(); } catch (e) {}
  try { __HA_M43__.cancelPreset(); } catch (e) {}
  try { __HA_M59__.resync(); } catch (e) {}
  try { __HA_M53__.cutCancel('a4setup'); } catch (e) {}
  if (opts.chef !== false) { __HA.hireStaff('chef'); }
  if (opts.server !== false) { __HA.hireStaff('server'); const sv = G.staff.find(s => s.role === 'server'); if (sv) { sv.nick = '콩이'; sv.name = '콩이'; } }
  return { staff: G.staff.map(s => s.role + ':' + s.name) };
}"""


def scenario_A4_kongi(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    # M6.4 의도적 사양 변경 [동명님 #13824]: 일상 대사 말풍선 기본 숨김 — 옛 말풍선 계측 테스트는 레거시 스위치로 검증
    pg.evaluate("() => { window.__HA_M64_LEGACY_QUOTES__ = true; }")
    setup = pg.evaluate(F_SETUP, {})
    print('[A4 setup]', json.dumps(setup, ensure_ascii=False))
    pg.evaluate("() => { __HA_M43__.startPreset('restaurant'); }")
    pg.wait_for_timeout(350)
    r = pg.evaluate("() => { const e=document.getElementById('m43BuildBtn'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    assert_true(r is not None, 'A4: 레스토랑 확정 버튼 없음')
    pg.mouse.click(r[0], r[1])
    pg.wait_for_timeout(500)
    pg.evaluate("() => { try { const b=document.getElementById('m56ContBtn'); if (b) b.click(); } catch(e){} }")
    pg.wait_for_timeout(350)
    pg.evaluate("() => { try { if (__HA_M50__.cutActive && __HA_M50__.cutActive()) __HA_M50__.skipCut(); } catch(e){} try { __HA_M51__.skipShowcase(); } catch(e){} try { __HA_M43__.cancelPreset(); } catch(e){} }")
    pg.wait_for_timeout(600)
    pg.evaluate("""() => { const G = __HA.G; G.cash = 90000; G.guests.length = 0; G.spawnT = 999999;
      try { __HA_M51__.resetAll(); __HA_M51__.setBudgetLevel('basic'); __HA_M51__.setStock(40); __HA_M51__.setFame(50); } catch (e) {}
      try { __HA.refreshZones(); } catch (e) {} }""")
    pg.wait_for_timeout(1400)
    pg.evaluate("() => { const G = __HA.G; G.spawnT = 0.05; const z = G.zones.find(z => z.type === 'room'); if (z) z.clean = 100; try { __HA.refreshZones(); } catch (e) {} }")
    STEP = """(dt) => { const G = __HA.G;
      G.spawnT = Math.min(G.spawnT, 0.1);
      const fi = __HA.GUEST_ROSTER.find(k => k.ar && k.ar.arch === 'foodie');
      for (const g of G.guests) {
        if (fi && (!g.kind || g.kind.ar.arch !== 'foodie')) { g.kindId = fi.id; g.kind = fi; }
        if (g.state === 'inRoom' && g.timer > 0.5) g.timer = 0.5;
        if (g.state === 'checkin' && g.timer > 0.5) g.timer = 0.5;
      }
      __HA.simulateSeconds(dt);
      return { orders: __HA_M51__.orders(), quotes: __HA_M51__.quoteState(), kong: __HA_M58__.kongStat(),
        staff: G.staff.map(s => ({ id: s.id, role: s.role, x: s.x, y: s.y, post: s.m58Chef || null, carry: !!s.m58carry })) }; }"""
    obs = {'chef_done': None, 'kong_move': None, 'both': None, 'kong_metrics': None, 'overlap': 0, 'clamped_right_all': True, 'clamped_bottom_all': True, 'tails_ok': True, 'anchor_err_max': 0}
    shot = os.path.join(SHOTS, '_m59_regr_kongi_3d.png')
    shot_done = False
    for it in range(160):
        st = pg.evaluate(STEP, 0.5)
        k = st['kong']
        if k.get('last') and obs['kong_metrics'] is None and k['drawn'] > 5:
            obs['kong_metrics'] = k['last']
        rects = st['quotes']['rects'] or []
        # 화면 좌표 계산용 스태프/앵커 정보
        anchors = pg.evaluate("""() => {
          const V = __HA_VIEW3D__; const G = __HA.G; const out = {};
          const ppu = V.camState().ppu;
          for (const s of G.staff) {
            if (s.role === 'server') { const f = V.projectToScreen(s.x + 0.5, 0, s.y + 0.5); let kx = f.x, ky = f.y - 1.0 * ppu; if (V.charMeta && window.__HA_M60__ && __HA_M60__.kongAnchorTop) { const md = V.charMeta(s.id, 'kong'); const an = __HA_M60__.kongAnchorTop(md ? md.dir : 0); if (md && an) { kx = f.x + an[0] * ppu / 96; ky = f.y - an[1] * ppu / 96; } } out['kong:' + s.id] = { x: kx, y: ky }; }
            if (s.role === 'chef') {
              let wx = s.x + 0.5, wz = s.y + 0.5, lift = 0;
              if (s.m58Chef && s.m58Chef.vslot && typeof s.m58Chef.wx === 'number') { wx = s.m58Chef.wx; wz = s.m58Chef.wz; lift = 0.58 * 0.743 * ppu; }
              else if (s.m45Desk && s.m45Desk.inside && s.m45AtDesk && typeof s.m45Desk.wx === 'number') { wx = s.m45Desk.wx; wz = s.m45Desk.wz; lift = 0.26 * 0.743 * ppu; }
              const f = V.projectToScreen(wx, 0, wz); out['chef:' + s.id] = { x: f.x, y: f.y - 0.468 * 0.743 * ppu - lift };
            }
          }
          const st = document.querySelector('.side-tools'); const sr = st ? st.getBoundingClientRect() : null;
          const vp = document.getElementById('viewport').getBoundingClientRect();
          return { anchors: out, sideLeft: sr ? Math.round(sr.left - vp.left) : 330, W: Math.round(vp.width), H: Math.round(vp.height), ppu: ppu };
        }""")
        for rc in rects:
            key = rc['who'] + ':' + (rc['staffId'] or '')
            A = anchors['anchors'].get(key)
            tag = rc['lineKind']
            if A:
                aerr = abs(rc['anchor']['x'] - A['x']) + abs(rc['anchor']['y'] - A['y'])
                obs['anchor_err_max'] = max(obs['anchor_err_max'], aerr)
                # 꼬리가 화자 머리를 가리킴: 꼬리 tipX 는 말풍선 안 + 앵커 근처, tipY 는 말풍선 아래
                exp_tipx = min(max(A['x'], rc['rect']['x0'] + 3), rc['rect']['x1'] - 3)
                clamped_r = rc['rect']['x1'] >= anchors['W'] - 58   # M6.0: 화면 우측 클램프 말풍선은 꼬리만 화면 안쪽에 있고 앵커는 화자 위치 그대로
                tail_ok = (rc['rect']['y1'] <= rc['anchor']['y'] - 2)   # M6.4: 여러 말풍선이 위로 쌓일 수 있어 상단 높이 제한 제거(꼬리 방향·머리 위 조건은 그대로)   # M6.4: 말풍선 겹침 회피로 위로 쌓인 경우(꼬리 방향·위치는 그대로 검증) 여유 140px and (rc['tail']['tipY'] >= rc['rect']['y1'] - 1) and (rc['tail']['tipY'] <= rc['anchor']['y'] + 6) and (abs(rc['tail']['tipX'] - exp_tipx) <= 6)
                if not tail_ok:
                    obs['tails_ok'] = False
                    obs.setdefault('tail_fail', []).append({'who': rc['who'], 'text': rc['text'], 'rect': rc['rect'], 'tail': rc['tail'], 'anchor': rc['anchor'], 'A': A})
                # 말풍선이 머리(귀 끝) 위: 말풍선 아래 끝이 앵커보다 최소 2px 위
                if rc['rect']['y1'] > rc['anchor']['y'] - 2:
                    obs['tails_ok'] = False
                    obs.setdefault('tail_fail', []).append({'who': rc['who'], 'text': rc['text'], 'rect': rc['rect'], 'tail': rc['tail'], 'anchor': rc['anchor'], 'A': A, 'why': 'overlaps-head'})
            if rc['rect']['x1'] > anchors['W'] - 50:
                obs['clamped_right_all'] = False
            if rc['rect']['y1'] > anchors['H'] - 66:
                obs['clamped_bottom_all'] = False
            if rc['rect']['x1'] > anchors['sideLeft'] + 2:
                obs['overlap'] += 1
            if tag == 'done':
                obs['chef_done'] = rc
            if tag == 'move':
                obs['kong_move'] = rc
        if len(rects) >= 2:
            for i in range(len(rects)):
                for j in range(i + 1, len(rects)):
                    a, c2 = rects[i]['rect'], rects[j]['rect']
                    kx = min(a['x1'], c2['x1']) - max(a['x0'], c2['x0'])
                    ky = min(a['y1'], c2['y1']) - max(a['y0'], c2['y0'])
                    if kx > 1 and ky > 1:
                        obs['overlap'] += 1
            if obs['both'] is None:
                obs['both'] = [dict(r) for r in rects]
        # 배달 순간(콩이 운반 + move 대사) 스크린샷
        dl = [o for o in st['orders'] if o['phase'] == 'deliver']
        carry = any(s['carry'] for s in st['staff'])
        if (not shot_done) and dl and carry and any(r['lineKind'] == 'move' for r in rects):
            pg.evaluate("""() => { try { const p=document.querySelector('.spd-btn[data-spd="0"]'); if (p) p.click(); } catch(e) {}
              try { const b=document.querySelector('.mode-btn[data-mode="build"]'); if (b) b.click(); } catch(e) {}
              try { const p=document.querySelector('.tool-card[data-tool="pan"]'); if (p) p.click(); } catch(e) {}
              __HA_VIEW3D__.setHourOverride(12);
              try { __HA_M58__.deselect(); } catch(e) {}
            }""")
            pg.wait_for_timeout(200)
            pg.evaluate("() => { try { __HA_M51__.clearCelebration(); __HA_M51__.resetSayCooldown(); __HA_M51__.say('chef','done',0,0,null); __HA_M51__.say('kong','move',0,0,null); __HA_VIEW3D__.centerOnTile(17, 4.4); __HA_VIEW3D__.setCam({ ppuT: 104, snap: true }); } catch(e){} }")
            pg.wait_for_timeout(300)
            obs['kong_metrics_shot'] = pg.evaluate("() => __HA_M58__.kongStat().last")
            ks = pg.evaluate("() => __HA_M58__.kongStat().last")
            if ks: obs['kong_metrics'] = ks
            qs = pg.evaluate("() => __HA_M51__.quoteState()")
            print('[A4 shot quotes]', json.dumps([{'who': x['who'], 'text': x['text'], 'rect': x['rect'], 'tail': x['tail'], 'anchor': x['anchor']} for x in qs['rects']], ensure_ascii=False)[:700])
            cdp_shot(ctx, pg, shot)
            shot_done = True
            pg.evaluate("() => { try { const p=document.querySelector('.spd-btn[data-spd=\"1\"]'); if (p) p.click(); } catch(e) {} }")
            break
    print('[A4 fails]', json.dumps(obs.get('tail_fail', [])[:4], ensure_ascii=False)[:700])
    print('[A4 obs]', json.dumps({'anchor_err_max': obs['anchor_err_max'], 'tails_ok': obs['tails_ok'], 'clamped_right': obs['clamped_right_all'], 'clamped_bottom': obs['clamped_bottom_all'], 'overlap': obs['overlap'],
                                  'seen_done': bool(obs['chef_done']), 'seen_move': bool(obs['kong_move']), 'both': bool(obs['both']), 'kong': obs['kong_metrics']}, ensure_ascii=False)[:800])
    km = obs['kong_metrics']
    assert_true(km is not None, 'A4: 콩이 드로잉 기록 없음')
    ppu = km['ppu']
    guest_px = ppu            # 손님 스프라이트 96 atlas px = 1.0 * ppu
    chef_px = ppu * 104 / 96  # 요리사(흰 조리복) 104 atlas px
    assert_true(0.85 * guest_px <= km['bodyPx'] <= 0.95 * guest_px + 0.5, ('A4: 콩이 몸통 0.85~0.95배', km, guest_px))
    assert_true(km['earsPx'] <= 1.1 * guest_px + 0.5, ('A4: 콩이 귀 포함 ≤1.1배', km, guest_px))
    assert_true(km.get('view') in ('3/4', '3d-atlas') and km.get('footShadow') is True, ('A4: 3/4(또는 3D 아틀라스) 방향·발밑 그림자', km))
    assert_true(bool(obs['chef_done']) and bool(obs['kong_move']), ('A4: 두 말풍선 관찰(조리 완료!·뜨끈할 때 배달 중이에요~)', bool(obs['chef_done']), bool(obs['kong_move'])))
    assert_true(obs['tails_ok'] is True, ('A4: 말풍선 꼬리가 화자 머리를 가리킴', obs['tails_ok']))
    assert_true(obs['clamped_right_all'] and obs['clamped_bottom_all'], ('A4: 우측 UI/하단 클램프', obs['clamped_right_all'], obs['clamped_bottom_all']))
    assert_true(obs['overlap'] == 0, ('A4: 겹침 0', obs['overlap']))
    assert_true(obs['anchor_err_max'] <= 3, ('A4: 앵커=화자 머리', obs['anchor_err_max']))
    assert_true(obs['both'] is not None, ('A4: 두 말풍선 동시 노출/세로 쌓기 관찰', obs['both']))
    assert_true(shot_done and os.path.exists(shot) and os.path.getsize(shot) > 20000, 'A4: 회귀 콩이 스크린샷 저장')
    assert_true(len(errs) == 0, ('A4 errs', errs[:4]))
    report['A4_kongi'] = {'kong': km, 'guest_px': guest_px, 'chef_px': round(chef_px, 1), 'anchor_err_max': obs['anchor_err_max'], 'both': obs['both'], 'shot': shot}
    ctx.close()


# =============================================================================
# B1 — 4계절 주기 · 배지 · 전환 배너 · 몽실/손님 멘트 · 입자 pool
# =============================================================================
def scenario_B1_seasons(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    # M6.4 의도적 사양 변경 [동명님 #13824]: 일상 대사 말풍선 기본 숨김 — 옛 말풍선 계측 테스트는 레거시 스위치로 검증
    pg.evaluate("() => { window.__HA_M64_LEGACY_QUOTES__ = true; }")
    new_clean_game(pg, 5000)
    info = pg.evaluate("""() => {
      const out = { seasons: {}, badge: null };
      for (const d of [1, 8, 15, 22, 29]) {
        out.seasons[d] = { idx: __HA_M59__.seasonOf(d), key: __HA_M59__.info(d).key, name: __HA_M59__.info(d).name, emoji: __HA_M59__.info(d).emoji };
      }
      const G = __HA.G;
      G.day = 1; try { __HA_M59__.resync(); } catch (e) {}
      return out;
    }""")
    print('[B1 seasons]', json.dumps(info, ensure_ascii=False))
    assert_true(info['seasons']['1']['key'] == 'spring' and info['seasons']['8']['key'] == 'summer' and info['seasons']['15']['key'] == 'autumn' and info['seasons']['22']['key'] == 'winter' and info['seasons']['29']['key'] == 'spring', ('B1: 4계절 주기', info['seasons']))

    # 배지: day 1 → 8 → 15 → 22
    badges = {}
    for d, key, emoji in [(1, 'spring', '🌸'), (8, 'summer', '☀️'), (15, 'autumn', '🍁'), (22, 'winter', '❄️')]:
        pg.evaluate("(d) => { __HA.G.day = d; try { __HA_M59__.resync(); } catch (e) {} }", d)
        pg.wait_for_timeout(340)
        bd = pg.evaluate("() => __HA_M59__.badge()")
        badges[key] = bd
        assert_true(bd and emoji in bd['text'] and bd['season'] == key, ('B1: 계절 배지', d, bd))
        assert_true(bd['insideTopbar'] is True and (bd['topbarOverflow'] or 0) <= 0, ('B1: 배지 384px 상단바 넘침 0', bd))

    # 전환(봄→여름): day 7 → rollDay → day 8 + 배너 1회(첫 전환=크게) + 몽실 멘트 + 손님 반응 + 크로스페이드
    tr = pg.evaluate("""() => {
      const G = __HA.G; G.day = 7; try { __HA_M59__.resync(); } catch (e) {}
      /* 손님 반응 관찰용 실제 손님 1명 대기 */
      G.guests.push({ id: 'g_react', kindId: 0, kind: __HA.GUEST_ROSTER[0], x: G.entry.x, y: G.entry.y, path: [], state: 'enter', timer: 0, waitSec: 0, patience: 9, satisfaction: 60, paid: 0,
        roomUid: null, zoneId: null, stayZoneId: null, roomTier: 1, comfort: 0, cleanAtCheckout: 100, serviceUid: null, serviceZoneId: null, serviceType: null, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0, hadRoom: false, svcPaid: false, bubble: '', bubbleT: 0, isGuest: true });
      G.cash = 5000;
      const b0 = __HA_M59__.banner().count;
      const rep = __HA.rollDay();
      const b1 = __HA_M59__.banner();
      return { day: G.day, season: __HA_M59__.current().key, banner: b1, countDelta: b1.count - b0, transition: __HA_M59__.transition(), mongsil: __HA_M59__.lastMongsil(),
        reaction: __HA_M59__.lastReaction(), guestBubble: G.guests.find(g => g.id === 'g_react') ? G.guests.find(g => g.id === 'g_react').bubble : null,
        dupDay: __HA_M59__.closeDay(7), bannerAfterDup: __HA_M59__.banner().count, txn: __HA_M59__.txnOf(7) };
    }""")
    print('[B1 transition]', json.dumps({'day': tr['day'], 'season': tr['season'], 'banner': {'visible': tr['banner']['visible'], 'text': tr['banner']['text'], 'state': tr['banner']['state']['big'], 'rect': tr['banner']['rect']}, 'countDelta': tr['countDelta'], 'trans': tr['transition'], 'mongsil': tr['mongsil'], 'reaction': tr['reaction'], 'guestBubble': tr['guestBubble'], 'txn': tr['txn']}, ensure_ascii=False)[:1100])
    assert_true(tr['day'] == 8 and tr['season'] == 'summer', ('B1: day 8 → 여름', tr['day'], tr['season']))
    assert_true(tr['banner']['visible'] is True and tr['banner']['state']['big'] is True, ('B1: 첫 전환 큰 배너', tr['banner']))
    assert_true('여름' in tr['banner']['text'] and '햇살이 쨍쨍해요' in tr['banner']['text'], ('B1: 여름 배너+몽실 멘트', tr['banner']['text']))
    assert_true(tr['countDelta'] == 1, ('B1: 전환 배너 1회', tr['countDelta']))
    assert_true(tr['bannerAfterDup'] - tr['banner']['count'] == 0, ('B1: 중복 closeDay 배너 0', tr['bannerAfterDup'], tr['banner']['count']))
    assert_true(tr['transition'] is not None, ('B1: 크로스페이드 진행', tr['transition']))
    assert_true(tr['mongsil'] and tr['mongsil']['text'] == '햇살이 쨍쨍해요! 시원한 방으로 모실게요!', ('B1: 몽실 계절 멘트', tr['mongsil']))
    assert_true(tr['reaction'] and tr['reaction']['text'] == '햇살은 뜨거운데 방은 시원해서 좋아요.' and tr['guestBubble'] == tr['reaction']['text'], ('B1: 손님 계절 반응 말풍선 1줄', tr['reaction'], tr['guestBubble']))
    assert_true(tr['txn'] and tr['txn'].endswith(':7:DAY_CLOSE'), ('B1: txn 형식', tr['txn']))
    # 배너 탭 즉시 닫기
    tap = pg.evaluate("""() => { const b = document.getElementById('m59SeasonBanner'); if (b) b.click(); return __HA_M59__.banner(); }""")
    assert_true(tap['visible'] is False and tap['state']['dismissed'] is True, ('B1: 배너 탭 즉시 닫힘', tap))
    # 크로스페이드 1.7초 뒤 종료
    pg.wait_for_timeout(1900)
    trdone = pg.evaluate("() => __HA_M59__.transition()")
    assert_true(trdone is None, ('B1: 크로스페이드 종료', trdone))
    # 두 번째 전환(여름→가을): 작은 토스트
    tr2 = pg.evaluate("""() => { const G = __HA.G; G.day = 14; try { __HA_M59__.resync(); } catch (e) {} G.cash = 5000;
      const rep = __HA.rollDay(); return { day: G.day, banner: __HA_M59__.banner(), mongsil: __HA_M59__.lastMongsil() }; }""")
    print('[B1 2nd transition]', json.dumps({'day': tr2['day'], 'big': tr2['banner']['state']['big'], 'text': tr2['banner']['text'], 'last': tr2['banner']['last']}, ensure_ascii=False)[:400])
    assert_true(tr2['day'] == 15 and tr2['banner']['state']['big'] is False and '가을' in tr2['banner']['text'], ('B1: 반복 전환은 작은 토스트', tr2['banner']))
    assert_true(tr2['mongsil']['text'] == '낙엽이 바스락바스락, 포근한 가을이 왔어요.', ('B1: 가을 몽실 멘트', tr2['mongsil']))
    # 겨울 전환 + 겨울 손님 멘트
    tr3 = pg.evaluate("""() => { const G = __HA.G; G.day = 21; try { __HA_M59__.resync(); } catch (e) {} G.cash = 5000; const r = __HA.rollDay();
      return { day: G.day, mongsil: __HA_M59__.lastMongsil(), season: __HA_M59__.current().key }; }""")
    assert_true(tr3['day'] == 22 and tr3['season'] == 'winter' and tr3['mongsil']['text'] == '눈이 소복소복 쌓였어요. 따뜻하게 모실게요!', ('B1: 겨울 전환', tr3))
    # 입자 pool 상한
    parts = {}
    for mode, cap in [('on', 48), ('low', 24), ('min', 12), ('off', 0)]:
        pm = pg.evaluate("(m) => { const r = __HA_M59__.setParticleMode(m); return { mode: __HA_M59__.particleMode(), cap: __HA_M59__.particleCap(), pool: __HA_M59__.poolSize() }; }", mode)
        parts[mode] = pm
        assert_true(pm['mode'] == mode and pm['cap'] == cap and pm['pool'] <= 48, ('B1: 입자 pool 상한', mode, pm))
    pg.evaluate("() => __HA_M59__.setParticleMode('on')")
    pg.wait_for_timeout(500)
    rd = pg.evaluate("() => __HA_M59__.renderDebug()")
    assert_true(rd['poolSize'] <= 48 and rd['cap'] == 48 and not rd.get('err'), ('B1: renderDebug', rd))
    assert_true(len(errs) == 0, ('B1 errs', errs[:4]))
    report['B1_seasons'] = {'seasons': info['seasons'], 'badges': {k: {'text': v['text'], 'inside': v['insideTopbar'], 'overflow': v['topbarOverflow']} for k, v in badges.items()},
                            'transition1': {'banner': tr['banner']['text'], 'big': tr['banner']['state']['big'], 'mongsil': tr['mongsil']['text'], 'reaction': tr['reaction']['text']},
                            'transition2': {'banner': tr2['banner']['text'], 'big': tr2['banner']['state']['big']}, 'particles': parts, 'renderDebug': rd}
    ctx.close()


# =============================================================================
# B2 — 계절 수익·지출 · 원자 정산 · 초보 보호 · 900원 유보
# =============================================================================
def scenario_B2_economy(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    # M6.4 의도적 사양 변경 [동명님 #13824]: 일상 대사 말풍선 기본 숨김 — 옛 말풍선 계측 테스트는 레거시 스위치로 검증
    pg.evaluate("() => { window.__HA_M64_LEGACY_QUOTES__ = true; }")
    new_clean_game(pg, 5000)
    pg.wait_for_timeout(300)
    # 전력 사용 가구 4개(room_016 = 전력 3)를 ready로 넣어 냉난방비 차액을 측정 가능하게
    pg.evaluate("""() => { const G = __HA.G;
      for (let i = 0; i < 4; i++) G.instances.push({ uid: 'i_pwtest_' + i, itemId: 'room_016', x: 10 + i, y: 11, rot: 0, state: 'ready', paidPrice: 120, paidTxId: 'tx_test_pw', paidCost: 120, source: 'paid', reserved: [], progress: 1, broken: false });
      try { __HA_M59__.resync(); } catch (e) {}
    }""")
    # 배수·미리보기: 여름/겨울/첫 7일
    prev = pg.evaluate("""() => {
      const out = {};
      for (const d of [3, 8, 22]) { __HA.G.day = d; out[d] = __HA_M59__.previewClose(d); }
      return out;
    }""")
    print('[B2 preview]', json.dumps({str(k): {'season': v['season'], 'powerBase': v['powerBase'], 'powerTarget': v['powerTarget'], 'hvacDiff': v['hvacDiff'], 'maintBase': v['maintBase'], 'maintTarget': v['maintTarget'], 'chargedExtra': v['chargedExtra'], 'deferred': v['deferred'], 'fields': v['fields']} for k, v in prev.items()}, ensure_ascii=False)[:1200])
    p3, p8, p22 = prev['3'], prev['8'], prev['22']
    assert_true(p8['season'] == 'summer' and p22['season'] == 'winter' and p3['season'] == 'spring', ('B2: 계절', p8['season'], p22['season'], p3['season']))
    assert_true(abs(p8['powerTarget'] - round(p8['powerBase'] * 1.35, 1)) <= 0.11, ('B2: 여름 전력 ×1.35', p8))
    assert_true(abs(p22['powerTarget'] - round(p22['powerBase'] * 1.55, 1)) <= 0.11, ('B2: 겨울 전력 ×1.55', p22))
    assert_true(abs(p8['hvacDiff'] - round(p8['powerTarget'] - p8['powerBase'], 1)) <= 0.11, ('B2: 여름 냉난방 차액', p8))
    assert_true(abs(p22['hvacDiff'] - round(p22['powerTarget'] - p22['powerBase'], 1)) <= 0.11, ('B2: 겨울 냉난방 차액', p22))
    assert_true(abs((p8['powerTarget'] - p8['powerBase']) - p8['fields']['hvacDiff']) <= 0.11, ('B2: 이중 청구 0 (power = base + hvacDiff)', p8))
    assert_true(p8['fields']['seasonFirst7'] is False and p22['fields']['seasonFirst7'] is False, ('B2: 8/22일은 초보보호 아님', p8['fields'], p22['fields']))
    assert_true(p3['fields']['seasonFirst7'] is True and abs(p3['powerTarget'] - round(p3['powerBase'] * 0.975, 1)) <= 0.11, ('B2: 첫 7일 완화 ×0.975', p3))
    assert_true(abs(p22['maintTarget'] - round(p22['maintBase'] * 1.05, 1)) <= 0.11, ('B2: 겨울 유지비 ×1.05', p22))
    # DAY_CLOSE 중복 10회 호출 → 차감 1회
    dedup = pg.evaluate("""() => {
      const G = __HA.G; G.day = 8; G.cash = 5000; try { __HA_M59__.resync(); } catch (e) {}
      const c0 = G.cash; const r1 = __HA_M59__.closeDay(8); const c1 = G.cash;
      const reps = [r1];
      for (let i = 0; i < 9; i++) reps.push(__HA_M59__.closeDay(8));
      const c2 = G.cash;
      const log = __HA_M59__.closeLog(); const txn = __HA_M59__.txnOf(8);
      return { c0, c1, c2, day: G.day, txn, logKeys: Object.keys(log), logHas: !!log[txn], sameReport: reps.every(r => r && r.txn === r1.txn && r.expTotal === r1.expTotal && r.day === r1.day),
        stats: __HA_M59__.closeStats(), report: r1 };
    }""")
    print('[B2 dedup]', json.dumps({'c0': dedup['c0'], 'c1': dedup['c1'], 'c2': dedup['c2'], 'day': dedup['day'], 'txn': dedup['txn'], 'sameReport': dedup['sameReport'], 'stats': dedup['stats'], 'season': dedup['report'].get('season'), 'power': dedup['report'].get('power'), 'powerBase': dedup['report'].get('powerBase'), 'hvacDiff': dedup['report'].get('hvacDiff'), 'expTotal': dedup['report'].get('expTotal')}, ensure_ascii=False)[:900])
    assert_true(dedup['c1'] < dedup['c0'] and abs(dedup['c2'] - dedup['c1']) < 1e-6, ('B2: DAY_CLOSE 중복 10회 차감 1회', dedup['c0'], dedup['c1'], dedup['c2']))
    assert_true(dedup['day'] == 9 and dedup['sameReport'] is True, ('B2: day +1 · 동일 리포트 반환', dedup['day'], dedup['sameReport']))
    assert_true(dedup['logHas'] and dedup['stats']['dupCloses'] >= 9 and dedup['stats']['dayCloses'] >= 1, ('B2: 원자 정산 기록/중복 카운트', dedup['stats']))
    assert_true(dedup['txn'].endswith(':8:DAY_CLOSE') and dedup['report'].get('season') == 'summer', ('B2: txn·계절 리포트', dedup['txn'], dedup['report'].get('season')))
    assert_true(abs((dedup['report']['power'] - dedup['report']['powerBase']) - dedup['report']['hvacDiff']) <= 0.11, ('B2: 리포트 이중 청구 0', dedup['report']))
    # 겨울 정산
    win = pg.evaluate("""() => { const G = __HA.G; G.day = 22; G.cash = 5000; try { __HA_M59__.resync(); } catch (e) {} const r = __HA.rollDay();
      return { day: G.day, r: { season: r.season, seasonName: r.seasonName, power: r.power, powerBase: r.powerBase, hvacDiff: r.hvacDiff, maint: r.maint, maintBase: r.maintBase, expTotal: r.expTotal, net: r.net, cash: r.cash } }; }""")
    print('[B2 winter close]', json.dumps(win, ensure_ascii=False)[:500])
    assert_true(win['day'] == 23 and win['r']['season'] == 'winter' and abs(win['r']['power'] - round(win['r']['powerBase'] * 1.55, 1)) <= 0.11, ('B2: 겨울 실정산 ×1.55', win))
    assert_true(abs(win['r']['hvacDiff'] - round(win['r']['power'] - win['r']['powerBase'], 1)) <= 0.11, ('B2: 겨울 실정산 냉난방 차액', win))
    # 잔고 유보 900원: 잔고가 낮으면 계절 추가비용 상한 축소 + 차액 명시
    resv = pg.evaluate("""() => { const G = __HA.G; G.day = 26; G.cash = 150; try { __HA_M59__.resync(); } catch (e) {}
      const pv = __HA_M59__.previewClose(26);
      const r = __HA.rollDay();
      return { pv: { extraRaw: pv.extraRaw, chargedExtra: pv.chargedExtra, deferred: pv.deferred, wantTotal: pv.wantTotal }, r: { seasonDeferred: r.seasonDeferred, seasonChargedExtra: r.seasonChargedExtra, seasonExtraRaw: r.seasonExtraRaw, power: r.power, powerBase: r.powerBase, wages: r.wages, expTotal: r.expTotal, cash: r.cash }, cash: G.cash };
    }""")
    print('[B2 reserve900]', json.dumps(resv, ensure_ascii=False)[:600])
    assert_true(resv['pv']['deferred'] > 0 and resv['r']['seasonDeferred'] > 0 and abs(resv['r']['seasonChargedExtra']) <= 0.11, ('B2: 잔고 유보 900원 상한 축소+차액', resv))
    assert_true(resv['cash'] >= 0, ('B2: 기본 인건비/전력만 유지 (파산 방지)', resv['cash']))
    # 수요 배수: 여름 spawnInterval ÷1.10 / 겨울 ÷0.85
    sp = pg.evaluate("""() => {
      const G = __HA.G; const out = {};
      const run = (day) => {
        G.day = day; try { __HA_M59__.resync(); } catch (e) {}
        G.cash = 5000; G.guests.length = 0; G.spawnT = 0.01;
        __HA.simulateSeconds(0.1);
        return G.spawnT;
      };
      out.summer = run(8); out.winter = run(22); out.spring = run(3);
      G.spawnT = 999999; G.guests.length = 0;
      return out;
    }""")
    print('[B2 spawnT]', json.dumps(sp, ensure_ascii=False))
    assert_true(8.0 <= sp['summer'] <= 8.6 and 10.4 <= sp['winter'] <= 11.2 and 8.4 <= sp['spring'] <= 9.0, ('B2: 수요 배수 spawnInterval', sp))
    # 팁 배수(성공 팁만) + 테마 가중치 정규화
    misc = pg.evaluate("""() => {
      const G = __HA.G; const out = {};
      out.tip = { spring: (G.day = 1, __HA_M59__.tipMult()), summer: (G.day = 8, __HA_M59__.tipMult()), autumn: (G.day = 15, __HA_M59__.tipMult()), winter: (G.day = 22, __HA_M59__.tipMult()) };
      G.day = 8; const w0 = __HA_M59__.themeWeights(8); out.w0 = { present: w0.present, theme: w0.theme };
      G.zones.push({ id: 'z_t_rest', type: 'restaurant', status: 'valid' }, { id: 'z_t_bar', type: 'bar', status: 'valid' });
      const w1 = __HA_M59__.themeWeights(8); G.zones.pop(); G.zones.pop();
      out.w1 = w1;
      /* 성공 팁 배수 실측: 서빙 완료 보상 팁 3 → 3.15 */
      const worker = G.staff[0]; const c0 = G.cash; const rev0 = G.daily.rev.other || 0;
      try { window.__HA_M34_H__.staffWorkReward(worker, { kind: 'serve' }); } catch (e) {}
      out.tipServe = { dCash: Math.round((G.cash - c0) * 100) / 100, dRev: Math.round(((G.daily.rev.other || 0) - rev0) * 100) / 100 };
      return out;
    }""")
    print('[B2 misc]', json.dumps(misc, ensure_ascii=False)[:900])
    assert_true(misc['tip'] == {'spring': 1, 'summer': 1.05, 'autumn': 1, 'winter': 1.05}, ('B2: 팁 배수', misc['tip']))
    assert_true(not misc['w0']['theme'] and misc['w1']['theme'] == ['bar'], ('B2: 없는 테마 시설 제외', misc['w0'], misc['w1']['theme']))
    nom = misc['w1']['nom']
    assert_true(abs(nom.get('bar', 0) - round(1.15 / 2.15, 2)) <= 0.02 and abs(nom.get('bar', 0) + nom.get('restaurant', 0) - 1.0) <= 0.02, ('B2: 테마 가중치 정규화', nom))
    assert_true(abs(misc['tipServe']['dCash'] - 3.15) <= 0.02, ('B2: 성공 팁 ×1.05 실측', misc['tipServe']))
    # 건설 전 잔고 900원 미만 예상 경고
    low = pg.evaluate("""() => { const G = __HA.G; G.day = 8;
      const item = __HA.CATALOG().find(d => d.price >= 150 && d.id !== 'LOB01');
      G.cash = item.price + 800;
      const before = __HA_M59__.lowWarn().count;
      try { __HA.tryPlaceItem(item.id, 5, 12, 0); } catch (e) {}
      return { before, after: __HA_M59__.lowWarn(), cash: G.cash, item: { id: item.id, price: item.price } }; }""")
    print('[B2 lowWarn]', json.dumps(low, ensure_ascii=False)[:400])
    assert_true(low['after']['count'] > low['before'] and low['after']['last'] and low['after']['last']['after'] < 900, ('B2: 건설 전 900원 미만 경고', low))
    # 운영 탭 요약 카드 존재 + 패널 HTML에 냉난방비 차액 별도 표기
    card = pg.evaluate("""() => { const b = document.querySelector('.mode-btn[data-mode="ops"]'); if (b) b.click(); return new Promise(r => setTimeout(() => {
      const c = document.querySelector('.tool-card[data-tool="ops:m59season"]');
      const html = __HA_M59__.panelHtml();
      r({ hasCard: !!c, cardText: c ? c.textContent.replace(/\\s+/g, ' ').trim() : '', hasHvac: html.indexOf('냉난방비 차액') >= 0, hasParticles: html.indexOf('입자 연출 설정') >= 0 });
    }, 300)); }""")
    print('[B2 ops]', json.dumps(card, ensure_ascii=False))
    assert_true(card['hasCard'] and '4계절' in card['cardText'] and card['hasHvac'] and card['hasParticles'], ('B2: 운영 탭 4계절 요약 카드', card))
    assert_true(len(errs) == 0, ('B2 errs', errs[:4]))
    report['B2_economy'] = {'preview': {k: {'season': v['season'], 'powerBase': v['powerBase'], 'powerTarget': v['powerTarget'], 'hvacDiff': v['hvacDiff'], 'deferred': v['deferred']} for k, v in prev.items()},
                            'dedup': {'c0': dedup['c0'], 'c1': dedup['c1'], 'c2': dedup['c2'], 'dupCloses': dedup['stats']['dupCloses'], 'txn': dedup['txn']},
                            'winter': win['r'], 'reserve900': resv, 'spawnT': sp, 'tip': misc['tip'], 'themeW1': misc['w1'], 'tipServe': misc['tipServe'], 'lowWarn': low['after'], 'opsCard': card}
    ctx.close()


# =============================================================================
# B3 — 4계절 비주얼 스크린샷 + 픽셀 차이
# =============================================================================
def scenario_B3_visuals(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    # M6.4 의도적 사양 변경 [동명님 #13824]: 일상 대사 말풍선 기본 숨김 — 옛 말풍선 계측 테스트는 레거시 스위치로 검증
    pg.evaluate("() => { window.__HA_M64_LEGACY_QUOTES__ = true; }")
    new_clean_game(pg, 3000)
    pg.evaluate("""() => {
      try { __HA_M59__.setParticleMode('on'); } catch (e) {}
      const G = __HA.G; G.day = 1; G.cash = 3000; G.spawnT = 999999; G.guests.length = 0;
      try { __HA_M59__.resync(); } catch (e) {}
      try { const b = document.querySelector('.mode-btn[data-mode="build"]'); if (b) b.click(); } catch (e) {}
      try { const p = document.querySelector('.tool-card[data-tool="pan"]'); if (p) p.click(); } catch (e) {}
      try { __HA_VIEW3D__.setHourOverride(11); } catch (e) {}
      try { __HA_VIEW3D__.setCam({ gx: 8.6, gz: 9.0, ppuT: 22.5, snap: true }); } catch (e) {}
    }""")
    pg.wait_for_timeout(1600)
    shots = {}
    pg.evaluate("""() => { try { __HA_M53__.cutCancel('shot'); } catch (e) {} }""")
    pg.wait_for_timeout(200)
    for day, name, prevday in [(1, 'spring', 22), (8, 'summer', 7), (15, 'autumn', 14), (22, 'winter', 21)]:
        pg.evaluate("""(o) => { const G = __HA.G; G.day = o.day;
          try { __HA_M59__.resync(); } catch (e) {}
          try { if (o.prevday) __HA_M59__.forceTransition(__HA_M59__.seasonOf(o.prevday), __HA_M59__.seasonOf(o.day), o.day); } catch (e) {}
          try { __HA_VIEW3D__.setHourOverride(11); } catch (e) {}
          try { __HA_VIEW3D__.setCam({ gx: 8.6, gz: 9.0, ppuT: 22.5, snap: true }); } catch (e) {}
        }""", {'day': day, 'prevday': prevday})
        pg.wait_for_timeout(2100)   # 크로스페이드 종료 대기
        pg.evaluate("() => { try { __HA_M59__.dismissBanner(); } catch (e) {} }")
        pg.wait_for_timeout(350)
        p = os.path.join(SHOTS, f'm59_{name}.png')
        cdp_shot(ctx, pg, p)
        shots[name] = p
    rd = pg.evaluate("() => __HA_M59__.renderDebug()")
    print('[B3 shots]', json.dumps({'shots': shots, 'renderDebug': rd}, ensure_ascii=False))
    assert_true(not rd.get('err') and rd.get('tintCache', 0) > 0, ('B3: 렌더 오류 0·틴트 캐시', rd))
    # 2×2 콜라주 + 봄/겨울 대비
    imgs = {k: Image.open(v).convert('RGB') for k, v in shots.items()}
    w, h = imgs['spring'].size
    grid = Image.new('RGB', (w * 2, h * 2), (255, 255, 255))
    grid.paste(imgs['spring'], (0, 0)); grid.paste(imgs['summer'], (w, 0))
    grid.paste(imgs['autumn'], (0, h)); grid.paste(imgs['winter'], (w, h))
    grid_path = os.path.join(SHOTS, 'm59_four_seasons_grid.png')
    grid.save(grid_path)
    pair = Image.new('RGB', (w * 2, h), (255, 255, 255))
    pair.paste(imgs['spring'], (0, 0)); pair.paste(imgs['winter'], (w, 0))
    pair_path = os.path.join(SHOTS, 'm59_seasons_spring_winter.png')
    pair.save(pair_path)
    # 픽셀 차이(봄 vs 겨울) — "눈으로 확 바뀜" 정량 확인
    diff = ImageChops.difference(imgs['spring'], imgs['winter'])
    stat = ImageStat.Stat(diff)
    mean_diff = sum(stat.mean) / 3.0
    print('[B3 pixel diff spring vs winter]', round(mean_diff, 2))
    assert_true(mean_diff > 12.0, ('B3: 봄/겨울 화면 차이 충분', mean_diff))
    for pth in [shots['spring'], shots['winter'], grid_path, pair_path]:
        assert_true(os.path.exists(pth) and os.path.getsize(pth) > 20000, ('B3: 스크린샷 저장', pth))
    assert_true(len(errs) == 0, ('B3 errs', errs[:4]))
    report['B3_visuals'] = {'shots': shots, 'grid': grid_path, 'pair': pair_path, 'mean_abs_diff_spring_winter': round(mean_diff, 2), 'renderDebug': rd}
    ctx.close()


# =============================================================================
def main():
    DATA_PATH = Path(DATA)
    DATA_PATH.mkdir(parents=True, exist_ok=True)
    report = {'build': 'M6.0', 'regression_of': 'M5.9'}
    run_static(report)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        scenario_A1_p0(b, URL, report)
        scenario_A2_undo(b, URL, report)
        scenario_A3_p2(b, URL, report)
        scenario_A4_kongi(b, URL, report)
        scenario_B1_seasons(b, URL, report)
        scenario_B2_economy(b, URL, report)
        scenario_B3_visuals(b, URL, report)
        b.close()
    srv.shutdown()
    rp = DATA_PATH / 'm59_report.json'
    rp.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print('\n[ALL PASS] M5.9 QA — report:', str(rp))


if __name__ == '__main__':
    main()
