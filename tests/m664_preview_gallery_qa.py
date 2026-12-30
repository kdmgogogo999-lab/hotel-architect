#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.6.4 QA — 타이틀 [👀 게임 미리보기] 풀스크린 갤러리 모달 + 스토어 캡처 대응
  S0  정적 (BUILD=M6.6.4 · m664 파트 주입 · preview/p1_play.jpg·p2_sky.jpg 실물/치수/용량 · 클린 스캔 0건)
  S1  타이틀 #m664PreviewBtn (384×824): .m34-sub-actions 안 · 문구 · 겹침 0px · 첫 화면 안 · 모달은 숨김 상태
  S2  모달 열기/탭/닫기 (순수 click 즉시): 전체 화면 fixed(0,0,384,824) z 10000 · 기본 play(p1_play.jpg) ·
      #m664TabSky → p2_sky.jpg 즉시 전환 · #m664CloseBtn · 배경 클릭 · Escape · 저장값 무변화
  S3  384×369 인앱 뷰포트: 버튼/모달/탭 잘림 0 · 헤더 슬림(≤48px) · 이미지 영역 · 콘솔 오류 0
  S4  격리: 게임 진입 시 모달 display:none 영향 0 · 모달 열린 채 타이틀 닫히면 자동 닫힘 · 콘솔 오류 0
