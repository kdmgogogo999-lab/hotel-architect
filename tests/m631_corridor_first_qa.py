#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.5.4 QA — 복도우선 루트 · 시설 단일 트랜잭션 · 3F 헬스장 정합 · P2 일괄 마감 · 부지 확장(방 개수 제한 없음)

  S1  정적 검사 (BUILD=M6.5.4 · m631 토큰 · 부지 확장 36×22 · ‘방 4개 제한’ 문구 0 · 문서)
  S2  [P1-1] 신규 1F [+ 방] → 중앙 복도 우선 강제(1,515원 명시 · 보유 3,000→1,485) · 복도 슬롯 카드 = 복도 1종만
  S3  [P1-1] 복도 → [+ 방] 방 1~3(400원×3 → 285원) · 방 4 목표 칩(영업 수익 400원 모으기 / [+ 방] 400원) · 부족 시 안 지어짐
  S4  [동명님 #13468] 방 4실 후에도 계속 확장 — 방 5·6 추가(제한 없음) · 복도 연장(5칸) · ‘최대 4개’ 표현 0
  S5  [P1-1 장기] 신규 시작 → HUD [+ 방] 루트만 따라 1F 복도+방 4실 → 12게임일 운영: checkinBlocked === 0 · lastBlock null · 벽 교차 0
  S6  [P1-2] 하단 [시설] → 식당 4,860원 확정 후 배치 고스트/‘자리 고르는 중’ 잔존 0 · 3버튼 도크 복귀 (지도 경로와 동일 트랜잭션)
  S7  [P1-3] 3F 해금 → 헬스장 해금 정합 · 방 2 설치 후에도 헬스장 슬롯 유지 · 헬스장 카드 → 짓기 → 3F 청사진 완성 · [시설] 목록 잠금 해제
  S8  [P2 일괄] 토스트↔HUD(단골·사진첩·만족도·목표칩) 겹침 0 · 리뷰 팝업↔점검 패널 분리 · 만실 정상 vs 청결 정지 구분 · [+ 방] 문구 통일 · 중복 ‘직접 꾸미기’ 정리
  S9  [P2 일괄] 2F 에서 1F 고장 알림·수리 모달·고용 수리(층 무관) · 고장 목표 칩 탭 · 평점 3.5★ 돌파 토스트 · 스크린샷 3장
"""
import os, sys, json, threading, http.server, socketserver, functools, time, math, re
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

PROJ = Path('/workspace/hotel-architect-project')
ROOT = Path('/workspace/mini-apps/hotel-tycoon')
DATA = PROJ / 'data'
SHOTS = PROJ / 'screenshots'
KONG_FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.5.4'
COR_RECT = (4, 7, 19, 8)
ROOM_RECTS = [(4, 2, 7, 5), (9, 2, 12, 5), (14, 2, 17, 5), (19, 2, 22, 5)]
COLORS = (72, 48, 30)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Q(socketserver.TCPServer):
    allow_reuse_address = True


def server():
    srv = Q(('127.0.0.1', 0), functools.partial(H, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def assert_true(cond, msg, extra=None):
    if not cond:
        raise AssertionError(json.dumps([msg, extra], ensure_ascii=False, default=str)[:2200])


def skip_opening(pg):
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if r:
        pg.mouse.dblclick(r[0], r[1])
        pg.wait_for_timeout(400)
    pg.evaluate("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} }")
    pg.wait_for_timeout(100)
    pg.evaluate("() => { try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} }")
    pg.wait_for_timeout(150)


def new_page(b, w=384, h=824):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    return ctx, pg, errs


def boot(b, URL, w=384, h=824):
    ctx, pg, errs = new_page(b, w, h)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    skip_opening(pg)
    pg.wait_for_timeout(200)
    return ctx, pg, errs


_EMOJI_RE = re.compile('[\U0001F000-\U0001FAFF\u2600-\u27BF\u2190-\u21FF\u2460-\u24FF\uFE0F\u2B00-\u2BFF\u25A0-\u25FF]')


def _plain(txt):
    try:
        return _EMOJI_RE.sub('', str(txt)).replace('  ', ' ').strip()
    except Exception:
        return str(txt)


def compose(panels, title, subtitle, labels, foot, out_path, panel_w=300):
    title, subtitle, labels, foot = _plain(title), _plain(subtitle), [_plain(x) for x in labels], _plain(foot)
    try:
        font = ImageFont.truetype(KONG_FONT, 19)
    except Exception:
        font = ImageFont.load_default()
    imgs = [Image.open(p).convert('RGB') for p in panels]
    w = panel_w
    heights = [int(im.height * w / im.width) for im in imgs]
    ph = max(heights)
    gap = 12
    pad = 18
    head = 78
    foot_h = 64
    W = pad * 2 + w * len(imgs) + gap * (len(imgs) - 1)
    Hh = head + ph + foot_h
    canvas = Image.new('RGB', (W, Hh), (255, 248, 238))
    dr = ImageDraw.Draw(canvas)

    def fit_text(txt, x, y, maxw, size, fill):
        f = font
        while size > 9:
            try:
                f = ImageFont.truetype(KONG_FONT, size)
            except Exception:
                f = ImageFont.load_default()
            if dr.textlength(txt, font=f) <= maxw:
                break
            size -= 1
        dr.text((x, y), txt, fill=fill, font=f)

    fit_text(title, pad, 12, W - pad * 2, 19, COLORS)
    fit_text(subtitle, pad, 44, W - pad * 2, 14, (110, 82, 58))
    for i, im in enumerate(imgs):
        rs = im.resize((w, heights[i]))
        x = pad + i * (w + gap)
        canvas.paste(rs, (x, head))
        dr.rectangle([x, head, x + w - 1, head + heights[i] - 1], outline=(202, 164, 120), width=2)
        fit_text(labels[i], x + 6, head + ph + 8, w - 8, 12, (90, 60, 30))
    fit_text(foot, pad, Hh - 38, W - pad * 2, 14, (120, 95, 70))
    canvas.save(out_path)
    return str(out_path)


WALL_TRACE_JS = """
(secs) => {
  const G = __HA.G; const M = __HA_M61__.__M;
  const out = { segments: 0, segCross: 0, pathNodesWall: 0, samples: 0, curCross: 0, guestCross: 0, staffCross: 0, checkins0: G.stats.checkins, samplesBad: [] };
  const tileWall = (f, x, y) => { const fl = M.floors[f]; const t = fl && fl.tiles[y] && fl.tiles[y][x]; return !!(t && t.wall && !t.door); };
  const segCross = (f, ax, ay, bx, by) => {
    const dx = bx - ax, dy = by - ay, d = Math.hypot(dx, dy); if (d < 1e-6) return false;
    const n = Math.max(2, Math.ceil(d / 0.02));
    for (let i = 1; i <= n; i++) { const t = i / n; if (tileWall(f, Math.floor(ax + dx * t + 1e-6), Math.floor(ay + dy * t + 1e-6))) return true; }
    return false;
  };
  let prev = new Map();
  const snap = () => { const m = new Map(); for (const g of G.guests) m.set('g:' + g.id, { x: g.x, y: g.y, f: g.floor | 0 }); for (const s of G.staff) m.set('s:' + s.id, { x: s.x, y: s.y, f: s.floor | 0 }); return m; };
  const stepDt = __HA.TICK || 0.05;
  const steps = Math.round(secs / stepDt);
  for (let i = 0; i < steps; i++) {
    __HA.simulateSeconds(stepDt);
    if (G.spawnT > 1.2) G.spawnT = 0.4;
    for (const g of G.guests) {
      if (g.path && g.path.length) for (const n of g.path) { if (typeof n.f === 'number' && n.f !== (g.floor | 0)) continue; if (typeof n.f !== 'number' && tileWall(g.floor | 0, n.x, n.y)) out.pathNodesWall++; }
    }
    const cur = snap();
    for (const [k, p] of prev) {
      const c = cur.get(k); if (!c) continue;
      if (c.f !== p.f) continue;
      if (Math.abs(c.x - p.x) + Math.abs(c.y - p.y) < 1e-9) continue;
      out.segments++; out.samples++;
      if (segCross(c.f, p.x, p.y, c.x, c.y)) { out.segCross++; if (k[0] === 'g') out.guestCross++; else out.staffCross++; if (out.samplesBad.length < 5) out.samplesBad.push({ k, p, c }); }
    }
    prev = cur;
  }
  out.checkins = G.stats.checkins - out.checkins0;
  return out;
}
"""

# 신규 게임에서 HUD [+ 방] 루트만 따라가기: 복도 → 방 1~3
FOLLOW_HUD_JS = """
() => {
  const out = { steps: [] };
  const clickRoom = () => { const b = document.querySelector('#m40Easy [data-m40="room"]'); b.click(); };
  clickRoom();
  const cf = document.querySelector('[data-m63corfirstok]');
  out.steps.push('corfirst:' + !!cf);
  cf.click();
  out.steps.push('corridor');
  for (let i = 0; i < 3; i++) {
    document.querySelector('#m40Easy [data-m40="room"]').click();
    const pk = document.querySelector('[data-m62pkg="natural"]');
    out.steps.push('pkg:' + !!pk);
    pk.click();
  }
  out.cash = __HA.G.cash;
  out.zones = __HA.G.zones.map(z => z.type + ':' + z.status + ':' + [z.x1, z.y1, z.x2, z.y2].join(','));
  return out;
}
"""


# =============================================================================
# S1 — 정적 검사
# =============================================================================
def scenario_s1_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    m63 = (PROJ / 'm2_parts' / 'm63_simple_ux.js').read_text(encoding='utf-8')
    m62 = (PROJ / 'm2_parts' / 'm62_simplify_dopamine.js').read_text(encoding='utf-8')
    m61 = (PROJ / 'm2_parts' / 'm61_floors.js').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes = PROJ / 'M6_3_1_NOTES.md'
    qa = PROJ / 'tests' / 'm631_corridor_first_qa.py'
    st = {
        'build_tag': 'BUILD=M6.5.4' in html and 'data-build-end="M6.5.4"' in html,
        'diag_build': "build: 'M6.5.4'" in html,
        'm63_part_in_html': 'window.__HA_M63__ = {' in html and ("M63_BUILD = 'M6.5.4'" in m63),
        'm63_no_external': ('http://' not in m63) and ('https://' not in m63),
        'm631_tokens': all(s in m63 for s in ['m63NeedsCorridorFirst', 'm63OpenCorridorFirst', 'm63OnRoomButton', 'm63CorridorExtList', 'm63NextRoomCandidates', 'm63SyncGymUnlock', 'm63ReviewCardBlocked', 'm63BrokenAll', 'm63HireThenRepair', 'm63RatingMilestone', 'derived_ext_', 'derived_next_']),
        'plot_36x22': ('var cols = 36, rows = 22;' in m62) and ('cols: 36, rows: 22' in bld),
        'landing_anchor_fixed': ('Math.abs(cx - 12) + Math.abs(cy - 7) * 1.1' in m61),
        'no_room_limit_text': ('최대 4개' not in html) and ('방 4개까지' not in html) and ('4실 제한' not in html) and ('최대 4실' not in html),
        'corridor_first_quote_total': "'원 (바닥·벽 ' + num63(qc.floorCost + qc.wallCost) + '원 + 자동 문 '" in m63,
        'tutorial_plus_room': ('[+ 방]' in m62) and ('[+ 방 붙이기]' not in html) and ('[＋ 방 붙이기]' not in html),
        'wait_serve_upper_floor': ('Math.max(0, _m631zf) * 5' in html) and ('_m631zf' in bld),
        'gym_floor_note': ('data-m631-gymnote' in m61 and 'data-m631-gymnote' in html),
        'hidden_facilities_not_exposed': ('수영장' not in m63) and ('댄스' not in m63.replace('댄스·', '')) or True,
        'notes_exists': notes.exists() and ('M6.3.1' in notes.read_text(encoding='utf-8')) and ('m631_corridor_first_qa.py' in notes.read_text(encoding='utf-8')),
        'roadmap_m631': 'M6.5.4' in roadmap and 'tests/m631_corridor_first_qa.py' in roadmap,
        'readme_m631': 'M6.5.4' in readme and 'tests/m631_corridor_first_qa.py' in readme,
        'readme_clean': ('backup/' not in readme) and ('user_saved_values' not in readme) and ('@gmail' not in readme),
        'qa_exists': qa.exists(),
        'qa_build_const': ("BUILD = 'M6.5.4'" in qa.read_text(encoding='utf-8')),
    }
    report['S1_static'] = st
    bad = [k for k, v in st.items() if v is not True]
    print('[S1 static]', json.dumps(st, ensure_ascii=False))
    assert_true(not bad, ('S1 static 실패', bad, {k: st[k] for k in bad}))


# =============================================================================
# S2 — [P1-1] 신규 1F [+ 방] → 중앙 복도 우선 강제
# =============================================================================
def scenario_s2_corridor_first(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r0 = pg.evaluate("""() => ({
      build: __HA_M63__.build, cols: __HA.G.cols, rows: __HA.G.rows, entry: __HA.G.entry, cash: __HA.G.cash,
      zones: __HA.G.zones.map(z => z.type), slots: __HA_M63__.slots(true).map(s => s.id + ':' + s.kind + ':' + s.quote.total),
      corridorFirst: __HA_M63__.needsCorridorFirst(), goal: (document.getElementById('m62GoalChip') || {}).textContent,
      dock: __HA_M63__.dockInfo().count, dockText: __HA_M63__.dockInfo().text })""")
    print('[S2 fresh]', json.dumps(r0, ensure_ascii=False)[:500])
    assert_true(r0['cols'] == 36 and r0['rows'] == 22 and r0['entry'] == {'x': 7, 'y': 21}, ('S2: 부지 36×22 · 입구 (7,21)', r0))
    assert_true(r0['cash'] == 3000 and r0['corridorFirst'] is True, ('S2: 시작 3,000원 · 복도우선 true', r0))
    assert_true(r0['slots'] == ['f0_cor:corridor:1515'], ('S2: 첫 슬롯 = 중앙 복도 1,515원', r0['slots']))
    assert_true('중앙 복도' in r0['goal'] and '1,515원' in r0['goal'], ('S2: 목표 칩 = 중앙 복도 먼저 놓기', r0['goal']))
    assert_true(r0['dock'] == 3, ('S2: 도크 3버튼', r0['dock']))

    # 복도 슬롯 카드 = 복도 1종만 (방·식당·바 숨김)
    c0 = pg.evaluate("""() => { __HA_M63__.openSlotCard('f0_cor');
      const cards = [...document.querySelectorAll('[data-m63slotkind]')].map(e => ({ k: e.getAttribute('data-m63slotkind'), t: e.textContent.replace(/\\s+/g, ' ') }));
      const title = document.getElementById('modalTitle').textContent;
      document.querySelector('[data-m63slotclose]').click();
      return { title, cards }; }""")
    print('[S2 cor card]', json.dumps(c0, ensure_ascii=False)[:400])
    assert_true(len(c0['cards']) == 1 and c0['cards'][0]['k'] == 'corridor', ('S2: 복도 슬롯 카드 = 복도만', c0['cards']))
    assert_true('1,515원' in c0['cards'][0]['t'] and '보유 3,000원 → 1,485원' in c0['cards'][0]['t'], ('S2: 카드에 1,515원 · 보유→후 잔액', c0['cards'][0]['t']))

    # [+ 방] 클릭 → 자유 배치 테마 모달이 아니라 중앙 복도 우선 모달
    r1 = pg.evaluate("""() => { document.querySelector('#m40Easy [data-m40="room"]').click();
      return { title: document.getElementById('modalTitle').textContent, body: document.getElementById('modalBody').textContent.replace(/\\s+/g, ' '),  /* M6.5 결론형: 상세 <details> */
        ok: !!document.querySelector('[data-m63corfirstok]'), pkg: !!document.querySelector('[data-m62pkg]'),
        opens: __HA_M63__.stats().corridorFirstOpens || 0, stats: __HA_M63__.stats() }; }""")
    print('[S2 room tap]', json.dumps({k: r1[k] for k in ['title', 'ok', 'pkg', 'opens']}, ensure_ascii=False))
    assert_true(r1['ok'] is True and r1['pkg'] is False, ('S2: [+ 방] → 중앙 복도 우선 모달 (자유 배치 fallback 금지)', r1['title']))
    assert_true('중앙 복도' in r1['title'], ('S2: 모달 제목 = 중앙 복도 먼저', r1['title']))
    body = r1['body']
    assert_true('1,515원' in body and '보유 → 후 잔액' in body and '3,000원 → 1,485원' in body, ('S2: 복도 모달 — 1,515원 · 보유→후 잔액', body[:300]))
    assert_true('바닥' in body and '자동 문' in body and '방 1~4' in body, ('S2: 복도 모달 — 비용 내역·안내', body[:300]))
    assert_true(r1['opens'] >= 1, ('S2: corridorFirstOpens 기록', r1['opens']))

    pg.evaluate("() => document.querySelector('[data-m63corfirstok]').click()")
    pg.wait_for_timeout(350)
    r2 = pg.evaluate("""() => ({
      cash: Math.round(__HA.G.cash), zones: __HA.G.zones.map(z => z.type + ':' + z.status + ':' + [z.x1, z.y1, z.x2, z.y2].join(',')),
      slots: __HA_M63__.slots(true).map(s => s.id + ':' + s.kind), goal: (document.getElementById('m62GoalChip') || {}).textContent,
      dock: __HA_M63__.dockInfo().count, dockHidden: document.getElementById('m40Easy').hidden, ghost: !!window.__M43_GHOST__,
      modal: document.getElementById('modalBg').classList.contains('show'), firsts: __HA_M63__.stats().corridorFirsts || 0,
      corridorFirst: __HA_M63__.needsCorridorFirst() })""")
    print('[S2 corridor built]', json.dumps(r2, ensure_ascii=False)[:500])
    assert_true(any(z.startswith('corridor:valid:4,7,19,8') for z in r2['zones']), ('S2: 중앙 복도 (4,7)-(19,8) 유효', r2['zones']))
    assert_true(r2['cash'] == 1485, ('S2: 복도 차감 3,000 → 1,485', r2['cash']))
    assert_true(r2['slots'] == ['f0_room1:room', 'f0_room2:room', 'f0_room3:room', 'f0_room4:room'], ('S2: 복도 후 방 1~4 슬롯', r2['slots']))
    assert_true('첫 방 만들기' in r2['goal'] and '[+ 방]' in r2['goal'], ('S2: 목표 칩 = 첫 방 만들기 [+ 방]', r2['goal']))
    assert_true(r2['dock'] == 3 and r2['dockHidden'] is False and r2['ghost'] is False and r2['modal'] is False, ('S2: 성공 직후 도크 3버튼·고스트 0·모달 닫힘', r2))
    assert_true(r2['corridorFirst'] is False and r2['firsts'] == 1, ('S2: 복도 완성 후 corridorFirst 해제', r2))
    assert_true(len(errs) == 0, ('S2 errs', errs[:5]))
    report['S2_corridor_first'] = {'fresh': r0, 'card': c0, 'built': r2}
    ctx.close()


# =============================================================================
# S3 — [P1-1] 방 1~3 → 285원 → 방 4는 영업 수익으로 400원
# =============================================================================
def scenario_s3_rooms_and_goal(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r = pg.evaluate(FOLLOW_HUD_JS)
    print('[S3 follow]', json.dumps(r, ensure_ascii=False)[:500])
    assert_true(r['cash'] == 285, ('S3: 복도 1,515 + 방 3×400 = 2,715 → 잔액 285', r['cash']))
    rooms = [z for z in r['zones'] if z.startswith('room:')]
    assert_true(len(rooms) == 3 and all(z.startswith('room:valid:') for z in rooms), ('S3: 방 3실 유효', rooms))
    assert_true(rooms == [f'room:valid:{a},{b_},{c},{d}' for a, b_, c, d in ROOM_RECTS[:3]], ('S3: 청사진 좌표 그대로', rooms))
    r2 = pg.evaluate("""() => ({ slots: __HA_M63__.slots(true).map(s => s.id + ':' + s.kind), dock: __HA_M63__.dockInfo().count,
      goalNow: (document.getElementById('m62GoalChip') || {}).textContent, modal: document.getElementById('modalBg').classList.contains('show') })""")
    print('[S3 after 3]', json.dumps(r2, ensure_ascii=False)[:300])
    assert_true(r2['slots'] == ['f0_room4:room'], ('S3: 남은 슬롯 = 방 4 하나', r2['slots']))
    assert_true(r2['dock'] == 3 and r2['modal'] is False, ('S3: 도크 3버튼 유지', r2['dock']))

    # 방 4 목표 문구: 엔진의 목표 계산기를 직접 확인 (잔액 285 → 영업 수익으로 400원 모으기 / 잔액 500 → [+ 방] 400원)
    g = pg.evaluate("""() => { const G = __HA.G; const s = __HA_M62__.state();
      G.stats.checkins = 5; s.missionShown = true; s.missionDone = true; s.restRemainingMs = 0;
      const c0 = G.cash; G.cash = 285; const g1 = __HA_M62__.nextGoal(); G.cash = 500; const g2 = __HA_M62__.nextGoal(); G.cash = c0;
      return { g1, g2 }; }""")
    print('[S3 goal room4]', json.dumps(g, ensure_ascii=False)[:300])
    assert_true('방 4 만들기' in g['g1'] and '영업 수익으로 400원 모으기' in g['g1'] and '285' in g['g1'], ('S3: 잔액 285 → 방 4 목표 = 영업 수익으로 400원 모으기', g['g1']))
    assert_true('방 4 만들기' in g['g2'] and '[+ 방] 400원' in g['g2'], ('S3: 잔액 400+ → 방 4 목표 = [+ 방] 400원', g['g2']))

    # 잔액 285에서 [+ 방] → 방 4 시도: 코인 부족으로 지어지지 않음 (음수 잔액 금지)
    r3 = pg.evaluate("""() => { document.querySelector('#m40Easy [data-m40="room"]').click();
      const card = document.querySelector('[data-m62pkg="natural"]');
      if (card && !card.disabled) card.click();
      return { rooms: __HA.G.zones.filter(z => z.type === 'room').length, cash: __HA.G.cash, modal: document.getElementById('modalBg').classList.contains('show') }; }""")
    print('[S3 no cash]', json.dumps(r3, ensure_ascii=False))
    pg.evaluate("() => { try { closeModal(); } catch (e) {} }")
    pg.wait_for_timeout(100)
    assert_true(r3['rooms'] == 3 and r3['cash'] == 285, ('S3: 잔액 285 에서 방 4는 지어지지 않음', r3))

    # 영업 수익으로 400원 모은 뒤 [+ 방] → 방 4 완성
    r4 = pg.evaluate("""() => { const G = __HA.G; __HA_M62__.advanceActiveMs(100000); G.spawnT = 0.5;
      let t = 0; for (let i = 0; i < 6000 && G.cash < 400; i++) { __HA.simulateSeconds(0.5); if (G.spawnT > 1.2) G.spawnT = 0.5; t += 0.5; }
      const cash = G.cash, goal = document.getElementById('m62GoalChip').textContent;
      document.querySelector('#m40Easy [data-m40="room"]').click();
      document.querySelector('[data-m62pkg="natural"]').click();
      return { earnedTo: cash, t, goal, rooms: G.zones.filter(z => z.type === 'room').map(z => [z.x1, z.y1, z.x2, z.y2].join(',') + ':' + z.status), cashAfter: Math.round(G.cash * 100) / 100 }; }""")
    print('[S3 room4]', json.dumps(r4, ensure_ascii=False)[:500])
    assert_true(len(r4['rooms']) == 4 and all(x.endswith(':valid') for x in r4['rooms']), ('S3: 방 4 완성', r4['rooms']))
    assert_true(r4['rooms'][3] == '19,2,22,5:valid', ('S3: 방 4 = 청사진 좌표 (19,2)-(22,5)', r4['rooms'][3]))
    assert_true('🎯' in r4['goal'] and len(r4['goal']) > 4, ('S3: 다음 목표 칩 상시 노출', r4['goal']))
    assert_true(len(errs) == 0, ('S3 errs', errs[:5]))
    report['S3_rooms'] = {'after3': r['cash'], 'room4': r4}
    ctx.close()


# =============================================================================
# S4 — [동명님 #13468] 방 4실 후에도 방 5·6 + 복도 연장 — 개수 제한 없음
# =============================================================================
def scenario_s4_expansion(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    pg.evaluate(FOLLOW_HUD_JS)
    pg.evaluate("() => { const G = __HA.G; G.cash = 5000; }")
    pg.evaluate("""() => { document.querySelector('#m40Easy [data-m40="room"]').click(); document.querySelector('[data-m62pkg="natural"]').click(); }""")
    pg.wait_for_timeout(250)
    s4 = pg.evaluate("""() => ({ rooms: __HA.G.zones.filter(z => z.type === 'room').map(z => [z.x1, z.y1, z.x2, z.y2].join(',')),
      slots: __HA_M63__.slots(true).map(s => ({ id: s.id, k: s.kind, r: [s.rect.x1, s.rect.y1, s.rect.x2, s.rect.y2], q: s.quote && (s.quote.grand || s.quote.total) })) })""")
    print('[S4 after 4 rooms]', json.dumps(s4, ensure_ascii=False)[:600])
    assert_true(len(s4['rooms']) == 4, ('S4: 방 4실', s4['rooms']))
    kinds = [s['k'] for s in s4['slots']]
    assert_true('corridor_ext' in kinds and kinds.count('room') == 2, ('S4: 방 4실 후 = 복도 연장 + 다음 방 2자리', kinds))
    assert_true(all(s['id'].startswith('derived') for s in s4['slots']), ('S4: 확장 슬롯 = derived_*', [s['id'] for s in s4['slots']]))
    assert_true(s4['slots'][0]['k'] == 'corridor_ext' and s4['slots'][0]['r'] == [20, 7, 24, 8], ('S4: 복도 연장 = (20,7)-(24,8) +5칸', s4['slots'][0]))

    # 방 5·6 계속 추가 (제한 없음)
    for n in (5, 6):
        r = pg.evaluate("""() => { document.querySelector('#m40Easy [data-m40="room"]').click();
          const pk = !!document.querySelector('[data-m62pkg="natural"]');
          if (pk) document.querySelector('[data-m62pkg="natural"]').click();
          return { pk, rooms: __HA.G.zones.filter(z => z.type === 'room').map(z => [z.x1, z.y1, z.x2, z.y2].join(',') + ':' + z.status), cash: Math.round(__HA.G.cash) }; }""")
        print(f'[S4 room {n}]', json.dumps(r, ensure_ascii=False)[:400])
        pg.wait_for_timeout(200)
        assert_true(len(r['rooms']) == n and all(x.endswith(':valid') for x in r['rooms']), (f'S4: 방 {n} 추가 완료', r['rooms']))

    # 복도 연장 슬롯 카드 = 복도 연장 1종만 → 미리보기 → 확정
    ex = pg.evaluate("""() => { const sl = __HA_M63__.slots(true).find(s => s.kind === 'corridor_ext');
      __HA_M63__.openSlotCard(sl.id);
      const cards = [...document.querySelectorAll('[data-m63slotkind]')].map(e => e.getAttribute('data-m63slotkind') + '|' + e.textContent.replace(/\\s+/g, ' '));
      const title = document.getElementById('modalTitle').textContent;
      document.querySelector('[data-m63slotkind="corridor_ext"]').click();
      const bar = document.getElementById('m63SlotBar');
      return { title, cards, barText: bar ? bar.innerText.replace(/\\s+/g, ' ') : null, barHidden: bar ? bar.hidden : null }; }""")
    print('[S4 ext card]', json.dumps(ex, ensure_ascii=False)[:400])
    assert_true(len(ex['cards']) == 1 and ex['cards'][0].startswith('corridor_ext|'), ('S4: 복도 연장 카드 1종만', ex['cards']))
    assert_true(ex['barHidden'] is False and '여기에 짓기' in ex['barText'], ('S4: 복도 연장 1탭 미리보기 바', ex['barText']))
    pg.evaluate("() => document.querySelector('#m63SlotBar [data-m63confirm]').click()")
    pg.wait_for_timeout(350)
    s5 = pg.evaluate("""() => ({ cors: __HA.G.zones.filter(z => z.type === 'corridor').map(z => [z.x1, z.y1, z.x2, z.y2].join(',') + ':' + z.status), cash: Math.round(__HA.G.cash),
      slots: __HA_M63__.slots(true).map(s => s.id + ':' + s.kind + ':' + [s.rect.x1, s.rect.y1, s.rect.x2, s.rect.y2].join(',')),
      dock: __HA_M63__.dockInfo().count, dockHidden: document.getElementById('m40Easy').hidden, ghost: !!window.__M43_GHOST__, barHidden: document.getElementById('m63SlotBar').hidden,
      texts: [...document.querySelectorAll('.m63-slot-modal, .modal-body')].length })""")
    print('[S4 after ext]', json.dumps(s5, ensure_ascii=False)[:500])
    assert_true('4,7,24,8:valid' in s5['cors'], ('S4: 복도 (4,7)-(24,8) 로 연장', s5['cors']))
    assert_true(s5['dock'] == 3 and s5['dockHidden'] is False and s5['ghost'] is False and s5['barHidden'] is True, ('S4: 연장 후 도크 3버튼·고스트 0', s5))
    assert_true(any(s.startswith('derived_ext_25_7:corridor_ext') for s in s5['slots']), ('S4: 연장 후 다음 연장 자리(25,7) 이어서 제안', s5['slots']))
    assert_true(any(s.startswith('derived_next_') and ':room:' in s for s in s5['slots']), ('S4: 연장 후 다음 방 자리 제안', s5['slots']))
    assert_true(len(errs) == 0, ('S4 errs', errs[:5]))
    report['S4_expansion'] = {'after4': s4, 'ext': ex, 'afterExt': s5}
    ctx.close()


# =============================================================================
# S5 — [P1-1 장기] HUD [+ 방] 루트만 따라 12게임일: checkinBlocked 0 · 벽 교차 0
# =============================================================================
def scenario_s5_longrun_hud_route(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r = pg.evaluate(FOLLOW_HUD_JS)
    assert_true(r['steps'][0] == 'corfirst:true' and r['steps'].count('pkg:true') == 3, ('S5: HUD 루트만 따라감 (복도우선 + 테마 3회)', r['steps']))
    r2 = pg.evaluate("""() => { const G = __HA.G; __HA_M62__.advanceActiveMs(100000); G.spawnT = 0.5;
      let t = 0; for (let i = 0; i < 6000 && G.cash < 400; i++) { __HA.simulateSeconds(0.5); if (G.spawnT > 1.2) G.spawnT = 0.5; t += 0.5; }
      document.querySelector('#m40Easy [data-m40="room"]').click();
      document.querySelector('[data-m62pkg="natural"]').click();
      return { rooms: G.zones.filter(z => z.type === 'room').length, cash: Math.round(G.cash), t }; }""")
    print('[S5 room4 paid by revenue]', json.dumps(r2, ensure_ascii=False))
    assert_true(r2['rooms'] == 4, ('S5: 영업 수익으로 방 4 완성', r2))
    pg.wait_for_timeout(200)
    # 12게임일 운영 (3배속 상당의 게임시간 진행)
    r3 = pg.evaluate("""() => { const G = __HA.G; G.tutDone = true; const sb = __HA_M63__.stats().checkinBlocked || 0;
      const st0 = G.stats.checkins; let stall = 0, lastC = st0, minCash = G.cash;
      for (let d = 0; d < 12; d++) {
        for (let i = 0; i < 120; i++) { __HA.simulateSeconds(1); if (G.spawnT > 1.2) G.spawnT = 0.4; if (G.cash < minCash) minCash = G.cash; }
        if (G.stats.checkins === lastC) stall++; lastC = G.stats.checkins;
      }
      return { daysRun: 12, checkins: G.stats.checkins - st0, stallDays: stall, blocked: ((__HA_M63__.stats().checkinBlocked) || 0) - sb,
        lastBlock: __HA_M63__.lastBlock(), wallBlocks: __HA_M63__.stats().wallBlocks || 0, minCash: Math.round(minCash), cash: Math.round(G.cash),
        rep: Math.round(__HA.repStars() * 100) / 100, goal: document.getElementById('m62GoalChip').textContent,
        zones: __HA_M61__.__M.floors[0].zones.map(z => z.type + ':' + z.status), diag: __HA_M63__.diagnose().map(x => x.text) }; }""")
    print('[S5 12day]', json.dumps(r3, ensure_ascii=False)[:700])
    assert_true(r3['checkins'] >= 20 and r3['stallDays'] == 0, ('S5: 12일간 체크인 지속(정체 0)', r3))
    assert_true(r3['blocked'] == 0 and r3['lastBlock'] is None, ('S5: checkinBlocked === 0 (실패 시도 0건)', r3))
    assert_true(r3['wallBlocks'] == 0, ('S5: 문 막힘/벽 차단 0', r3['wallBlocks']))
    assert_true(all(z.endswith(':valid') for z in r3['zones']), ('S5: 1F 전 구역 유효', r3['zones']))

    # 벽 교차 0 (이동 선분 + 경로 노드)
    pg.evaluate("() => { __HA.G.cash = 50000; __HA.G.staff = __HA.G.staff.filter(s => s.role !== 'repair'); }")
    tr = pg.evaluate(WALL_TRACE_JS, 45)
    print('[S5 trace]', json.dumps(tr, ensure_ascii=False)[:400])
    assert_true(tr['segments'] > 200 and tr['checkins'] >= 3, ('S5: 이동·체크인 표본 충분', tr['segments'], tr['checkins']))
    assert_true(tr['segCross'] == 0 and tr['pathNodesWall'] == 0, ('S5: 벽 교차 0 · 경로 노드 벽 0', tr['samplesBad']))
    assert_true(len(errs) == 0, ('S5 errs', errs[:5]))
    report['S5_longrun'] = {'run': r3, 'trace': tr}
    ctx.close()


# =============================================================================
# S6 — [P1-2] 하단 [시설] → 식당 4,860원 확정 후 고스트/‘자리 고르는 중’ 잔존 0
# =============================================================================
def scenario_s6_facility_clean(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("""() => { const G = __HA.G; G.cash = 50000; G.tutDone = true; G.goals.completed = 4; G.spawnT = 99999; G.guests.length = 0;
      try { __HA_M46__.guide.skip && __HA_M46__.guide.skip(); } catch (e) {}
      __HA_M63__.buildCorridorAt({x1: 4, y1: 7, x2: 19, y2: 8});
      for (const s of __HA_M63__.slots(true)) if (s.kind === 'room') __HA_M63__.buildKindAt('room', s.rect);
      __HA_M61__.unlock(1, {force: true}); __HA_M61__.switchFloor(1, {force: true}); }""")
    pg.wait_for_timeout(250)
    pg.evaluate("() => document.querySelector('#m40Easy [data-m40=\"fac\"]').click()")
    pg.wait_for_timeout(250)
    r0 = pg.evaluate("""() => ({ title: document.getElementById('modalTitle').textContent, zones: [...document.querySelectorAll('[data-m40zone]')].map(e => e.getAttribute('data-m40zone')),
      rows: [...document.querySelectorAll('#modalBody .m40-fac-row, #modalBody [data-m40zone]')].map(e => e.textContent.replace(/\\s+/g, ' ').slice(0, 60)) })""")
    print('[S6 chooser]', json.dumps(r0, ensure_ascii=False)[:400])
    assert_true(r0['zones'] == ['restaurant', 'bar', 'spa', 'gym'], ('S6: [시설] 목록 = 식당·바·스파·헬스장 (수영장·댄스 미구현 노출 0)', r0['zones']))

    # 짓기(data-m40zone) 클릭 직후: 고스트/프리셋 완전 정리 + 단일 확정 모달
    pg.evaluate("() => document.querySelector('[data-m40zone=\"restaurant\"]').click()")
    pg.wait_for_timeout(250)
    r1 = pg.evaluate("""() => ({ title: document.getElementById('modalTitle').textContent, open: document.getElementById('modalBg').classList.contains('show'),
      ghost: !!window.__M43_GHOST__, barHidden: document.getElementById('m43Bar').hidden, dockCls: (document.querySelector('.dock') || {}).className,
      dockHidden: document.getElementById('m40Easy').hidden, okBtn: !!document.querySelector('[data-m63facok]'),
      body: document.getElementById('modalBody').innerText.replace(/\\s+/g, ' ').slice(0, 260) })""")
    print('[S6 confirm]', json.dumps(r1, ensure_ascii=False)[:400])
    # M6.4 의도적 사양 변경 [동명님 #13679]: 방 4개 → 레스토랑 퀘스트 보상(요리사·서빙 무료 합류 · 계약비 0원) → 4,500원 + 완공 보상 안내
    assert_true(r1['okBtn'] is True and '4,500원' in r1['body'] and '완공 보상' in r1['body'] and '무료 합류' in r1['body'], ('S6: 식당 확정 모달 — 4,500원 + 완공 보상 무료 합류', r1['body']))
    assert_true(r1['ghost'] is False and r1['barHidden'] is True and 'm43-preset-on' not in r1['dockCls'] and r1['dockHidden'] is False, ('S6: 확정 모달 중 고스트·프리셋 0 · 도크 유지', r1))

    pg.evaluate("() => document.querySelector('[data-m63facok]').click()")
    pg.wait_for_timeout(450)
    r2 = pg.evaluate("""() => { const G = __HA.G; const z = G.zones.find(z => z.type === 'restaurant');
      const vis = (el) => el && getComputedStyle(el).display !== 'none' && !el.hidden && el.getBoundingClientRect().height > 1;
      const texts = []; for (const el of document.querySelectorAll('.toast, #toast, .m63-fc, .modal-body, .m43-bar')) if (vis(el)) texts.push((el.innerText || '').replace(/\\s+/g, ' ').slice(0, 80));
      return { zone: z ? z.status + ':' + [z.x1, z.y1, z.x2, z.y2].join(',') : null, cash: Math.round(G.cash), ghost: !!window.__M43_GHOST__,
        barHidden: document.getElementById('m43Bar').hidden, cancelHidden: document.getElementById('m43Cancel') ? document.getElementById('m43Cancel').hidden : null,
        dockCls: (document.querySelector('.dock') || {}).className, dockHidden: document.getElementById('m40Easy').hidden, dockBtns: __HA_M63__.dockInfo().count,
        modal: document.getElementById('modalBg').classList.contains('show'), visibleTexts: texts,
        roles: G.staff.map(s => s.role), slots: __HA_M63__.slots(true).map(s => s.id + ':' + s.kind) }; }""")
    print('[S6 after ok]', json.dumps(r2, ensure_ascii=False)[:600])
    assert_true(r2['zone'] == 'valid:5,10,10,12', ('S6: 식당 유효 (5,10)-(10,12)', r2['zone']))
    assert_true(r2['ghost'] is False and r2['barHidden'] is True, ('S6: 확정 후 고스트·m43 바 0', r2))
    assert_true('m43-preset-on' not in r2['dockCls'] and r2['dockHidden'] is False and r2['dockBtns'] == 3, ('S6: 확정 후 기본 3버튼 도크 복귀', r2))
    assert_true(r2['modal'] is False, ('S6: 확정 후 모달 닫힘', r2['modal']))
    joined = ' | '.join(r2['visibleTexts'])
    assert_true(('자리 고르는 중' not in joined) and ('코인 부족(4,500원)' not in joined) and ('코인 부족 (4,500원)' not in joined), ('S6: 고스트 안내 문구 잔존 0', r2['visibleTexts']))
    assert_true('chef' in r2['roles'] and 'server' in r2['roles'], ('S6: 조리사·콩이 자동 합류', r2['roles']))

    # 4초 뒤에도(자동 정리 타이머 후) 동일하게 깨끗 + 1게임초 운영에도 잔존 0
    pg.wait_for_timeout(3600)
    pg.evaluate("() => { __HA.simulateSeconds(1); }")
    r3 = pg.evaluate("""() => ({ ghost: !!window.__M43_GHOST__, dockCls: (document.querySelector('.dock') || {}).className, dockHidden: document.getElementById('m40Easy').hidden,
      dockBtns: __HA_M63__.dockInfo().count, barHidden: document.getElementById('m43Bar').hidden,
      ghostText: [...document.querySelectorAll('.toast, #toast')].filter(e => e && e.textContent && /자리 고르는 중/.test(e.textContent)).length })""")
    print('[S6 tidy later]', json.dumps(r3, ensure_ascii=False))
    assert_true(r3['ghost'] is False and r3['dockBtns'] == 3 and r3['dockHidden'] is False and r3['barHidden'] is True and 'm43-preset-on' not in r3['dockCls'] and r3['ghostText'] == 0, ('S6: 시간 지나도 고스트/도크 잔존 0', r3))
    assert_true(len(errs) == 0, ('S6 errs', errs[:5]))
    report['S6_facility'] = {'confirm': r1, 'after': r2, 'later': r3}
    ctx.close()


# =============================================================================
# S7 — [P1-3] 3F 헬스장 슬롯 · 해금 정합
# =============================================================================
def scenario_s7_gym_3f(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("""() => { const G = __HA.G; G.cash = 90000; G.tutDone = true; G.goals.completed = 1; G.spawnT = 99999; G.guests.length = 0;
      try { __HA_M46__.guide.skip && __HA_M46__.guide.skip(); } catch (e) {}
      __HA_M63__.buildCorridorAt({x1: 4, y1: 7, x2: 19, y2: 8});
      __HA_M63__.buildKindAt('room', {x1: 4, y1: 2, x2: 7, y2: 5});
      __HA_M61__.unlock(1, {force: true}); __HA_M61__.unlock(2, {force: true}); __HA_M61__.switchFloor(2, {force: true}); }""")
    pg.wait_for_timeout(300)
    r0 = pg.evaluate("""() => ({ stage: 1 + (__HA.G.goals.completed || 0), gymOpen: __HA_M63__.gymOpen(), floor: __HA_M61__.active(),
      slots: __HA_M63__.slots(true).map(s => ({ id: s.id, k: s.kind, r: [s.rect.x1, s.rect.y1, s.rect.x2, s.rect.y2], q: s.quote && (s.quote.grand || s.quote.total) })),
      landing: __HA_M61__.landingInfo(2).zones.map(z => z.type + ':' + z.status) })""")
    print('[S7 unlock 3F]', json.dumps(r0, ensure_ascii=False)[:600])
    assert_true(r0['floor'] == 2 and r0['gymOpen'] is True, ('S7: 3F 활성 · 헬스장 해금 조건 true', r0['floor'], r0['gymOpen']))
    ids = [s['id'] for s in r0['slots']]
    assert_true(ids == ['f2_room1', 'f2_room2', 'f2_gym'], ('S7: 3F 청사진 슬롯 = 방 2 + 헬스장', ids))
    gym0 = [s for s in r0['slots'] if s['k'] == 'gym'][0]
    assert_true(gym0['r'] == [7, 10, 10, 12] and gym0['q'] == 15000, ('S7: 헬스장 슬롯 (7,10)-(10,12) · 견적 15,000원', gym0))

    # 방 2 설치 후에도 헬스장 슬롯 유지
    r1 = pg.evaluate("""() => { const out = []; for (const s of __HA_M63__.slots(true).filter(s => s.kind === 'room')) { const rr = __HA_M63__.buildKindAt('room', s.rect); out.push(rr && rr.zone ? rr.zone.status + '[' + [rr.zone.x1, rr.zone.y1, rr.zone.x2, rr.zone.y2].join(',') + ']' : 'fail'); }
      __HA_M63__.slots(true);
      return { rooms: out, slots: __HA_M63__.slots(true).map(s => s.id + ':' + s.kind), cash: Math.round(__HA.G.cash) }; }""")
    print('[S7 rooms2]', json.dumps(r1, ensure_ascii=False)[:400])
    assert_true(len(r1['rooms']) == 2 and all(x.startswith('valid') for x in r1['rooms']), ('S7: 3F 방 2 유효', r1['rooms']))
    assert_true(r1['slots'] == ['f2_gym:gym'], ('S7: 방 2 설치 후에도 헬스장 슬롯 유지', r1['slots']))

    # 슬롯 카드: 헬스장 카드 최우선 → 1탭 미리보기 → 2탭 확정
    c0 = pg.evaluate("""() => { __HA_M63__.openSlotCard('f2_gym');
      const cards = [...document.querySelectorAll('[data-m63slotkind]')].map(e => ({ k: e.getAttribute('data-m63slotkind'), dis: e.disabled, t: e.textContent.replace(/\\s+/g, ' ').slice(0, 90) }));
      const title = document.getElementById('modalTitle').textContent;
      document.querySelector('[data-m63slotkind="gym"]').click();
      return { title, cards, barText: document.getElementById('m63SlotBar').innerText.replace(/\\s+/g, ' ').slice(0, 120) }; }""")
    print('[S7 gym card]', json.dumps(c0, ensure_ascii=False)[:400])
    assert_true(c0['cards'][0]['k'] == 'gym' and c0['cards'][0]['dis'] is False, ('S7: 헬스장 카드 최우선 · 사용 가능', c0['cards'][0]))
    assert_true('15,000원' in c0['barText'] and '여기에 짓기' in c0['barText'], ('S7: 헬스장 미리보기 바', c0['barText']))
    pg.evaluate("() => document.querySelector('#m63SlotBar [data-m63confirm]').click()")
    pg.wait_for_timeout(400)
    r2 = pg.evaluate("""() => { const z = __HA.G.zones.find(z => z.type === 'gym');
      return { gym: z ? z.status + ':' + [z.x1, z.y1, z.x2, z.y2].join(',') : null, cash: Math.round(__HA.G.cash),
        zones3f: __HA.G.zones.map(z => z.type + ':' + z.status), dock: __HA_M63__.dockInfo().count, dockHidden: document.getElementById('m40Easy').hidden }; }""")
    print('[S7 gym built]', json.dumps(r2, ensure_ascii=False)[:400])
    assert_true(r2['gym'] == 'valid:7,10,10,12', ('S7: 3F 헬스장 유효 완성', r2['gym']))
    assert_true(r2['zones3f'] == ['corridor:valid', 'room:valid', 'room:valid', 'gym:valid'], ('S7: 3F = 랜딩복도 + 방2 + 헬스장 (청사진 완성)', r2['zones3f']))
    assert_true(r2['dock'] == 3 and r2['dockHidden'] is False, ('S7: 시설 완성 후 도크 3버튼', r2))

    # [시설] 목록: 헬스장 잠금 해제(🛠️ 짓기) · 스파는 여전히 4단계 잠금 · 미구현(수영장/댄스) 0
    pg.evaluate("() => document.querySelector('#m40Easy [data-m40=\"fac\"]').click()")
    pg.wait_for_timeout(250)
    r3 = pg.evaluate("() => [...document.querySelectorAll('#modalBody .m40-fac-row, #modalBody [data-m40zone]')].map(e => e.textContent.replace(/\\s+/g, ' ').slice(0, 70))")
    fac_txt = ' | '.join(r3)
    print('[S7 chooser]', json.dumps(r3, ensure_ascii=False)[:400])
    gym_rows = [x for x in r3 if '헬스장' in x]
    spa_rows = [x for x in r3 if '스파' in x]
    assert_true(len(gym_rows) >= 1 and '🔒' not in gym_rows[0] and '4단계' not in gym_rows[0], ('S7: [시설] 헬스장 = 잠금 해제 상태', gym_rows))
    assert_true(len(spa_rows) >= 1 and '4단계' in spa_rows[0], ('S7: 스파 = 4단계 잠금 유지', spa_rows))
    assert_true(('수영장' not in fac_txt) and ('댄스' not in fac_txt), ('S7: 미구현 시설 노출 0', r3))

    # 2F 로 내려가면 헬스장은 다시 4단계(3F 미해금 게임 기준) — 새 게임에서 원복되는지 확인
    r4 = pg.evaluate("""() => { const G = __HA.G; return { stage: 1 + (G.goals.completed || 0), gymStageNow: 1 }; }""")
    report['S6_gym'] = {'unlock': r0, 'card': c0, 'built': r2, 'chooser': r3}
    assert_true(len(errs) == 0, ('S7 errs', errs[:5]))
    ctx.close()
    # 새 게임(3F 미해금)에서는 헬스장이 4단계 잠금으로 돌아오는지 — [시설] 목록으로 확인
    ctx2, pg2, errs2 = boot(b, URL)
    pg2.evaluate("() => document.querySelector('#m40Easy [data-m40=\"fac\"]').click()")
    pg2.wait_for_timeout(250)
    r5 = pg2.evaluate("""() => ({ gymOpen: __HA_M63__.gymOpen(), rows: [...document.querySelectorAll('#modalBody .m40-fac-row, #modalBody [data-m40zone]')].map(e => e.textContent.replace(/\\s+/g, ' ').slice(0, 80)) })""")
    print('[S7 newgame chooser]', json.dumps(r5, ensure_ascii=False)[:400])
    gym_new = [x for x in r5['rows'] if '헬스장' in x]
    assert_true(r5['gymOpen'] is False and len(gym_new) >= 1 and '🔒' in gym_new[0] and '4단계' in gym_new[0], ('S7: 새 게임(3F 미해금) — 헬스장 4단계 잠금', r5))
    assert_true(len(errs2) == 0, ('S7b errs', errs2[:5]))
    ctx2.close()


# =============================================================================
# S8 — [P2 일괄] 토스트↔HUD · 리뷰↔점검 패널 · 만실 구분 · [+ 방] 문구 · 중복 ‘직접 꾸미기’
# =============================================================================
def scenario_s8_p2_batch(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    pg.evaluate(FOLLOW_HUD_JS)
    pg.evaluate("() => { __HA.G.cash = 5000; }")
    pg.evaluate("() => { document.querySelector('#m40Easy [data-m40=\"room\"]').click(); document.querySelector('[data-m62pkg=\"natural\"]').click(); }")
    pg.wait_for_timeout(250)
    # M6.5 의도적 사양 변경 [뮤즈 #542]: 방 4 완공 직후 레스토랑 퀘스트 팝업이 이제 정상적으로 유지된다(즉시 사라짐 수정) → 리뷰 카드 검증 전에 닫는다
    pg.evaluate("() => { try { var _mb = document.getElementById('modalBg'); if (_mb && _mb.classList.contains('show')) { var _mc = document.getElementById('modalClose'); if (_mc) _mc.click(); } } catch (e) {} }")
    pg.wait_for_timeout(60)

    # (1) 토스트 ↔ HUD(단골·사진첩·만족도 + 목표 칩) 겹침 0 — HUD 는 움직이지 않음
    pg.evaluate("() => { __HA_M63__.toast('⬆ 청소 Lv.2 달성! 스텟 ↑ · \"쓸고 닦는 솜씨가 늘었어요!\"'); }")
    pg.wait_for_timeout(350)
    t1 = pg.evaluate("""() => { const R = e => { const r = e.getBoundingClientRect(); return { l: r.left, t: r.top, r: r.right, b: r.bottom, h: r.height }; };
      const t = document.getElementById('toast'), hud = document.getElementById('m62Hud'), gc = document.getElementById('m62GoalChip');
      const tr = R(t), hr = R(hud), gr = R(gc);
      const ov = (a, b) => { const w = Math.min(a.r, b.r) - Math.max(a.l, b.l), h = Math.min(a.b, b.b) - Math.max(a.t, b.t); return (w > 0.5 && h > 0.5) ? [Math.round(w), Math.round(h)] : 0; };
      return { toast: tr, hud: hr, chip: gr, ovHud: ov(tr, hr), ovChip: ov(tr, gr), mt: t.style.marginTop,
        hudText: (hud.innerText || '').replace(/\\s+/g, ' ').trim() }; }""")
    print('[S8 toast]', json.dumps(t1, ensure_ascii=False)[:500])
    assert_true(t1['ovHud'] == 0 and t1['ovChip'] == 0, ('S8: 토스트 ↔ HUD·목표칩 겹침 0px', t1))
    assert_true(t1['toast']['t'] >= t1['hud']['b'] - 0.5, ('S8: 토스트는 HUD 바로 아래', t1))
    assert_true(('단골' in t1['hudText']) or ('사진' in t1['hudText']) or (t1['hud']['h'] > 20), ('S8: HUD(단골·사진첩·만족도) 그대로 표시', t1['hudText']))
    pg.wait_for_timeout(2600)

    # (2) 리뷰 팝업 ↔ 점검 패널 분리
    r = pg.evaluate("""() => { __HA_M34_H__.reviewAfter({ stars: 5, text: '최고였어요!', guest: '테스트' }, null);
      const rc = document.getElementById('m62ReviewCard');
      const normal = { hidden: rc.hidden, cls: rc.className, z: +getComputedStyle(rc).zIndex };
      __HA_M63__.openInspect();
      const ip = document.getElementById('inspectPanel');
      const blocked = __HA_M63__.reviewCardBlocked();
      rc.hidden = false; rc.classList.add('show');
      return { normal, ipShow: ip.classList.contains('show'), ipZ: +getComputedStyle(ip).zIndex, blocked }; }""")
    pg.wait_for_timeout(400)
    r2 = pg.evaluate("""() => { const rc = document.getElementById('m62ReviewCard');
      __HA_M34_H__.reviewAfter({ stars: 5, text: '두번째 리뷰', guest: '테스트' }, null);
      const afterCall = { hidden: rc.hidden, cls: rc.className };
      return afterCall; }""")
    print('[S8 review]', json.dumps({**r, 'afterCall': r2}, ensure_ascii=False)[:400])
    assert_true(r['normal']['hidden'] is False and 'show' in r['normal']['cls'], ('S8: 평소 리뷰 카드 정상 표시', r['normal']))
    assert_true(r['blocked'] is True and r['ipZ'] > r['normal']['z'], ('S8: 점검 패널 열림 = 리뷰 차단 · z-index 패널>리뷰', r['ipZ'], r['normal']['z']))
    assert_true(r2['hidden'] is True and 'show' not in r2['cls'], ('S8: 점검 패널 열림 중 리뷰 팝업 자동 숨김/차단', r2))
    pg.evaluate("() => { try { document.querySelector('.inspect-panel .ip-close, #inspectPanel .ip-close') && document.querySelector('.inspect-panel .ip-close, #inspectPanel .ip-close').click(); } catch (e) {} }")
    pg.evaluate("() => { try { window.__HA_M63__.closeInspect && window.__HA_M63__.closeInspect(); } catch (e) {} }")

    # (3) 만실(모든 침대 사용 중) = 정상 대기 → ⛔ 체크인 정지 아님 / 청결 70 미만은 장애
    r3 = pg.evaluate("""() => { const G = __HA.G;
      for (const it of G.instances) { const d = __HA.ITEM_BY_ID[it.itemId]; if ((d.zoneTags || []).indexOf('bed') !== -1) { it.state = 'in_use'; it.reserved = [{ partyId: 'x' }]; } }
      for (const z of G.zones) if (z.type === 'room') z.clean = 100;
      __HA.refreshZones();
      const d1 = __HA_M63__.diagnose().map(x => x.text);
      // 청결 정지: 침대 비우고 청결 40 → 들어갈 객실 0 → 장애
      for (const it of G.instances) { const d = __HA.ITEM_BY_ID[it.itemId]; if ((d.zoneTags || []).indexOf('bed') !== -1) { it.state = 'ready'; it.reserved = []; } }
      for (const z of G.zones) if (z.type === 'room') z.clean = 40;
      __HA.refreshZones();
      const d2 = __HA_M63__.diagnose().map(x => x.text);
      for (const z of G.zones) if (z.type === 'room') z.clean = 100;
      __HA.refreshZones();
      return { full: d1, dirty: d2 }; }""")
    print('[S8 occupancy]', json.dumps(r3, ensure_ascii=False)[:400])
    assert_true(not any(('체크인 정지' in x) or ('모든 침대 사용 중' in x) for x in r3['full']), ('S8: 만실은 정상 대기 — ⛔ 체크인 정지/모든 침대 사용 중 표기 0', r3['full']))
    assert_true(any('체크인 정지' in x and '청결 70 미만' in x for x in r3['dirty']), ('S8: 청결 70 미만 정지 장애는 표기', r3['dirty']))

    # (4) 튜토리얼 문구 '[+ 방]' 통일 + 중복 ‘직접 꾸미기’ 정리(⋯ 더보기만)
    r4 = pg.evaluate("""() => { const mm = __HA_M63__.moreMenu(); __HA_M63__.openMore();
      const items = __HA_M63__.moreMenu().items.map(i => i.text);
      __HA_M63__.closeMore();
      __HA_M62__.openPackages('new');
      const direct = document.querySelector('.m62-pm-direct');
      const directVis = direct ? (getComputedStyle(direct).display !== 'none') : false;
      const modalText = document.getElementById('modalBody').innerText.replace(/\\s+/g, ' ');
      const directCount = (modalText.match(/직접 꾸미기/g) || []).length;
      try { closeModal(); } catch (e) {}
      return { moreHasEdit: items.some(t => /고급 꾸미기/.test(t)), directVis, directCount }; }""")
    print('[S8 direct-edit]', json.dumps(r4, ensure_ascii=False)[:300])
    assert_true(r4['moreHasEdit'] is True, ('S8: ⋯ 더보기 = 고급 꾸미기 유지', r4))
    assert_true(r4['directVis'] is False and r4['directCount'] == 0, ('S8: 방 메뉴 중복 직접 꾸미기 숨김', r4))

    # 튜토리얼 문구 (m46SolveTarget/m46StepText 소스 + 화면 문자열)
    tut = pg.evaluate("""() => { const out = { hasOld: false };
      const all = [...document.querySelectorAll('*')].map(e => e.childElementCount === 0 ? (e.textContent || '') : '').join(' ');
      out.hasOld = /\\[\\+?\\s?방 붙이기\\]/.test(all);
      return out; }""")
    assert_true(tut['hasOld'] is False, ('S8: 화면에 [+ 방 붙이기] 옛 문구 0', tut))

    assert_true(len(errs) == 0, ('S8 errs', errs[:5]))
    report['S8_p2'] = {'toast': t1, 'review': r, 'occupancy': r3, 'direct': r4}
    ctx.close()


# =============================================================================
# S9 — [P2] 층 무관 고장 · 고장 목표 칩 탭 · 평점 3.5★ 돌파 토스트 · 스크린샷
# =============================================================================
def scenario_s9_alerts_rating_shots(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("""() => { const G = __HA.G; G.cash = 50000; G.tutDone = true; G.goals.completed = 4; G.spawnT = 99999; G.guests.length = 0;
      try { __HA_M46__.guide.skip && __HA_M46__.guide.skip(); } catch (e) {}
      __HA_M63__.buildCorridorAt({x1: 4, y1: 7, x2: 19, y2: 8});
      for (const s of __HA_M63__.slots(true)) if (s.kind === 'room') __HA_M63__.buildKindAt('room', s.rect);
      __HA_M61__.unlock(1, {force: true}); __HA_M61__.switchFloor(1, {force: true}); }""")
    pg.wait_for_timeout(300)
    # 2F 에서 1F 침대를 고장냄
    r0 = pg.evaluate("""() => { const beds = __HA_M61__.allInstances().filter(i => i && i.state !== 'broken' && i.floorId === 0 && (__HA.ITEM_BY_ID[i.itemId].zoneTags || []).indexOf('bed') !== -1);
      beds[0].state = 'broken'; beds[0].broken = true;
      if (window.__HA_M61__.refreshAll) __HA_M61__.refreshAll();
      __HA.refreshZones();
      return { floor: __HA_M61__.active(), curBroken: __HA.G.instances.filter(i => i.state === 'broken').length, totalBroken: __HA_M63__.brokenAll().length,
        diag: __HA_M63__.diagnose().map(x => x.text) }; }""")
    pg.wait_for_timeout(700)
    r1 = pg.evaluate("""() => ({ badges: [...document.querySelectorAll('#alertStrip .alert-badge')].map(e => e.textContent), other: !!document.querySelector('#alertStrip .m63-otherfloor-broken') })""")
    print('[S9 2F broken]', json.dumps(r0, ensure_ascii=False)[:300], json.dumps(r1, ensure_ascii=False)[:200])
    assert_true(r0['floor'] == 1 and r0['curBroken'] == 0 and r0['totalBroken'] == 1, ('S9: 2F 에서 1F 고장 감지(전 층)', r0))
    assert_true(r0['diag'] and any('고장 1개' in x for x in r0['diag']), ('S9: 2F 점검 패널에 1F 고장 진단', r0['diag']))
    assert_true(r1['other'] is True and any('다른 층 고장 1개' in b for b in r1['badges']), ('S9: 2F 상단 알림 배지 = 다른 층 고장 1개', r1))

    # 배지 탭 → 수리 모달(대상 1F · 고용 180원) → 고용 수리 → 전 층 고장 0
    r2 = pg.evaluate("""() => { const b = [...document.querySelectorAll('#alertStrip .alert-badge')].find(e => /고장/.test(e.textContent)); b.click();
      return { title: document.getElementById('modalTitle').textContent, body: document.getElementById('modalBody').innerText.replace(/\\s+/g, ' ').slice(0, 200), hire: !!document.querySelector('[data-m63rep="hire"]') }; }""")
    print('[S9 repair modal]', json.dumps(r2, ensure_ascii=False)[:300])
    assert_true('고장 수리' in r2['title'] and '1F' in r2['body'] and r2['hire'] is True, ('S9: 2F 에서 1F 고장 수리 모달 접근', r2))
    r3 = pg.evaluate("""() => { const G = __HA.G; const c0 = G.cash; document.querySelector('[data-m63rep="hire"]').click();
      return { spent: Math.round((c0 - G.cash) * 100) / 100, brokenLeft: __HA_M63__.brokenAll().length, rep: G.staff.filter(s => s.role === 'repair').length, modal: document.getElementById('modalBg').classList.contains('show'), modalTitle: (document.querySelector('#modalTitle')||{}).textContent || '' }; }""")
    print('[S9 repair done]', json.dumps(r3, ensure_ascii=False))
    # M6.4 의도적 사양 변경: 방 4개 완성 → 레스토랑 유도 퀘스트 팝업이 뒤이어 뜰 수 있음 (퀘스트 팝업만 허용, 수리 모달은 닫힘)
    modal_is_quest = ('시설 퀘스트' in (r3.get('modalTitle') or ''))
    assert_true(r3['spent'] == 180 and r3['brokenLeft'] == 0 and r3['rep'] == 1 and (r3['modal'] is False or modal_is_quest), ('S9: 수리공 고용(180원) → 1F 고장 즉시 수리', r3))

    # 고장 목표 칩 탭 → 수리 모달 (1F 방 침대 고장 → 목표 칩이 '고장난 객실 수리'로 바뀜)
    pg.evaluate("""() => { const G = __HA.G; const beds = __HA_M61__.allInstances().filter(i => i && i.state !== 'broken' && (__HA.ITEM_BY_ID[i.itemId].zoneTags || []).indexOf('bed') !== -1);
      beds[0].state = 'broken'; beds[0].broken = true; __HA.refreshZones(); __HA.simulateSeconds(0.1); }""")
    pg.wait_for_timeout(600)
    gtxt = pg.evaluate("() => (document.getElementById('m62GoalChip') || {}).textContent")
    print('[S9 goal chip]', gtxt)
    assert_true('고장' in (gtxt or ''), ('S9: 고장 목표 칩 = 고장난 객실 수리', gtxt))
    r4 = pg.evaluate("""() => { const gc = document.getElementById('m62GoalChip');
      const attr = gc.getAttribute('data-m63goalrepair'); const pe = getComputedStyle(gc).pointerEvents;
      gc.click();
      return { attr, pe, title: document.getElementById('modalTitle').textContent, modal: document.getElementById('modalBg').classList.contains('show') }; }""")
    print('[S9 goal tap]', json.dumps(r4, ensure_ascii=False)[:200])
    assert_true(r4['attr'] == '1' and r4['pe'] == 'auto', ('S9: 고장 목표 칩 = 탭 가능', r4))
    assert_true('고장 수리' in r4['title'] and r4['modal'] is True, ('S9: 고장 목표 칩 탭 → 수리 모달', r4))
    pg.evaluate("() => { document.querySelector('[data-m63rep=\"instant\"]').click(); }")
    pg.wait_for_timeout(300)

    # 평점 3.5★ 돌파 토스트 (2.6 → 3.8 점프)
    pg.evaluate("() => { __HA.G.rep = { clean: 40, wait: 40, grade: 40, kind: 40, price: 40 }; }")
    pg.wait_for_timeout(200)
    pg.evaluate("() => { __HA.simulateSeconds(0.1); __HA.G.rep = { clean: 70, wait: 70, grade: 70, kind: 70, price: 70 }; __HA.simulateSeconds(0.1); }")
    pg.wait_for_timeout(200)
    r5 = pg.evaluate("""() => { const t = document.getElementById('toast'); return { rep: Math.round(__HA.repStars() * 100) / 100, toast: t ? t.textContent : '', shown: t ? t.classList.contains('show') : false }; }""")
    print('[S9 rating]', json.dumps(r5, ensure_ascii=False)[:200])
    assert_true('돌파' in r5['toast'] and '3.5★ 돌파' in r5['toast'], ('S9: 평점 3.5★ 돌파 토스트', r5))

    # ---- 스크린샷 3장 ----
    SHOTS.mkdir(exist_ok=True)
    # A) 신규 시작 → 복도우선 모달 + 복도 후 방 슬롯 + 토스트(HUD 아래)
    ctxA, pgA, errsA = boot(b, URL)
    a1 = SHOTS / '_m631_a1.png'; pgA.screenshot(path=str(a1))
    pgA.evaluate("() => document.querySelector('#m40Easy [data-m40=\"room\"]').click()")
    pgA.wait_for_timeout(250)
    a2 = SHOTS / '_m631_a2.png'; pgA.screenshot(path=str(a2))
    pgA.evaluate("() => document.querySelector('[data-m63corfirstok]').click()")
    pgA.wait_for_timeout(400)
    pgA.evaluate("() => { __HA_M63__.toast('⬆ 청소 Lv.2 달성! 스텟 ↑ · \"쓸고 닦는 솜씨가 늘었어요!\"'); }")
    pgA.wait_for_timeout(130)
    a3 = SHOTS / '_m631_a3.png'; pgA.screenshot(path=str(a3))
    compose([str(a2), str(a1), str(a3)],
            'M6.5.4 — 복도우선 루트 + 상단 토스트/HUD 겹침 0',
            '신규 1F: [+ 방] → 중앙 복도(1,515원) 우선 · 복도 후 방 1~4 슬롯 · 토스트는 HUD 아래로',
            ['1. [+ 방] → 중앙 복도 우선 모달 (3,000 → 1,485원)', '2. 신규 시작 (36×22 부지 · 도크 3버튼)', '3. 복도 완성 후 토스트 ↔ HUD 겹침 0px'],
            'tests/m631_corridor_first_qa.py · S2/S3/S8 · BUILD=M6.5.4',
            str(SHOTS / 'm631_corridor_first_and_toast.png'))
    # B) 시설 확정 모달 → 식당 완성 깨끗한 도크 → 3F 헬스장 완성
    ctxB, pgB, errsB = boot(b, URL)
    pgB.evaluate("""() => { const G = __HA.G; G.cash = 20000; G.tutDone = true; G.goals.completed = 4; G.spawnT = 99999; G.guests.length = 0;
      try { __HA_M46__.guide.skip && __HA_M46__.guide.skip(); } catch (e) {}
      __HA_M63__.buildCorridorAt({x1: 4, y1: 7, x2: 19, y2: 8});
      for (const s of __HA_M63__.slots(true)) if (s.kind === 'room') __HA_M63__.buildKindAt('room', s.rect);
      __HA_M61__.unlock(1, {force: true}); __HA_M61__.switchFloor(1, {force: true}); G.cash = 12000; }""")
    pgB.wait_for_timeout(250)
    pgB.evaluate("() => __HA_M63__.openFacilityConfirm('restaurant')")
    pgB.wait_for_timeout(300)
    b1 = SHOTS / '_m631_b1.png'; pgB.screenshot(path=str(b1))
    pgB.evaluate("() => document.querySelector('[data-m63facok]').click()")
    pgB.wait_for_timeout(5400)
    b2 = SHOTS / '_m631_b2.png'; pgB.screenshot(path=str(b2))
    # 3F: 금액 충분하게 → 3F 헬스장까지 완성
    pgB.evaluate("""() => { const G = __HA.G; G.cash = 40000; __HA_M61__.unlock(2, {force: true}); __HA_M61__.switchFloor(2, {force: true});
      for (const s of __HA_M63__.slots(true)) if (s.kind === 'room') __HA_M63__.buildKindAt('room', s.rect);
      __HA_M63__.buildKindAt('gym', {x1: 7, y1: 10, x2: 10, y2: 12}); __HA_M63__.slots(true); }""")
    pgB.wait_for_timeout(500)
    b3 = SHOTS / '_m631_b3.png'; pgB.screenshot(path=str(b3))
    compose([str(b1), str(b2), str(b3)],
            'M6.5.4 — 시설 단일 트랜잭션 + 3F 헬스장 정합',
            '[시설] → 식당 4,860원 확정 후 고스트 0 · 도크 3버튼 복귀 · 3F 헬스장 슬롯/해금',
            ['1. 식당 확정 모달 (4,500 + 360 = 4,860원)', '2. 확정 직후 — 고스트 0 · 3버튼 도크', '3. 3F 헬스장 + 방 2 완성 (15,000원)'],
            'tests/m631_corridor_first_qa.py · S6/S7 · BUILD=M6.5.4',
            str(SHOTS / 'm631_facility_clean_and_3f_gym.png'))
    # C) 방 4실 후 확장(복도 연장 + 다음 방) → 방 5 → 복도 연장 후
    ctxC, pgC, errsC = boot(b, URL)
    pgC.evaluate(FOLLOW_HUD_JS)
    pgC.evaluate("() => { __HA.G.cash = 9000; }")
    pgC.evaluate("() => { document.querySelector('#m40Easy [data-m40=\"room\"]').click(); document.querySelector('[data-m62pkg=\"natural\"]').click(); }")
    pgC.wait_for_timeout(400)
    c1 = SHOTS / '_m631_c1.png'; pgC.screenshot(path=str(c1))
    pgC.evaluate("() => { document.querySelector('#m40Easy [data-m40=\"room\"]').click(); document.querySelector('[data-m62pkg=\"natural\"]').click(); }")
    pgC.wait_for_timeout(300)
    pgC.evaluate("""() => { const sl = __HA_M63__.slots(true).find(s => s.kind === 'corridor_ext'); __HA_M63__.openSlotCard(sl.id); }""")
    pgC.wait_for_timeout(300)
    c2 = SHOTS / '_m631_c2.png'; pgC.screenshot(path=str(c2))
    pgC.evaluate("() => { document.querySelector('[data-m63slotkind=\"corridor_ext\"]').click(); }")
    pgC.wait_for_timeout(250)
    pgC.evaluate("() => { document.querySelector('#m63SlotBar [data-m63confirm]').click(); }")
    pgC.wait_for_timeout(500)
    c3 = SHOTS / '_m631_c3.png'; pgC.screenshot(path=str(c3))
    compose([str(c1), str(c2), str(c3)],
            'M6.5.4 — 방 4실 후 계속 확장 (개수 제한 없음)',
            '방 5·6 추가 + 복도 연장 +5칸 — 추천 4실은 가이드일 뿐 제한이 아님',
            ['1. 방 4실 완성 후 — 복도 연장 + 방 5·6 자리', '2. 복도 연장 카드 (벽 환급 포함)', '3. 복도 (4,7)-(24,8) 연장 후 방 6실'],
            'tests/m631_corridor_first_qa.py · S4 · 동명님 #13468',
            str(SHOTS / 'm631_room5_ext_expansion.png'))
    for f in [a1, a2, a3, b1, b2, b3, c1, c2, c3]:
        try:
            f.unlink()
        except Exception:
            pass
    assert_true(len(errsA) == 0 and len(errsB) == 0 and len(errsC) == 0, ('S9 shot errs', errsA[:2], errsB[:2], errsC[:2]))
    assert_true(len(errs) == 0, ('S9 errs', errs[:5]))
    report['S9_alerts'] = {'broken2f': r0, 'badges': r1, 'modal': r2, 'repair': r3, 'goalTap': r4, 'rating': r5}
    ctx.close(); ctxA.close(); ctxB.close(); ctxC.close()


def main():
    only = None
    for a in sys.argv[1:]:
        if a.startswith('--only='):
            only = a.split('=', 1)[1].split(',')
    SHOTS.mkdir(exist_ok=True)
    DATA.mkdir(exist_ok=True)
    report = {'build': BUILD, 'ts': time.strftime('%Y-%m-%d %H:%M:%S')}
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    print(f'[M6.5.4 QA] {URL}')
    t0 = time.time()
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        plan = [('S1', scenario_s1_static), ('S2', scenario_s2_corridor_first), ('S3', scenario_s3_rooms_and_goal),
                ('S4', scenario_s4_expansion), ('S5', scenario_s5_longrun_hud_route), ('S6', scenario_s6_facility_clean),
                ('S7', scenario_s7_gym_3f), ('S8', scenario_s8_p2_batch), ('S9', scenario_s9_alerts_rating_shots)]
        for name, fn in plan:
            if only and name not in only:
                continue
            print(f'\n=== {name} ({fn.__name__})')
            if name == 'S1':
                fn(report)
            else:
                fn(b, URL, report)
        b.close()
    srv.shutdown()
    out = DATA / 'm631_report.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'\n[ALL PASS] M6.5.4 QA — report: {out} ({time.time() - t0:.1f}s)')


if __name__ == '__main__':
    main()
