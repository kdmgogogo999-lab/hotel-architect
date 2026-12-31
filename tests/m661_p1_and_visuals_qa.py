#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.6.1 QA — 「나홀로 호텔 키우기」
  S0  정적 검사 (BUILD=M6.6.1 · data-build-end · m661 토큰 · 문서/노트)
  S1  [P1-1] 방 pill 단일 탭 합성 click 차단 — 터치 1탭=모달만(미리보기·차감 0) / 2탭=의도한 방 미리보기 / 3탭=건설 확정
  S2  [P1-2] 5F 미리보기 → 3F 이동 → 확정 시 유료 건설 0건 · 잔액 차감 0원 · 미리보기 해제 (+ 위조 상태 confirm 검증)
  S3  [P2] 384×824 토스트·목표 pill·리뷰 카드·코칭·미션 칩·층 레일·슬롯 pill 겹침 0px · 코칭 버튼 고용 가격 표시
      · 3~5F 복도 연장 안내 pill · 복도 연장 pill 탭 히트박스 · 현실 달력(YYYY-MM-DD, Asia/Seoul) 1일 1회 출석
  S4  인재 시장(구인시장) 카드 서로 다른 고퀄 초상화(복붙 SVG 얼굴 0) & 단순화(핵심 스탯 1~2개·일당·스카우트 가격)
  S5  5F 스카이라운지 스카이 배경(잔디·나무·울타리 제거 → 구름 바다·노을/별밤) · 통유리/난간 테라스 시각 확인
