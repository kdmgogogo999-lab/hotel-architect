#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.5.6 QA — 「나홀로 호텔 키우기」 타이틀 UX 개선 + 경미 UI P2
  S0  정적 검사 (BUILD=M6.5.6 · data-build-end · 타이틀 마크업/문구/토큰 · 문서)
  S1  첫 부팅(새 사용자): 초기 1일차 3,000원 슬롯 → '시작하기' · 하단 '+ 새 호텔 시작하기' ·
      점선 '+ 새 호텔 만들기' 없음 · 부제 '나홀로 호텔에 오신 걸 환영해요' · '아이디어 보내기' full-width ·
      슬롯 카드 우측 버튼 실탭 진입
  S2  진행된 슬롯(방 4개+5F) → '이어하기' · 새 호텔(초기) → '시작하기' 나란히(384×824) + 레이아웃(2줄 깨짐 0) +
      스크린샷 m656_title_screen.png · '이어하기' 실탭 전환/진입 · '시작하기' 실탭 진입 ·
      하단 '+ 새 호텔 시작하기' 실탭 새 호텔 생성/진입
  S3  하단 버튼 기본 이름 생성(중복 거절 0) · 이름 저장 · 삭제된 호텔(N) 토글/삭제 · 사용 중 배지 유지
  S4  구 세이브 호환: summary.played 없는 슬롯(day1·3,000원이어도 실제 진행본/초기본) 판정 = 스냅샷 검사
  S5  오프라인 모달 ↔ 시설 퀘스트 팝업 겹침: 타이틀 위 팝업 0 · 슬롯 버튼 진입 시 오프라인 팝업 우선 →
      닫으면 퀘스트 팝업 표시
  S6  384×369(인앱 뷰포트) 타이틀 레이아웃/터치 · 직원 모달 문구 줄바꿈(keep-all) · 콘솔 오류 0
