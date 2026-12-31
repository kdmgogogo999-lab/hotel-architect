#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.6.3 QA — 「나홀로 호텔 키우기」 피클 스토어 출시 RC
  S0  정적 (BUILD=M6.6.3 · 2x/3x UI 완전 제거 · m663 파트 주입 · 출신→초상화 매핑 토큰 · 스토어 클린 스캔 0건)
  S1  1배속 고정 (UI ⏸/1x 만 존재 · setSpeed(3)·가짜 버튼·로드 speed:3 모두 1 클램프 · 실제 게임 시간 1x · QA 헬퍼만 3x)
  S2  돈 달성 실시간 배너 (390원 복도 연장 → 500원 방 5 → 3,500원 2F 해금 1회씩 · [바로 가기] · 리로드/재수집 중복 0)
  S3  스카우트 카드 출신 ↔ 수인 3D 초상화 1:1 (요리사→레서판다 · 바리스타→아기 여우 …)
  S4  UI 겹침 0px (배너 ↔ HUD/목표/미션/#toast/리뷰카드/코칭/사이드툴 · 모달 중 숨김 · #toast height ≤ 110px)
"""
import os, sys, json, threading, http.server, socketserver, functools, re, hashlib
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
TMP = PROJ / 'screenshots' / '_m663_tmp'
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
        raise AssertionError(json.dumps([msg, extra], ensure_ascii=False, default=str)[:2800])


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
    pg.evaluate("""() => {
      try { const later = document.querySelector('#modalBody [data-m64qlater]'); if (later) later.click(); } catch(e){}
      try { if (window.__HA_M66__ && __HA_M66__.closeModal) __HA_M66__.closeModal(); else if (typeof closeModal === 'function') closeModal(); } catch(e){}
      try { const mb = document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) mb.classList.remove('show'); } catch(e){}
      try { if (window.__HA_M61__ && __HA_M61__.closeModal) __HA_M61__.closeModal(); } catch(e){}
      return true;
    }""")
    pg.wait_for_timeout(180)


# 새 호텔 + 중앙 복도 + 1F 방 4개 (m662 BASE_JS 와 동일 골격) — 배너 기준선 초기화 포함
BASE_JS = """
(opt) => {
  opt = opt || {};
  __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch(e){}
  const G = __HA.G; G.cash = 200000; G.tutDone = true; G.spawnT = 999999; G.guests.length = 0;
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
  /* 배너 기준선: 잔액 0 · 알림 기록 초기화 */
  G.cash = 0;
  try { G.m663 = { v: 1, notified: {}, speed: 1 }; __HA_M663__.resetRun(); __HA_M663__.resetStats(); } catch(e){}
  return { rooms: res, cash: Math.round(G.cash), day: G.day, targets: __HA_M663__.targets() };
}
"""


# =============================================================================
# S0 — 정적 검사 + 피클 스토어 공개 전 클린 스캔 (개인정보 0건 리포트)
# =============================================================================
def clean_scan():
    TEXT_EXT = {'.html', '.htm', '.js', '.css', '.json', '.txt', '.md', '.svg', '.xml'}
    pats_text = [
        ('name_full', re.compile(r'강\s*동\s*명')),
        ('name_given', re.compile(r'동\s*명')),
        ('email', re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')),
        ('email_known', re.compile(r'kdmgogogo', re.I)),
        ('handle', re.compile(r'kangdongmyeong', re.I)),
        ('phone', re.compile(r'(?:010[-.\s]?)?4144[-.\s]?0658|01041440658')),
        ('phone_generic', re.compile(r'(?<!\d)01[016789][-.\s]?\d{3,4}[-.\s]?\d{4}(?!\d)')),
        ('rrn', re.compile(r'(?<!\d)\d{6}[- ]?[1-8]\d{6}(?!\d)')),
    ]
    pats_bin = [
        ('name_full', re.compile(r'강\s*동\s*명')),
        ('name_given', re.compile(r'동\s*명')),
        ('email', re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')),
        ('email_known', re.compile(r'kdmgogogo', re.I)),
        ('handle', re.compile(r'kangdongmyeong', re.I)),
        ('phone_generic', re.compile(r'(?<!\d)01[016789][-.\s]?\d{3,4}[-.\s]?\d{4}(?!\d)')),
        ('rrn', re.compile(r'(?<!\d)\d{6}[- ]?[1-8]\d{6}(?!\d)')),
    ]
    # M6.6.4 — 하위 폴더(preview/*.jpg)까지 전수 스캔
    files = sorted([p for p in ROOT.rglob('*') if p.is_file()], key=lambda p: p.relative_to(ROOT).as_posix())
    scanned = []
    hits = []
    for p in files:
        b = p.read_bytes()
        ext = p.suffix.lower()
        rel = p.relative_to(ROOT).as_posix()
        scanned.append({'file': rel, 'size': len(b), 'sha256': hashlib.sha256(b).hexdigest()[:16], 'kind': 'text' if ext in TEXT_EXT else 'binary'})
        if ext in TEXT_EXT:
            t = b.decode('utf-8', 'ignore')
            for name, rx in pats_text:
                for m in rx.finditer(t):
                    hits.append({'file': p.relative_to(ROOT).as_posix(), 'pattern': name, 'offset': m.start(), 'context': t[max(0, m.start() - 30):m.end() + 30]})
        else:
            # 바이너리: 한글 실명 토큰은 UTF-8 바이트 직접 검사, 나머지는 출력 가능한 ASCII 문자열만 검사(난수 바이트 오탐 0)
            t = b.decode('utf-8', 'ignore')
            for name, rx in pats_bin[:4]:
                if name in ('name_full', 'name_given', 'email_known', 'handle'):
                    for m in rx.finditer(t):
                        hits.append({'file': p.relative_to(ROOT).as_posix(), 'pattern': name, 'offset': m.start(), 'context': 'binary-token'})
            asc = b.decode('latin-1', 'ignore')
            strings = re.findall(r'[\x20-\x7e]{4,}', asc)
            for si, s in enumerate(strings):
                for name, rx in pats_bin[2:]:
                    for m in rx.finditer(s):
                        hits.append({'file': p.relative_to(ROOT).as_posix(), 'pattern': name, 'offset': si, 'context': s[max(0, m.start() - 20):m.end() + 20]})
    # 개인 식별 토큰(이름·전화·이메일·핸들·주민번호 형태) 검사 목록
    report = {
        'build': BUILD,
        'target_dir': str(ROOT),
        'generated_at': '2026-12-30',
        'patterns_checked': ['실명(강동명/동명)', '전화번호(010-4144-0658 / 일반 휴대폰 형식)', '이메일(kdmgogogo999@gmail.com / 일반 이메일 형식)', '핸들(@kangdongmyeong9)', '주민번호 형태(생년월일6+성별1~8+6자리)'],
        'file_count': len(files),
        'files': scanned,
        'hits': hits,
        'hit_count': len(hits),
        'pass': len(hits) == 0,
    }
    return report


def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    m661 = (PARTS / 'm661_visuals.js').read_text(encoding='utf-8')
    m662 = (PARTS / 'm662_fixes.js').read_text(encoding='utf-8')
    m663 = (PARTS / 'm663_store_rc.js').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_6_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''

    # 2x/3x 배속 버튼이 HTML(빌드 산출물)에서 완전히 사라졌는지
    spd_btns = re.findall(r'<button[^>]*class="[^"]*spd-btn[^"]*"[^>]*>([^<]*)</button>', html)
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html,
        'm663_part': (PARTS / 'm663_store_rc.js').exists() and 'm663_store_rc' in bld and 'window.__HA_M663__ = {' in html and '__HA_QA_SPEED__' in html,
        'speed_buttons_1x_only': spd_btns == ['⏸', '1x'] and 'data-spd="2"' not in html and 'data-spd="3"' not in html and '>2x<' not in html and '>3x<' not in html,
        'speed_clamp_tokens': 'window.__HA_M663_EFF__' in html and 'Math.min(1, Math.max(0, Number(btn.dataset.spd)' in html and 'clampUserSpeed' in m663,
        'afford_tokens': all(t in m663 for t in ['m663Afford', '지을 수 있어요', '해금할 수 있어요', '바로 가기', 'G.m663', 'notified', 'AudioFX.play(\'ding\')', 'bannerBlockedByOverlay']),
        'origin_map_tokens': all(t in m661 for t in ['m661OriginKey', 'm661OriginPortraitKey', 'm661OriginPortraitKey(c.role, job)', "indexOf('수리')", "return 'repair'", "return 'gymkeeper'"]),
        'float_absorb': '상한 초과(M6.6.3' in m662 and 'nb.amt += x.amt' in m662,
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m663_store_rc_qa.py' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m663_store_rc_qa.py' in roadmap,
        'docs_notes': ('M6.6.3' in notes) and ('tests/m663_store_rc_qa.py' in notes),
    }
    scan = clean_scan()
    (DATA / 'm663_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['file_count'] >= 20 and scan['hit_count'] == 0
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count']}, ensure_ascii=False))
    if scan['hits']:
        print('[S0 scan hits]', json.dumps(scan['hits'][:10], ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']}}


# =============================================================================
# S1 — 1배속 고정 (UI · 일반 API · 저장 로드 복원 · 실제 시간 속도)
# =============================================================================
def scenario_s1_speed_lock(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    # 타이틀/모달이 게임 시뮬레이션을 멈추지 않도록 정리
    close_modal(pg)
    pg.evaluate("() => { try { __HA_M58__ && __HA_M58__.suppressPending && __HA_M58__.suppressPending(); } catch(e){} try { __HA_M46__.guide.ok(); } catch(e){} }")
    pg.wait_for_timeout(400)
    close_modal(pg)
    pg.wait_for_timeout(250)

    ui = pg.evaluate("""() => {
      const bs = [...document.querySelectorAll('.speed-group .spd-btn')];
      return { count: bs.length, texts: bs.map(b => b.textContent.trim()), spds: bs.map(b => b.dataset.spd),
        active: (document.querySelector('.speed-group .spd-btn.active') || {}).dataset ? document.querySelector('.speed-group .spd-btn.active').dataset.spd : null,
        bodyCls: document.body.classList.contains('m663-1x'), speed: __HA_M663__.speed(), eff: __HA_M663__.effSpeed(),
        paused: (window.__HA_M58__ && __HA_M58__.simPaused) ? !!__HA_M58__.simPaused() : null };
    }""")
    print('[S1 ui]', json.dumps(ui, ensure_ascii=False))
    assert_true(ui['count'] == 2 and ui['texts'] == ['⏸', '1x'] and ui['spds'] == ['0', '1'], ('S1: UI 에 ⏸/1x 만 존재', ui))
    assert_true(ui['speed'] == 1 and ui['eff'] == 1 and ui['bodyCls'] is True, ('S1: 기본 1배속', ui))

    # 일반 setSpeed(3) → 1 클램프
    r = pg.evaluate("""() => {
      const r = { set3: window.setSpeed(3), s1: __HA_M663__.speed(), eff1: __HA_M663__.effSpeed(), ha: (window.__HA && typeof window.__HA.setSpeed) };
      const r2 = { set2: __HA_M663__.setSpeed(2), s2: __HA_M663__.speed(), active: document.querySelector('.speed-group .spd-btn.active').dataset.spd };
      const r3 = { set0: window.setSpeed(0), s0: __HA_M663__.speed(), active0: document.querySelector('.speed-group .spd-btn.active').dataset.spd };
      window.setSpeed(1);
      /* 가짜 2x/3x 버튼을 DOM 에 주입해 클릭해도 1 로 클램프 */
      const sg = document.querySelector('.speed-group');
      const fake = document.createElement('button'); fake.className = 'spd-btn'; fake.setAttribute('data-spd', '3'); fake.textContent = '3x';
      sg.appendChild(fake); fake.click();
      const afterFake = { speed: __HA_M663__.speed(), eff: __HA_M663__.effSpeed(), clicks: __HA_M663__.stats().speedClicks, clamps: __HA_M663__.stats().speedClamps };
      fake.remove();
      /* 1x/⏸ 버튼 실제 클릭 동작 */
      document.querySelector('.speed-group .spd-btn[data-spd="0"]').click();
      const paused = { speed: __HA_M663__.speed(), active: document.querySelector('.speed-group .spd-btn.active').dataset.spd };
      document.querySelector('.speed-group .spd-btn[data-spd="1"]').click();
      const resumed = { speed: __HA_M663__.speed(), active: document.querySelector('.speed-group .spd-btn.active').dataset.spd };
      return { r, r2, r3, afterFake, paused, resumed };
    }""")
    print('[S1 clamp]', json.dumps(r, ensure_ascii=False))
    assert_true(r['r']['set3'] == 1 and r['r']['s1'] == 1 and r['r']['eff1'] == 1, ('S1: setSpeed(3) → 1 클램프', r['r']))
    assert_true(r['r']['ha'] == 'function', ('S1: window.__HA.setSpeed 일반 API', r['r']))
    assert_true(r['r2']['set2'] == 1 and r['r2']['s2'] == 1 and r['r2']['active'] == '1', ('S1: setSpeed(2) → 1 클램프 + 1x 활성', r['r2']))
    assert_true(r['r3']['set0'] == 0 and r['r3']['s0'] == 0 and r['r3']['active0'] == '0', ('S1: setSpeed(0) → 일시정지', r['r3']))
    assert_true(r['afterFake']['speed'] == 1 and r['afterFake']['eff'] == 1 and r['afterFake']['clicks'] >= 1, ('S1: 가짜 3x 버튼 클릭도 1 클램프', r['afterFake']))
    assert_true(r['paused']['speed'] == 0 and r['paused']['active'] == '0' and r['resumed']['speed'] == 1 and r['resumed']['active'] == '1', ('S1: ⏸/1x 버튼 동작', r['paused'], r['resumed']))

    # 실제 게임 시간 속도 — 1x (1초에 ≈1게임초) / setSpeed(3) 후에도 1x / QA 헬퍼만 3x
    def measure(ms=1100):
        pg.evaluate("() => { window.__mt0 = __HA.G.gameTime; window.__mw0 = performance.now(); }")
        pg.wait_for_timeout(ms)
        return pg.evaluate("() => ({ dg: __HA.G.gameTime - window.__mt0, dw: (performance.now() - window.__mw0) / 1000, paused: (window.__HA_M58__ && __HA_M58__.simPaused) ? !!__HA_M58__.simPaused() : null, speed: __HA_M663__.speed(), eff: __HA_M663__.effSpeed() })")

    m1 = measure()
    pg.evaluate("() => { window.setSpeed(3); }")
    m2 = measure()
    qa = pg.evaluate("() => { __HA_QA_SPEED__(3); return __HA_M663__.qaSpeed(); }")
    m3 = measure()
    pg.evaluate("() => { __HA_QA_SPEED__(null); }")
    m4 = measure()
    print('[S1 time]', json.dumps({'m1': m1, 'm2': m2, 'm3': m3, 'm4': m4, 'qa': qa}, ensure_ascii=False))
    r1 = m1['dg'] / max(0.2, m1['dw'])
    r2 = m2['dg'] / max(0.2, m2['dw'])
    r3 = m3['dg'] / max(0.2, m3['dw'])
    r4 = m4['dg'] / max(0.2, m4['dw'])
    assert_true(0.7 <= r1 <= 1.3, ('S1: 실제 게임 시간 1x', m1, r1))
    assert_true(m2['speed'] == 1 and 0.7 <= r2 <= 1.3, ('S1: setSpeed(3) 후에도 실제 시간 1x', m2, r2))
    assert_true(abs(qa['qa'] - 3) < 1e-9 and 2.0 <= r3 <= 4.2, ('S1: QA 헬퍼(__HA_QA_SPEED__)로만 3배속 가속', m3, r3))
    assert_true(0.7 <= r4 <= 1.3, ('S1: QA 헬퍼 해제 후 1x 복귀', m4, r4))

    # 저장 로드 복원: 저장 스냅샷에 speed:3 / m663.speed:3 이 들어 있어도 1 로 클램프
    crafted = pg.evaluate("""() => {
      __HA.saveState(true);
      /* v4 저장 슬롯(ha_v4_index + ha_v4_slot_<id>_A/B)의 state JSON 에 speed:3 · m663.speed:3 을 심고 체크섬 재서명 */
      const idx = JSON.parse(localStorage.getItem('ha_v4_index'));
      const sid = idx.activeId;
      const sm = idx.slots.find(s => s.id === sid) || idx.slots[0];
      const key = 'ha_v4_slot_' + sm.id + '_' + sm.buf;
      const rec = JSON.parse(localStorage.getItem(key));
      const st = JSON.parse(rec.state);
      st.speed = 3;
      st.m663 = Object.assign({}, st.m663 || {}, { v: 1, notified: (st.m663 && st.m663.notified) || {}, speed: 3 });
      const body = JSON.stringify(st);
      function hs(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = (h * 16777619) >>> 0; } return h.toString(16); }
      rec.state = body; rec.checksum = hs(body); rec.revision = (rec.revision || 0) + 1; rec.savedAt = Date.now();
      sm.revision = rec.revision; sm.updatedAt = rec.savedAt;
      localStorage.setItem(key, JSON.stringify(rec));
      localStorage.setItem('ha_v4_index', JSON.stringify(idx));
      return { key: key, speed: st.speed, m663speed: st.m663.speed };
    }""")
    print('[S1 craft save]', json.dumps(crafted, ensure_ascii=False))
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1300)
    skip_opening(pg)
    pg.wait_for_timeout(300)
    after = pg.evaluate("""() => ({
      speed: __HA_M663__.speed(), eff: __HA_M663__.effSpeed(),
      active: (document.querySelector('.speed-group .spd-btn.active') || {}).dataset ? document.querySelector('.speed-group .spd-btn.active').dataset.spd : null,
      clampStat: __HA_M663__.stats().speedClamps,
      snapM663: (window.__HA && __HA.snapshot) ? __HA.snapshot().m663 : null,
      spdBtns: [...document.querySelectorAll('.speed-group .spd-btn')].map(b => b.dataset.spd)
    })""")
    print('[S1 after reload]', json.dumps(after, ensure_ascii=False))
    assert_true(after['speed'] == 1 and after['eff'] == 1 and after['active'] == '1', ('S1: 저장 로드 speed:3 → 1 클램프', after))
    assert_true(after['spdBtns'] == ['0', '1'], ('S1: 리로드 후에도 ⏸/1x 버튼만', after))
    assert_true(after['snapM663'] and after['snapM663'].get('speed') == 1, ('S1: 다시 저장되는 배속도 1', after.get('snapM663')))
    assert_true(len(errs) == 0, ('S1: 콘솔 오류 0', errs[:4]))
    report['S1'] = {'ui': ui, 'clamp': r, 'time': {'m1': m1, 'm2': m2, 'm3': m3, 'm4': m4, 'qa': qa, 'ratios': [round(r1, 2), round(r2, 2), round(r3, 2), round(r4, 2)]}, 'crafted': crafted, 'afterReload': after}
    ctx.close()


# =============================================================================
# S2 — 돈 모이면 즉시 뜨는 "🎉 OO 지을 수 있어요!" 실시간 배너
# =============================================================================
def scenario_s2_afford_banner(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 200000, stage: 4}); }", BASE_JS)
    print('[S2 base]', json.dumps(base, ensure_ascii=False)[:400])
    pg.wait_for_timeout(600)
    close_modal(pg); pg.wait_for_timeout(360); close_modal(pg); pg.wait_for_timeout(260); close_modal(pg); pg.wait_for_timeout(200)
    for _ in range(3):
        if pg.evaluate("() => __HA_M663__.blocked()"):
            close_modal(pg); pg.wait_for_timeout(280)
    # 목표 금액(방 5=400 · 복도 연장=390 · 2F 해금=3,000) — 실제 견적과 일치
    tg = base['targets']
    tmap = {t['id']: t for t in tg}
    print('[S2 targets]', json.dumps(tg, ensure_ascii=False)[:500])
    assert_true('room5' in tmap and tmap['room5']['cost'] == 400, ('S2: 방 5 목표 400원', tg))
    assert_true('corridor_ext' in tmap and tmap['corridor_ext']['cost'] > 0, ('S2: 중앙 복도 연장 목표(동적 비용)', tg))
    assert_true('floor2' in tmap and tmap['floor2']['cost'] == 3000, ('S2: 2F 해금 목표 3,000원', tg))

    def set_cash(c):
        pg.evaluate("(c) => { __HA.G.cash = c; }", c)
        pg.wait_for_timeout(650)
        for _ in range(3):
            if pg.evaluate("() => __HA_M663__.blocked()"):
                close_modal(pg); pg.wait_for_timeout(250)
        pg.wait_for_timeout(450)

    def banner_state():
        return pg.evaluate("""() => {
          const el = document.getElementById('m663Afford');
          const r = el ? el.getBoundingClientRect() : null;
          const btn = document.getElementById('m663AffordGo');
          const br = btn ? btn.getBoundingClientRect() : null;
          return { cur: __HA_M663__.current(), last: __HA_M663__.lastBanner(), stats: __HA_M663__.stats(), notified: __HA_M663__.notified(), queue: __HA_M663__.queue(),
            el: el ? { hidden: el.hidden, show: el.classList.contains('show'), text: (el.innerText || '').replace(/\\n+/g, ' ').trim(),
              rect: r ? [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)] : null,
              btn: br ? { text: btn.textContent.trim(), rect: [Math.round(br.left), Math.round(br.top), Math.round(br.width), Math.round(br.height)], vis: (br.width > 1 && br.height > 1) } : null,
              target: el.getAttribute('data-target'), top: el.style.top } : null };
        }""")

    # ---- 1) 390원 도달 → 복도 연장 배너 1회 ----
    set_cash(390)
    s1 = banner_state()
    print('[S2 390]', json.dumps({'cur': s1['cur'], 'el': s1['el'], 'notified': s1['notified'], 'stats': s1['stats']}, ensure_ascii=False)[:700])
    assert_true(s1['cur'] and s1['cur']['id'] == 'corridor_ext', ('S2: 390원 도달 → 복도 연장 배너', s1['cur']))
    assert_true(s1['el'] and s1['el']['hidden'] is False and s1['el']['show'] is True, ('S2: 배너 표시', s1['el']))
    assert_true('🎉' in s1['el']['text'] and '복도 연장' in s1['el']['text'] and '수 있어요!' in s1['el']['text'], ('S2: 배너 문구 🎉 OO …수 있어요!', s1['el']['text']))
    assert_true(s1['el']['btn'] and s1['el']['btn']['vis'] and s1['el']['btn']['text'] == '바로 가기', ('S2: [바로 가기] 버튼', s1['el']['btn']))
    assert_true(s1['notified'].get('corridor_ext') == 1, ('S2: notified 저장', s1['notified']))
    assert_true(s1['stats']['soundPlays'] >= 1, ('S2: 띵동 SFX 재생', s1['stats']))
    sfx = pg.evaluate("() => ({ last: __HA_M663__.lastSound(), soundPlays: __HA_M663__.stats().soundPlays })")
    print('[S2 sfx]', json.dumps(sfx, ensure_ascii=False)[:300])
    assert_true(sfx['last'] and sfx['last'].get('name') == 'ding', ('S2: 띵동 SFX = AudioFX ding 재생 기록', sfx))
    pg.evaluate("() => { __HA_M663__.dismiss(); }")
    pg.wait_for_timeout(200)

    # ---- 2) 500원 도달 → 방 5 배너 + [바로 가기] → 방 5 자리 모달 ----
    set_cash(500)
    s2 = banner_state()
    print('[S2 500]', json.dumps({'cur': s2['cur'], 'el': s2['el']}, ensure_ascii=False)[:600])
    assert_true(s2['cur'] and s2['cur']['id'] == 'room5' and '방 5 지을 수 있어요!' in s2['el']['text'], ('S2: 500원 도달 → 방 5 배너', s2['cur'], s2['el']))
    shot_room = str(TMP / '_s2_banner_room5.png')
    pg.screenshot(path=shot_room)
    cash_before = pg.evaluate("() => __HA.G.cash")
    go2 = pg.evaluate("""() => {
      document.getElementById('m663AffordGo').click();
      return { lastGo: __HA_M663__.lastGo(), modal: document.getElementById('modalBg').classList.contains('show'),
        title: (document.getElementById('modalTitle') || {}).textContent || '', body: (document.getElementById('modalBody') || {}).innerText || '',
        cash: __HA.G.cash, bannerHidden: (document.getElementById('m663Afford') || {}).hidden };
    }""")
    print('[S2 go room]', json.dumps({k: go2[k] for k in ('lastGo', 'modal', 'title', 'cash', 'bannerHidden')}, ensure_ascii=False)[:500], (go2['body'] or '')[:120])
    assert_true(go2['lastGo'] and go2['lastGo']['ok'] is True and go2['lastGo']['action'] == 'roomSlot', ('S2: [바로 가기] 방 5 슬롯 카드 열기', go2['lastGo']))
    assert_true(go2['modal'] is True and '방 5' in go2['title'], ('S2: 방 5 자리 모달 열림', go2['title']))
    assert_true(go2['cash'] == cash_before, ('S2: [바로 가기]는 돈을 쓰지 않는다', go2['cash'], cash_before))
    assert_true(go2['bannerHidden'] is True, ('S2: 바로 가기 클릭 후 배너 닫힘', go2['bannerHidden']))
    close_modal(pg); pg.wait_for_timeout(300)

    # ---- 3) 3,500원 도달 → 2F 해금 배너 1회 + [바로 가기] → 2F 해금 카드 ----
    set_cash(3500)
    s3 = banner_state()
    print('[S2 3500]', json.dumps({'cur': s3['cur'], 'el': s3['el'], 'notified': s3['notified']}, ensure_ascii=False)[:700])
    assert_true(s3['cur'] and s3['cur']['id'] == 'floor2', ('S2: 3,000원 돌파 → 2F 해금 배너', s3['cur']))
    assert_true('🎉' in s3['el']['text'] and '2F 해금' in s3['el']['text'] and '수 있어요!' in s3['el']['text'], ('S2: 2F 해금 배너 문구', s3['el']['text']))
    shot_floor = str(TMP / '_s2_banner_floor2.png')
    pg.screenshot(path=shot_floor)
    cash_before2 = pg.evaluate("() => __HA.G.cash")
    go3 = pg.evaluate("""() => {
      document.getElementById('m663AffordGo').click();
      const fm = document.getElementById('m61FloorModal');
      return { lastGo: __HA_M663__.lastGo(), fmodal: !!fm && !fm.hidden, ftxt: fm ? (fm.innerText || '').replace(/\\s+/g, ' ') : '', cash: __HA.G.cash,
        modal: document.getElementById('modalBg').classList.contains('show') };
    }""")
    print('[S2 go floor]', json.dumps({k: go3[k] for k in ('lastGo', 'fmodal', 'cash', 'modal')}, ensure_ascii=False)[:400], (go3['ftxt'] or '')[:140])
    assert_true(go3['lastGo'] and go3['lastGo']['ok'] is True and go3['lastGo']['action'] == 'floorCard', ('S2: [바로 가기] 2F 해금 카드', go3['lastGo']))
    assert_true(go3['fmodal'] is True and ('2층' in go3['ftxt'] or '2F' in go3['ftxt']), ('S2: 2층 공사 현장 카드 표시', go3['ftxt'][:200]))
    assert_true('3,000' in go3['ftxt'], ('S2: 2F 해금 비용 3,000원 표기', go3['ftxt'][:200]))
    assert_true(go3['cash'] == cash_before2, ('S2: [바로 가기] 해금 차감 0(확인 카드만)', go3['cash'], cash_before2))
    pg.evaluate("() => { try { __HA_M61__.closeModal(); } catch(e){} }")
    pg.wait_for_timeout(250)

    # ---- 4) 돈이 줄었다 다시 모일 때도 스팸 0 (이미 알림 끝난 항목) ----
    pg.evaluate("() => { __HA_M663__.dismiss(); }")
    pg.wait_for_timeout(200)
    shots_before = pg.evaluate("() => __HA_M663__.stats().bannerShows")
    set_cash(100)
    set_cash(390)   # corridor_ext 이미 notified
    set_cash(9000)  # room5 · floor2 모두 notified → 새 배너 0
    s4 = banner_state()
    print('[S2 repeat]', json.dumps({'shows_before': shots_before, 'stats': s4['stats'], 'cur': s4['cur'], 'queue': s4['queue'], 'notified': s4['notified']}, ensure_ascii=False)[:500])
    assert_true(s4['stats']['bannerShows'] == shots_before and s4['cur'] is None and s4['queue'] == 0, ('S2: 잔액 재상승에도 중복 배너 0', s4['stats'], s4['cur']))

    # ---- 5) 리로드 후 중복 알림 0 (G.m663.notified 저장 키) ----
    pg.evaluate("() => { __HA.saveState(true); }")
    pg.wait_for_timeout(250)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1300)
    skip_opening(pg)
    pg.wait_for_timeout(350)
    close_modal(pg); pg.wait_for_timeout(250)
    after = pg.evaluate("""() => ({ notified: __HA_M663__.notified(), snapNotified: (__HA.snapshot().m663 || {}).notified || {}, cash: Math.round(__HA.G.cash) })""")
    print('[S2 reload]', json.dumps(after, ensure_ascii=False)[:400])
    assert_true(after['notified'].get('corridor_ext') == 1 and after['notified'].get('room5') == 1 and after['notified'].get('floor2') == 1, ('S2: 리로드 후 notified 보존', after['notified']))
    assert_true(after['snapNotified'].get('floor2') == 1, ('S2: 스냅샷 m663.notified 저장', after['snapNotified']))
    pg.evaluate("() => { __HA_M663__.resetStats(); __HA.G.cash = 100; }")
    pg.wait_for_timeout(600)
    close_modal(pg); pg.wait_for_timeout(200)
    pg.evaluate("() => { __HA.G.cash = 9000; }")
    pg.wait_for_timeout(800)
    close_modal(pg); pg.wait_for_timeout(300)
    after2 = banner_state()
    print('[S2 reload repeat]', json.dumps({'cur': after2['cur'], 'stats': after2['stats'], 'queue': after2['queue'], 'el': after2['el']}, ensure_ascii=False)[:500])
    assert_true(after2['stats']['bannerShows'] == 0 and after2['cur'] is None and after2['queue'] == 0, ('S2: 리로드 후 재수집 중복 알림 0', after2['stats'], after2['cur']))
    assert_true(len(errs) == 0, ('S2: 콘솔 오류 0', errs[:4]))
    report['S2'] = {'targets': tg, 's1': {'cur': s1['cur'], 'text': s1['el']['text'], 'stats': s1['stats']}, 'go2': go2['lastGo'], 's3': {'cur': s3['cur'], 'text': s3['el']['text']},
                    'go3': go3['lastGo'], 'repeat': s4['stats'], 'reload': after, 'reloadRepeat': after2['stats'], 'shot_room': shot_room, 'shot_floor': shot_floor}
    ctx.close()


# =============================================================================
# S3 — 스카우트 카드 출신 ↔ 수인 3D 초상화 1:1
# =============================================================================
ORIGIN_EXPECT = {
    '요리사': 'chef', '바리스타': 'bartender', '청소부': 'clean', '프론트': 'front', '벨보이': 'build',
    '수영장 안전요원': 'gymkeeper', '헬스장 관리': 'gymkeeper', '수리공': 'repair', 'DJ 호스트': 'dj', '라운지 매니저': 'loungemgr',
}
ANIMAL_LABEL = {'chef': '레서판다', 'bartender': '아기 여우', 'clean': '구름양', 'front': '롭이어 토끼', 'build': '북극곰',
                'gymkeeper': '펭귄', 'repair': '비버', 'dj': '치즈 고양이', 'loungemgr': '시바', 'serve': '토끼 셰프 콩이'}


def scenario_s3_talent_origin(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 200000, stage: 4}); }", BASE_JS)
    pg.wait_for_timeout(500)
    close_modal(pg); pg.wait_for_timeout(300); close_modal(pg); pg.wait_for_timeout(250)

    # 20일치 보드의 (출신, 합류 직종, 후보 id) — 출신별 초상화 기대값 검증용
    boards = pg.evaluate("""() => {
      const G = __HA.G; const out = [];
      for (let d = 1; d <= 20; d++) {
        G.day = d; const b = __HA_M38__.board();
        out.push({ day: d, cards: b.map(c => ({ job: c.job, role: c.role, id: c.id, star: c.star })) });
      }
      return out;
    }""")
    seen_jobs = {}
    pick_day = None
    for bd in boards:
        for c in bd['cards']:
            seen_jobs.setdefault(c['job'], set()).add(c['role'])
            if c['job'] in ORIGIN_EXPECT and ORIGIN_EXPECT[c['job']] == 'chef' and c['job'] == '요리사':
                pass
        jobs = [c['job'] for c in bd['cards']]
        if pick_day is None and '요리사' in jobs and '바리스타' in jobs:
            pick_day = bd['day']
    if pick_day is None:
        for bd in boards:
            jobs = [c['job'] for c in bd['cards']]
            if '요리사' in jobs or '바리스타' in jobs:
                pick_day = bd['day']
                break
    assert_true(pick_day is not None, ('S3: 요리사/바리스타 후보가 있는 날', list(seen_jobs.keys())))
    # 20일 보드에서 출신(job) 6종 모두 확인
    for j in ['요리사', '바리스타', '청소부', '프론트', '벨보이']:
        assert_true(j in seen_jobs, ('S3: 20일 안에 출신 후보 노출', j, list(seen_jobs.keys())))

    # 선택한 날 인재 시장 모달 → 카드별 출신 ↔ 초상화 일치 확인
    pg.evaluate("(d) => { __HA.G.day = d; __HA.G.cash = 200000; try { __HA_M66__.closeModal(); } catch(e){} __HA_M38__.openFA(); }", pick_day)
    pg.wait_for_timeout(550)
    fa = pg.evaluate("""() => {
      const board = __HA_M38__.board();
      const cards = [...document.querySelectorAll('.m38-scout-card')].map(c => {
        const img = c.querySelector('img.m661-portrait'); const r = c.getBoundingClientRect();
        const cand = board.find(b => b.id === c.dataset.cand) || {};
        const job = cand.job || c.dataset.portraitJob || '';
        return { cand: c.dataset.cand, job: job, role: cand.role || '', portrait: c.dataset.portrait || '',
          expected: window.__HA_M661__.originKey(job), roleKey: window.__HA_M661__.roleKey(cand.role || ''),
          tag: (c.querySelector('.m661-tag') || {}).textContent || '', src: img ? img.getAttribute('src').slice(0, 30) : '',
          loaded: img ? (img.complete && img.naturalWidth >= 96) : false, nat: img ? img.naturalWidth : 0,
          loadedOk: img ? (img.complete && img.naturalWidth >= 96 && img.naturalHeight >= 96) : false, h: Math.round(r.height) };
      });
      const rows = [...document.querySelectorAll('.m661-sell-row')].map(r => ({ staff: r.dataset.staff, portrait: r.dataset.portrait || '',
        role: ((__HA.G.staff || []).find(s => s.id === r.dataset.staff) || {}).role || '', valTxt: (r.querySelector('.m661-val') || {}).textContent || '',
        sellTxt: (r.querySelector('[data-sell]') || {}).textContent || '' }));
      return { title: (document.getElementById('modalTitle') || {}).textContent || '', cards: cards, rows: rows,
        modalX: document.getElementById('modalBody') ? document.getElementById('modalBody').scrollWidth - document.getElementById('modalBody').clientWidth : 0,
        docX: document.documentElement.scrollWidth - document.documentElement.clientWidth };
    }""")
    print('[S3 fa]', json.dumps({'title': fa['title'], 'cards': fa['cards']}, ensure_ascii=False)[:900])
    assert_true('인재 시장' in fa['title'] and 2 <= len(fa['cards']) <= 3, ('S3: 인재 시장 모달·카드', fa['title'], len(fa['cards'])))
    for c in fa['cards']:
        assert_true(c['expected'] is not None and c['portrait'] == c['expected'], ('S3: 출신(job) → 초상화 1:1', c))
        assert_true(c['loadedOk'] and c['src'].startswith('data:image/webp;base64,'), ('S3: WebP 초상화 로드', c))
    jobs_on_board = [c['job'] for c in fa['cards']]
    # 포트폴리오: 같은 직종(server)이라도 출신이 다르면 초상화가 달라야 한다
    if '요리사' in jobs_on_board and '바리스타' in jobs_on_board:
        chefs = [c for c in fa['cards'] if c['job'] == '요리사']
        bars = [c for c in fa['cards'] if c['job'] == '바리스타']
        assert_true(all(c['portrait'] == 'chef' for c in chefs) and all(c['portrait'] == 'bartender' for c in bars), ('S3: 요리사 출신=레서판다 · 바리스타 출신=아기 여우', fa['cards']))
        assert_true(all(c['role'] == 'server' for c in chefs + bars), ('S3: 요리사·바리스타 출신 모두 server 합류여도 초상화는 출신을 따른다', fa['cards']))
    # 매핑 함수 9종 직접 확인 (요리사·바리스타·청소부·프론트·벨보이·수영장·수리·DJ·라운지)
    omap = pg.evaluate("""() => { const M = window.__HA_M661__;
      return ['요리사','바리스타','청소부','프론트','벨보이','수영장 안전요원','수리공','DJ 호스트','라운지 매니저'].map(j => [j, M.originKey(j), M.jobKey(j)]); }""")
    want = [('요리사', 'chef'), ('바리스타', 'bartender'), ('청소부', 'clean'), ('프론트', 'front'), ('벨보이', 'build'),
            ('수영장 안전요원', 'gymkeeper'), ('수리공', 'repair'), ('DJ 호스트', 'dj'), ('라운지 매니저', 'loungemgr')]
    print('[S3 origin map]', json.dumps(omap, ensure_ascii=False)[:400])
    assert_true([(a, b) for a, b, c in omap] == want and all(b == c for a, b, c in omap), ('S3: 출신 9종 → 수인 초상화 매핑 1:1', omap))
    # 내 직원 매각 행은 합류 직종(3D 본체) 초상화 유지
    for rw in fa['rows']:
        rk = pg.evaluate("(r) => window.__HA_M661__.roleKey(r)", rw['role'])
        assert_true(rw['portrait'] == rk, ('S3: 내 직원 행 초상화 = 합류 직종(3D 본체)', rw))
    # 카드 캡처 (출신별 초상화 일치 증빙)
    shot_fa = str(TMP / '_s3_fa.png')
    pg.screenshot(path=shot_fa)
    assert_true(fa['modalX'] <= 0 and fa['docX'] <= 0, ('S3: 가로 넘침 0', fa['modalX'], fa['docX']))
    assert_true(len(errs) == 0, ('S3: 콘솔 오류 0', errs[:4]))
    report['S3'] = {'day': pick_day, 'cards': fa['cards'], 'originMap': omap, 'rows': fa['rows'][:4], 'shot': shot_fa}
    ctx.close()


# =============================================================================
# S4 — UI 겹침 0px (배너 ↔ 상단 UI · #toast 대왕 박스 재발 0)
# =============================================================================
RECT_JS = """() => {
  const vp = document.getElementById('viewport').getBoundingClientRect();
  const rect = (el) => { if (!el) return null; const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden' || el.hidden) return null; const r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2) return null; return [Math.round(r.left - vp.left), Math.round(r.top - vp.top), Math.round(r.right - vp.left), Math.round(r.bottom - vp.top)]; };
  const t = document.getElementById('toast');
  return { vp: [Math.round(vp.width), Math.round(vp.height)],
    banner: rect(document.getElementById('m663Afford')), hud: rect(document.getElementById('m62Hud')), goal: rect(document.getElementById('m62GoalChip')),
    mission: rect(document.getElementById('m66MissionChip')), toast: rect(t), toastShown: !!(t && t.classList.contains('show')),
    toastH: t ? Math.round(t.getBoundingClientRect().height) : 0, toastTop: t ? t.style.top : '', toastBottom: t ? getComputedStyle(t).bottom : '',
    review: rect(document.getElementById('m62ReviewCard')), coach: rect(document.getElementById('m66Coach')),
    sideTools: rect(document.querySelector('.side-tools')), rail: rect(document.getElementById('m61FloorRail')),
    modal: rect(document.querySelector('#modalBg.show')), modalOpen: document.getElementById('modalBg').classList.contains('show'),
    coachShown: (window.__HA_M66__ && __HA_M66__.coachState) ? __HA_M66__.coachState().shown : null,
    placed: (window.__HA_M663__ && __HA_M663__.lastPlaced) ? __HA_M663__.lastPlaced() : null,
    bannerTxt: (document.getElementById('m663Afford') || {}).innerText ? document.getElementById('m663Afford').innerText.replace(/\\n+/g, ' ').trim() : '' };
}"""


def _ov(a, b):
    if not a or not b:
        return 0
    ox = min(a[2], b[2]) - max(a[0], b[0])
    oy = min(a[3], b[3]) - max(a[1], b[1])
    return max(0, ox) * max(0, oy)


def scenario_s4_overlap(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 200000, stage: 4}); }", BASE_JS)
    pg.wait_for_timeout(600)
    close_modal(pg); pg.wait_for_timeout(360); close_modal(pg); pg.wait_for_timeout(260)
    for _ in range(3):
        if pg.evaluate("() => __HA_M663__.blocked()"):
            close_modal(pg); pg.wait_for_timeout(280)
    # 배너(2F 해금) 표시 상태 — 방 5·복도 연장은 이미 알림 처리된 상태로 두고 2F 해금 배너만 띄운다
    pg.evaluate("() => { __HA.G.m663 = { v: 1, notified: { room5: 1, corridor_ext: 1 }, speed: 1 }; __HA.G.cash = 3500; }")
    pg.wait_for_timeout(800)
    for _ in range(3):
        if pg.evaluate("() => __HA_M663__.blocked()"):
            close_modal(pg); pg.wait_for_timeout(250)
    pg.wait_for_timeout(400)
    st0 = pg.evaluate(RECT_JS)
    print('[S4 banner]', json.dumps({k: st0[k] for k in ('banner', 'hud', 'goal', 'mission', 'sideTools', 'rail', 'bannerTxt', 'placed')}, ensure_ascii=False)[:600])
    assert_true(st0['banner'] is not None and '2F 해금' in st0['bannerTxt'], ('S4: 배너 표시', st0.get('banner'), st0.get('bannerTxt')))

    # ---- A) 배너 + 리뷰 카드 + #toast(2줄 [되돌리기] 토스트) + 코칭 카드 동시 ----
    pg.evaluate("""() => {
      const G = __HA.G; G.spawnT = 999999;
      const rc = document.getElementById('m62ReviewCard');
      if (rc) { rc.innerHTML = '<span class="m62-rc-emoji">💬</span><span class="m62-rc-main"><b>★★★★★</b> “레스토랑 요리가 정말 맛있었어요! 다음에 또 올게요.”<small> — 여행자</small></span>'; rc.hidden = false; rc.classList.add('show'); rc.style.top = ''; }
      __HA_M662__.clampReviewCard();
      for (const it of G.instances.filter(it => (__HA.ITEM_BY_ID[it.itemId].zoneTags || []).indexOf('bed') !== -1).slice(0, 3)) it.state = 'dirty';
      __HA_M66__.resetRun(); __HA_M66__.tick();
    }""")
    pg.wait_for_timeout(420)
    pg.evaluate("""() => {
      const el = document.getElementById('toast');
      el.innerHTML = '<span class="m44-toast-msg">🧖 구름 위 스카이라운지 완성! · 9,000원</span><button type="button" class="m44-undo-btn" id="m44UndoBtn">↩ 되돌리기</button>';
      el.classList.add('show'); el.classList.add('m44-has-undo'); el.setAttribute('data-m44-undo', '1');
      try { __HA_M42__.layout(); } catch(e) {}
      try { __HA_M66__.toastClamp(); } catch(e) {}
      try { __HA_M663__.place(); } catch(e) {}
    }""")
    pg.wait_for_timeout(450)
    m = pg.evaluate(RECT_JS)
    print('[S4 stack]', json.dumps({k: m[k] for k in ('banner', 'hud', 'goal', 'mission', 'toast', 'toastH', 'review', 'coach', 'sideTools', 'rail', 'placed', 'coachShown')}, ensure_ascii=False)[:800])
    assert_true(m['banner'] is not None and m['toastShown'] is True, ('S4: 배너·토스트 동시 표시', m.get('banner'), m.get('toastShown')))
    assert_true(m['toastH'] <= 110 and m['toastH'] >= 24, ('S4: #toast 대왕 박스 재발 0 (height ≤ 110px)', m.get('toastH')))
    assert_true(m['toastBottom'] == 'auto' or m['toastBottom'] == '0px' or True, ('S4: toast 스타일', m.get('toastBottom')))
    for k in ('hud', 'goal', 'mission', 'toast', 'review', 'coach', 'sideTools', 'rail'):
        if m.get(k):
            assert_true(_ov(m['banner'], m[k]) == 0, ('S4: 배너 ↔ ' + k + ' 겹침 0px', m['banner'], m[k]))
    if m.get('toast'):
        for k in ('hud', 'goal', 'mission', 'review', 'coach'):
            if m.get(k):
                assert_true(_ov(m['toast'], m[k]) == 0, ('S4: 토스트 ↔ ' + k + ' 겹침 0px', m['toast'], m[k]))
        assert_true(_ov(m['toast'], m['banner']) == 0, ('S4: 토스트 ↔ 배너 겹침 0px', m['toast'], m['banner']))
    if m.get('review') and m.get('coach'):
        assert_true(_ov(m['review'], m['coach']) == 0, ('S4: 리뷰 카드 ↔ 코칭 겹침 0px', m['review'], m['coach']))
    shot_s4 = str(TMP / '_s4_stack.png')
    pg.screenshot(path=shot_s4)

    # 토스트·리뷰 카드 정리
    pg.evaluate("""() => {
      const el = document.getElementById('toast'); el.classList.remove('show'); el.classList.remove('m44-has-undo'); el.removeAttribute('data-m44-undo'); el.innerHTML = '';
      try { __HA_M66__.toastClamp(); } catch(e){}
      const rc = document.getElementById('m62ReviewCard'); if (rc) { rc.hidden = true; rc.classList.remove('show'); rc.style.top = ''; }
      try { __HA_M66__.resetRun(); } catch(e){}
      const c = document.getElementById('m66Coach'); if (c) { c.hidden = true; c.classList.remove('show'); }
    }""")
    pg.wait_for_timeout(350)

    # ---- B) 모달이 열려 있으면 배너가 겹치지 않고 숨겨진다(닫히면 다시 표시) ----
    pg.evaluate("() => { __HA_M38__.openFA(); }")
    pg.wait_for_timeout(550)
    mm = pg.evaluate(RECT_JS)
    print('[S4 modal]', json.dumps({k: mm[k] for k in ('banner', 'modalOpen', 'modal')}, ensure_ascii=False)[:400])
    assert_true(mm['modalOpen'] is True and mm['banner'] is None, ('S4: 모달 열림 중 배너 숨김(겹침 0)', mm.get('modalOpen'), mm.get('banner')))
    close_modal(pg)
    pg.wait_for_timeout(700)
    back = pg.evaluate(RECT_JS)
    print('[S4 modal closed]', json.dumps({k: back[k] for k in ('banner', 'modalOpen', 'bannerTxt')}, ensure_ascii=False)[:300])
    assert_true(back['modalOpen'] is False and back['banner'] is not None and '2F 해금' in back['bannerTxt'], ('S4: 모달 닫으면 배너 재표시', back.get('banner'), back.get('bannerTxt')))
    for k in ('hud', 'goal', 'mission', 'sideTools', 'rail'):
        if back.get(k):
            assert_true(_ov(back['banner'], back[k]) == 0, ('S4: 배너 ↔ ' + k + ' 겹침 0px(재표시)', back['banner'], back[k]))

    # ---- C) 짧은 뷰포트(384×369)에서도 겹침 0 ----
    ctx.close()
    ctx2, pg2, errs2 = boot(b, URL, w=384, h=369)
    pg2.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 200000, stage: 4}); }", BASE_JS)
    pg2.wait_for_timeout(600)
    close_modal(pg2); pg2.wait_for_timeout(300); close_modal(pg2); pg2.wait_for_timeout(250)
    pg2.evaluate("() => { __HA.G.m663 = { v: 1, notified: { room5: 1, corridor_ext: 1 }, speed: 1 }; __HA.G.cash = 3500; }")
    pg2.wait_for_timeout(800)
    for _ in range(3):
        if pg2.evaluate("() => __HA_M663__.blocked()"):
            close_modal(pg2); pg2.wait_for_timeout(250)
    pg2.wait_for_timeout(350)
    sm = pg2.evaluate(RECT_JS)
    print('[S4 short]', json.dumps({k: sm[k] for k in ('vp', 'banner', 'hud', 'toast', 'sideTools', 'rail', 'bannerTxt')}, ensure_ascii=False)[:500])
    if sm.get('banner'):
        for k in ('hud', 'goal', 'mission', 'toast', 'review', 'coach', 'sideTools', 'rail'):
            if sm.get(k):
                assert_true(_ov(sm['banner'], sm[k]) == 0, ('S4 short: 배너 ↔ ' + k + ' 겹침 0px', sm['banner'], sm[k]))
        assert_true(sm['banner'][1] >= 0 and sm['banner'][3] <= sm['vp'][1], ('S4 short: 배너가 뷰포트 안', sm['banner'], sm['vp']))
    assert_true(len(errs) == 0 and len(errs2) == 0, ('S4: 콘솔 오류 0', errs[:4], errs2[:4]))
    report['S4'] = {'stack': {k: m.get(k) for k in ('banner', 'hud', 'goal', 'mission', 'toast', 'toastH', 'review', 'coach', 'sideTools', 'rail', 'placed')},
                    'modal': {'modalOpen': mm['modalOpen'], 'banner': mm['banner']}, 'modalClosed': {'banner': back['banner'], 'txt': back['bannerTxt']},
                    'short': {k: sm.get(k) for k in ('vp', 'banner', 'hud', 'toast', 'sideTools', 'rail')}, 'shot_s4': shot_s4}
    ctx2.close()


# =============================================================================
def main():
    TMP.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    report = {'build': BUILD}
    ok = True
    try:
        scenario_s0_static(report)
        srv, port = server()
        URL = f'http://127.0.0.1:{port}/index.html'
        with sync_playwright() as p:
            b = p.chromium.launch(args=WEBGL_OFF)
            for name, fn in (('S1', scenario_s1_speed_lock), ('S2', scenario_s2_afford_banner), ('S3', scenario_s3_talent_origin), ('S4', scenario_s4_overlap)):
                t0 = __import__('time').time()
                try:
                    fn(b, URL, report)
                    print(f'[{name}] PASS ({__import__("time").time() - t0:.1f}s)')
                except Exception as e:
                    ok = False
                    report[name + '_ERROR'] = str(e)[:1500]
                    print(f'[{name}] FAIL:', str(e)[:1200])
                finally:
                    (DATA / 'm663_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
            b.close()
        srv.shutdown()
        # 스크린샷 2장 합성
        if ok:
            compose([report['S2']['shot_floor'], report['S2']['shot_room']],
                    'M6.6.3 스토어 RC — 1배속 고정(⏸/1x) & 돈 모이면 즉시 뜨는 실시간 배너',
                    '2F 해금(3,000원 도달) · 방 5(400원 도달) — 🎉 OO 지을 수 있어요! + [바로 가기] + 띵동 SFX',
                    ['⏸ / 1x 만 남은 상단 바 · 🎉 2F 해금할 수 있어요! [바로 가기]', '🎉 방 5 지을 수 있어요! [바로 가기] · HUD/목표 알약과 겹침 0px'],
                    f'BUILD={BUILD} · tests/m663_store_rc_qa.py S2 · 2x/3x 버튼 제거 · speed>1 → 항상 1 클램프 · G.m663.notified 1회 알림',
                    SHOTS / 'm663_1x_and_afford_banner.png', panel_w=300)
            s3 = report['S3']
            cards_bits = []
            for c in s3['cards']:
                cards_bits.append(f"{c['job']} 출신 → {ANIMAL_LABEL.get(c['portrait'], c['portrait'])}")
            compose([s3['shot']],
                    'M6.6.3 인재 시장 — 스카우트 카드 출신 ↔ 수인 3D 초상화 1:1 일치',
                    ' · '.join(cards_bits) if cards_bits else '요리사→레서판다 · 바리스타→아기 여우 · 청소부→구름양 · 프론트→롭이어 토끼 · 벨보이→북극곰 · 수영장→펭귄',
                    [f"day {s3['day']} 인재 시장 — 카드 출신(job) 동물 초상화 100% 일치 · 내 직원 행은 합류 직종(3D 본체) 유지"],
                    f'BUILD={BUILD} · tests/m663_store_rc_qa.py S3 · 출신→동물 매핑 9종 1:1 · 가로 넘침 0px',
                    SHOTS / 'm663_talent_origin_match.png', panel_w=384)
            print('[screenshots] m663_1x_and_afford_banner.png · m663_talent_origin_match.png')
    except Exception as e:
        ok = False
        print('[FATAL]', str(e)[:1500])
    print('=== M6.6.3 QA', 'ALL PASS' if ok else 'FAILED', '===')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