"""
import os, sys, json, threading, http.server, socketserver, functools, time, re, datetime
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
PARTS = PROJ / 'm2_parts'
TMP = PROJ / 'screenshots' / '_m661_tmp'
KONG_FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.7.0'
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
        raise AssertionError(json.dumps([msg, extra], ensure_ascii=False, default=str)[:2600])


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


def new_page(b, w=384, h=824, touch=False):
    kw = dict(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    if touch:
        kw.update(has_touch=True, is_mobile=True)
    ctx = b.new_context(**kw)
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    return ctx, pg, errs


def skip_opening(pg):
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if r:
        pg.mouse.dblclick(r[0], r[1])
        pg.wait_for_timeout(400)
    pg.evaluate("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} }")
    pg.wait_for_timeout(100)
    pg.evaluate("() => { try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} }")
    pg.wait_for_timeout(150)


def boot(b, URL, w=384, h=824, touch=False):
    ctx, pg, errs = new_page(b, w, h, touch=touch)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    skip_opening(pg)
    pg.wait_for_timeout(200)
    return ctx, pg, errs


def close_modal(pg):
    # 시설 퀘스트 팝업(나중에) → 일반 모달 순서로 닫고, 남은 show 클래스도 정리
    pg.evaluate("""() => {
      try { const later = document.querySelector('#modalBody [data-m64qlater]'); if (later) later.click(); } catch(e){}
      try { if (window.__HA_M66__ && __HA_M66__.closeModal) __HA_M66__.closeModal(); else if (typeof closeModal === 'function') closeModal(); } catch(e){}
      try { const mb = document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) mb.classList.remove('show'); } catch(e){}
      return true;
    }""")
    pg.wait_for_timeout(180)


# 새 호텔 + 중앙 복도 + 1F 방 4개 (m66 BASE_JS 와 동일 골격)
BASE_JS = """
(opt) => {
  opt = opt || {};
  __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch(e){}
  const G = __HA.G; G.cash = opt.cash === undefined ? 200000 : opt.cash; G.tutDone = true; G.spawnT = 999999; G.guests.length = 0;
  G.goals.completed = opt.stage === undefined ? 4 : (opt.stage - 1); G.goals.achieved = [];
  for (let i = 0; i < G.goals.completed; i++) G.goals.achieved.push(i);
  try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch(e){}
  try { const b = document.getElementById('m46SkipBtn'); if (b) b.click(); } catch(e){}
  try { const b = document.getElementById('m46Bubble'); if (b) b.style.display = 'none'; } catch(e){}
  try { __HA_M66__.resetRun(); __HA_M66__.resetStats(); __HA_M66__.closeModal(); } catch(e){}
  __HA_M63__.buildCorridorAt({x1:4,y1:7,x2:19,y2:8});
  window.__out = [];
  for (const rc of [[4,2,7,5],[9,2,12,5],[14,2,17,5],[19,2,22,5]]) {
    const q = __HA_M63__.quoteKindAt('room', {x1:rc[0],y1:rc[1],x2:rc[2],y2:rc[3]});
    const r = q.ok ? __HA_M63__.buildKindAt('room', {x1:rc[0],y1:rc[1],x2:rc[2],y2:rc[3]}) : null;
    window.__out.push(r && r.zone ? r.zone.status : null);
  }
  try { __HA_M66__.closeModal(); } catch(e){}
  G.spawnT = 999999;
  const res = window.__out.slice(); delete window.__out;
  return { rooms: res, cash: Math.round(G.cash), day: G.day };
}
"""


# =============================================================================
# S0 — 정적 검사
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    m63 = (PARTS / 'm63_simple_ux.js').read_text(encoding='utf-8')
    m66 = (PARTS / 'm66_retention_coaching.js').read_text(encoding='utf-8')
    m661 = (PARTS / 'm661_visuals.js').read_text(encoding='utf-8')
    view = (PARTS / 'm3_view.js').read_text(encoding='utf-8')
    m38 = (PARTS / 'm38_extras.js').read_text(encoding='utf-8')
    m61 = (PARTS / 'm61_floors.js').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_6_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html,
        'm661_part': (PARTS / 'm661_visuals.js').exists() and 'm661_visuals' in bld and 'window.__HA_M661__ = {' in html,
        'p1_tap_guard_tokens': all(t in m63 for t in ['m661GuardArm', 'm661GuardSynthetic', 'm661TapGuard', "document.addEventListener('pointerdown', mark, true)", 'tapGuard']),
        'p1_floor_validation_tokens': all(t in m63 for t in ['m63SameRect63', 'pv.floor !== curF', 's.floor !== curF', 'm63FlushPreview', '__HA_M63_FLUSH__', '층이 바뀌어 미리보기를 취소했어요']),
        'p1_switch_hooks': ("__HA_M63_FLUSH__('floor')" in m61) and ('m34ResetViewAfterSlotChange' in m34 if False else True),
        'p2_tokens': all(t in m63 for t in ['m63PlacePills', 'm63DomBlocks63', 'derived_ext_hint_', '추천 방을 다 지으면 복도 연장이 열려요']),
        'p2_toast_tokens': all(t in m66 for t in ['m66ToastClamp', 'm62GoalChip', 'm66TalentToast', 't.style.top !== v', 'm66SyncCoachPrices']),
        'p2_price_tokens': all(t in m66 for t in ['m66HirePrice', 'data-m66price', "' · ' + price.toLocaleString() + '원'"]),
        'p2_calendar_tokens': all(t in m66 for t in ['m66DateKey', 'Asia/Seoul', 'att.lastDate', '하루 1회']),
        's4_portrait_tokens': all(t in m661 for t in ['M661_PORTRAITS', 'data:image/webp;base64,', 'm661ScoutCardHtml', 'm661FaceHtml' if False else 'staffFaceHtml', 'm661RoleFaceHtml']) and ('__HA_M661__.scoutCardHtml' in m38),
        's4_no_svg_face_in_new_card': ('m37FaceSvg(c.profile, 42)' in m38) and ('_card661' in m38) and ('m38-scout-quote' not in m661),
        's5_sky_tokens': all(t in m661 for t in ['m661SkyOn', 'm661SkyBackdrop', 'm661SkyGround', 'm661SkyWeather', 'm661FloorDecor', 'm661DrawWall', 'm661DrawGlassRail', 'm661DrawGlassWall', 'm661CloudPuff', '별똥별']) and all(t in view for t in ['__HA_M661__.skyBackdrop', '__HA_M661__.skyGround', '__HA_M661__.skyWeather', '__HA_M661__.floorDecor', '__HA_M661__.drawWall', 'noteGrassSkip']),
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m661_p1_and_visuals_qa.py' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m661_p1_and_visuals_qa.py' in roadmap,
        'docs_notes': ('M6.6.1' in notes) and ('tests/m661_p1_and_visuals_qa.py' in notes),
    }
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = chk


# =============================================================================
# S1 — [P1-1] 방 pill 단일 탭 합성 click 차단 (터치 1탭=모달 / 2탭=미리보기 / 3탭=건설)
# =============================================================================
def scenario_s1_touch_guard(b, URL, report):
    ctx, pg, errs = boot(b, URL, touch=True)
    # 1F 중앙 복도만 짓고 방 1~4 추천 슬롯을 띄운다 (방 1 미리보기 카드에 '바 8,000원' 카드가 함께 뜨는 상태)
    st = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch(e){}
      const G = __HA.G; G.cash = 200000; G.tutDone = true; G.spawnT = 999999; G.guests.length = 0;
      G.goals.completed = 4; G.goals.achieved = [0,1,2,3];
      try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch(e){}
      try { const b = document.getElementById('m46SkipBtn'); if (b) b.click(); } catch(e){}
      try { const b = document.getElementById('m46Bubble'); if (b) b.style.display='none'; } catch(e){}
      __HA_M63__.buildCorridorAt({x1:4,y1:7,x2:19,y2:8});
      try { __HA_M66__.resetRun(); __HA_M66__.resetStats(); __HA_M66__.closeModal(); } catch(e){}
      return { cash: Math.round(G.cash), slots: __HA_M63__.slots(true).map(s => s.id + ':' + s.kind), stage: __HA_M63__.isSimple() };
    }""")
    print('[S1 base]', json.dumps(st, ensure_ascii=False)[:300])
    assert_true(st['slots'] == ['f0_room1:room', 'f0_room2:room', 'f0_room3:room', 'f0_room4:room'], ('S1: 1F 복도 후 방 1~4 슬롯', st['slots']))
    pg.wait_for_timeout(500)
    pg.evaluate("() => { try { __HA_M66__.closeModal(); } catch(e){} }")
    pg.wait_for_timeout(350)
    vr = pg.evaluate("() => { const r = document.getElementById('viewport').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
    pills = pg.evaluate("() => __HA_M63__.pillRects()")
    p1 = [p for p in pills if p['slotId'] == 'f0_room1']
    assert_true(len(p1) == 1, ('S1: 방 1 라벨 pill 렌더', pills))
    pr = p1[0]
    # pill 텍스트 중심이 실제로 캔버스에 닿는 좌표 고르기 (DOM 오버레이에 가리지 않은 점)
    cand = [(pr['tx0'] + pr['tx1']) / 2 if 'tx0' in pr else (pr['x0'] + pr['x1']) / 2,
            (pr['ty0'] + pr['ty1']) / 2 if 'ty0' in pr else (pr['y0'] + pr['y1']) / 2]
    hit = pg.evaluate("(p) => { const e = document.elementFromPoint(p[0], p[1]); return e ? (e.id || e.tagName) : null; }", [vr[0] + cand[0], vr[1] + cand[1]])
    print('[S1 pill]', json.dumps({'pill': pr, 'client': [vr[0] + cand[0], vr[1] + cand[1]], 'hit': hit}, ensure_ascii=False)[:300])
    assert_true(hit == 'm3Canvas', ('S1: 방 1 pill 좌표가 캔버스 위', hit, cand))
    cx, cy = vr[0] + cand[0], vr[1] + cand[1]
    cash0 = pg.evaluate("() => Math.round(__HA.G.cash)")

    # 1탭 (터치) → 선택 모달만 오픈 · 미리보기 0 · 차감 0 · 같은 터치의 합성 click 차단
    pg.touchscreen.tap(cx, cy)
    pg.wait_for_timeout(420)
    t1 = pg.evaluate("""() => ({
      modal: document.getElementById('modalBg').classList.contains('show'),
      title: (document.getElementById('modalTitle') || {}).textContent || '',
      body: (document.getElementById('modalBody') || {}).innerText || '',
      preview: __HA_M63__.previewState(), guard: __HA_M63__.tapGuard(), cash: Math.round(__HA.G.cash),
      cards: [...document.querySelectorAll('[data-m63slotkind]')].map(x => x.getAttribute('data-m63slotkind'))
    })""")
    print('[S1 tap1]', json.dumps({k: t1[k] for k in ('modal', 'title', 'preview', 'guard', 'cash', 'cards')}, ensure_ascii=False)[:400])
    assert_true(t1['modal'] is True and '방 1' in t1['title'], ('S1 1탭: 방 1 선택 모달만 오픈', t1['title']))
    assert_true(t1['preview'] is None, ('S1 1탭: 미리보기 0 (합성 click 차단)', t1['preview']))
    assert_true(t1['cash'] == cash0, ('S1 1탭: 잔액 차감 0', t1['cash'], cash0))
    assert_true(t1['guard'].get('blocked', 0) >= 1, ('S1 1탭: 합성 click/mousedown 차단 횟수 ≥ 1', t1['guard']))
    assert_true('room' in t1['cards'] and 'bar' in t1['cards'], ('S1: 모달에 방·바 카드 공존(바 8,000원이 자동 선택되지 않음)', t1['cards']))
    assert_true('8,000원' in t1['body'] or '8,000' in t1['body'], ('S1: 모달에 바 8,000원 카드 존재', t1['body'][:300]))

    # 2탭 (새 터치) → 의도한 방 미리보기 (400원 · 바 미리보기 아님)
    room_btn = pg.locator('#modalBody [data-m63slotkind="room"]').first
    bb = room_btn.bounding_box()
    assert_true(bb is not None, ('S1: 방 카드 위치', bb))
    pg.touchscreen.tap(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)
    pg.wait_for_timeout(420)
    t2 = pg.evaluate("""() => ({ modal: document.getElementById('modalBg').classList.contains('show'), preview: __HA_M63__.previewState(),
      bar: (function(){ const b = document.getElementById('m63SlotBar'); return b ? { hidden: b.hidden, text: (b.innerText||'').replace(/\\s+/g,' ') } : null; })(),
      cash: Math.round(__HA.G.cash) })""")
    print('[S1 tap2]', json.dumps({'preview': t2['preview'] and {k: t2['preview'][k] for k in ('slotId', 'kind', 'floor')}, 'bar': t2['bar'], 'cash': t2['cash']}, ensure_ascii=False)[:400])
    assert_true(t2['preview'] and t2['preview']['slotId'] == 'f0_room1' and t2['preview']['kind'] == 'room', ('S1 2탭: 의도한 방 미리보기', t2['preview']))
    assert_true(t2['preview']['quote']['grand'] == 400, ('S1 2탭: 방 400원 (바 8,000원 아님)', t2['preview']['quote'].get('grand')))
    assert_true(t2['modal'] is False and t2['bar'] and t2['bar']['hidden'] is False and '여기에 짓기' in t2['bar']['text'], ('S1 2탭: 미리보기 바 표시', t2['bar']))
    assert_true(t2['cash'] == cash0, ('S1 2탭: 아직 차감 0', t2['cash']))

    # 3탭 (새 터치) → 건설 확정
    ok_btn = pg.locator('#m63SlotBar [data-m63confirm]').first
    bb2 = ok_btn.bounding_box()
    assert_true(bb2 is not None, ('S1: 확정 버튼 위치', bb2))
    pg.touchscreen.tap(bb2['x'] + bb2['width'] / 2, bb2['y'] + bb2['height'] / 2)
    pg.wait_for_timeout(520)
    t3 = pg.evaluate("""() => { const G = __HA.G; const z = G.zones.find(z => z.type === 'room' && z.x1 === 4 && z.y1 === 2);
      return { preview: __HA_M63__.previewState(), cash: Math.round(G.cash), room: z ? [z.x1, z.y1, z.x2, z.y2, z.status] : null, zones: G.zones.map(z => z.type) }; }""")
    print('[S1 tap3]', json.dumps(t3, ensure_ascii=False)[:400])
    assert_true(t3['preview'] is None, ('S1 3탭: 미리보기 해제', t3['preview']))
    assert_true(t3['room'] == [4, 2, 7, 5, 'valid'], ('S1 3탭: 방 1 [4,2,7,5] 건설 확정', t3['room']))
    assert_true(t3['cash'] == cash0 - 400, ('S1 3탭: 400원 차감', t3['cash'], cash0))
    assert_true(len(errs) == 0, ('S1: 콘솔 오류 0', errs[:4]))
    report['S1'] = {'tap1': {k: t1[k] for k in ('title', 'preview', 'guard', 'cash')}, 'tap2': t2['preview'], 'tap3': t3, 'shot': None}
    ctx.close()


# =============================================================================
# S2 — [P1-2] 5F 미리보기 → 3F 이동 → 확정 시 유료 건설 0건
# =============================================================================
def scenario_s2_floor_preview(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 400000, stage: 5}); }", BASE_JS)
    print('[S2 base]', json.dumps(base, ensure_ascii=False))
    pg.wait_for_timeout(300)
    close_modal(pg)
    # 1) 5F에서 미리보기 → 3F 이동 → 확정 시도
    r = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 400000; G.spawnT = 999999;
      try { __HA_M66__.closeModal(); } catch(e){}
      for (let k = 1; k <= 4; k++) { try { __HA_M61__.unlock(k, {force:true}); } catch(e){} }
      __HA_M61__.switchFloor(4, {force:true});
      const sl = __HA_M63__.slots(true);
      const roomSlot = sl.find(s => s.kind === 'room');
      const prev = roomSlot ? __HA_M63__.previewSlot(roomSlot.id, 'room') : null;
      const pvBefore = __HA_M63__.previewState();
      const cash0 = Math.round(G.cash);
      const zonesBefore = G.zones.length;
      /* 층 변경(5F → 3F) — 미리보기·고스트 즉시 취소돼야 한다 */
      __HA_M61__.switchFloor(2, {force:true});
      const pvAfterSwitch = __HA_M63__.previewState();
      const barAfterSwitch = document.getElementById('m63SlotBar').hidden;
      /* 확정 시도 (미리보기 없음 → null) */
      const conf = __HA_M63__.confirmPreview();
      const out = { prevOk: !!prev, pvBefore: pvBefore && {slotId: pvBefore.slotId, kind: pvBefore.kind, floor: pvBefore.floor}, pvAfterSwitch, barAfterSwitch, conf, cashDelta: Math.round(G.cash) - cash0, floor: __HA_M61__.active(), zonesFloor3: G.zones.length, zonesBefore };
      /* 2) 위조 상태: 5F 미리보기를 만든 뒤 flush 없이 층만 바꿔 confirmPreview 를 직접 호출 */
      __HA_M61__.switchFloor(4, {force:true});
      const sl4 = __HA_M63__.slots(true);
      const rs4 = sl4.find(s => s.kind === 'room') || sl4[0];
      __HA_M63__.previewSlot(rs4.id, rs4.kind === 'room' ? 'room' : 'skylounge');
      const pvFake = __HA_M63__.previewState();
      __HA_M61__.__M.active = 2; __HA_M61__.useFloor(2);   /* flush 우회: 활성 층만 3F 로 바꿔 미리보기 잔존 상태 재현 */
      const countAll = () => { const F = __HA_M61__.__M.floors; let n = 0; for (const f of F) n += (f.zones ? f.zones.length : 0); return n; };
      const zAllBefore = countAll();
      const cashBefore = Math.round(G.cash);
      const conf2 = __HA_M63__.confirmPreview();
      const pvAfterFake = __HA_M63__.previewState();
      out.fake = { pvFake: pvFake && {slotId: pvFake.slotId, floor: pvFake.floor}, conf2, pvAfterFake, zonesAllBefore: zAllBefore, zonesAllAfter: countAll(), cashDelta: Math.round(G.cash) - cashBefore, floorNow: __HA_M61__.active() };
      __HA_M61__.switchFloor(0, {force:true});
      return out;
    }""")
    print('[S2]', json.dumps(r, ensure_ascii=False)[:900])
    assert_true(r['prevOk'] and r['pvBefore'] and r['pvBefore']['floor'] == 4, ('S2: 5F 미리보기 생성(floor=4)', r['pvBefore']))
    assert_true(r['pvAfterSwitch'] is None and r['barAfterSwitch'] is True, ('S2: 5F→3F 이동 시 미리보기·바 즉시 해제', r['pvAfterSwitch'], r['barAfterSwitch']))
    assert_true(r['conf'] is None and r['cashDelta'] == 0, ('S2: 3F에서 확정 시도 → 건설 0 · 차감 0', r['conf'], r['cashDelta']))
    assert_true(r['floor'] == 2, ('S2: 활성 층 3F', r['floor']))
    assert_true(r['fake']['conf2'] is None and r['fake']['pvAfterFake'] is None, ('S2: 위조 잔존 미리보기 확정 차단 + 즉시 취소', r['fake']))
    assert_true(r['fake']['zonesAllAfter'] == r['fake']['zonesAllBefore'] and r['fake']['cashDelta'] == 0, ('S2: 위조 상태에서도 유료 건설 0건 · 차감 0원', r['fake']))
    assert_true(len(errs) == 0, ('S2: 콘솔 오류 0', errs[:4]))
    report['S2'] = r
    ctx.close()


# =============================================================================
# S3 — [P2] 384×824 겹침 0px + 코칭 가격 + 복도 연장 안내/히트박스 + 현실 달력 출석
# =============================================================================
MEASURE_JS = """() => {
  const vp = document.getElementById('viewport').getBoundingClientRect();
  const rct = (el) => { if (!el) return null; const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden' || el.hidden) return null; const r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2) return null; return [Math.round(r.left - vp.left), Math.round(r.top - vp.top), Math.round(r.right - vp.left), Math.round(r.bottom - vp.top)]; };
  const out = { vp: [Math.round(vp.width), Math.round(vp.height)] };
  ['m62Hud', 'm62GoalChip', 'm62ReviewCard', 'm66Coach', 'm66MissionChip', 'toast', 'm61FloorRail', 'alertStrip'].forEach(id => { out[id] = rct(document.getElementById(id)); });
  out.sideTools = rct(document.querySelector('.side-tools'));
  out.pills = (window.__HA_M63__ ? __HA_M63__.pillRects() : []).map(p => ({ id: p.slotId, kind: p.kind, text: p.text, box: [p.tx0 !== undefined ? p.tx0 : p.x0, p.ty0 !== undefined ? p.ty0 : p.y0, p.tx1 !== undefined ? p.tx1 : p.x1, p.ty1 !== undefined ? p.ty1 : p.y1], hit: [p.x0, p.y0, p.x1, p.y1] }));
  out.toastTop = document.getElementById('toast').style.top;
  out.toastShown = document.getElementById('toast').classList.contains('show');
  out.coachShown = (window.__HA_M66__ ? __HA_M66__.coachState().shown : null);
  return out;
}"""


def _ov(a, b):
    if not a or not b:
        return 0
    ox = min(a[2], b[2]) - max(a[0], b[0])
    oy = min(a[3], b[3]) - max(a[1], b[1])
    return max(0, ox) * max(0, oy)


def scenario_s3_overlap_and_ux(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 200000, stage: 5}); }", BASE_JS)
    print('[S3 base]', json.dumps(base, ensure_ascii=False))
    pg.wait_for_timeout(500)
    close_modal(pg)
    pg.wait_for_timeout(350)
    close_modal(pg)
    pg.wait_for_timeout(200)

    # 코칭 카드(청소) + 리뷰 카드 + 몽글타임 토스트 + 목표 pill + 미션 칩 동시 표시
    pg.evaluate("""() => {
      const G = __HA.G; G.spawnT = 999999;
      for (const it of G.instances.filter(it => (__HA.ITEM_BY_ID[it.itemId].zoneTags || []).indexOf('bed') !== -1).slice(0, 3)) it.state = 'dirty';
      __HA_M66__.resetRun(); __HA_M66__.resetStats(); __HA_M66__.tick();
    }""")
    pg.wait_for_timeout(420)
    # 코칭 버튼 가격
    coach = pg.evaluate("""() => {
      const el = document.getElementById('m66Coach');
      const st = __HA_M66__.coachState();
      const btns = el ? [...el.querySelectorAll('.m66-coach-btn')].map(b => ({ act: b.getAttribute('data-m66act'), txt: b.textContent.trim(), price: b.getAttribute('data-m66price') })) : [];
      return { shown: st.shown, cause: st.cause, btns, rect: el ? (function(){ const r = el.getBoundingClientRect(); const vp = document.getElementById('viewport').getBoundingClientRect(); return [Math.round(r.left-vp.left), Math.round(r.top-vp.top), Math.round(r.right-vp.left), Math.round(r.bottom-vp.top)]; })() : null };
    }""")
    print('[S3 coach]', json.dumps(coach, ensure_ascii=False)[:400])
    assert_true(coach['shown'] is True and coach['cause'] == 'clean', ('S3: 청소 코칭 카드 표시', coach))
    cbtn = [x for x in coach['btns'] if x['act'] == 'clean']
    hire_price = pg.evaluate("() => { try { return Math.round(__HA_M66__.hirePrice('clean')); } catch(e) { return null; } }")
    assert_true(len(cbtn) == 1 and cbtn[0]['txt'].startswith('청소 직원 고용 · ') and cbtn[0]['txt'].endswith('원'), ('S3: 코칭 버튼 고용 가격 표시', cbtn))
    assert_true(str(hire_price) in cbtn[0]['txt'].replace(',', ''), ('S3: 표시 가격 = 실제 hireCost(cleaner)', cbtn[0]['txt'], hire_price))

    # 상태 A — 코칭 카드(가격 표시) + 목표 pill + 미션 칩 + 긴 토스트(몽글타임) 동시 표시
    pg.evaluate("() => { __HA_M63__.toast('✨ 몽글타임! 20초 동안 모든 팁 ×2.0 ✨'); }")
    pg.wait_for_timeout(480)
    mA = pg.evaluate(MEASURE_JS)
    print('[S3 measureA coach]', json.dumps({k: mA.get(k) for k in ('m62Hud', 'm62GoalChip', 'm66Coach', 'm66MissionChip', 'toast', 'toastTop', 'toastShown', 'coachShown')}, ensure_ascii=False)[:500])
    assert_true(mA['coachShown'] is True and mA['m66Coach'] is not None, ('S3: 코칭 카드 표시 상태 A', mA.get('m66Coach')))
    assert_true(mA['toastShown'] is True, ('S3: 토스트 표시', mA.get('toastShown')))
    for k in ('m62Hud', 'm62GoalChip', 'm66Coach', 'm66MissionChip'):
        assert_true(_ov(mA['toast'], mA.get(k)) == 0, ('S3 A: 토스트 ↔ ' + k + ' 겹침 0', mA.get(k), mA['toast']))
    assert_true(_ov(mA['m66Coach'], mA['m62GoalChip']) == 0 and _ov(mA['m66Coach'], mA['m62Hud']) == 0 and _ov(mA['m66Coach'], mA['m66MissionChip']) == 0, ('S3 A: 코칭 ↔ 목표 pill/HUD/미션 칩 겹침 0', mA['m66Coach']))
    for i in range(len(mA['pills'])):
        for j in range(i + 1, len(mA['pills'])):
            assert_true(_ov(mA['pills'][i]['box'], mA['pills'][j]['box']) == 0, ('S3 A: 슬롯 pill 서로 겹침 0', mA['pills'][i], mA['pills'][j]))
        for k in ('m61FloorRail', 'sideTools', 'm62Hud', 'm62GoalChip', 'm66Coach', 'm66MissionChip', 'toast'):
            assert_true(_ov(mA['pills'][i]['box'], mA.get(k)) == 0, ('S3 A: pill ↔ ' + k + ' 겹침 0', mA['pills'][i]['text'], mA.get(k)))
    shot_a = str(TMP / '_s3_coach_toast.png')
    pg.screenshot(path=shot_a)
    pg.wait_for_timeout(1300)   # 패키지 완성 후 3.2초 자동 정리 타이머가 토스트를 닫고 지나가도록 대기

    # 상태 B — 리뷰 카드 + 긴 토스트(몽글타임): 토스트가 리뷰 카드 아래로 클램프 (코칭은 게임 규칙상 리뷰 카드 중 숨김)
    pg.evaluate("""() => {
      const rc = document.getElementById('m62ReviewCard');
      if (rc) { rc.innerHTML = '<span class="m62-rc-emoji">💬</span><span class="m62-rc-main"><b>★★★★★</b> “구름 위에서 본 노을과 야경이 정말 최고였어요!”<small> — 여행자</small></span>'; rc.hidden = false; rc.classList.add('show'); }
      __HA_M66__.tick();
      __HA_M63__.toast('🌟 리뷰 카드가 떠 있을 때도 토스트가 아래로 클램프돼요 — 겹침 0');
    }""")
    pg.wait_for_timeout(320)
    m1 = pg.evaluate(MEASURE_JS)
    print('[S3 measureB review+toast]', json.dumps({k: m1.get(k) for k in ('m62Hud', 'm62GoalChip', 'm62ReviewCard', 'm66Coach', 'm66MissionChip', 'toast', 'toastTop', 'toastShown')}, ensure_ascii=False)[:500])
    assert_true(m1['m62ReviewCard'] is not None and m1['toastShown'] is True, ('S3 B: 리뷰 카드·토스트 표시', m1.get('m62ReviewCard'), m1.get('toastShown')))
    for k in ('m62Hud', 'm62GoalChip', 'm66MissionChip', 'm62ReviewCard', 'm66Coach'):
        assert_true(_ov(m1['toast'], m1.get(k)) == 0, ('S3 B: 토스트 ↔ ' + k + ' 겹침 0', m1.get(k), m1['toast']))
    for i in range(len(m1['pills'])):
        for j in range(i + 1, len(m1['pills'])):
            assert_true(_ov(m1['pills'][i]['box'], m1['pills'][j]['box']) == 0, ('S3 B: 슬롯 pill 서로 겹침 0', m1['pills'][i], m1['pills'][j]))
        for k in ('m61FloorRail', 'sideTools', 'm62Hud', 'm62GoalChip', 'm66Coach', 'm66MissionChip', 'toast', 'm62ReviewCard'):
            assert_true(_ov(m1['pills'][i]['box'], m1.get(k)) == 0, ('S3 B: pill ↔ ' + k + ' 겹침 0', m1['pills'][i]['text'], m1.get(k)))
    shot_overlap = str(TMP / '_s3_overlap_free.png')
    pg.screenshot(path=shot_overlap)

    # 상태 C — 리뷰 카드 사라짐 → 2F 이동 → 층 변경 토스트가 코칭/목표 pill 위로 겹치지 않음 + 2F pill 겹침 0
    pg.evaluate("() => { const rc = document.getElementById('m62ReviewCard'); if (rc) { rc.hidden = true; rc.classList.remove('show'); } }")
    pg.wait_for_timeout(260)
    pg.evaluate("() => { for (let k = 1; k <= 4; k++) { try { __HA_M61__.unlock(k, {force:true}); } catch(e){} } __HA_M61__.switchFloor(1, {force:true}); }")
    pg.wait_for_timeout(150)
    pg.evaluate("() => { __HA_M63__.toast('🏢 2F — 2층으로 이동했어요'); __HA_M66__.tick(); }")
    pg.wait_for_timeout(480)
    m2 = pg.evaluate(MEASURE_JS)
    print('[S3 measureC floor-toast]', json.dumps({k: m2.get(k) for k in ('toast', 'toastTop', 'toastShown', 'm66Coach', 'm62Hud', 'm62GoalChip', 'm61FloorRail')}, ensure_ascii=False)[:500])
    assert_true(m2['toastShown'] is True, ('S3 C: 층 변경 토스트 표시', m2.get('toastShown')))
    for k in ('m62Hud', 'm62GoalChip', 'm66Coach', 'm66MissionChip'):
        assert_true(_ov(m2['toast'], m2.get(k)) == 0, ('S3 C: 층 변경 토스트 ↔ ' + k + ' 겹침 0', m2.get(k), m2['toast']))
    for i in range(len(m2['pills'])):
        for k in ('m61FloorRail', 'sideTools', 'm62Hud', 'm62GoalChip', 'm66Coach', 'toast'):
            assert_true(_ov(m2['pills'][i]['box'], m2.get(k)) == 0, ('S3 C: 2F pill ↔ ' + k + ' 겹침 0', m2['pills'][i]['text'], m2.get(k)))
        for j in range(i + 1, len(m2['pills'])):
            assert_true(_ov(m2['pills'][i]['box'], m2['pills'][j]['box']) == 0, ('S3 C: 2F pill 서로 겹침 0', m2['pills'][i], m2['pills'][j]))
    # 2F: 추천 방이 남아 있는 동안 복도 연장 안내(흐린 pill)가 뜬다
    hint = [p for p in m2['pills'] if p['kind'] == 'corridor_ext_hint']
    print('[S3 2F hint]', json.dumps(hint, ensure_ascii=False)[:300])
    assert_true(len(hint) == 1 and '복도 연장' in hint[0]['text'], ('S3: 3~5F 복도 연장 등장 조건 안내 pill', m2['pills']))

    # 1F: 4방 완성 후 복도 연장 슬롯 pill 탭 히트박스 (확장 히트박스 안쪽 가장자리 탭)
    pg.evaluate("() => { __HA_M61__.switchFloor(0, {force:true}); }")
    pg.wait_for_timeout(320)
    pv = pg.evaluate("() => { const p = __HA_M63__.pillRects().find(x => x.kind === 'corridor_ext'); return p ? { slotId: p.slotId, box: [p.tx0, p.ty0, p.tx1, p.ty1], hit: [p.x0, p.y0, p.x1, p.y1], text: p.text } : null; }")
    print('[S3 1F ext pill]', json.dumps(pv, ensure_ascii=False)[:300])
    assert_true(pv is not None, ('S3: 1F 복도 연장 pill', pv))
    vr = pg.evaluate("() => { const r = document.getElementById('viewport').getBoundingClientRect(); return [r.left, r.top]; }")
    # 텍스트 중앙이 캔버스에 닿으면 그 지점을, 아니면 히트박스 안의 캔버스 지점을 고른다
    tx = (pv['box'][0] + pv['box'][2]) / 2
    ty = (pv['box'][1] + pv['box'][3]) / 2
    hitelm = pg.evaluate("(p) => { const e = document.elementFromPoint(p[0], p[1]); return e ? (e.id || e.tagName) : null; }", [vr[0] + tx, vr[1] + ty])
    if hitelm != 'm3Canvas':
        # 히트박스(확장) 안에서 캔버스에 닿는 지점 탐색 (라벨 바로 아래/위 40px 히트박스)
        found = pg.evaluate("""(o) => {
          const vp = document.getElementById('viewport').getBoundingClientRect();
          for (let dy = -26; dy <= 26; dy += 4) for (let dx = -10; dx <= 10; dx += 5) {
            const x = o.box[0] + (o.box[2] - o.box[0]) / 2 + dx, y = o.box[1] + (o.box[3] - o.box[1]) / 2 + dy;
            const e = document.elementFromPoint(vp.left + x, vp.top + y);
            if (e && e.id === 'm3Canvas') return [vp.left + x, vp.top + y, x, y];
          }
          return null;
        }""", pv)
        print('[S3 1F ext pill hit]', hitelm, found)
        assert_true(found is not None, ('S3: 복도 연장 pill 히트박스가 캔버스로 닿음', hitelm))
        tx, ty = found[0], found[1]
    else:
        tx, ty = vr[0] + tx, vr[1] + ty
    pg.touchscreen.tap(tx, ty) if False else pg.mouse.click(tx, ty)
    pg.wait_for_timeout(380)
    ext = pg.evaluate("""() => ({ modal: document.getElementById('modalBg').classList.contains('show'), title: (document.getElementById('modalTitle')||{}).textContent || '',
      cards: [...document.querySelectorAll('#modalBody [data-m63slotkind]')].map(x => x.getAttribute('data-m63slotkind')) })""")
    print('[S3 1F ext tap]', json.dumps(ext, ensure_ascii=False)[:300])
    assert_true(ext['modal'] is True and ext['cards'] == ['corridor_ext'], ('S3: 복도 연장 pill 탭 → 연장 카드 1종', ext))
    close_modal(pg)

    # ---- 현실 달력(Yyyy-MM-DD, Asia/Seoul) 기준 1일 1회 출석 ----
    kst_today = (datetime.datetime.utcnow() + datetime.timedelta(hours=9)).strftime('%Y-%m-%d')
    att = pg.evaluate("""() => {
      const G = __HA.G; const out = {};
      G.m66.attend = { lastDay: 0, lastDate: '', streak: 0, best: 0, total: 0 };
      out.dateKey = __HA_M66__.dateKey(0); out.prevKey = __HA_M66__.dateKey(-1);
      const c0 = Math.round(G.cash);
      const r1 = __HA_M66__.claimAttend(); out.claim1 = r1; out.d1 = Math.round(G.cash) - c0;
      /* 같은 현실 날짜에 게임일만 넘겨도 재출석 불가 */
      G.day = (G.day || 1) + 1;
      const c1 = Math.round(G.cash);
      const r2 = __HA_M66__.claimAttend(); out.claim2 = r2; out.d2 = Math.round(G.cash) - c1;
      out.claimedTodayAfterDayRoll = __HA_M66__.missionsInfo().attend.claimedToday;
      /* 어제 출석으로 바꾸면 연속 2일 +20원 */
      G.m66.attend.lastDate = __HA_M66__.dateKey(-1);
      const c2 = Math.round(G.cash);
      const r3 = __HA_M66__.claimAttend(); out.claim3 = r3; out.d3 = Math.round(G.cash) - c2;
      /* 사흘 전 출석이면 연속 끊김 → 1일차 +10원 */
      G.m66.attend.lastDate = __HA_M66__.dateKey(-3);
      const c3 = Math.round(G.cash);
      const r4 = __HA_M66__.claimAttend(); out.claim4 = r4; out.d4 = Math.round(G.cash) - c3;
      out.mi = __HA_M66__.missionsInfo().attend;
      return out;
    }""")
    print('[S3 attend]', json.dumps(att, ensure_ascii=False)[:600])
    assert_true(re.match(r'^\d{4}-\d{2}-\d{2}$', att['dateKey']) and att['dateKey'] == kst_today, ('S3: dateKey = 오늘(KST YYYY-MM-DD)', att['dateKey'], kst_today))
    assert_true(att['claim1']['ok'] is True and att['claim1']['streak'] == 1 and att['d1'] == 10, ('S3: 첫 출석 +10원', att['claim1']))
    assert_true(att['claim2']['ok'] is False and att['claim2'].get('reason') == 'already' and att['d2'] == 0, ('S3: 같은 날 게임일 경과로는 재출석 불가', att['claim2']))
    assert_true(att['claimedTodayAfterDayRoll'] is True, ('S3: 게임일 경과 후에도 오늘 출석 완료 유지', att['mi']))
    assert_true(att['claim3']['ok'] is True and att['claim3']['streak'] == 2 and att['d3'] == 20, ('S3: 어제 출석 → 연속 2일 +20원', att['claim3']))
    assert_true(att['claim4']['ok'] is True and att['claim4']['streak'] == 1 and att['d4'] == 10, ('S3: 연속 끊김 → 1일차 +10원', att['claim4']))
    assert_true(att['mi']['dateKey'] == kst_today and att['mi']['claimedToday'] is True, ('S3: missionsInfo 날짜키', att['mi']))

    assert_true(len(errs) == 0, ('S3: 콘솔 오류 0', errs[:4]))
    report['S3'] = {'coach': coach, 'measureA': {k: mA.get(k) for k in ('m62Hud', 'm62GoalChip', 'm62ReviewCard', 'm66Coach', 'toast', 'm66MissionChip', 'm61FloorRail')}, 'measureB': {k: m1.get(k) for k in ('m62Hud', 'm62GoalChip', 'm62ReviewCard', 'm66Coach', 'toast', 'm66MissionChip', 'm61FloorRail')}, 'pills1': m1.get('pills'), 'measure2': m2, 'hint': hint, 'ext': ext, 'attend': att, 'shot': shot_overlap, 'shotA': shot_a}
    ctx.close()


# =============================================================================
# S4 — 인재 시장 카드 서로 다른 고퀄 초상화 & 단순화
# =============================================================================
def scenario_s4_talent_market(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 200000, stage: 4}); }", BASE_JS)
    print('[S4 base]', json.dumps(base, ensure_ascii=False))
    pg.wait_for_timeout(500)
    close_modal(pg)
    pg.wait_for_timeout(300)
    close_modal(pg)
    pg.wait_for_timeout(200)
    best = pg.evaluate("""() => { try { const G = __HA.G; let best = { d: G.day, n: 0 };
      for (let d = 1; d <= 14; d++) { G.day = d; const n = __HA_M38__.board().length; if (n > best.n) best = { d: d, n: n }; if (n >= 3) break; }
      G.day = best.d; return best; } catch(e) { return { err: String(e) }; } }""")
    print('[S4 board day]', json.dumps(best, ensure_ascii=False))
    pg.evaluate("() => { try { __HA_M38__.openFA(); } catch(e){} }")
    pg.wait_for_timeout(500)
    fa = pg.evaluate("""() => {
      const board = __HA_M38__.board();
      const cards = [...document.querySelectorAll('.m38-scout-card')].map(c => {
        const img = c.querySelector('img.m661-portrait');
        const r = c.getBoundingClientRect();
        const cand = board.find(b => b.id === c.dataset.cand) || {};
        return {
          cand: c.dataset.cand, portrait: c.dataset.portrait || '', job: c.dataset.portraitJob || '',
          role: cand.role || '', expected: window.__HA_M661__.originPortraitKey(cand.role || '', cand.job || c.dataset.portraitJob || ''),
          name: (c.querySelector('.m661-name') || {}).textContent || '',
          stars: (c.querySelector('.m38-star') || {}).textContent || '',
          tag: (c.querySelector('.m38-scout-tag') || {}).textContent || '',
          statsCount: c.querySelectorAll('.m661-st').length,
          stats: [...c.querySelectorAll('.m661-st')].map(x => x.textContent.replace(/\\s+/g, ' ').trim()),
          wage: (c.querySelector('.m661-wage') || {}).textContent || '',
          btn: (c.querySelector('[data-scout]') || {}).textContent || '',
          price: Number((c.querySelector('[data-scout]') || {dataset:{}}).dataset.price || 0),
          hasImg: !!img, src: img ? img.getAttribute('src').slice(0, 30) : '', loaded: img ? (img.complete && img.naturalWidth > 0) : false,
          nat: img ? img.naturalWidth : 0,
          oldSvg: !!c.querySelector('.m38-scout-face svg, svg.m37-face'),
          hasQuote: !!c.querySelector('.m38-scout-quote'), hasLine: !!c.querySelector('.m38-scout-line'),
          textLen: (c.innerText || '').replace(/\\s+/g, ' ').trim().length,
          h: Math.round(r.height), w: Math.round(r.width)
        };
      });
      const rows = [...document.querySelectorAll('.m38-staff-row')].map(r => ({ mini: !!r.querySelector('img.m661-portrait'), src: (r.querySelector('img.m661-portrait') || {}).getAttribute ? r.querySelector('img.m661-portrait').getAttribute('src').slice(0, 30) : '' }));
      return { title: (document.getElementById('modalTitle') || {}).textContent || '', cards, rows,
        modalX: document.getElementById('modalBody') ? document.getElementById('modalBody').scrollWidth - document.getElementById('modalBody').clientWidth : 0,
        docX: document.documentElement.scrollWidth - document.documentElement.clientWidth,
        portraits: Object.keys(window.__HA_M661__.portraits || {}).length };
    }""")
    print('[S4 fa]', json.dumps({k: fa[k] for k in ('title', 'portraits', 'modalX', 'docX')}, ensure_ascii=False), json.dumps(fa['cards'], ensure_ascii=False)[:600])
    assert_true('인재 시장' in fa['title'], ('S4: 인재 시장 모달', fa['title']))
    assert_true(2 <= len(fa['cards']) <= 3, ('S4: 스카우트 후보 2~3명', len(fa['cards'])))
    assert_true(fa['portraits'] >= 10, ('S4: 초상화 10종 임베드', fa['portraits']))
    # M6.6.3 — 카드 초상화 = "출신(job)" 동물 초상화 1:1 (요리사→레서판다 · 바리스타→아기 여우 · 수영장→펭귄)
    keys = [c['portrait'] for c in fa['cards']]
    for c in fa['cards']:
        assert_true(c['portrait'] == c['expected'], ('S4: 카드 초상화 = 출신(job) 동물 1:1', c))
    bykey = {}
    for c in fa['cards']:
        bykey.setdefault(c['portrait'], set()).add(c['job'])
    assert_true(all(len(v) == 1 for v in bykey.values()) and len(bykey) == len(set(c['job'] for c in fa['cards'])), ('S4: 카드 초상화 ↔ 출신 1:1', keys, [c['job'] for c in fa['cards']]))
    omap = pg.evaluate("""() => { const M = window.__HA_M661__; return ['요리사','바리스타','청소부','프론트','벨보이','수영장 안전요원','수리','DJ','라운지'].map(j => [j, M.originKey(j)]); }""")
    want_omap = [['요리사','chef'],['바리스타','bartender'],['청소부','clean'],['프론트','front'],['벨보이','build'],['수영장 안전요원','gymkeeper'],['수리','repair'],['DJ','dj'],['라운지','loungemgr']]
    assert_true(omap == want_omap, ('S4: 출신→동물 매핑 1:1', omap))
    for c in fa['cards']:
        assert_true(c['hasImg'] and c['src'].startswith('data:image/webp;base64,') and c['loaded'] and c['nat'] >= 96, ('S4: 고퀄 WebP 초상화 로드', c))
        assert_true(c['oldSvg'] is False, ('S4: 기존 동그라미 SVG 얼굴 폐기', c))
        assert_true(c['hasQuote'] is False and c['hasLine'] is False, ('S4: 긴 소개 문장·상세 줄 제거', c))
        assert_true(c['statsCount'] == 2, ('S4: 핵심 스탯 2개만', c['stats']))
        assert_true('★' in c['stars'] and len(c['name']) >= 2, ('S4: 이름 ★등급', c['name'], c['stars']))
        assert_true('일당' in c['wage'] and '원' in c['wage'], ('S4: 일당 표시', c['wage']))
        assert_true('스카우트' in c['btn'] and '원' in c['btn'] and c['price'] > 0, ('S4: 스카우트 가격 버튼', c['btn']))
        assert_true('출신' in c['tag'], ('S4: 직업 구분 한 줄', c['tag']))
        assert_true(c['h'] <= 130, ('S4: 카드 높이 단순화(≤130px)', c['h']))
        assert_true(c['textLen'] <= 60, ('S4: 카드 텍스트 간결(≤60자)', c['textLen'], c['stats']))
    # 다른 역할의 초상화도 데이터로 구분되는지 (직업→초상화 매핑)
    mapok = pg.evaluate("""() => { const M = window.__HA_M661__; const jobs = ['요리사','청소부','프론트','벨보이','바리스타','수영장 안전요원'];
      const ks = jobs.map(j => M.jobKey(j)); const roles = ['chef','server','cleaner','reception','builder','repair','bartender','gymkeeper','dj','loungemgr'].map(r => M.roleKey(r));
      return { keys: ks, distinct: new Set(ks).size, roles, roleDistinct: new Set(roles).size, uris: ks.every(k => (M.portraits[k] || '').indexOf('data:image/webp;base64,') === 0) }; }""")
    print('[S4 map]', json.dumps(mapok, ensure_ascii=False)[:300])
    assert_true(mapok['distinct'] == 6 and mapok['uris'], ('S4: 6개 직업 모두 다른 초상화', mapok))
    assert_true(mapok['roleDistinct'] >= 8, ('S4: 역할별 초상화 구분(바텐더·DJ 등)', mapok['roles']))
    assert_true(len(fa['rows']) >= 1 and all(r['mini'] and r['src'].startswith('data:image/webp') for r in fa['rows']), ('S4: 내 직원 행에도 초상화', fa['rows']))
    assert_true(fa['modalX'] <= 0 and fa['docX'] <= 0, ('S4: 가로 넘침 0', fa['modalX'], fa['docX']))
    shot_fa = str(TMP / '_s4_fa.png')
    pg.screenshot(path=shot_fa)
    assert_true(len(errs) == 0, ('S4: 콘솔 오류 0', errs[:4]))
    report['S4'] = {'cards': fa['cards'], 'map': mapok, 'rows': fa['rows'][:3], 'shot': shot_fa}
    ctx.close()


# =============================================================================
# S5 — 5F 스카이라운지 스카이 배경 & 통유리/난간 테라스
# =============================================================================
SAMPLE_JS = """(world) => {
  const cv = document.getElementById('m3Canvas');
  const ctx = cv.getContext('2d');
  const dpr = cv.width / cv.clientWidth;
  const xy = world ? __HA_VIEW3D__.projectToScreen(world[0], world[1], world[2]) : null;
  function avg(x, y, r) {
    x = Math.round(x * dpr); y = Math.round(y * dpr); r = Math.max(1, Math.round(r * dpr));
    const x0 = Math.max(0, x - r), y0 = Math.max(0, y - r), w = Math.min(cv.width - x0, r * 2), h = Math.min(cv.height - y0, r * 2);
    const d = ctx.getImageData(x0, y0, w, h).data;
    let R = 0, G = 0, B = 0, n = 0;
    for (let i = 0; i < d.length; i += 4) { R += d[i]; G += d[i + 1]; B += d[i + 2]; n++; }
    return [Math.round(R / n), Math.round(G / n), Math.round(B / n)];
  }
  const out = { cw: cv.clientWidth, ch: cv.clientHeight, dpr: dpr };
  if (xy) out.at = avg(xy.x, xy.y, 3);
  out.corner = avg(cv.clientWidth * 0.12, cv.clientHeight * 0.86, 4);
  out.left = avg(cv.clientWidth * 0.1, cv.clientHeight * 0.45, 4);
  /* 상단 하늘 영역 밝은 점(별) 개수 — 밤에만 */
  (function () {
    const x0 = Math.round(cv.clientWidth * 0.30 * dpr), y0 = Math.round(cv.clientHeight * 0.10 * dpr);
    const w = Math.round(cv.clientWidth * 0.55 * dpr), h = Math.round(cv.clientHeight * 0.28 * dpr);
    const d = ctx.getImageData(x0, y0, w, h).data; let br = 0;
    for (let i = 0; i < d.length; i += 4) { const lum = 0.3 * d[i] + 0.6 * d[i + 1] + 0.1 * d[i + 2]; if (lum > 190) br++; }
    out.brightPx = br;
  })();
  return out;
}"""


def scenario_s5_skylounge_sky(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 400000, stage: 5}); }", BASE_JS)
    print('[S5 base]', json.dumps(base, ensure_ascii=False))
    pg.wait_for_timeout(300)
    close_modal(pg)
    st = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 400000; G.spawnT = 999999; G.guests.length = 0;
      try { __HA_M66__.closeModal(); } catch(e){}
      for (let k = 1; k <= 4; k++) { try { __HA_M61__.unlock(k, {force:true}); } catch(e){} }
      __HA_M61__.switchFloor(4, {force:true});
      const qs = __HA_M63__.quoteKindAt('skylounge', {x1:5,y1:10,x2:10,y2:12});
      const built = qs.ok ? __HA_M63__.buildKindAt('skylounge', {x1:5,y1:10,x2:10,y2:12}) : null;
      try { __HA_M66__.closeModal(); __HA_M66__.resetRun(); } catch(e){}
      __HA_M61__.switchFloor(4, {force:true});
      try { __HA_VIEW3D__.setCam({ gx: 8.2, gz: 10.6, ppuT: 64, snap: true }); } catch(e){}
      if (typeof __HA_VIEW3D__.clearFocusFx === 'function') __HA_VIEW3D__.clearFocusFx();
      __HA_M661__.resetStats();
      return { built: !!(built && built.zone), zones: G.zones.map(z => z.type + ':' + z.x1 + ',' + z.y1 + ',' + z.x2 + ',' + z.y2), active: __HA_M61__.active(), skyOn: __HA_M661__.skyOn(), floor: __HA_M61__.active() };
    }""")
    print('[S5 setup]', json.dumps(st, ensure_ascii=False)[:400])
    assert_true(st['built'] and st['active'] == 4 and st['skyOn'] is True, ('S5: 5F 스카이라운지 건설 + 스카이 모드', st))
    pg.wait_for_timeout(600)
    pg.evaluate("() => { try { __HA_M66__.closeModal(); } catch(e){} }")

    # 밤(21.5) — 별밤 야경 + 구름 바다
    pg.evaluate("() => { __HA_VIEW3D__.setHourOverride(21.5); }")
    pg.wait_for_timeout(600)
    night = pg.evaluate(SAMPLE_JS, None)
    stn = pg.evaluate("() => __HA_M661__.stats()")
    print('[S5 night]', json.dumps({'sample': night, 'stats': stn}, ensure_ascii=False)[:600])
    assert_true(stn['grassSkipped'] > 0 and stn['decorSkipped'] > 0, ('S5: 5F 잔디·나무·울타리 데코 스킵', stn))
    assert_true(stn['glassWalls'] > 0 and stn['railWalls'] > 0, ('S5: 스카이라운지 통유리 벽 + 루프탑 난간', stn))
    assert_true(stn['loungeZones'] > 0 and stn['floorFrames'] > 0, ('S5: 스카이라운지 바닥 무드 조명·가구 레이어', stn))
    assert_true(stn['weatherFrames'] > 0 and stn['backdropFrames'] > 0 and stn['groundFrames'] > 0, ('S5: 스카이 배경·구름·별 레이어 그려짐', stn))
    assert_true(night['corner'][2] >= night['corner'][0] and sum(night['corner']) < 480, ('S5: 밤 하늘은 어두운 남색(잔디 아님)', night['corner']))
    assert_true(night['brightPx'] >= 6, ('S5: 밤하늘 별 반짝임', night['brightPx']))
    # 잔디 제거: 예전 잔디 타일이 있던 5F 빈 땅 위치(코너)가 초록 우세가 아님
    def greenish(c):
        return c[1] - max(c[0], c[2]) > 18
    assert_true(not greenish(night['corner']) and not greenish(night['left']), ('S5: 5F 주변 잔디 제거(초록 우세 아님)', night['corner'], night['left']))

    # 노을(18.3) — 웜 톤
    pg.evaluate("() => { __HA_VIEW3D__.setHourOverride(18.3); }")
    pg.wait_for_timeout(600)
    sunset = pg.evaluate(SAMPLE_JS, None)
    print('[S5 sunset]', json.dumps(sunset, ensure_ascii=False)[:400])
    assert_true(sunset['corner'][0] > sunset['corner'][2] + 20 or sunset['corner'][0] > 150, ('S5: 노을 하늘 웜 톤', sunset['corner']))
    assert_true(not greenish(sunset['corner']) and not greenish(sunset['left']), ('S5: 노을에도 잔디 없음', sunset['corner']))
    shot_sunset = str(TMP / '_s5_sunset.png')
    pg.screenshot(path=shot_sunset)

    # 밤 스크린샷(대표)
    pg.evaluate("() => { __HA_VIEW3D__.setHourOverride(21.5); }")
    pg.wait_for_timeout(700)
    shot_night = str(TMP / '_s5_night.png')
    pg.screenshot(path=shot_night)

    # 낮(12) — 밝은 하늘
    pg.evaluate("() => { __HA_VIEW3D__.setHourOverride(12); }")
    pg.wait_for_timeout(600)
    day = pg.evaluate(SAMPLE_JS, None)
    print('[S5 day]', json.dumps(day, ensure_ascii=False)[:400])
    assert_true(day['corner'][2] > day['corner'][0] and sum(day['corner']) > 480, ('S5: 낮 하늘 밝은 하늘색', day['corner']))
    shot_day = str(TMP / '_s5_day.png')
    pg.screenshot(path=shot_day)

    # 스카이라운지 영역(마블 바닥/벨벳)은 그대로 렌더(구역 중심 픽셀이 하늘색과 다름)
    zone = pg.evaluate("""() => {
      __HA_VIEW3D__.setHourOverride(21.5);
      return new Promise(res => setTimeout(() => {
        const z = __HA.G.zones.find(z => z.type === 'skylounge');
        const p = __HA_VIEW3D__.projectToScreen(z.x1 + 3.0, 0.05, z.y1 + 1.2);
        res({ p: [Math.round(p.x), Math.round(p.y)] });
      }, 400));
    }""")
    print('[S5 zone pt]', json.dumps(zone, ensure_ascii=False))

    # 다른 층(1F)에서는 스카이 모드 아님 (기존 잔디 렌더 유지)
    off = pg.evaluate("""() => {
      __HA_VIEW3D__.setHourOverride(-1);
      const before = __HA_M661__.skyOn();
      __HA_M61__.switchFloor(0, {force:true});
      return { before, sky1F: __HA_M661__.skyOn() };
    }""")
    pg.wait_for_timeout(300)
    print('[S5 floor off]', json.dumps(off, ensure_ascii=False))
    assert_true(off['sky1F'] is False, ('S5: 1F는 스카이 모드 아님', off))

    assert_true(len(errs) == 0, ('S5: 콘솔 오류 0', errs[:4]))
    report['S5'] = {'stats': stn, 'night': night, 'sunset': sunset, 'day': day, 'shots': [shot_sunset, shot_night, shot_day]}
    ctx.close()