"""
import os, sys, json, threading, http.server, socketserver, functools, re
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright

PROJ = Path('/workspace/hotel-architect-project')
ROOT = Path('/workspace/mini-apps/hotel-tycoon')
DATA = PROJ / 'data'
SHOTS = PROJ / 'screenshots'
PARTS = PROJ / 'm2_parts'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.5.6'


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


def new_page(b, w=384, h=824):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    return ctx, pg, errs


def suppress_after_enter(pg):
    """오프닝 스토리/퀘스트 팝업을 정리(테스트 흐름용)"""
    pg.evaluate("""() => {
      try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){}
      try { __HA_M49__.suppressPending(); } catch(e){}
      try { if (__HA.G && __HA.G.m64) { __HA.G.m64.pendingPopup = null; for (const k in (__HA.G.m64.quests||{})) { const q=__HA.G.m64.quests[k]; if (q) q.prompted = true; } } } catch(e){}
      try { const mb=document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) { const c=document.getElementById('modalClose'); if (c) c.click(); } } catch(e){}
    }""")


def enter_game_api(pg):
    """오프닝(스토리) 표시 없이 인트로를 닫는다(헬퍼) — 인트로가 열려 있을 때만 동작"""
    pg.evaluate("() => { try { __HA_M49__.suppressPending(); } catch(e){} try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} }")
    pg.wait_for_timeout(120)
    suppress_after_enter(pg)


def settle_quests(pg):
    """퀘스트 개방/팝업 판정을 먼저 끝내고 대기 상태로 정리(테스트 흐름용)"""
    pg.evaluate("() => { try { __HA_M64__.tick(); } catch(e){} }")
    pg.wait_for_timeout(150)
    suppress_after_enter(pg)
    pg.wait_for_timeout(120)
    suppress_after_enter(pg)
    pg.wait_for_timeout(80)


def show_intro(pg):
    pg.evaluate("() => { try { __HA_M34__.showIntro(); } catch(e){} }")
    pg.wait_for_timeout(280)


SETUP_PROGRESS_JS = r"""
() => {
  const G = __HA.G; G.cash = 300000; G.tutDone = true;
  try { __HA_M46__.guide && __HA_M46__.guide.skip && __HA_M46__.guide.skip(); } catch(e){}
  const cor = __HA_M63__.buildCorridorAt({x1:4,y1:7,x2:19,y2:8});
  const rooms = [];
  for (const rc of [[4,2,7,5],[9,2,12,5],[14,2,17,5],[19,2,22,5]]) {
    const r = __HA_M63__.buildKindAt('room', {x1:rc[0],y1:rc[1],x2:rc[2],y2:rc[3]});
    rooms.push(r && r.zone ? r.zone.status : null);
  }
  for (const role of ['reception','cleaner','cleaner','repair']) { __HA.hireStaff(role); }
  for (let f = 1; f <= 4; f++) { try { __HA_M61__.unlock(f, {force:true}); } catch(e){} }
  G.cash = 300000; __HA_M61__.switchFloor(4, {force:true});
  const r5 = __HA_M63__.buildKindAt('room', {x1:4,y1:2,x2:7,y2:5});
  __HA_M61__.switchFloor(0, {force:true});
  try { __HA.saveState(true); __HA.saveState(true); } catch(e){}
  const a = __HA_M34__.activeSlot();
  return { cor: cor && cor.zone ? cor.zone.status : null, rooms, r5: r5 && r5.zone ? r5.zone.status : null,
           slotId: a.id, name: a.name, counts: __HA_M61__.integrity().counts, cash: Math.round(G.cash), day: G.day };
}
"""

READ_TITLE_JS = r"""
() => {
  const rb = (e) => { if (!e) return null; const k = e.getBoundingClientRect(); return {x: Math.round(k.x), y: Math.round(k.y), w: Math.round(k.width), h: Math.round(k.height), right: Math.round(k.right), bottom: Math.round(k.bottom)}; };
  const list = document.getElementById('m34SlotList');
  const rows = list ? Array.from(list.querySelectorAll('.m34-slot')).map(r => {
    const b = r.getBoundingClientRect();
    const kids = Array.from(r.children).map(c => { const k = c.getBoundingClientRect(); const cs = getComputedStyle(c); return {
      cls: c.className, tag: c.tagName, text: (c.textContent || '').trim().slice(0, 26), x: Math.round(k.x), y: Math.round(k.y), w: Math.round(k.width), h: Math.round(k.height),
      right: Math.round(k.right), bottom: Math.round(k.bottom), sw: c.scrollWidth, cw: c.clientWidth, sh: c.scrollHeight, ch: c.clientHeight, ws: cs.whiteSpace }; });
    return { slot: r.getAttribute('data-slot'), active: r.classList.contains('active'), x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height), kids };
  }) : [];
  const btn = document.getElementById('m34StartBtn');
  const idea = document.getElementById('m34IdeaBtn'), gift = document.getElementById('m34GiftBtn'), branch = document.getElementById('m38IntroBranchBtn');
  const sub = document.querySelector('.m34-sub-actions');
  const copy = document.querySelector('.m34-copy');
  const card = document.querySelector('.m34-intro-card');
  const intro = document.getElementById('m34Intro');
  return {
    introOpen: __HA_M34__.isIntroOpen(),
    title: (document.querySelector('.m34-title') || {}).textContent || '',
    copy: copy ? copy.innerText.replace(/\n/g, ' / ') : '',
    start: btn ? btn.textContent : null, startRect: rb(btn),
    idea: rb(idea), gift: rb(gift), branch: rb(branch), sub: rb(sub),
    ideaCls: idea ? idea.className : null, ideaCol: idea ? getComputedStyle(idea).gridColumnStart + ' / ' + getComputedStyle(idea).gridColumnEnd : null,
    newSlotEl: !!document.getElementById('m34NewSlot'), newSlotText: document.body.innerText.indexOf('새 호텔 만들기') >= 0,
    trashBtn: !!document.getElementById('m35TrashToggle'), trashTxt: (document.getElementById('m35TrashToggle') || {}).innerText || '', trashCount: (document.getElementById('m35TrashCount') || {}).textContent || '',
    rows, slots: __HA_M34__.slots(),
    card: card ? { w: Math.round(card.getBoundingClientRect().width), sw: card.scrollWidth, cw: card.clientWidth } : null,
    introSW: intro ? intro.scrollWidth : null, introCW: intro ? intro.clientWidth : null,
    docSW: document.documentElement.scrollWidth, docCW: document.documentElement.clientWidth,
    hint: (function(){ const h = document.querySelector('.m46-intro-hint'); return h ? h.textContent : null; })(),
    modalShow: document.getElementById('modalBg').classList.contains('show'),
    modalTitle: (document.getElementById('modalTitle') || {}).textContent || ''
  };
}
"""


def run_s0(report):
    idx = (ROOT / 'index.html').read_text(encoding='utf-8')
    m34 = (PARTS / 'm34_extras.js').read_text(encoding='utf-8')
    m40 = (PARTS / 'm40_extras.js').read_text(encoding='utf-8')
    m64 = (PARTS / 'm64_quests_and_topfloors.js').read_text(encoding='utf-8')
    css = (PARTS / 'm3_style_extra.css').read_text(encoding='utf-8')
    bm = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    tokens = {
        'build': 'BUILD=' + BUILD in idx,
        'end': ('data-build-end="' + BUILD + '"') in idx,
        'diag': ("build: '" + BUILD + "'") in bm,
        'startBtnText': '+ 새 호텔 시작하기' in idx,
        'subtitle': '나홀로 호텔에 오신 걸 환영해요' in idx,
        'noOldSubtitle': '몽글몽글 호텔에 오신' not in idx,
        'noNewSlotBtn': 'id="m34NewSlot"' not in idx and '＋ 새 호텔 만들기' not in idx,
        'noNewSlotCss': '.m34-new-btn' not in css,
        'goBtnCss': '.m34-slot-go' in css and '.m34-slot-go.fresh' in css,
        'goBtnData': 'data-go="' in m34 and 'm34QuickEnterSlot' in m34,
        'freshFn': 'function m34SlotIsFresh' in m34 and 'function m34LiveProgressed' in m34 and 'function m34SnapshotProgressed' in m34,
        'playedFlag': 'played: m34LiveProgressed()' in m34,
        'startNewFn': 'function m34StartNewFromTitle' in m34,
        'enterApi': 'slotFresh: m34SlotIsFresh' in m34 and 'quickEnter: m34QuickEnterSlot' in m34 and 'startNew: m34StartNewFromTitle' in m34,
        'pillWide': 'm34-pill-wide' in idx and '.m34-pill-wide { grid-column: 1 / -1; }' in css,
        'keepAllStaff': 'word-break: keep-all' in css and '.m40-sq-main small' in css,
        'offlineGo': "tg.closest('[data-go]')" in m40 and 'm40OfflineAfterEnter()' in m40,
        'introBusy64': "isIntroOpen()) return true" in m64 and 'M6.5.6' in m64,
        'goLabel': 'const goLabel = fresh ? \'시작하기\' : \'이어하기\';' in m34,
        'toastBrand': '나홀로 호텔에 오신 걸 환영해요!' in m34,
        'notes': (PROJ / 'M6_5_6_NOTES.md').exists() and 'M6.5.6' in (PROJ / 'M6_5_6_NOTES.md').read_text(encoding='utf-8'),
        'readme': BUILD in (PROJ / 'README.md').read_text(encoding='utf-8'),
        'roadmap': BUILD in (PROJ / 'ROADMAP.md').read_text(encoding='utf-8'),
        'qaFile': True,
    }
    bad = [k for k, v in tokens.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = tokens


def run_s1_s2_s3(b, URL, report):
    ctx, pg, errs = new_page(b, 384, 824)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1000)
    t0 = pg.evaluate(READ_TITLE_JS)
    assert_true(t0['introOpen'] is True and len(t0['rows']) == 1, ('S1: 첫 부팅 인트로/슬롯', t0))
    assert_true(t0['title'] == '나홀로 호텔 키우기', ('S1: 타이틀', t0['title']))
    assert_true(t0['copy'].startswith('나홀로 호텔에 오신 걸 환영해요'), ('S1: 부제 통일', t0['copy']))
    assert_true(t0['start'] == '+ 새 호텔 시작하기', ('S1: 하단 버튼 문구', t0['start']))
    assert_true(t0['newSlotEl'] is False and t0['newSlotText'] is False, ('S1: 점선 새 호텔 만들기 제거', t0['newSlotEl'], t0['newSlotText']))
    assert_true(t0['slots'][0]['fresh'] is True and len(t0['slots']) == 1, ('S1: 초기 슬롯 fresh', t0['slots']))
    row0 = t0['rows'][0]
    go0 = [k for k in row0['kids'] if 'm34-slot-go' in k['cls']][0]
    now0 = [k for k in row0['kids'] if 'm34-slot-now' in k['cls']]
    assert_true(go0['text'] == '시작하기' and 'fresh' in go0['cls'], ('S1: 초기 1일차 3,000원 슬롯 = 시작하기', go0))
    assert_true(len(now0) == 1 and now0[0]['text'] == '사용 중' and row0['active'], ('S1: 사용 중 배지 유지', now0))
    assert_true(t0['trashBtn'] and '삭제된 호텔' in t0['trashTxt'], ('S1: 삭제된 호텔 버튼 보존', t0['trashTxt']))
    assert_true(t0['hint'] and '더블탭' in t0['hint'], ('S1: 더블탭 힌트 유지', t0['hint']))
    # 아이디어 보내기 full-width 정렬
    assert_true('m34-pill-wide' in t0['ideaCls'], ('S1: 아이디어 보내기 full-width 클래스', t0['ideaCls']))
    assert_true(abs(t0['idea']['w'] - t0['sub']['w']) <= 2, ('S1: 아이디어 보내기 폭 = 2열 전체', t0['idea'], t0['sub']))
    assert_true(abs(t0['idea']['x'] - t0['gift']['x']) <= 1 and t0['idea']['y'] > t0['gift']['bottom'], ('S1: 아이디어 보내기 2행 전체 정렬', t0['idea'], t0['gift']))
    assert_true(abs(t0['gift']['w'] - t0['branch']['w']) <= 2, ('S1: 1행 2열 균등', t0['gift'], t0['branch']))
    # 2줄 깨짐 없음: 슬롯행 자식 전부 한 줄
    assert_true(row0['h'] <= 48, ('S1: 슬롯 행 높이(한 줄)', row0['h']))
    for k in row0['kids']:
        assert_true(k['sh'] <= k['ch'] + 1 and k['sw'] <= k['cw'] + 1, ('S1: 슬롯 자식 잘림 0', k))
    report['S1'] = {'copy': t0['copy'], 'start': t0['start'], 'row': row0, 'idea': t0['idea'], 'gift': t0['gift'], 'branch': t0['branch'], 'sub': t0['sub'], 'hint': t0['hint']}

    # ---- S1b: 초기 슬롯 우측 '시작하기' 실탭 → 진입
    pg.locator('.m34-slot-go').first.click()
    pg.wait_for_timeout(350)
    a1 = pg.evaluate("() => ({ intro: __HA_M34__.isIntroOpen(), active: __HA_M34__.activeSlot().name, day: __HA.G.day, cash: Math.round(__HA.G.cash), zones: __HA.G.zones.length, inst: __HA.G.instances.length, modal: document.getElementById('modalBg').classList.contains('show'), title: (document.getElementById('modalTitle')||{}).textContent })")
    print('[S1b tap 시작하기]', json.dumps(a1, ensure_ascii=False)[:400])
    assert_true(a1['intro'] is False and a1['day'] == 1 and a1['cash'] == 3000, ('S1b: 시작하기 실탭 진입', a1))
    suppress_after_enter(pg)
    # 저장 후 summary.played=false 확인
    saved_fresh = pg.evaluate("() => { try { __HA.saveState(true); } catch(e){} const s = __HA_M34__.activeSlot(); return { buf: s.buf, summary: s.summary }; }")
    assert_true(saved_fresh['buf'] and saved_fresh['summary'] and saved_fresh['summary']['played'] is False, ('S1b: 초기 저장 played=false', saved_fresh))

    # ---- S2: 진행된 슬롯 구성
    st = pg.evaluate(SETUP_PROGRESS_JS)
    print('[S2 setup]', json.dumps(st, ensure_ascii=False)[:400])
    assert_true(st['rooms'] == ['valid'] * 4 and st['r5'] == 'valid', ('S2: 진행 슬롯 준비', st))
    pg.wait_for_timeout(200)
    settle_quests(pg)
    ren = pg.evaluate("() => { const ok = __HA_M34__.renameSlot('전주 호텔'); return { ok: ok, name: __HA_M34__.activeSlot().name }; }")
    assert_true(ren['ok'] and ren['name'] == '전주 호텔', ('S2: 진행 슬롯 이름', ren))
    prog_id = st['slotId']
    prog_cash = st['cash']
    pg.evaluate("() => { try { __HA.saveState(true); } catch(e){} }")
    show_intro(pg)

    # 하단 '+ 새 호텔 시작하기' 실탭 (이름 입력 = '새 호텔 테스트')
    pg.fill('#m34HotelName', '새 호텔 테스트')
    pg.wait_for_timeout(80)
    pg.locator('#m34StartBtn').click()
    pg.wait_for_timeout(350)
    new1 = pg.evaluate("() => ({ intro: __HA_M34__.isIntroOpen(), active: __HA_M34__.activeSlot().name, day: __HA.G.day, cash: Math.round(__HA.G.cash), zones: __HA.G.zones.length, inst: __HA.G.instances.length, slots: __HA_M34__.slots().map(s => ({name:s.name, fresh:s.fresh, active:s.active, played: s.summary && s.summary.played, buf:s.buf})) })")
    print('[S2 startNew typed]', json.dumps(new1, ensure_ascii=False)[:500])
    assert_true(new1['intro'] is False and new1['active'] == '새 호텔 테스트' and len(new1['slots']) == 2, ('S2: 하단 버튼 실탭 새 호텔 생성/진입', new1))
    assert_true(new1['day'] == 1 and new1['cash'] == 3000 and new1['zones'] == 1 and new1['inst'] == 1, ('S2: 새 호텔 초기 상태', new1))
    fresh_id = [s for s in pg.evaluate("() => __HA_M34__.slots()") if s['name'] == '새 호텔 테스트'][0]['id']
    suppress_after_enter(pg)

    show_intro(pg)
    t1 = pg.evaluate(READ_TITLE_JS)
    assert_true(t1['introOpen'] is True and len(t1['rows']) == 2, ('S2: 두 슬롯 타이틀', t1))
    by_id = {r['slot']: r for r in t1['rows']}
    rp, rf = by_id.get(prog_id), by_id.get(fresh_id)
    assert_true(rp and rf, ('S2: 두 슬롯 행 존재', list(by_id.keys())))
    gp = [k for k in rp['kids'] if 'm34-slot-go' in k['cls']][0]
    gf = [k for k in rf['kids'] if 'm34-slot-go' in k['cls']][0]
    assert_true(gp['text'] == '이어하기' and 'fresh' not in gp['cls'], ('S2: 진행된 슬롯 = 이어하기', gp))
    assert_true(gf['text'] == '시작하기' and 'fresh' in gf['cls'], ('S2: 새 호텔 슬롯 = 시작하기', gf))
    assert_true(rf['active'] and any('m34-slot-now' in k['cls'] for k in rf['kids']), ('S2: 사용 중 배지 = 새 호텔 슬롯', rf))
    assert_true(not rp['active'] and not any('m34-slot-now' in k['cls'] for k in rp['kids']), ('S2: 비활성 슬롯 배지 없음', rp))
    # 레이아웃: 두 행 모두 한 줄, 잘림 0, 버튼/휴지통 간격 확보
    for r in t1['rows']:
        assert_true(r['h'] <= 48, ('S2: 슬롯 행 2줄 깨짐 0', r))
        for k in r['kids']:
            assert_true(k['sh'] <= k['ch'] + 1 and k['sw'] <= k['cw'] + 1, ('S2: 슬롯 자식 잘림 0', r['slot'], k))
        g = [k for k in r['kids'] if 'm34-slot-go' in k['cls']][0]
        dl = [k for k in r['kids'] if 'm34-slot-del' in k['cls']][0]
        assert_true(g['w'] >= 54 and g['h'] >= 32, ('S2: 우측 버튼 터치 크기', g))
        assert_true(dl['x'] - g['right'] >= 6, ('S2: 휴지통 오탭 방지 간격', dl['x'] - g['right']))
        assert_true(g['right'] <= r['x'] + r['w'] and dl['right'] <= r['x'] + r['w'] + 1, ('S2: 행 범위 내 정렬', r, g, dl))
    assert_true(t1['card']['sw'] <= t1['card']['cw'] + 1 and t1['docSW'] <= t1['docCW'] + 1, ('S2: 가로 넘침 0', t1['card'], t1['docSW'], t1['docCW']))
    report['S2_layout'] = {'rows': t1['rows'], 'card': t1['card'], 'start': t1['start']}
    # 스크린샷(384×824)
    SHOTS.mkdir(exist_ok=True)
    raw = SHOTS / '_m656_title_raw.png'
    final = SHOTS / 'm656_title_screen.png'
    pg.screenshot(path=str(raw))
    from PIL import Image
    im = Image.open(raw).convert('RGB')
    im.save(final)
    report['screenshot'] = str(final)

    # ---- S2b: 진행된 슬롯 '이어하기' 실탭 → 전환+진입
    pg.locator('.m34-slot-go:not(.fresh)').first.click()
    pg.wait_for_timeout(400)
    c1 = pg.evaluate("() => ({ intro: __HA_M34__.isIntroOpen(), active: __HA_M34__.activeSlot().name, cash: Math.round(__HA.G.cash), counts: __HA_M61__.integrity().counts })")
    print('[S2b tap 이어하기]', json.dumps(c1, ensure_ascii=False)[:300])
    assert_true(c1['intro'] is False and c1['active'] == '전주 호텔', ('S2b: 이어하기 실탭 슬롯 전환/진입', c1))
    assert_true(abs(c1['cash'] - prog_cash) <= 2000 and c1['counts'] == st['counts'], ('S2b: 진행 슬롯 상태 로드', c1, prog_cash, st['counts']))
    suppress_after_enter(pg)

    # ---- S2c: 새 호텔 슬롯 '시작하기' 실탭 → 진입
    show_intro(pg)
    pg.locator('.m34-slot-go.fresh').first.click()
    pg.wait_for_timeout(400)
    c2 = pg.evaluate("() => ({ intro: __HA_M34__.isIntroOpen(), active: __HA_M34__.activeSlot().name, day: __HA.G.day, cash: Math.round(__HA.G.cash), zones: __HA.G.zones.length, inst: __HA.G.instances.length })")
    print('[S2c tap 시작하기]', json.dumps(c2, ensure_ascii=False)[:300])
    assert_true(c2['intro'] is False and c2['active'] == '새 호텔 테스트' and c2['day'] == 1 and c2['cash'] == 3000 and c2['zones'] == 1, ('S2c: 시작하기 실탭 초기 슬롯 진입', c2))
    suppress_after_enter(pg)

    # ---- S3: 하단 버튼 기본 이름(이름칸이 지금 호텔 이름 그대로) → 중복 거절 없이 생성
    show_intro(pg)
    t2 = pg.evaluate("() => ({ inp: document.getElementById('m34HotelName').value, active: __HA_M34__.activeSlot().name })")
    assert_true(t2['inp'] == t2['active'] == '새 호텔 테스트', ('S3: 이름칸 = 현재 호텔명', t2))
    pg.locator('#m34StartBtn').click()
    pg.wait_for_timeout(350)
    s3 = pg.evaluate("() => ({ intro: __HA_M34__.isIntroOpen(), active: __HA_M34__.activeSlot().name, slots: __HA_M34__.slots().map(s => ({id:s.id, name:s.name, fresh:s.fresh, active:s.active})) })")
    print('[S3 default-name startNew]', json.dumps(s3, ensure_ascii=False)[:400])
    assert_true(s3['intro'] is False and len(s3['slots']) == 3 and s3['active'] != '새 호텔 테스트' and s3['active'].startswith('새 호텔 '), ('S3: 기본 이름 새 호텔 생성(중복 거절 0)', s3))
    suppress_after_enter(pg)

    # 이름 저장 보존
    show_intro(pg)
    pg.fill('#m34HotelName', '이름 저장 호텔')
    pg.locator('#m34SaveName').click()
    pg.wait_for_timeout(250)
    rn = pg.evaluate("() => ({ active: __HA_M34__.activeSlot().name, slots: __HA_M34__.slots().map(s => s.name) })")
    assert_true(rn['active'] == '이름 저장 호텔' and '이름 저장 호텔' in rn['slots'], ('S3: 이름 저장 보존', rn))
    # 삭제된 호텔 버튼(빈 휴지통: 비활성 유지 — 기존 동작 보존)
    tr0 = pg.evaluate("() => ({ disabled: document.getElementById('m35TrashToggle').disabled, hidden: document.getElementById('m35TrashList').hidden, count: document.getElementById('m35TrashCount').textContent })")
    assert_true(tr0['disabled'] is True and tr0['count'] == '' and tr0['hidden'] is True, ('S3: 빈 휴지통 상태 보존', tr0))
    # 슬롯 삭제(2탭 확인) → 휴지통 (1)
    non_active_del = pg.locator('.m34-slot:not(.active) .m34-slot-del').first
    non_active_del.click()
    pg.wait_for_timeout(150)
    conf = pg.evaluate("() => { const b = document.querySelector('.m34-slot-del[data-confirm=\"1\"]'); return b ? b.textContent : null; }")
    assert_true(conf == '정말 삭제?', ('S3: 삭제 1탭 확인 문구', conf))
    pg.locator('.m34-slot-del[data-confirm="1"]').click()
    pg.wait_for_timeout(250)
    tr1 = pg.evaluate("() => ({ n: __HA_M34__.slots().length, count: document.getElementById('m35TrashCount').textContent, names: __HA_M34__.slots().map(s => s.name) })")
    print('[S3 delete]', json.dumps(tr1, ensure_ascii=False)[:300])
    assert_true(tr1['n'] == 2 and tr1['count'] == '(1)', ('S3: 삭제 후 휴지통 (1)', tr1))
    # 삭제된 호텔 (1) 토글 열기 → 복구 버튼 확인
    pg.locator('#m35TrashToggle').click()
    pg.wait_for_timeout(150)
    tr2 = pg.evaluate("() => ({ hidden: document.getElementById('m35TrashList').hidden, rows: document.querySelectorAll('.m35-trash-row').length, restore: document.querySelectorAll('.m35-trash-restore').length, open: document.getElementById('m35TrashToggle').dataset.open })")
    assert_true(tr2['hidden'] is False and tr2['rows'] == 1 and tr2['restore'] == 1, ('S3: 삭제된 호텔 목록/복구 버튼 보존', tr2))
    pg.locator('#m35TrashToggle').click()
    pg.wait_for_timeout(100)
    report['S3'] = {'default_name': s3['active'], 'rename': rn, 'trash_after_delete': tr1}
    report['S2_taps'] = {'start_new': new1, 'continue_slot': c1, 'fresh_slot': c2}
    report['errors_tail'] = errs[:5]
    assert_true(len(errs) == 0, ('S1~S3: 콘솔 오류 0', errs[:6]))
    ctx.close()
    return {'prog_id': prog_id, 'fresh_id': fresh_id}


def run_s4_s5(b, URL, ids, report):
    """S4 구 세이브 호환 · S5 오프라인/퀘스트 팝업 겹침"""
    ctx, pg, errs = new_page(b, 384, 824)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(900)
    # 새로 시작한 컨텍스트(빈 저장)라 초기 슬롯 1개 → 진행본 구성
    enter_game_api(pg)
    st = pg.evaluate(SETUP_PROGRESS_JS)
    pg.wait_for_timeout(200)
    settle_quests(pg)
    pg.evaluate("() => { __HA_M34__.renameSlot('진행 호텔'); try { __HA.saveState(true); } catch(e){} }")
    prog_id = st['slotId']
    # 구 세이브 시나리오: day=1·cash=3000 으로 맞추고 저장 → played 플래그 제거
    pg.evaluate("() => { __HA.G.cash = 3000; __HA.G.day = 1; try { __HA.saveState(true); } catch(e){} }")
    show_intro(pg)
    # 새 호텔(초기) 추가
    pg.evaluate("() => { const inp=document.getElementById('m34HotelName'); inp.value='새 슬롯'; }")
    pg.wait_for_timeout(60)
    pg.locator('#m34StartBtn').click()
    pg.wait_for_timeout(300)
    suppress_after_enter(pg)
    show_intro(pg)
    idx_before = pg.evaluate("() => JSON.parse(localStorage.getItem('ha_v4_index')).slots.map(s => ({id:s.id, name:s.name, summary:s.summary, deletedAt:s.deletedAt}))")
    print('[S4 slots before strip]', json.dumps(idx_before, ensure_ascii=False)[:600])
    # played 플래그 제거 (구 세이브와 동일 형태)
    pg.evaluate("() => { const idx = JSON.parse(localStorage.getItem('ha_v4_index')); for (const s of idx.slots) if (s.summary) delete s.summary.played; localStorage.setItem('ha_v4_index', JSON.stringify(idx)); return idx.slots.map(s => s.summary); }")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1300)
    t = pg.evaluate(READ_TITLE_JS)
    assert_true(t['introOpen'] is True and len(t['rows']) == 2, ('S4: reload 후 인트로 2슬롯', t))
    by_id = {r['slot']: r for r in t['rows']}
    gp = [k for k in by_id[prog_id]['kids'] if 'm34-slot-go' in k['cls']][0]
    fresh_id = [r['slot'] for r in t['rows'] if r['slot'] != prog_id][0]
    gf = [k for k in by_id[fresh_id]['kids'] if 'm34-slot-go' in k['cls']][0]
    print('[S4 legacy]', gp['text'], gf['text'], [s['summary'] for s in t['slots']])
    assert_true(gp['text'] == '이어하기', ('S4: 구 세이브(day1·3,000원·실제 진행본) = 이어하기(스냅샷 검사)', gp, t['slots']))
    assert_true(gf['text'] == '시작하기', ('S4: 구 세이브(day1·3,000원·초기본) = 시작하기', gf, t['slots']))
    report['S4'] = {'legacy_prog': gp['text'], 'legacy_fresh': gf['text'], 'slots': [{'name': s['name'], 'fresh': s['fresh'], 'summary': s['summary']} for s in t['slots']]}

    # ---- S5: 오프라인 팝업 ↔ 시설 퀘스트 팝업 겹침
    # 진입: active 슬롯을 결정한 뒤 인트로에서 진행 호텔의 '이어하기' 실탭
    pg.locator('.m34-slot-go:not(.fresh)').first.click()
    pg.wait_for_timeout(350)
    settle_quests(pg)
    cur = pg.evaluate("() => ({ active: __HA_M34__.activeSlot().name, intro: __HA_M34__.isIntroOpen() })")
    assert_true(cur['intro'] is False and cur['active'] == '진행 호텔', ('S5: 진행 호텔 진입', cur))
    # 오프라인 대기 + 시설 퀘스트 대기 + 인트로 열기(한 번에)
    s5a = pg.evaluate("""() => {
      try { document.getElementById('modalClose').click(); } catch(e){}
      const g = __HA.G;
      if (!g.m64) g.m64 = { v: 1, quests: {}, ledger: {}, pendingPopup: null };
      g.m64.quests.q_restaurant = { state: 'open', openedAt: Date.now(), prompted: false, used0: null };
      g.m64.pendingPopup = 'q_restaurant';
      const rec = __HA_M40__.prepareOffline(7200);
      __HA_M34__.showIntro();
      return { rec: rec, intro: __HA_M34__.isIntroOpen(), pending: g.m64.pendingPopup, calc: __HA_M40__.offlineCalc(7200*1000) };
    }""")
    print('[S5a]', json.dumps(s5a, ensure_ascii=False)[:300])
    assert_true(s5a['rec'] and s5a['rec'].get('pending', 0) > 0 and s5a['intro'] is True, ('S5: 오프라인 대기 + 인트로', s5a))
    pg.wait_for_timeout(900)
    s5b = pg.evaluate("() => ({ intro: __HA_M34__.isIntroOpen(), show: document.getElementById('modalBg').classList.contains('show'), title: (document.getElementById('modalTitle')||{}).textContent || '' })")
    assert_true(s5b['intro'] is True and s5b['show'] is False, ('S5: 타이틀 위로 퀘스트 팝업 겹침 0', s5b))
    # 진행 호텔의 '이어하기' 실탭 → 오프라인 팝업이 먼저
    pg.locator('.m34-slot-go:not(.fresh)').first.click()
    pg.wait_for_timeout(400)
    s5c = pg.evaluate("() => ({ intro: __HA_M34__.isIntroOpen(), show: document.getElementById('modalBg').classList.contains('show'), title: (document.getElementById('modalTitle')||{}).textContent || '', hasClaim: !!document.getElementById('m40OffClaim'), hasLater: !!document.getElementById('m40OffLater') })")
    print('[S5c after tap]', json.dumps(s5c, ensure_ascii=False)[:300])
    assert_true(s5c['intro'] is False and s5c['show'] and s5c['title'] == '🌙 오프라인 방치 수익' and s5c['hasClaim'] and s5c['hasLater'], ('S5: 오프라인 모달 우선 표시', s5c))
    pg.locator('#m40OffLater').click()
    pg.wait_for_timeout(200)
    # 퀘스트 팝업은 오프라인 모달이 닫힌 뒤 표시
    got_quest = False
    waited = 0
    for _ in range(16):
        pg.wait_for_timeout(250); waited += 250
        q = pg.evaluate("() => ({ show: document.getElementById('modalBg').classList.contains('show'), title: (document.getElementById('modalTitle')||{}).textContent || '' })")
        if q['show'] and q['title'].startswith('🎯 시설 퀘스트'):
            got_quest = True; break
    print('[S5d quest after offline]', got_quest, waited, json.dumps(q, ensure_ascii=False)[:200])
    assert_true(got_quest, ('S5: 오프라인 모달 닫은 뒤 퀘스트 팝업 표시', q))
    report['S5'] = {'intro_no_popup': s5b, 'offline_first': s5c, 'quest_after': {'got': got_quest, 'waitedMs': waited, 'title': q['title']}}
    pg.evaluate("() => { try { const c=document.getElementById('modalClose'); if (c) c.click(); } catch(e){} }")
    report['errors_s45'] = errs[:5]
    assert_true(len(errs) == 0, ('S4~S5: 콘솔 오류 0', errs[:5]))
    ctx.close()


STAFF_MODAL_CHECK_JS = r"""
() => {
  const modal = document.getElementById('modalBody');
  if (!modal) return { err: 'no modal' };
  const out = [];
  for (const el of modal.querySelectorAll('.m40-sq-main b, .m40-sq-main small, .m40-sq-hire, .m40-sq-lead, .m40-sq-note')) {
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    const lines = Math.round(r.height / (parseFloat(cs.lineHeight) || (parseFloat(cs.fontSize) * 1.25)));
    out.push({ tag: el.tagName, cls: el.className, txt: (el.textContent || '').trim().slice(0, 44), w: Math.round(r.width), h: Math.round(r.height),
      sw: el.scrollWidth, cw: el.clientWidth, sh: el.scrollHeight, ch: el.clientHeight, wb: cs.wordBreak, ws: cs.whiteSpace, lines });
  }
  // 한글 단어 중간 줄바꿈(예: '전/담') 검출 — Range 로 줄별 rect 를 만들어 줄 텍스트를 확인
  const mid = [];
  for (const el of modal.querySelectorAll('.m40-sq-main small')) {
    const t = el.firstChild; if (!t || t.nodeType !== 3) continue;
    const s = t.textContent || '';
    const range = document.createRange();
    let prevTop = null, lineStart = 0;
    for (let i = 0; i < s.length; i++) {
      range.setStart(t, i); range.setEnd(t, i + 1);
      const rects = range.getClientRects(); if (!rects.length) continue;
      const top = Math.round(rects[0].top);
      if (prevTop !== null && top !== prevTop) {
        const before = s[lineStart]; const cur = s[i];
        // 단어 중간(앞 글자·뒤 글자가 모두 한글/영문이고 사이에 공백/기호 없음)인지
        if (before && cur && /[가-힣A-Za-z]/.test(before) && /[가-힣A-Za-z]/.test(cur)) mid.push({ txt: s.slice(0, 40), before, cur, lineStart: s.slice(lineStart, i) });
        lineStart = i;
      }
      prevTop = top;
    }
  }
  const body = modal; const card = document.querySelector('.modal-card') || document.querySelector('.modal');
  return { items: out, midWordSplits: mid, bodyScroll: { sh: body.scrollHeight, ch: body.clientHeight, sw: body.scrollWidth, cw: body.clientWidth },
           viewport: [innerWidth, innerHeight], title: (document.getElementById('modalTitle') || {}).textContent };
}
"""


def run_s6(b, URL, report):
    # (a) 384×369: 타이틀 레이아웃/터치 + 직원 모달
    ctx, pg, errs = new_page(b, 384, 369)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1000)
    t = pg.evaluate(READ_TITLE_JS)
    assert_true(t['introOpen'] is True and len(t['rows']) == 1, ('S6: 384×369 인트로', t))
    row = t['rows'][0]
    assert_true(t['card']['w'] <= 384 and t['introSW'] <= t['introCW'] + 1 and t['docSW'] <= t['docCW'] + 1, ('S6: 384×369 가로 넘침 0', t['card'], t['introSW'], t['introCW'], t['docSW'], t['docCW']))
    assert_true(row['h'] <= 40, ('S6: 384×369 슬롯 행 한 줄', row['h']))
    for k in row['kids']:
        assert_true(k['sh'] <= k['ch'] + 2 and k['sw'] <= k['cw'] + 2, ('S6: 384×369 잘림 0', k))
    # 터치 지점(elementFromPoint) 이 우측 버튼
    hit = pg.evaluate("""() => { const g = document.querySelector('.m34-slot-go'); const b = g.getBoundingClientRect(); const x = b.left + b.width / 2, y = b.top + b.height / 2; const el = document.elementFromPoint(x, y); return { hit: !!(el && (el === g || g.contains(el))), x: Math.round(x), y: Math.round(y), tag: el ? el.tagName + '.' + el.className : null }; }""")
    assert_true(hit['hit'], ('S6: 384×369 우측 버튼 터치 가능', hit))
    shot369 = SHOTS / '_m656_title_369_raw.png'
    pg.screenshot(path=str(shot369))
    # 진입 후 직원 모달 (384×369)
    pg.locator('.m34-slot-go').first.click()
    pg.wait_for_timeout(320)
    suppress_after_enter(pg)
    pg.evaluate("() => { try { __HA.G.cash = 100000; } catch(e){} try { __HA_M40__.openStaff(); } catch(e){} }")
    pg.wait_for_timeout(400)
    sm369 = pg.evaluate(STAFF_MODAL_CHECK_JS)
    print('[S6 staff modal 369]', json.dumps({'title': sm369.get('title'), 'mid': sm369.get('midWordSplits'), 'scroll': sm369.get('bodyScroll'), 'items': [{k: i[k] for k in ('tag','cls','txt','w','h','sw','cw','sh','ch','wb','lines')} for i in sm369.get('items', [])][:12]}, ensure_ascii=False)[:1500])
    assert_true(sm369 and sm369.get('title') == '👷 직원 빠른 고용', ('S6: 직원 모달 열림(369)', sm369.get('title') if sm369 else None))
    for it in sm369['items']:
        assert_true(it['sw'] <= it['cw'] + 1 and it['sh'] <= it['ch'] + 2, ('S6: 직원 모달 문구 잘림 0(369)', it))
    assert_true(len(sm369['midWordSplits']) == 0, ('S6: 직원 모달 한글 단어 중간 줄바꿈 0(369)', sm369['midWordSplits']))
    assert_true(sm369['bodyScroll']['sw'] <= sm369['bodyScroll']['cw'] + 1, ('S6: 직원 모달 가로 넘침 0(369)', sm369['bodyScroll']))
    # keep-all 적용 확인 (b/small)
    wb_items = [i for i in sm369['items'] if i.get('tag') in ('B', 'SMALL')]
    assert_true(len(wb_items) == 12 and all(i['wb'] == 'keep-all' for i in wb_items), ('S6: keep-all(369)', [(i.get('tag'), i['wb']) for i in wb_items][:12]))
    pg.screenshot(path=str(SHOTS / '_m656_staff_369_raw.png'))
    report['S6_369'] = {'row': row, 'hit': hit, 'staffMidSplits': sm369['midWordSplits'], 'staffScroll': sm369['bodyScroll'], 'staffItems': [{k: i[k] for k in ('tag','cls','txt','w','h','sw','cw','sh','ch','wb','lines')} for i in sm369['items']]}
    assert_true(len(errs) == 0, ('S6 369: 콘솔 오류 0', errs[:5]))
    ctx.close()

    # (b) 384×824: 직원 모달 문구 줄바꿈/잘림
    ctx, pg, errs = new_page(b, 384, 824)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1000)
    enter_game_api(pg)
    pg.evaluate("() => { try { __HA.G.cash = 100000; } catch(e){} try { __HA_M40__.openStaff(); } catch(e){} }")
    pg.wait_for_timeout(400)
    sm824 = pg.evaluate(STAFF_MODAL_CHECK_JS)
    print('[S6 staff modal 824]', json.dumps({'title': sm824.get('title'), 'mid': sm824.get('midWordSplits'), 'scroll': sm824.get('bodyScroll')}, ensure_ascii=False)[:500])
    assert_true(sm824['title'] == '👷 직원 빠른 고용', ('S6: 직원 모달 열림(824)', sm824['title']))
    for it in sm824['items']:
        assert_true(it['sw'] <= it['cw'] + 1 and it['sh'] <= it['ch'] + 2, ('S6: 직원 모달 문구 잘림 0(824)', it))
    assert_true(len(sm824['midWordSplits']) == 0, ('S6: 직원 모달 한글 단어 중간 줄바꿈 0(824)', sm824['midWordSplits']))
    assert_true(sm824['bodyScroll']['sh'] <= sm824['bodyScroll']['ch'] + 1, ('S6: 824 직원 모달 스크롤 없이 전체 표시', sm824['bodyScroll']))
    pg.screenshot(path=str(SHOTS / '_m656_staff_824_raw.png'))
    report['S6_824'] = {'staffMidSplits': sm824['midWordSplits'], 'staffScroll': sm824['bodyScroll'], 'staffItems': [{k: i[k] for k in ('tag','cls','txt','w','h','sw','cw','sh','ch','wb','lines')} for i in sm824['items']]}
    assert_true(len(errs) == 0, ('S6 824: 콘솔 오류 0', errs[:5]))
    ctx.close()


def main():
    want = [a.upper() for a in sys.argv[1:] if a.strip()]
    if not want:
        want = ['S0', 'S1', 'S2', 'S3', 'S4', 'S5', 'S6']
    report = {}
    rep_path = DATA / 'm656_report.json'
    if rep_path.exists():
        try:
            report = json.loads(rep_path.read_text(encoding='utf-8'))
        except Exception:
            report = {}
    report['build'] = BUILD

    def on(keys):
        return any(k in want for k in keys)

    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    try:
        if on(['S0']):
            run_s0(report)
        with sync_playwright() as p:
            b = p.chromium.launch(args=WEBGL_OFF)
            if on(['S1', 'S2', 'S3']):
                ids = run_s1_s2_s3(b, URL, report)
                rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
            if on(['S4', 'S5']):
                run_s4_s5(b, URL, report.get('ids') or {}, report)
                rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
            if on(['S6']):
                run_s6(b, URL, report)
                rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
            b.close()
    finally:
        srv.shutdown()
    report['ok'] = True
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('[M6.5.6 QA] ALL PASS —', rep_path)


if __name__ == '__main__':
    main()
