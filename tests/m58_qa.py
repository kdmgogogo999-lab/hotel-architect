#!/usr/bin/env python3
"""M5.8 QA — 1방 스타터 · 요리사 조리대 안쪽 · 서빙 전담 「콩이」 · GPT 실제 UI 버그 3건 수정

검증 (WebGL 완전 차단 헤드리스 Chromium 384×824)
 A  정적: BUILD=M5.9 · __HA_M58__ · m58_extras · 대비 CSS · README/ROADMAP 최신 · 외부 에셋 0 · m58 localStorage 0
 B  타이틀 화면 일시정지: 타이틀 열린 채 3.5초+ 경과 → 시간 불변 · 손님 0명 → 시작 후 재개
 C  1방 스타터 + 기존 저장 슬롯 무변경: 신규 UUID 유효 객실 1 · 접수/청소 · 기존 localStorage 슬롯 문자열 동일
    + 손님 HUD '입실/운영객실 · 대기 N' (초과 입실 오해 제거) + 스크린샷 screenshots/m58_starter_one_room.png
 D  쉬운 모드 복도 확장 = 단일 트랜잭션 + 5초 ↩ 되돌리기 (잔액 오차 0원) · 5초 경과 후 되돌리기 소멸
 E  조리대 안쪽 작업 셀 + 바깥 픽업 셀 — 4방향 회전 변환·BFS 검증·겹침 0 (오픈 주방 셀 / 벽 밀착 가상 슬롯)
 F  요리사 조리대 안쪽 상주 + 콩이 주문→픽업→서빙 완주:
     orderId 상태 ORDERED→COOKING→READY→CLAIMED→SERVED→PAID · 결제 1회 · 원재료 1회 ·
     요리사는 READY까지만(claim: cook만) · 콩이 server만 take/pickup/deliver · 대사 5줄 · 겹침 0 ·
     깊이 정렬(벽 → 요리사 → 조리대 상판) · 스크린샷 screenshots/m58_chef_inside_and_kongi.png
 G  서버 없음: 안내 경고 배지 + 주문 유예(대기시간 동결·취소 없음) → 1탭 콩이 고용 → 주문 재개
출력: data/m58_report.json
"""
import os
import sys
import json
import re
import base64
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


# =============================================================================
# A — 정적
# =============================================================================
def run_static(report):
    html = (Path(ROOT) / 'index.html').read_text(encoding='utf-8')
    m58 = (PROJ / 'm2_parts' / 'm58_extras.js').read_text(encoding='utf-8')
    css = (PROJ / 'm2_parts' / 'm3_style_extra.css').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8') if (PROJ / 'ROADMAP.md').exists() else ''
    st = {
        'build_tag': ('BUILD=M5.9' in html or 'BUILD=M6.0' in html or 'BUILD=M6.0.1' in html or 'BUILD=M6.1.1' in html or 'BUILD=M6.1.2' in html or 'BUILD=M6.2.2' in html or 'BUILD=M6.3.3' in html or 'BUILD=M6.5.6' in html) and ('data-build-end="M5.9"' in html or 'data-build-end="M6.0"' in html or 'data-build-end="M6.0.1"' in html or 'data-build-end="M6.1.1"' in html or 'data-build-end="M6.1.2"' in html or 'data-build-end="M6.2.2"' in html or 'data-build-end="M6.5.6"' in html),
        'diag_build': ("build: 'M5.9'" in html or "build: 'M6.0'" in html or "build: 'M6.0.1'" in html or "build: 'M6.1.1'" in html or "build: 'M6.1.2'" in html or "build: 'M6.2.2'" in html or "build: 'M6.5.6'" in html),
        'has_m58_api': '__HA_M58__' in html and 'kongDrawStat' in html and 'simPaused' in html,   # M6.0: Canvas2D 콩이(__HA_M58_DRAW__) 제거 → 3D 아틀라스 kongDrawStat
        'has_m58_part': 'M5.8 — 1방 스타터' in m58 and 'm58CompatMigrate' in m58 and ('m58DrawKong' not in m58),   # M6.0: m58DrawKong 완전 제거 확인
        'has_starter_marker': 'M5.8 — 신규 호텔 1방 스타터' in html,
        'has_chef_role': "ROLE_INFO.chef" in m58 and "STAFF_ROLES.indexOf('chef')" in m58,
        'has_undo_zones_changed': 'zonesChanged' in html and "'corridorExt'" in html,
        'has_kong_lines': all(s in html for s in ('주문 접수 완료! 금방 가져올게요!', '뜨끈할 때 배달 중이에요~', '짜잔! 맛있게 드세요!', '지글지글, 오늘도 맛있게!', '주문 나왔어요! 픽업 부탁해요!')),
        'has_order_states': all(s in html for s in ("'ORDERED'", "'COOKING'", "'READY'", "'CLAIMED'", "'SERVED'", "'PAID'", "'CANCELLED'")),
        'contrast_css': ('#8a5a0a' in css and '.guide-pill .gp-x' in css and '#6b4e2c' in css),
        'roadmap_m58': ('BUILD=M5.9' in roadmap or 'BUILD=M6.0' in roadmap or 'BUILD=M6.0.1' in roadmap or 'BUILD=M6.1.1' in roadmap or 'BUILD=M6.1.2' in roadmap or 'BUILD=M6.2.2' in roadmap or 'BUILD=M6.5.6' in roadmap) and 'M5.9' in roadmap,
        'readme_m58': ('BUILD=M5.9' in readme or 'BUILD=M6.0' in readme or 'BUILD=M6.0.1' in readme or 'BUILD=M6.1.1' in readme or 'BUILD=M6.1.2' in readme or 'BUILD=M6.2.2' in readme or 'BUILD=M6.5.6' in readme) and 'tests/m58_qa.py' in readme and 'tests/m571_qa.py' in readme,
        'readme_clean': ('backup/' not in readme and 'user_saved_values' not in readme and '@gmail' not in readme),
        'm58_no_external': (('http://' not in m58) and ('https://' not in m58) and ('localStorage' not in m58)),
    }
    print('[A static]', json.dumps(st, ensure_ascii=False))
    assert_true(all(st.values()), ('A static fail', {k: v for k, v in st.items() if not v}))
    report['A_static'] = st