"""
import os, sys, json, threading, http.server, socketserver, functools, re, hashlib, time
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright
from PIL import Image

PROJ = Path('/workspace/hotel-architect-project')
ROOT = Path('/workspace/mini-apps/hotel-tycoon')
DATA = PROJ / 'data'
SHOTS = PROJ / 'screenshots'
PARTS = PROJ / 'm2_parts'
TMP = SHOTS / '_m664_tmp'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.6.4'

sys.path.insert(0, str(PROJ / 'tests'))
import m663_store_rc_qa as m663qa  # compose() · clean_scan() 재사용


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


def boot_title(b, URL, w=384, h=824):
    ctx, pg, errs = new_page(b, w, h)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1400)
    ok = pg.evaluate("() => !!(window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen())")
    if not ok:
        pg.evaluate("() => { try { __HA_M49__.suppressPending(); } catch(e){} try { __HA_M46__.guide.ok(); } catch(e){} try { __HA_M34__.showIntro(); } catch(e){} }")
        pg.wait_for_timeout(250)
    return ctx, pg, errs


# =============================================================================
# S0 — 정적 + 클린 스캔 + preview 이미지 실물 확인
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    part = (PARTS / 'm664_preview_gallery.js').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes = (PROJ / 'M6_6_NOTES.md').read_text(encoding='utf-8')
    p1 = ROOT / 'preview' / 'p1_play.jpg'
    p2 = ROOT / 'preview' / 'p2_sky.jpg'
    imgs = {}
    for p in (p1, p2):
        assert_true(p.exists(), ('S0: preview 이미지 존재', str(p)))
        im = Image.open(p)
        imgs[p.name] = {'format': im.format, 'w': im.width, 'h': im.height, 'bytes': p.stat().st_size,
                        'sha256': hashlib.sha256(p.read_bytes()).hexdigest()[:16]}
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html,
        'm664_part': (PARTS / 'm664_preview_gallery.js').exists() and 'm664_preview_gallery' in bld and 'window.__HA_M664__ = {' in html,
        'm664_ids': all(t in html for t in ['m664PreviewBtn', 'm664PreviewModal', 'm664PreviewImg', 'm664TabPlay', 'm664TabSky', 'm664CloseBtn']),
        'm664_srcs': "'preview/p1_play.jpg'" in part and "'preview/p2_sky.jpg'" in part,
        'm664_no_state': all(t not in part for t in ['localStorage', 'saveState', 'sessionStorage', 'newGame', 'restoreSnap', 'snapshot']),
        'm664_no_transition': ('transition' not in part.split('st.textContent')[1].split('(document.head')[0]),
        'preview_copy_build': "preview_dst = M3_ATLAS_DIR / 'preview'" in bld,
        'p1_jpeg': imgs.get('p1_play.jpg', {}).get('format') == 'JPEG' and imgs['p1_play.jpg']['h'] > imgs['p1_play.jpg']['w'],
        'p2_jpeg': imgs.get('p2_sky.jpg', {}).get('format') == 'JPEG' and imgs['p2_sky.jpg']['h'] > imgs['p2_sky.jpg']['w'],
        'p1_size': 296 == imgs['p1_play.jpg']['w'] and 639 == imgs['p1_play.jpg']['h'] and 30_000 < imgs['p1_play.jpg']['bytes'] < 250_000,
        'p2_size': 326 == imgs['p2_sky.jpg']['w'] and 634 == imgs['p2_sky.jpg']['h'] and 30_000 < imgs['p2_sky.jpg']['bytes'] < 250_000,
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m664_preview_gallery_qa.py' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m664_preview_gallery_qa.py' in roadmap,
        'docs_notes': ('M6.6.4' in notes) and ('tests/m664_preview_gallery_qa.py' in notes),
        'm663_modal_guard': '#m664PreviewModal:not([hidden])' in (PARTS / 'm663_store_rc.js').read_text(encoding='utf-8'),
    }
    scan = m663qa.clean_scan()
    (DATA / 'm664_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 22
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count'], 'imgs': imgs}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad, imgs))
    report['S0'] = {'chk': chk, 'imgs': imgs, 'scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']}}


# =============================================================================
# S1 — 타이틀 버튼 (384×824)
# =============================================================================
S1_JS = """() => {
  const b = document.getElementById('m664PreviewBtn');
  const intro = document.getElementById('m34Intro');
  const card = document.querySelector('#m34Intro .m34-intro-card');
  const idea = document.getElementById('m34IdeaBtn'), gift = document.getElementById('m34GiftBtn'), branch = document.getElementById('m38IntroBranchBtn'), start = document.getElementById('m34StartBtn');
  const cr = document.querySelector('#m34Intro .m34-copyright');
  const modal = document.getElementById('m664PreviewModal');
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left*10)/10, Math.round(r.top*10)/10, Math.round(r.right*10)/10, Math.round(r.bottom*10)/10]; };
  const cs = e => e ? getComputedStyle(e) : null;
  return {
    exists: !!b, parentCls: b && b.parentElement ? b.parentElement.className : null,
    inSub: !!(b && b.closest('.m34-sub-actions')), cls: b ? b.className : '', text: b ? b.textContent.trim() : '',
    rect: R(b), idea: R(idea), gift: R(gift), branch: R(branch), start: R(start), cr: R(cr), card: R(card),
    vw: innerWidth, vh: innerHeight,
    scrollW: b ? b.scrollWidth : null, clientW: b ? b.clientWidth : null, scrollH: b ? b.scrollHeight : null, clientH: b ? b.clientHeight : null,
    fs: b ? cs(b).fontSize : null, fw: b ? cs(b).fontWeight : null, bg: b ? cs(b).backgroundImage.slice(0, 60) : null, radius: b ? cs(b).borderRadius : null,
    cardScrollH: card ? card.scrollHeight : null, cardClientH: card ? card.clientHeight : null,
    modalExists: !!modal, modalHidden: modal ? modal.hidden : null, modalDisplay: modal ? cs(modal).display : null,
    introOpen: window.__HA_M34__ ? __HA_M34__.isIntroOpen() : null,
    btnCount: document.querySelectorAll('#m664PreviewBtn').length,
    subCount: document.querySelectorAll('#m664Intro .m664-head, .m664-tab').length
  };
}"""


def scenario_s1_title(b, URL, report):
    ctx, pg, errs = boot_title(b, URL)
    pg.wait_for_timeout(200)
    info = pg.evaluate(S1_JS)
    print('[S1 title]', json.dumps(info, ensure_ascii=False))
    assert_true(info['exists'] and info['inSub'], ('S1: #m664PreviewBtn 이 .m34-sub-actions 안에', info))
    assert_true(info['btnCount'] == 1, ('S1: 버튼 1개만', info['btnCount']))
    assert_true('게임 미리보기' in info['text'] and '👀' in info['text'], ('S1: 문구 👀 게임 미리보기', info['text']))
    assert_true('m34-pill-btn' in info['cls'] and 'm34-pill-wide' in info['cls'], ('S1: 타이틀 pill 버튼과 동일 스타일 클래스', info['cls']))
    r = info['rect']
    assert_true(r is not None and r[2] - r[0] >= 300, ('S1: 하단 보조 버튼 전체 너비', r))
    assert_true(r[3] - r[1] >= 36, ('S1: 터치 높이 36px 이상', r))
    # 겹침 0 — 다른 버튼/저작권/카드 경계
    def ov(a, b_):
        w = min(a[2], b_[2]) - max(a[0], b_[0]); h = min(a[3], b_[3]) - max(a[1], b_[1])
        return round(max(0, w) * max(0, h), 1)
    for k in ('idea', 'gift', 'branch', 'start', 'cr'):
        assert_true(ov(r, info[k]) == 0, ('S1: 버튼 ↔ ' + k + ' 겹침 0px', r, info[k]))
    assert_true(r[0] >= info['card'][0] and r[2] <= info['card'][2] and r[1] >= info['card'][1] and r[3] <= info['card'][3], ('S1: 카드 안', r, info['card']))
    assert_true(r[1] >= 0 and r[3] <= info['vh'], ('S1: 첫 화면(스크롤 없이) 안', r, info['vh']))
    assert_true(info['scrollW'] <= info['clientW'] + 1, ('S1: 버튼 텍스트 잘림 0', info['scrollW'], info['clientW']))
    assert_true(info['modalExists'] and info['modalHidden'] is True and info['modalDisplay'] == 'none', ('S1: 닫힌 모달 display:none', info))
    assert_true(info['introOpen'] is True, ('S1: 타이틀 열림', info['introOpen']))
    assert_true(len(errs) == 0, ('S1: 콘솔 오류 0', errs[:4]))
    shot = str(TMP / 'm664_title_btn.png')
    pg.screenshot(path=shot)
    report['S1'] = {'info': info, 'shot': shot}
    ctx.close()


# =============================================================================
# S2 — 모달 열기 · 탭 · 닫기 (즉시 동작)
# =============================================================================
OPEN_NOW_JS = """() => {
  const m = document.getElementById('m664PreviewModal'), img = document.getElementById('m664PreviewImg');
  const cs = getComputedStyle(m); const mr = m.getBoundingClientRect(); const ir = img.getBoundingClientRect();
  return { open: __HA_M664__.isOpen(), hidden: m.hidden, display: cs.display, position: cs.position, z: cs.zIndex,
    rect: [mr.left, mr.top, mr.width, mr.height], imgRect: [ir.left, ir.top, ir.width, ir.height],
    tab: __HA_M664__.currentTab(), src: img.getAttribute('src'), alt: img.getAttribute('alt'),
    playActive: document.getElementById('m664TabPlay').classList.contains('active'), skyActive: document.getElementById('m664TabSky').classList.contains('active'),
    playSel: document.getElementById('m664TabPlay').getAttribute('aria-selected'), skySel: document.getElementById('m664TabSky').getAttribute('aria-selected'),
    objFit: getComputedStyle(img).objectFit, bgImg: document.getElementById('m664Bg').style.backgroundImage,
    stats: __HA_M664__.stats(), ls: JSON.stringify(localStorage) };
}"""


def scenario_s2_modal(b, URL, report):
    ctx, pg, errs = boot_title(b, URL)
    pg.wait_for_timeout(200)
    ls0 = pg.evaluate("() => JSON.stringify(localStorage)")
    # 1) 순수 click 즉시 열림 — click 직후 wait 0ms 로 평가
    pg.click('#m664PreviewBtn')
    st = pg.evaluate(OPEN_NOW_JS)
    print('[S2 open]', json.dumps({k: st[k] for k in ('open', 'hidden', 'display', 'position', 'z', 'rect', 'imgRect', 'tab', 'src', 'playActive', 'skyActive', 'objFit', 'stats')}, ensure_ascii=False))
    assert_true(st['open'] is True and st['hidden'] is False and st['display'] == 'flex', ('S2: 클릭 즉시 모달 열림', st))
    assert_true(st['position'] == 'fixed' and st['rect'] == [0, 0, 384, 824], ('S2: 전체 화면 fixed inset 0', st['rect']))
    assert_true(int(st['z']) >= 10000, ('S2: 최상단 z-index', st['z']))
    assert_true(st['tab'] == 'play' and st['src'] == 'preview/p1_play.jpg' and st['playActive'] and not st['skyActive'], ('S2: 기본 play 탭 → p1_play.jpg', st))
    assert_true('p1_play.jpg' in st['bgImg'], ('S2: 배경 블러 = p1', st['bgImg']))
    assert_true(st['objFit'] in ('contain', 'cover'), ('S2: object-fit', st['objFit']))
    assert_true(st['stats']['opens'] == 1 and st['stats']['clicks'] == 1, ('S2: 통계', st['stats']))
    pg.wait_for_function("() => { const i = document.getElementById('m664PreviewImg'); return i.complete && i.naturalWidth > 0; }", timeout=3000)
    im1 = pg.evaluate("() => __HA_M664__.imgState()")
    assert_true(im1['naturalW'] == 296 and im1['naturalH'] == 639, ('S2: p1 실제 로드 296×639', im1))
    shot_play = str(TMP / 'm664_modal_play_raw.png')
    pg.screenshot(path=shot_play)

    # 2) #m664TabSky 클릭 즉시 전환
    pg.click('#m664TabSky')
    st2 = pg.evaluate(OPEN_NOW_JS)
    print('[S2 sky]', json.dumps({k: st2[k] for k in ('tab', 'src', 'playActive', 'skyActive', 'playSel', 'skySel', 'stats')}, ensure_ascii=False))
    assert_true(st2['tab'] == 'sky' and st2['src'] == 'preview/p2_sky.jpg' and st2['skyActive'] and not st2['playActive'], ('S2: Sky 탭 즉시 p2_sky.jpg', st2))
    assert_true(st2['skySel'] == 'true' and st2['playSel'] == 'false', ('S2: aria-selected', st2))
    assert_true('p2_sky.jpg' in st2['bgImg'], ('S2: 배경 블러 = p2', st2['bgImg']))
    assert_true(st2['stats']['tabSwitches'] == 1, ('S2: 탭 전환 1회', st2['stats']))
    pg.wait_for_function("() => { const i = document.getElementById('m664PreviewImg'); return i.complete && i.naturalWidth === 326; }", timeout=3000)
    shot_sky = str(TMP / 'm664_modal_sky_raw.png')
    pg.screenshot(path=shot_sky)

    # 3) #m664TabPlay 복귀
    pg.click('#m664TabPlay')
    st3 = pg.evaluate("() => ({tab: __HA_M664__.currentTab(), src: __HA_M664__.imgSrc(), sw: __HA_M664__.stats().tabSwitches})")
    assert_true(st3['tab'] == 'play' and st3['src'] == 'preview/p1_play.jpg' and st3['sw'] == 2, ('S2: Play 탭 복귀', st3))

    # 4) 닫기 버튼
    pg.click('#m664CloseBtn')
    c1 = pg.evaluate("() => ({open: __HA_M664__.isOpen(), hidden: document.getElementById('m664PreviewModal').hidden, display: getComputedStyle(document.getElementById('m664PreviewModal')).display, by: __HA_M664__.lastCloseBy(), stats: __HA_M664__.stats()})")
    assert_true(c1['open'] is False and c1['hidden'] is True and c1['display'] == 'none' and c1['by'] == 'button' and c1['stats']['closes'] == 1, ('S2: 닫기 버튼', c1))

    # 5) 다시 열고 배경 클릭으로 닫기 (좌측 여백 = #m664Bg)
    pg.click('#m664PreviewBtn')
    assert_true(pg.evaluate("() => __HA_M664__.isOpen() && __HA_M664__.currentTab() === 'play'"), ('S2: 재열기 기본 play', None))
    pg.mouse.click(2, 420)
    c2 = pg.evaluate("() => ({open: __HA_M664__.isOpen(), by: __HA_M664__.lastCloseBy(), stats: __HA_M664__.stats()})")
    assert_true(c2['open'] is False and c2['by'] == 'backdrop' and c2['stats']['backdropCloses'] == 1, ('S2: 배경 클릭 닫기', c2))

    # 6) 다시 열고 Escape 로 닫기
    pg.click('#m664PreviewBtn')
    pg.keyboard.press('Escape')
    c3 = pg.evaluate("() => ({open: __HA_M664__.isOpen(), by: __HA_M664__.lastCloseBy(), stats: __HA_M664__.stats()})")
    assert_true(c3['open'] is False and c3['by'] == 'escape' and c3['stats']['escCloses'] == 1, ('S2: Escape 닫기', c3))

    # 7) 저장값 무변화 (모달은 localStorage 를 건드리지 않는다)
    pg.wait_for_timeout(400)
    ls1 = pg.evaluate("() => JSON.stringify(localStorage)")
    assert_true(ls0 == ls1, ('S2: 모달 열고 닫아도 저장값 무변화', len(ls0), len(ls1)))
    assert_true(len(errs) == 0, ('S2: 콘솔 오류 0', errs[:4]))
    report['S2'] = {'open': {k: st[k] for k in ('rect', 'imgRect', 'tab', 'src', 'z', 'objFit', 'stats')}, 'sky': {k: st2[k] for k in ('tab', 'src', 'stats')},
                    'close': c1, 'backdrop': c2, 'escape': c3, 'ls_same': ls0 == ls1,
                    'shot_play': shot_play, 'shot_sky': shot_sky}
    ctx.close()


# =============================================================================
# S3 — 384×369 인앱 뷰포트
# =============================================================================
SHORT_JS = """() => {
  const b = document.getElementById('m664PreviewBtn'), card = document.querySelector('#m34Intro .m34-intro-card');
  const R = e => { const r = e.getBoundingClientRect(); return [Math.round(r.left*10)/10, Math.round(r.top*10)/10, Math.round(r.right*10)/10, Math.round(r.bottom*10)/10]; };
  return { btn: R(b), card: R(card), cardScrollH: card.scrollHeight, cardClientH: card.clientHeight, vh: innerHeight,
    textCut: b.scrollWidth > b.clientWidth + 1, text: b.textContent.trim() };
}"""


def scenario_s3_short(b, URL, report):
    ctx, pg, errs = boot_title(b, URL, 384, 369)
    pg.wait_for_timeout(200)
    s0 = pg.evaluate(SHORT_JS)
    print('[S3 short title]', json.dumps(s0, ensure_ascii=False))
    assert_true(not s0['textCut'], ('S3: 버튼 문구 잘림 0', s0))
    # 스크롤해서 버튼을 실제 클릭
    pg.evaluate("() => document.getElementById('m664PreviewBtn').scrollIntoView({ block: 'center' })")
    pg.wait_for_timeout(80)
    rect = pg.evaluate("() => { const r = document.getElementById('m664PreviewBtn').getBoundingClientRect(); return [r.left + r.width/2, r.top + r.height/2]; }")
    pg.mouse.click(rect[0], rect[1])
    st = pg.evaluate("""() => {
      const m = document.getElementById('m664PreviewModal'); const mr = m.getBoundingClientRect();
      const head = m.querySelector('.m664-head').getBoundingClientRect();
      const stage = document.getElementById('m664Stage').getBoundingClientRect();
      const tabs = ['m664TabPlay','m664TabSky'].map(id => { const e = document.getElementById(id); return { id, sw: e.scrollWidth, cw: e.clientWidth, w: e.getBoundingClientRect().width, h: e.getBoundingClientRect().height, txt: e.textContent }; });
      const cl = document.getElementById('m664CloseBtn').getBoundingClientRect();
      return { open: __HA_M664__.isOpen(), hidden: m.hidden, rect: [mr.left, mr.top, mr.width, mr.height], headH: head.height, stageH: stage.height, tabs,
        close: [cl.width, cl.height], stageBottom: stage.bottom, vh: innerHeight };
    }""")
    print('[S3 short modal]', json.dumps(st, ensure_ascii=False))
    assert_true(st['open'] is True and st['hidden'] is False, ('S3: 짧은 화면에서도 모달 열림', st))
    assert_true(st['rect'] == [0, 0, 384, 369], ('S3: 384×369 전체 화면', st['rect']))
    assert_true(st['headH'] <= 48, ('S3: 헤더 슬림 ≤48px', st['headH']))
    assert_true(st['stageH'] >= 369 - 48 - 1, ('S3: 이미지 영역 충분', st['stageH']))
    for t in st['tabs']:
        assert_true(t['sw'] <= t['cw'] + 1, ('S3: 탭 문구 잘림 0', t))
    assert_true(st['close'][0] >= 34 and st['close'][1] >= 34, ('S3: 닫기 터치 34px 이상', st['close']))
    shot = str(TMP / 'm664_modal_short_raw.png')
    pg.screenshot(path=shot)
    pg.click('#m664TabSky')
    ok_sky = pg.evaluate("() => __HA_M664__.currentTab() === 'sky' && __HA_M664__.imgSrc() === 'preview/p2_sky.jpg'")
    assert_true(ok_sky, ('S3: 짧은 화면 탭 전환', None))
    pg.click('#m664CloseBtn')
    assert_true(pg.evaluate("() => !__HA_M664__.isOpen() && document.getElementById('m664PreviewModal').hidden"), ('S3: 짧은 화면 닫기', None))
    assert_true(len(errs) == 0, ('S3: 콘솔 오류 0', errs[:4]))
    report['S3'] = {'title': s0, 'modal': st, 'shot': shot}
    ctx.close()


# =============================================================================
# S4 — 게임 본 화면 격리 + 타이틀 닫힘 시 자동 닫힘
# =============================================================================
def scenario_s4_isolation(b, URL, report):
    ctx, pg, errs = boot_title(b, URL)
    pg.wait_for_timeout(200)
    # 1) 모달을 연 채 타이틀을 닫으면(게임 진입) 자동으로 닫힘
    pg.click('#m664PreviewBtn')
    assert_true(pg.evaluate("() => __HA_M664__.isOpen()"), ('S4: 열림', None))
    pg.evaluate("() => { try { __HA_M34__.enterGame(); } catch(e) { const el = document.getElementById('m34Intro'); el.hidden = true; } }")
    pg.wait_for_timeout(500)
    a = pg.evaluate("""() => ({ open: __HA_M664__.isOpen(), hidden: document.getElementById('m664PreviewModal').hidden,
      display: getComputedStyle(document.getElementById('m664PreviewModal')).display, introHidden: document.getElementById('m34Intro').hidden,
      by: __HA_M664__.lastCloseBy(), auto: __HA_M664__.stats().autoCloses })""")
    print('[S4 auto-close]', json.dumps(a, ensure_ascii=False))
    assert_true(a['open'] is False and a['hidden'] is True and a['display'] == 'none' and a['auto'] == 1, ('S4: 타이틀 닫힘 → 모달 자동 닫힘', a))

    # 2) 게임 본 화면: 모달/버튼이 레이아웃·터치를 가리지 않음
    g = pg.evaluate("""() => {
      const m = document.getElementById('m664PreviewModal'), b = document.getElementById('m664PreviewBtn');
      const at = document.elementFromPoint(innerWidth/2, innerHeight/2);
      return { modalDisplay: getComputedStyle(m).display, modalHidden: m.hidden,
        btnVisible: !!(b && b.offsetParent), btnRect: (() => { const r = b.getBoundingClientRect(); return [r.width, r.height]; })(),
        centerEl: at ? (at.id || at.className || at.tagName) : null,
        hud: !!document.querySelector('.topbar'), vpH: document.getElementById('viewport') ? document.getElementById('viewport').getBoundingClientRect().height : 0 };
    }""")
    print('[S4 in-game]', json.dumps(g, ensure_ascii=False))
    assert_true(g['modalDisplay'] == 'none' and g['modalHidden'] is True, ('S4: 게임 화면에서 모달 display:none', g))
    assert_true(g['btnVisible'] is False, ('S4: 타이틀 닫힌 뒤 버튼 비표시(부모 hidden)', g))
    assert_true('m664' not in str(g['centerEl']), ('S4: 화면 중앙 터치 대상이 모달 아님', g['centerEl']))
    pg.wait_for_timeout(300)
    assert_true(len(errs) == 0, ('S4: 콘솔 오류 0', errs[:4]))
    shot = str(TMP / 'm664_ingame_isolated_raw.png')
    pg.screenshot(path=shot)
    report['S4'] = {'auto': a, 'ingame': g, 'shot': shot}
    ctx.close()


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
            for name, fn in (('S1', scenario_s1_title), ('S2', scenario_s2_modal), ('S3', scenario_s3_short), ('S4', scenario_s4_isolation)):
                t0 = time.time()
                try:
                    fn(b, URL, report)
                    print(f'[{name}] PASS ({time.time() - t0:.1f}s)')
                except Exception as e:
                    ok = False
                    report[name + '_ERROR'] = str(e)[:1800]
                    print(f'[{name}] FAIL:', str(e)[:1200])
                finally:
                    (DATA / 'm664_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
            b.close()
        srv.shutdown()
        if ok:
            # 합성 스크린샷: 타이틀(버튼) · 모달 play · 모달 sky
            m663qa.compose([report['S1']['shot'], report['S2']['shot_play'], report['S2']['shot_sky']],
                           'M6.6.4 타이틀 [게임 미리보기] 갤러리 — 스토어 캡처 대응',
                           '타이틀 하단 👀 게임 미리보기 → 전체 화면 갤러리 (탭 2개 · 1x & 확장 알림 / 5F 스카이라운지 · 닫기/Escape)',
                           ['타이틀 하단 👀 게임 미리보기 버튼 (겹침 0px)', '기본 탭 — 1x & 확장 알림 · preview/p1_play.jpg', '5F 스카이라운지 탭 — 구름 위 야경 · preview/p2_sky.jpg'],
                           f'BUILD={BUILD} · tests/m664_preview_gallery_qa.py · 순수 click 즉시 열기/탭 전환 · hidden 시 display:none 격리',
                           SHOTS / 'm664_preview_gallery.png', panel_w=300)
            print('[screenshots] m664_preview_gallery.png')
    except Exception as e:
        ok = False
        print('[FATAL]', str(e)[:1500])
    print('=== M6.6.4 QA', 'ALL PASS' if ok else 'FAILED', '===')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