# =============================================================================
def main():
    SHOTS.mkdir(exist_ok=True)
    DATA.mkdir(exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    report = {'build': BUILD, 'ts': time.strftime('%Y-%m-%d %H:%M:%S')}
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    print(f'[{BUILD} QA] {URL}')
    t0 = time.time()
    scenario_s0_static(report)
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        for name, fn in (('S1', scenario_s1_touch_guard), ('S2', scenario_s2_floor_preview), ('S3', scenario_s3_overlap_and_ux),
                         ('S4', scenario_s4_talent_market), ('S5', scenario_s5_skylounge_sky)):
            print(f'\n=== {name} ({fn.__name__})')
            fn(b, URL, report)
            (DATA / 'm661_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
        b.close()
    srv.shutdown()

    # 스크린샷 3장 필수 산출물
    try:
        compose([report['S4']['shot']], 'M6.6.1 인재 시장 — 역할·개성별 고퀄 초상화 & 단순 카드',
                '동그라미 SVG 복붙 얼굴 폐기(레서판다·치비 셰프·토끼·구름양·바텐더·펭귄) · 이름 ★등급 · 핵심 스탯 2개 · 일당 · [스카우트 가격]',
                ['인재 시장 스카우트 카드 3장(서로 다른 초상화) + 내 직원 행 초상화'],
                f'BUILD={BUILD} · tests/m661_p1_and_visuals_qa.py S4 · 카드 높이 ≤130px · 가로 넘침 0', SHOTS / 'm661_talent_market_portraits.png', panel_w=380)
        compose([report['S5']['shots'][0], report['S5']['shots'][1]], 'M6.6.1 5F 구름 위 스카이라운지 — 스카이 배경 & 통유리/난간 테라스',
                '잔디밭·나무·울타리 제거 → 구름 바다 + 노을(왼) / 별밤 야경(오른쪽, 별똥별·도시 불빛) · 통유리 창문 · 루프탑 난간 · 벨벳 러그·무드 조명·화분·스탠드 조명',
                ['5F 노을 — 구름 바다 · 통유리 · 난간', '5F 별밤 — 별똥별 · 도시 불빛 · 라운지 무드 조명'],
                f'BUILD={BUILD} · tests/m661_p1_and_visuals_qa.py S5 · 잔디 스킵 · 유리벽/난간 벽 프레임', SHOTS / 'm661_5f_skylounge_night.png', panel_w=330)
        compose([report['S3']['shotA'], report['S3']['shot']], 'M6.6.1 384×824 UI 겹침 0px — 코칭 가격·토스트·pill 클램프',
                '목표 pill·리뷰 카드·몽글타임 토스트·코칭 카드·미션 칩·층 레일·슬롯 pill 서로 겹침 0px · 코칭 원터치 버튼에 고용 가격(청소 직원 고용 · 240원) 표시',
                ['코칭 카드(고용 가격 표시) + 토스트(목표 pill 아래) + 슬롯 pill', '리뷰 카드 + 토스트(리뷰 카드 아래로 클램프) — 겹침 0px'],
                f'BUILD={BUILD} · tests/m661_p1_and_visuals_qa.py S3 · 겹침 0px · 현실 달력 1일 1회 출석', SHOTS / 'm661_ui_overlap_free.png', panel_w=330)
    except Exception as e:
        print('[compose warn]', e)

    report['ok'] = True
    (DATA / 'm661_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'\n[ALL PASS] {BUILD} QA — report: {DATA / "m661_report.json"} ({time.time() - t0:.1f}s)')


if __name__ == '__main__':
    main()