# =============================================================================
# B — 타이틀 일시정지
# =============================================================================
def scenario_B_title_pause(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    s0 = pg.evaluate("""() => ({ intro: __HA_M34__.isIntroOpen(), paused: __HA_M58__.simPaused(), t: __HA.G.gameTime, guests: __HA.G.guests.length, day: __HA.G.day })""")
    assert_true(s0['intro'] is True and s0['paused'] is True, ('B: 타이틀 열림·일시정지', s0))
    pg.wait_for_timeout(3600)
    s1 = pg.evaluate("""() => ({ intro: __HA_M34__.isIntroOpen(), paused: __HA_M58__.simPaused(), t: __HA.G.gameTime, guests: __HA.G.guests.length, stats: __HA_M58__.stats() })""")
    print('[B title 3.6s]', json.dumps({'t0': s0['t'], 't1': s1['t'], 'guests': s1['guests'], 'pausedFrames': s1['stats']['pausedFrames']}, ensure_ascii=False))
    assert_true(s1['intro'] is True and abs(s1['t'] - s0['t']) < 0.05, ('B: 타이틀 중 시간 불변', s0['t'], s1['t']))
    # M6.4: 헤드리스 환경 프레임률 여유(3.6초간 ~16fps = 55~60프레임) → 임계 40 (타이틀 중 시간 불변·손님 0 은 그대로 검증)
    assert_true(s1['guests'] == 0 and s1['stats']['pausedFrames'] > 40, ('B: 타이틀 중 손님 0', s1))
    # 시작 → 재개
    enter_game(pg)
    pg.wait_for_timeout(300)
    s2 = pg.evaluate("""() => ({ intro: __HA_M34__.isIntroOpen(), paused: __HA_M58__.simPaused(), t: __HA.G.gameTime, stats: __HA_M58__.stats() })""")
    assert_true(s2['intro'] is False and s2['paused'] is False, ('B: 시작 후 재개', s2))
    assert_true(s2['stats']['resumeCount'] >= 1, ('B: resumeCount', s2['stats']))
    # 손님 등장까지 시뮬레이션 (2초 뒤 첫 손님)
    pg.evaluate("() => { __HA.simulateSeconds(4.2); }")
    s3 = pg.evaluate("() => ({ t: __HA.G.gameTime, guests: __HA.G.guests.length })")
    print('[B resumed]', json.dumps({'s2_t': s2['t'], 's3': s3, 'resume': s2['stats']['resumeCount']}, ensure_ascii=False))
    assert_true(s3['t'] > s2['t'] + 2.0 and s3['guests'] >= 1, ('B: 재개 후 시간 진행·손님 등장', s2, s3))
    assert_true(len(errs) == 0, ('B errs', errs[:4]))
    report['B_title_pause'] = {'t_paused': s1['t'], 'pausedFrames': s1['stats']['pausedFrames'], 'resumeCount': s2['stats']['resumeCount'], 'after': s3}
    ctx.close()


# =============================================================================
# C — 1방 스타터 · 기존 저장 슬롯 무변경 · HUD · 스크린샷
# =============================================================================
def scenario_C_starter_hud(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1300)
    enter_game(pg)
    pg.wait_for_timeout(400)
    # 기존 슬롯 저장 스냅샷 (신규 UUID 생성 전) — 활성 슬롯의 호텔 내용을 보존 비교
    before = pg.evaluate("""() => { const act = __HA_M34__.activeSlot(); const o = { slotId: act && act.id, m51: {} };
      for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (/^ha_m51_/.test(k)) o.m51[k] = localStorage.getItem(k); }
      for (const sfx of ['A', 'B']) { const raw = localStorage.getItem('ha_v4_slot_' + o.slotId + '_' + sfx); if (raw) { try { o[sfx] = JSON.parse(raw); } catch (e) {} } }
      return o; }""")
    assert_true(bool(before.get('slotId')) and bool(before.get('A') or before.get('B')), 'C: 기존 슬롯 저장 없음')
    res = pg.evaluate("""() => {
      try { __HA_M49__.suppressPending(); } catch (e) {}
      try { __HA_M50__.setLabels(false); } catch (e) {}
      const slot = __HA_M34__.createSlot('M5.8 새 호텔');
      try { __HA_M49__.suppressPending(); } catch (e) {}
      const G = __HA.G; G.cash = 3000;
      return { slotId: slot && slot.id, starter: __HA_M58__.starterInfo(),
        zones: G.zones.map(z => ({ t: z.type, n: z.name, r: [z.x1, z.y1, z.x2, z.y2], st: z.status })),
        inst: G.instances.map(i => i.itemId), staff: G.staff.map(s => s.role) };
    }""")
    after = pg.evaluate("""(sid) => { const o = { m51: {} };
      for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (/^ha_m51_/.test(k)) o.m51[k] = localStorage.getItem(k); }
      for (const sfx of ['A', 'B']) { const raw = localStorage.getItem('ha_v4_slot_' + sid + '_' + sfx); if (raw) { try { o[sfx] = JSON.parse(raw); } catch (e) {} } }
      return o; }""", before['slotId'])

    def slot_content(rec):
        # 최신 리비전 슬롯의 state(호텔 내용)만 비교 — savedAt/lastSeen 같은 시각 필드는 제외
        best = None
        for sfx in ('A', 'B'):
            v = rec.get(sfx)
            if v and (best is None or (v.get('revision', 0) > best.get('revision', 0))):
                best = v
        if not best:
            return None
        st = json.loads(best['state']) if isinstance(best.get('state'), str) else best.get('state')
        return {
            'day': st.get('day'), 'cash': st.get('cash'),   # gameTime 은 실시간 진행으로 당연히 흐름 → 제외
            'zones': [(z.get('id'), z.get('type'), z.get('x1'), z.get('y1'), z.get('x2'), z.get('y2'), z.get('status')) for z in st.get('zones', [])],
            'inst': [(i.get('uid'), i.get('itemId'), i.get('x'), i.get('y'), i.get('rot')) for i in st.get('instances', [])],
            'staff': [(s.get('id'), s.get('role'), s.get('name'), s.get('nick')) for s in st.get('staff', [])],
            'startMode': st.get('startMode'), 'tutDone': st.get('tutDone'),
        }

    unchanged = (slot_content(before) == slot_content(after)) and (before.get('m51') == after.get('m51'))
    changed_keys = [] if unchanged else [before['slotId']]
    print('[C starter]', json.dumps(res['starter'], ensure_ascii=False))
    print('[C slots preserved]', json.dumps({'slotId': before['slotId'], 'unchanged': unchanged, 'changed': changed_keys[:5], 'newSlot': res['slotId']}, ensure_ascii=False))
    assert_true(res['starter']['validRooms'] == 1, ('C: 신규 호텔 유효 객실 1개', res['starter']))
    assert_true(res['starter']['lobby'] >= 1 and res['starter']['corridor'] >= 1, ('C: 로비/복도 필수', res['starter']))
    roles = res['starter']['roles']
    assert_true(roles.get('reception', 0) >= 1 and roles.get('cleaner', 0) >= 1, ('C: 접수·청소 인력', roles))
    assert_true(roles.get('builder', 0) == 0 and roles.get('server', 0) == 0 and roles.get('chef', 0) == 0, ('C: 1방 스타터 직원 구성', roles))
    if not unchanged:
        cb, ca = slot_content(before), slot_content(after)
        diff = {k: (cb.get(k) if cb else None, ca.get(k) if ca else None) for k in (cb or {}) if (cb or {}).get(k) != (ca or {}).get(k)}
        print('[C diff]', json.dumps(diff, ensure_ascii=False)[:1500], 'm51same', before.get('m51') == after.get('m51'))
    assert_true(unchanged, ('C: 기존 저장 슬롯 변경됨', changed_keys[:5], before.get('m51') == after.get('m51')))
    assert_true(len([z for z in res['zones'] if z['t'] == 'room']) == 1, ('C: room zone 1개', res['zones']))

    # HUD: 1개 방에 손님 2명 → 초과 입실('2/1') 오해 없는 표기
    pg.evaluate("""() => { const G = __HA.G; G.cash = 3000; G.spawnT = 0.05;
      const st = __HA.G.zones.find(z => z.type === 'room'); if (st) st.clean = 100; try { __HA.refreshZones(); } catch (e) {} }""")
    hud = None
    for _ in range(80):
        hud = pg.evaluate("""() => { const G = __HA.G; G.spawnT = Math.min(G.spawnT, 0.1); __HA.simulateSeconds(0.5);
          const h = __HA_M58__.hud(); return { h: h, text: document.getElementById('guestPill').textContent, title: document.getElementById('guestPill').title, guests: G.guests.length }; }""")
        if hud['h']['wait'] >= 1 and hud['h']['inRoom'] >= 0 and hud['guests'] >= 2:
            break
    pg.wait_for_timeout(300)
    hud_dom = pg.evaluate("() => ({ text: document.getElementById('guestPill').textContent, title: document.getElementById('guestPill').title, data: document.getElementById('guestPill').getAttribute('data-m58') })")
    print('[C hud]', json.dumps({'hud': hud, 'dom': hud_dom}, ensure_ascii=False))
    assert_true('객실' not in hud_dom['text'] and (re.search(r'^\U0001F3E8\d+/\d+(·\U0001F465\d+(?:/\d+)?명)?(·\u23F3\d+팀)?$', hud_dom['text']) is not None or re.search(r'^\U0001F9F3 \d+/\d+( \u23F3\d+)?$', hud_dom['text']) is not None), ('C: HUD 표기 형식(M6.0 🏨X/Y·👥Z명·⏳W팀)', hud_dom))
    h = pg.evaluate("() => __HA_M58__.hud()")
    assert_true(h['inRoom'] <= h['op'], ('C: 입실 <= 운영객실', h))
    assert_true(('\u23F3' in hud_dom['text']) and h['wait'] >= 1, ('C: 대기 구분 표시', h, hud_dom))
    assert_true(('입실' in hud_dom['title'] and '운영 객실' in hud_dom['title']) or ('객실' in hud_dom['title'] and '투숙' in hud_dom['title'] and '대기' in hud_dom['title']), ('C: HUD 설명 title', hud_dom))

    # 스크린샷: 1방 스타터 + HUD (손님 1명 입실 + 대기 1명 이상 상태로 정리)
    pg.evaluate("""() => { const G = __HA.G; G.spawnT = 999999;
      for (let i = 0; i < 40; i++) { __HA.simulateSeconds(0.5); const h = __HA_M58__.hud(); for (const g of G.guests) { if (g.state === 'inRoom' && g.timer > 3) g.timer = 3; } if (h.inRoom >= 1 && h.wait >= 1) break; }
      G.spawnT = 999999; G.cash = 3000;
      try { __HA_M46__.guide.ok(); } catch (e) {}
      try { __HA_VIEW3D__.setHourOverride(11); } catch (e) {}
      try { const b = document.querySelector('.mode-btn[data-mode="build"]'); if (b) b.click(); } catch (e) {}
      try { const p = document.querySelector('.tool-card[data-tool="pan"]'); if (p) p.click(); } catch (e) {}
    }""")
    pg.wait_for_timeout(2400)
    pg.evaluate("() => { try { __HA_VIEW3D__.centerOnTile(8.2, 8.8); __HA_VIEW3D__.setCam({ ppuT: 44, snap: true }); } catch (e) {} }")
    pg.wait_for_timeout(600)
    shot = os.path.join(SHOTS, 'm58_starter_one_room.png')
    cdp_shot(ctx, pg, shot)
    report['C_starter_hud'] = {'starter': res['starter'], 'slots_unchanged': unchanged, 'hud_text': hud_dom['text'], 'hud_title': hud_dom['title'], 'shot': shot}
    assert_true(os.path.exists(shot) and os.path.getsize(shot) > 20000, 'C: 스크린샷 저장')
    assert_true(len(errs) == 0, ('C errs', errs[:4]))
    ctx.close()


# =============================================================================
# D — 쉬운 모드 복도 확장 + 5초 되돌리기 (0원 오차)
# =============================================================================
def scenario_D_corridor_undo(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    pre = pg.evaluate("""() => {
      try { __HA_M49__.suppressPending(); } catch (e) {}
      __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch (e) {}
      const G = __HA.G; G.cash = 5000; G.tutDone = true; G.goals.completed = 4; G.goals.achieved = [0,1,2,3,4];
      G.spawnT = 999999; G.guests.length = 0;
      try { __HA.refreshZones(); } catch (e) {}
      try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch (e) {}
      try { __HA_M40__.setEasy(true); } catch (e) {}
      const z = G.zones.find(z => z.type === 'corridor');
      const wall0 = G.tiles[7][15] ? { floor: G.tiles[7][15].floor, wall: !!G.tiles[7][15].wall, pw: !!G.tiles[7][15].pw } : null;
      return { cash: G.cash, corr: z ? [z.x1, z.y1, z.x2, z.y2] : null, wall0: wall0, timeout: (window.__HA_M44__ && __HA_M44__.undoTimeoutMs) || 0, zones: G.zones.length };
    }""")
    exp = pg.evaluate("""() => {
      const G = __HA.G; const c0 = G.cash;
      const q = __HA_M40__.corridorQuote();
      const r = __HA_M40__.expandCorridor();
      const z = G.zones.find(z => z.type === 'corridor');
      const us = __HA_M44__.undoState();
      const btn = document.querySelector('#m44UndoBtn');
      const toast = document.getElementById('toast');
      return { total: q && (q.total !== undefined ? q.total : null), cost: c0 - G.cash, cash: G.cash, corr: z ? [z.x1, z.y1, z.x2, z.y2] : null,
        undo: us, hasBtn: !!btn, toast: toast ? toast.textContent : '', zones: G.zones.length, r: r ? true : false };
    }""")
    print('[D expand]', json.dumps(exp, ensure_ascii=False)[:700])
    assert_true(exp['cost'] == 490, ('D: 복도 확장 비용 490', exp))
    assert_true(exp['corr'] == [2, 7, 19, 8] and exp['zones'] == pre['zones'], ('D: 복도 확장 결과', exp))
    assert_true(exp['undo'] and exp['undo']['kind'] == 'corridorExt' and exp['undo']['dCash'] == -490 and exp['undo'].get('zonesChanged') == 1, ('D: 단일 txn 되돌리기 기록', exp['undo']))
    assert_true(exp['hasBtn'] and '↩ 되돌리기' in exp['toast'], ('D: 5초 되돌리기 버튼', exp['toast']))
    assert_true(pre['timeout'] == 5000, ('D: 5초 타이머', pre['timeout']))
    # 5초 안에 되돌리기 → 잔액 오차 0원 복구
    pg.wait_for_timeout(260)
    un = pg.evaluate("""() => {
      const btn = document.querySelector('#m44UndoBtn'); if (!btn) return { noBtn: true };
      btn.click();
      const G = __HA.G; const z = G.zones.find(z => z.type === 'corridor');
      const t = G.tiles[7][15];
      return { cash: G.cash, corr: z ? [z.x1, z.y1, z.x2, z.y2] : null, zones: G.zones.length,
        wall: { floor: t.floor, wall: !!t.wall, pw: !!t.pw }, undo: __HA_M44__.undoState(), toast: document.getElementById('toast').textContent };
    }""")
    print('[D undo]', json.dumps(un, ensure_ascii=False)[:600])
    assert_true(un['cash'] == pre['cash'], ('D: 잔액 오차 0원', pre['cash'], un['cash']))
    assert_true(un['corr'] == pre['corr'] and un['zones'] == pre['zones'], ('D: 복도 구역 원복', pre['corr'], un['corr'], un['zones']))
    assert_true(un['wall'] == pre['wall0'], ('D: 타일 원복', pre['wall0'], un['wall']))
    assert_true(un['undo'] is None, ('D: 되돌리기 소비', un['undo']))
    # 두 번째 확장 → 5초 경과 후 되돌리기 소멸 (그 후 잔액 복구 불가)
    pg.wait_for_timeout(300)
    exp2 = pg.evaluate("() => { const G = __HA.G; const r = __HA_M40__.expandCorridor(); const q = __HA_M44__.undoState(); return { ok: !!r, dCash: q && q.dCash, hasBtn: !!document.querySelector('#m44UndoBtn') }; }")
    pg.wait_for_timeout(5400)
    gone = pg.evaluate("() => ({ undo: __HA_M44__.undoState(), hasBtn: !!document.querySelector('#m44UndoBtn'), cash: __HA.G.cash })")
    print('[D 5s expire]', json.dumps({'exp2': exp2, 'gone': gone}, ensure_ascii=False))
    assert_true(exp2['ok'] and exp2['dCash'] == -490, ('D: 2차 확장', exp2))
    assert_true(gone['undo'] is None and gone['hasBtn'] is False, ('D: 5초 후 되돌리기 소멸', gone))
    assert_true(gone['cash'] == pre['cash'] - 490, ('D: 5초 후 잔액 유지', gone['cash']))
    report['D_corridor_undo'] = {'cost': exp['cost'], 'cash_before': pre['cash'], 'cash_after_undo': un['cash'], 'timeoutMs': pre['timeout'], 'expired': True}
    assert_true(len(errs) == 0, ('D errs', errs[:4]))
    ctx.close()


# =============================================================================
# E — 조리대 안쪽/바깥 셀 4방향 회전·BFS·겹침 0
# =============================================================================
def scenario_E_rotation(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    pg.evaluate("""() => { try { __HA_M49__.suppressPending(); } catch (e) {} __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch (e) {} const G = __HA.G; G.cash = 90000; G.tutDone = true; G.goals.completed = 4; G.spawnT = 999999; G.guests.length = 0; try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch (e) {} }""")
    pg.wait_for_timeout(200)
    out = pg.evaluate("""() => {
      const res = [];
      const FRONTS = [[0,1],[-1,0],[0,-1],[1,0]];
      for (const wallBehind of [false, true]) {
        for (let rot = 0; rot < 4; rot++) {
          try { __HA_M49__.suppressPending(); } catch (e) {}
          __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch (e) {}
          const G = __HA.G;
          G.cash = 90000; G.tutDone = true; G.goals.completed = 4; G.spawnT = 999999; G.guests.length = 0; G.jobs.length = 0;
          try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch (e) {}
          G.staff.length = 0;
          __HA.hireStaff('chef');
          const def = __HA.ITEM_BY_ID['RES03'];
          /* 4방향 회전 검증판: 열린 잔디(19,11) 에 식당 구역 + RES03 하나 */
          const zr = __HA.paintZone('restaurant', 17, 9, 22, 13);
          const inst = __HA.tryPlaceItem('RES03', 19, 11, rot);
          if (!inst) { res.push({ wallBehind: wallBehind, rot: rot, error: 'place_fail' }); continue; }
          inst.state = 'ready';
          G.jobs.length = 0;
          try { __HA.refreshZones(); } catch (e) {}
          const f = FRONTS[rot];
          const cells = __HA.instCells(inst);
          let cx = 0, cz = 0; for (const c of cells) { cx += c[0] + 0.5; cz += c[1] + 0.5; } cx /= cells.length; cz /= cells.length;
          if (wallBehind) {
            for (const c of cells) {
              const bx = c[0] - f[0], by = c[1] - f[1];
              if (bx >= 0 && by >= 0 && bx < G.cols && by < G.rows) __HA.paintTile(bx, by, 'wall');
            }
          }
          /* 요리사가 조리대 상주 배정받도록 한 틱 */
          __HA.simulateSeconds(0.15);
          const plans = __HA_M51__.stationPlans();
          const posts = __HA_M51__.chefPosts();
          const p = plans.find(x => x.uid === inst.uid) || null;
          const post = posts[0] && posts[0].post ? posts[0].post : null;
          let pickupDirOk = false, insideDirOk = false;
          if (p && p.pickupCell) {
            const dx = (p.pickupCell[0] + 0.5) - cx, dz = (p.pickupCell[1] + 0.5) - cz;
            pickupDirOk = (Math.abs(dz - f[1]) < 0.9 && Math.abs(dx - f[0]) < 0.9) && (Math.abs(dx) + Math.abs(dz) > 0.4);
          }
          if (p) {
            if (p.insideMode === 'cell' && p.insideCell) {
              const dx = (p.insideCell[0] + 0.5) - cx, dz = (p.insideCell[1] + 0.5) - cz;
              insideDirOk = (Math.abs(dz + f[1]) < 0.9 && Math.abs(dx + f[0]) < 0.9);
            } else if (p.insideMode === 'vslot') {
              const dx = p.wx - cx, dz = p.wz - cz;
              insideDirOk = (Math.abs(dz + f[1] * 0.5) < 0.2 && Math.abs(dx + f[0] * 0.5) < 0.2);
            }
          }
          let overlap = 0;
          if (p && p.insideCell && p.pickupCell && p.insideCell[0] === p.pickupCell[0] && p.insideCell[1] === p.pickupCell[1]) overlap++;
          if (p && p.pickupCell) {
            for (const sv of G.staff) { if (Math.abs(sv.x - (p.pickupCell[0] + 0.5)) + Math.abs(sv.y - (p.pickupCell[1] + 0.5)) < 0.3) overlap++; }
            for (const g of G.guests) { if (Math.abs(g.x - (p.pickupCell[0] + 0.5)) + Math.abs(g.y - (p.pickupCell[1] + 0.5)) < 0.3) overlap++; }
          }
          res.push({ wallBehind: wallBehind, rot: rot, front: f, center: [cx, cz], plan: p, post: post, pickupDirOk: pickupDirOk, insideDirOk: insideDirOk, overlap: overlap,
            cells: cells, zone: zr ? [zr.x1, zr.y1, zr.x2, zr.y2] : null, instUid: inst.uid, chefVis: null });
        }
      }
      return res;
    }""")
    ok = True
    details = []
    for r in out:
        p = r['plan']
        good = bool(p and p['insideOk'] and p['pickupOk'] and r['pickupDirOk'] and r['insideDirOk'] and r['overlap'] == 0 and r['post'] and r.get('instUid') and r['post']['stationUid'] == r['instUid'] and r['post']['vslot'] == r['wallBehind'])
        if not good:
            ok = False
        details.append({'wallBehind': r['wallBehind'], 'rot': r['rot'], 'insideMode': p and p['insideMode'], 'insideCell': p and p['insideCell'], 'pickupCell': p and p['pickupCell'], 'wx': p and p['wx'], 'wz': p and p['wz'],
                        'pickupDirOk': r['pickupDirOk'], 'insideDirOk': r['insideDirOk'], 'overlap': r['overlap'], 'postVslot': r['post'] and r['post']['vslot'], 'chefVis': r['chefVis']})
    print('[E rotation]', json.dumps(details, ensure_ascii=False)[:2400])
    assert_true(ok, ('E: 4방향 회전 계획 실패', [d for d in details if not (d['pickupDirOk'] and d['insideDirOk'] and d['overlap'] == 0)][:4]))
    report['E_rotation'] = details
    assert_true(len(errs) == 0, ('E errs', errs[:4]))
    ctx.close()


# =============================================================================
# F — 요리사 안쪽 상주 + 콩이 주문→픽업→서빙 완주
# =============================================================================
F_SETUP = """(opts) => {
  opts = opts || {};
  try { __HA_M49__.suppressPending(); } catch (e) {}
  try { __HA_M50__.setLabels(false); } catch (e) {}
  __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch (e) {}
  const G = __HA.G; G.cash = 90000; G.tutDone = true; G.goals.completed = 4; G.goals.achieved = [0,1,2,3,4];
  G.spawnT = 999999; G.guests.length = 0; G.m38ui = { previewed: true };
  try { __HA.refreshZones(); } catch (e) {}
  try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch (e) {}
  try { __HA_M49__.clearReactions(); __HA_M49__.clearReactionDom(); } catch (e) {}
  try { __HA_M40__.setEasy(false); } catch (e) {}
  try { __HA_M52__.disposeAll(); } catch (e) {}
  try { __HA_M53__.resetStats(); } catch (e) {}
  try { window.__HA_M56__.reset && __HA_M56__.reset(); } catch (e) {}
  try { __HA_M51__.resetAll(); } catch (e) {}
  try { __HA_M43__.cancelPreset(); } catch (e) {}
  if (opts.chef !== false) { __HA.hireStaff('chef'); }
  if (opts.server !== false) { __HA.hireStaff('server'); const sv = G.staff.find(s => s.role === 'server'); if (sv) { sv.nick = '콩이'; sv.name = '콩이'; } }
  return { staff: G.staff.map(s => s.role + ':' + s.name) };
}"""


def scenario_F_chef_kongi(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    setup = pg.evaluate(F_SETUP, {})
    print('[F setup]', json.dumps(setup, ensure_ascii=False))
    # 레스토랑 세트 설치 (실제 확정 버튼 경로)
    pg.evaluate("() => { __HA_M43__.startPreset('restaurant'); }")
    pg.wait_for_timeout(350)
    r = pg.evaluate("() => { const e=document.getElementById('m43BuildBtn'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    assert_true(r is not None, 'F: 레스토랑 확정 버튼 없음')
    pg.mouse.click(r[0], r[1])
    pg.wait_for_timeout(500)
    pg.evaluate("() => { try { const b=document.getElementById('m56ContBtn'); if (b) b.click(); } catch(e){} }")
    pg.wait_for_timeout(350)
    pg.evaluate("() => { try { if (__HA_M50__.cutActive && __HA_M50__.cutActive()) __HA_M50__.skipCut(); } catch(e){} try { __HA_M51__.skipShowcase(); } catch(e){} try { __HA_M43__.cancelPreset(); } catch(e){} }")
    pg.wait_for_timeout(700)
    pg.evaluate("() => { const G = __HA.G; G.cash = 90000; G.guests.length = 0; G.spawnT = 999999; try { __HA_M51__.resetAll(); __HA_M51__.setBudgetLevel('basic'); __HA_M51__.setStock(40); __HA_M51__.setFame(50); } catch (e) {} try { __HA.refreshZones(); } catch (e) {} }")
    pg.wait_for_timeout(1500)
    pre = pg.evaluate("""() => { const G = __HA.G;
      const z = G.zones.find(z => z.type === 'restaurant');
      const plans = __HA_M51__.stationPlans();
      const posts = __HA_M51__.chefPosts();
      const res03 = G.instances.find(i => i.itemId === 'RES03');
      const wallBack = (function () { const t = G.tiles[2] && G.tiles[2][17]; return t ? !!t.wall : false; })();
      return { zone: z ? [z.x1, z.y1, z.x2, z.y2, z.status] : null, plans: plans, posts: posts, res03: res03 ? { uid: res03.uid, x: res03.x, y: res03.y, rot: res03.rot } : null, wallBack: wallBack,
        staff: G.staff.map(s => ({ id: s.id, role: s.role, name: s.name, nick: s.nick || '' })),
        order: __HA_VIEW3D__.drawOrder().map(o => ({ k: o.k, u: o.u, d: o.d, id: o.id })).filter(o => o.k === 'wall' || o.k === 'char' || o.k === 'item').slice(0, 120) }; }""")
    print('[F pre]', json.dumps({'zone': pre['zone'], 'plans': pre['plans'], 'posts': pre['posts'], 'res03': pre['res03'], 'wallBack': pre['wallBack'], 'staff': pre['staff']}, ensure_ascii=False)[:1500])
    assert_true(pre['zone'] and pre['zone'][4] == 'valid', ('F: 레스토랑 구역 valid', pre['zone']))
    plan03 = next((p for p in pre['plans'] if p['itemId'] == 'RES03'), None)
    assert_true(plan03 and plan03['ok'] and plan03['insideOk'] and plan03['pickupOk'], ('F: 조리대 계획 ok', plan03))
    chef = next((s for s in pre['staff'] if s['role'] == 'chef'), None)
    server = next((s for s in pre['staff'] if s['role'] == 'server'), None)
    assert_true(chef is not None and server is not None and server['nick'] == '콩이', ('F: 요리사/콩이 직원', pre['staff']))
    post = next((p for p in pre['posts'] if p['id'] == chef['id']), None)
    assert_true(post and post['post'] and post['post']['stationUid'] == plan03['uid'], ('F: 요리사 조리대 상주 배정', post))
    if plan03['insideMode'] == 'vslot':
        assert_true(abs(post['post']['wx'] - plan03['wx']) < 1e-6 and abs(post['post']['wz'] - plan03['wz']) < 1e-6 and post['post']['vslot'] is True, ('F: 가상 슬롯 좌표', post['post'], plan03))
    # 깊이 정렬: 벽(조리대 뒤) → 요리사 → 조리대 상판
    order = pre['order']
    idx = {}
    for i, o in enumerate(order):
        if o['k'] == 'wall' and o['u'] == 'w:17,2':
            idx['wall'] = i
        if o['k'] == 'char' and o['id'] == chef['id']:
            idx['chef'] = i
        if o['k'] == 'item' and o['u'] == plan03['uid']:
            idx['counter'] = i
    print('[F depth]', json.dumps({'wallBack': pre['wallBack'], 'idx': idx}, ensure_ascii=False))
    assert_true(pre['wallBack'], 'F: 조리대 뒤 벽(17,2) 없음')
    assert_true('wall' in idx and 'chef' in idx and 'counter' in idx and idx['wall'] < idx['chef'] < idx['counter'], ('F: 벽→요리사→조리대 상판 순서', idx))
    # 요리사가 그려지는 위치(vis)가 조리대 안쪽 슬롯인지 (논리 위치는 강사 시점 그대로일 수 있음)
    cd = pg.evaluate("() => { const d = __HA_VIEW3D__.debug(); const c = (d.charDirs || []).find(c => c.id === %s); return c ? { dir: c.dir, tile: c.tile, vis: c.vis } : null; }" % json.dumps(chef['id']))
    print('[F chef vis]', json.dumps({'cd': cd, 'wx': post['post']['wx'], 'wz': post['post']['wz']}, ensure_ascii=False))
    assert_true(cd and abs((cd['vis'][0] + 0.5) - post['post']['wx']) < 0.15 and abs((cd['vis'][1] + 0.5) - post['post']['wz']) < 0.15, ('F: 요리사 렌더 위치=안쪽 슬롯', cd, post['post']))

    # 손님 유도 → 주문 완주 관찰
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
      return { orders: __HA_M51__.orders(), dbg: __HA_M51__.debug(), log: __HA_M51__.orderLog(),
        posts: __HA_M51__.chefPosts(), servers: __HA_M51__.serverStaff(), quotes: __HA_M51__.quote(), kstat: __HA_M58__.kongStat() };
    }"""
    seen = {'phases': [], 'states': [], 'carry': False, 'quoteKong': False, 'quoteChef': False, 'chefSlotFixed': True, 'overlap': 0, 'kongDrawn0': None}
    paid = None
    shot = os.path.join(SHOTS, 'm58_chef_inside_and_kongi.png')
    shot_done = False
    for it in range(200):
        st = pg.evaluate(STEP, 0.5)
        for o in st['orders']:
            if o['phase'] not in seen['phases']:
                seen['phases'].append(o['phase'])
            if o['gptState'] and o['gptState'] not in seen['states']:
                seen['states'].append(o['gptState'])
        if seen['kongDrawn0'] is None:
            seen['kongDrawn0'] = st['kstat']['drawn']
        for p in st['posts']:
            if p['id'] == chef['id'] and p['post']:
                if p['post']['stationUid'] != plan03['uid'] or abs(p['post']['wx'] - post['post']['wx']) > 1e-6 or abs(p['post']['wz'] - post['post']['wz']) > 1e-6:
                    seen['chefSlotFixed'] = False
        for sv in st['servers']:
            if sv['carry']:
                seen['carry'] = True
        qq = st['quotes']
        if qq and qq.get('who') == 'kong':
            seen['quoteKong'] = True
        if qq and qq.get('who') == 'chef':
            seen['quoteChef'] = True
        # 완주 전 콩이 배달 순간 스크린샷
        dl = [o for o in st['orders'] if o['phase'] == 'deliver']
        if (not shot_done) and dl and seen['carry']:
            pg.evaluate("""() => { try { const p=document.querySelector('.spd-btn[data-spd="0"]'); if (p) p.click(); } catch(e) {}
              try { const b = document.querySelector('.mode-btn[data-mode="build"]'); if (b) b.click(); } catch (e) {}
              try { const p = document.querySelector('.tool-card[data-tool="pan"]'); if (p) p.click(); } catch (e) {}
              __HA_VIEW3D__.setHourOverride(12); }""")
            pg.wait_for_timeout(260)
            # 선택 해제 (구역 이름표·컨텍스트 바 제거 → 요리사·콩이 깔끔히 보이게)
            pg.evaluate("() => { try { __HA_M58__.deselect(); } catch(e){} }")
            pg.wait_for_timeout(300)
            pg.evaluate("() => { try { __HA_VIEW3D__.centerOnTile(17, 4.4); __HA_VIEW3D__.setCam({ ppuT: 104, snap: true }); } catch(e){} }")
            pg.wait_for_timeout(240)
            cdp_shot(ctx, pg, shot)
            shot_done = True
            pg.evaluate("() => { try { const p=document.querySelector('.spd-btn[data-spd=\"1\"]'); if (p) p.click(); } catch(e) {} }")
        # 완주 확인
        paid = None
        for oid, rec in st['log'].items():
            if rec['state'] == 'PAID':
                paid = (oid, rec)
                break
        if paid and shot_done:
            break
    assert_true(paid is not None, ('F: 주문 완주(PAID) 실패', seen, pg.evaluate("() => ({o:__HA_M51__.orders(), log:__HA_M51__.orderLog(), hold:__HA_M51__.holdLog()})")))
    oid, rec = paid
    print('[F paid]', json.dumps(rec, ensure_ascii=False))
    print('[F seen]', json.dumps(seen, ensure_ascii=False)[:800])
    assert_true(rec['states'] == ['ORDERED', 'COOKING', 'READY', 'CLAIMED', 'SERVED', 'PAID'], ('F: 상태기계 순서', rec['states']))
    assert_true(rec['payments'] == 1 and rec['stockDeduct'] == 1, ('F: 결제 1회·원재료 1회', rec))
    dbg = pg.evaluate("() => __HA_M51__.debug()")
    logall = pg.evaluate("() => __HA_M51__.orderLog()")
    assert_true(dbg.get('payments', 0) == sum(r['payments'] for r in logall.values()), ('F: 결제 수 == 완료 주문 수', dbg.get('payments'), logall))
    assert_true(dbg.get('stockDeducts', 0) == sum(r['stockDeduct'] for r in logall.values()), ('F: 원재료 차감 수 == 주문 수', dbg.get('stockDeducts'), logall))
    # 요리사 READY 까지만 · 콩이는 take/pickup/deliver
    cl = pg.evaluate("() => __HA_M51__.claimLog()")
    bad_claim = [c for c in cl if c['action'] == 'claim' and ((c['jobKind'] == 'cook' and c['staffId'] != chef['id']) or (c['jobKind'] in ('take', 'pickup', 'deliver') and c['staffId'] != server['id']))]
    cook_claims = [c for c in cl if c['action'] == 'claim' and c['jobKind'] == 'cook']
    srv_claims = [c for c in cl if c['action'] == 'claim' and c['jobKind'] in ('take', 'pickup', 'deliver')]
    print('[F claims]', json.dumps({'cook': len(cook_claims), 'server': len(srv_claims), 'bad': bad_claim[:3]}, ensure_ascii=False))
    assert_true(len(cook_claims) >= 1 and len(srv_claims) >= 3 and not bad_claim, ('F: 역할 분리 claim', cook_claims[:2], srv_claims[:3], bad_claim[:3]))
    # 대사 5줄 + 연속 중복 금지
    says = pg.evaluate("() => __HA_M51__.sayLog()")
    texts = [x['text'] for x in says]
    need = ['주문 접수 완료! 금방 가져올게요!', '뜨끈할 때 배달 중이에요~', '짜잔! 맛있게 드세요!', '지글지글, 오늘도 맛있게!', '주문 나왔어요! 픽업 부탁해요!']
    missing = [t for t in need if t not in texts]
    assert_true(not missing, ('F: 대사 5줄 누락', missing, texts))
    dup_consec = [1 for i in range(1, len(says)) if says[i]['who'] == says[i - 1]['who'] and says[i]['text'] == says[i - 1]['text'] and (says[i]['at'] - says[i - 1]['at']) < 9]
    assert_true(len(dup_consec) == 0, ('F: 같은 줄 연속 출력', says))
    # 콩이 렌더(Canvas) · 배달 중 트레이 들고 있음 · 요리사 상주 고정
    assert_true(seen['chefSlotFixed'], 'F: 요리사 상주 슬롯이 흔들림')
    assert_true(seen['carry'] and seen['quoteKong'] and seen['quoteChef'], ('F: 콩이 배달·대사 관찰', seen))
    kstat = pg.evaluate("() => __HA_M58__.kongStat()")
    assert_true(kstat['drawn'] > 10 and not kstat.get('err'), ('F: 콩이 드로잉', kstat))
    assert_true(shot_done and os.path.exists(shot) and os.path.getsize(shot) > 20000, 'F: 스크린샷 저장')
    report['F_chef_kongi'] = {'order': rec, 'states_seen': seen['states'], 'phases': seen['phases'], 'claim_cook': len(cook_claims), 'claim_server': len(srv_claims),
                              'says': texts[:12], 'kong': kstat, 'shot': shot, 'depth_idx': idx}
    assert_true(len(errs) == 0, ('F errs', errs[:4]))
    ctx.close()


# =============================================================================
# G — 서버 없음: 경고 + 주문 유예 + 1탭 고용 재개
# =============================================================================
def scenario_G_no_server(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    setup = pg.evaluate(F_SETUP, {'chef': True, 'server': False})
    print('[G setup]', json.dumps(setup, ensure_ascii=False))
    pg.evaluate("() => { __HA_M43__.startPreset('restaurant'); }")
    pg.wait_for_timeout(350)
    rr = pg.evaluate("() => { const e=document.getElementById('m43BuildBtn'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    pg.mouse.click(rr[0], rr[1])
    pg.wait_for_timeout(500)
    pg.evaluate("() => { try { const b=document.getElementById('m56ContBtn'); if (b) b.click(); } catch(e){} }")
    pg.wait_for_timeout(350)
    pg.evaluate("() => { try { if (__HA_M50__.cutActive && __HA_M50__.cutActive()) __HA_M50__.skipCut(); } catch(e){} try { __HA_M51__.skipShowcase(); } catch(e){} try { __HA_M43__.cancelPreset(); } catch(e){} }")
    pg.wait_for_timeout(600)
    pg.evaluate("() => { const G = __HA.G; G.cash = 90000; G.guests.length = 0; G.spawnT = 999999; try { __HA_M51__.resetAll(); __HA_M51__.setBudgetLevel('basic'); __HA_M51__.setStock(20); __HA_M51__.setFame(50); } catch (e) {} try { __HA.refreshZones(); } catch (e) {} }")
    pg.wait_for_timeout(1200)
    # 경고 배지 확인
    arr = pg.evaluate("() => ({ alert: document.getElementById('alertStrip').innerText, hasBadge: !!document.querySelector('[data-m58hire=\"server\"]'), hasChefBadge: !!document.querySelector('[data-m58hire=\"chef\"]'), servers: __HA_M51__.serverStaff().length })")
    print('[G alert]', json.dumps(arr, ensure_ascii=False)[:500])
    assert_true(arr['hasBadge'] and arr['servers'] == 0, ('G: 콩이 없음 경고 배지', arr))
    assert_true(arr['hasChefBadge'] is False, ('G: 요리사 있음 → 요리사 배지 없음', arr))
    # 손님 유도 → 주문 유예 상태
    pg.evaluate("() => { const G = __HA.G; G.spawnT = 0.05; const z = G.zones.find(z => z.type === 'room'); if (z) z.clean = 100; try { __HA.refreshZones(); } catch (e) {} }")
    STEP = """(dt) => { const G = __HA.G; G.spawnT = Math.min(G.spawnT, 0.1);
      const fi = __HA.GUEST_ROSTER.find(k => k.ar && k.ar.arch === 'foodie');
      for (const g of G.guests) { if (fi && (!g.kind || g.kind.ar.arch !== 'foodie')) { g.kindId = fi.id; g.kind = fi; }
        if (g.state === 'inRoom' && g.timer > 0.5) g.timer = 0.5; if (g.state === 'checkin' && g.timer > 0.5) g.timer = 0.5; }
      __HA.simulateSeconds(dt);
      return { orders: __HA_M51__.orders(), hold: __HA_M51__.holdLog(), dbg: __HA_M51__.debug() }; }"""
    held = None
    for it in range(80):
        st = pg.evaluate(STEP, 0.5)
        for o in st['orders']:
            if o['hold'] == 'no_server':
                held = o
                break
        if held:
            break
    assert_true(held is not None, ('G: 주문 유예(no_server) 미발생', pg.evaluate("() => ({o:__HA_M51__.orders(), h:__HA_M51__.holdLog()})")))
    w0 = held['waitT']
    # 홀드 중 8초 경과 → 대기시간 동결 · 취소 없음 · 주문은 ORDERED 유지
    st2 = pg.evaluate("""() => { __HA.simulateSeconds(8); const o = __HA_M51__.orders().find(x => x.hold === 'no_server'); const d = __HA_M51__.debug(); return { o: o, cancels: d.cancels, hold: __HA_M51__.holdLog().slice(-3), toast: document.getElementById('toast').textContent }; }""")
    print('[G hold 8s]', json.dumps({'w0': w0, 'o': st2['o'], 'cancels': st2['cancels'], 'toast': st2['toast']}, ensure_ascii=False)[:600])
    assert_true(st2['o'] is not None and st2['o']['hold'] == 'no_server' and st2['o']['gptState'] == 'ORDERED', ('G: 주문 유예 유지', st2['o']))
    assert_true(abs(st2['o']['waitT'] - w0) < 0.01 and st2['cancels'] == 0, ('G: 대기시간 동결·취소 없음', w0, st2['o']['waitT'], st2['cancels']))
    assert_true(len(st2['hold']) >= 1 and st2['hold'][-1]['reason'] == 'no_server', ('G: holdLog', st2['hold']))
    # 1탭 고용 → 콩이 합류 · 주문 재개
    c0 = pg.evaluate("() => __HA.G.cash")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const b = document.querySelector('[data-m58hire=\"server\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(400)
    hired = pg.evaluate("() => ({ servers: __HA_M51__.serverStaff(), cash: __HA.G.cash, hasBadge: !!document.querySelector('[data-m58hire=\"server\"]'), clicks: __HA_M58__.stats().hireClicks })")
    print('[G 1tap hire]', json.dumps(hired, ensure_ascii=False)[:500])
    assert_true(len(hired['servers']) == 1 and hired['servers'][0]['nick'] == '콩이', ('G: 1탭 콩이 고용', hired))
    assert_true(hired['cash'] < c0 and hired['clicks'] >= 1, ('G: 고용 비용 차감', c0, hired))
    # 재개: 주문이 ORDERED → COOKING/READY 로 진행
    adv = None
    for it in range(60):
        st3 = pg.evaluate(STEP, 0.5)
        log = pg.evaluate("() => __HA_M51__.orderLog()")
        rec = next((r for r in log.values() if r['gid'] == held['gid'] and r['orderId'] == held['orderId']), None)
        if rec and len(rec['states']) >= 2:
            adv = rec
            break
    print('[G resumed]', json.dumps(adv, ensure_ascii=False)[:400])
    assert_true(adv is not None and adv['states'][0] == 'ORDERED' and ('COOKING' in adv['states'] or 'READY' in adv['states']), ('G: 고용 후 주문 재개', adv))
    report['G_no_server'] = {'wait_frozen': w0, 'resumed_states': adv['states'] if adv else None, 'hire_clicks': hired['clicks'], 'badge': True}
    assert_true(len(errs) == 0, ('G errs', errs[:4]))
    ctx.close()


# =============================================================================
def main():
    DATA_PATH = Path(DATA)
    DATA_PATH.mkdir(parents=True, exist_ok=True)
    report = {'build': 'M6.0', 'regression_of': 'M5.8'}
    run_static(report)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        scenario_B_title_pause(b, URL, report)
        scenario_C_starter_hud(b, URL, report)
        scenario_D_corridor_undo(b, URL, report)
        scenario_E_rotation(b, URL, report)
        scenario_F_chef_kongi(b, URL, report)
        scenario_G_no_server(b, URL, report)
        b.close()
    srv.shutdown()
    rp = DATA_PATH / 'm58_report.json'
    rp.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print('\n[ALL PASS] M5.8 QA — report:', str(rp))


if __name__ == '__main__':
    main()
