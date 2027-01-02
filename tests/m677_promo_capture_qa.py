#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.7 QA — 「나홀로 호텔 키우기」 🖼️ 스토어 홍보 사진 3장 원래대로 복구 (캡처 전용 숨김 #m664PreviewBtn)

  동명님 #18399·#18411·#18474: "스토어 올리는 사진은 전으로 바꿔 놔 / 업데이트 내용으로 하지 말고 /
    사진 똑같잖아 사진 전으로 바꿔"
  원인: M6.7.4 에서 타이틀 [👀 게임 미리보기] 버튼(#m664PreviewBtn)을 없애자, 스토어 캡처가 누르던
    #m664PreviewBtn · #m664TabSky 셀렉터가 아무것도 못 찾고 스킵 → promo_screens 3장이 전부
    똑같은 타이틀 화면으로 찍힘.
  수정: #m664PreviewBtn 을 화면 0px(오프스크린 1px · opacity 0 · pointer-events none · tabindex -1 ·
    aria-hidden) '캡처 전용 숨김 버튼'으로 DOM 에 복구 → document.querySelector('#m664PreviewBtn').click()
    으로 m664 미리보기 갤러리 모달이 타이틀 위 전체 화면으로 열린다.

  S0  정적: BUILD=M6.7.7 · m664 파트 캡처 숨김 버튼 토큰 · preview/p1_play.jpg·p2_sky.jpg 실물 ·
      promo_screens JSON 3장(문구 원문 그대로 · 셀렉터) · CITY_PUBLIC_ENABLED=false · 클린 스캔 0건
  S1  타이틀 384×824 (새 복사본 · --disable-webgl): 숨김 버튼은 DOM 에 렌더되지만 화면 밖(오프스크린 1px ·
      opacity 0 · pointer-events none · tabindex -1 · aria-hidden) → 화면에 '게임 미리보기' 버튼 0개 ·
      타이틀 비주얼 유지(EVENT 배너 · 인라인 7일 출석판 `1주차`/`7일 완주` · 저장 안내 · 칩 2종 ·
      카드 스크롤 0 · 겹침 0px → 1px도 안 망가짐)
  S2  스토어 캡처 방식 그대로(새 복사본 → show.tap 셀렉터를 JS .click() → 2초 대기 → 스크린샷) 3장:
      screenshots/m677_promo_1.png (타이틀) · m677_promo_2.png (1x & 확장 알림 · preview/p1_play.jpg) ·
      m677_promo_3.png (5F 스카이라운지 · preview/p2_sky.jpg) — md5 3장 모두 다름 + 픽셀 차이 60%↑
      (서로 완전히 다른 화면) · 2·3번은 갤러리 모달이 화면 전체를 덮음
  S3  갤러리 동작·격리: .click() 즉시 모달 열림(z-index ≥ 10000 · fixed inset 0) · #m664TabSky ↔ #m664TabPlay
      전환 · #m664CloseBtn · 배경(#m664Bg) · Escape 닫힘 · 숨김 버튼 클릭으로 게임이 시작되지 않음 ·
      저장값 무변화 · 콘솔 오류 0
"""
import os, sys, json, re, threading, http.server, socketserver, functools, time, hashlib
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np

PROJ = Path('/workspace/hotel-architect-project')
ROOT = Path('/workspace/mini-apps/hotel-tycoon')
DATA = PROJ / 'data'
SHOTS = PROJ / 'screenshots'
PARTS = PROJ / 'm2_parts'
TMP = SHOTS / '_m677_tmp'
TMP.mkdir(parents=True, exist_ok=True)
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.7.15'  # M6.7.10에서 최신 빌드 태그 동기화
PROMO_FILE = DATA / 'm677_store_promo_screens.json'
NOTE_TXT = '💾 원활한 게임 저장을 위해 미니앱에 받아서 플레이하세요'
SPOILER = ('도시 키우기', '도시')
VW, VH = 384, 824

# 동명님 지시 — 홍보 화면 문구 3개는 원래 그대로 (업데이트 내용으로 바꾸지 않음)
PROMO_TEXT = [
    {'kicker': '작은 방 1개에서 시작', 'title': '빈 땅이 5층 호텔이 되는 맛!',
     'body': '프런트 하나에서 시작해 레스토랑·바·댄스홀·스카이라운지까지 내 손으로 키워요.'},
    {'kicker': '1배속 힐링 · 실시간 알림', 'title': '돈 모이면 띵동! 바로 확장',
     'body': '"지을 수 있어요!" 배너 누르면 원터치 건설! 느긋한 1배속으로 키우는 재미가 쏠쏠해요.'},
    {'kicker': '최종 목표 · 5F 루프탑', 'title': '구름 위 스카이라운지 야경!',
     'body': '노을·별밤 뷰와 통유리 테라스까지! 귀여운 동물 직원들과 5층을 완성해 보세요.'},
]

sys.path.insert(0, str(PROJ / 'tests'))
import m663_store_rc_qa as m663qa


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


def new_page(b, w=VW, h=VH):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    return ctx, pg, errs


def boot_title(b, URL, w=VW, h=VH, tag='m677'):
    """새 복사본(빈 localStorage) → 타이틀 열림까지 (~2초: 스토어 캡처와 같은 대기)."""
    ctx, pg, errs = new_page(b, w, h)
    pg.goto(URL + '?qa_' + tag + '=' + str(int(time.time() * 1000) % 100000), wait_until='load')
    pg.wait_for_timeout(2000)
    ok = pg.evaluate("() => !!(window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen())")
    if not ok:
        pg.evaluate("() => { try { __HA_M49__.suppressPending(); } catch(e){} try { __HA_M46__.guide.ok(); } catch(e){} try { __HA_M34__.showIntro(); } catch(e){} }")
        pg.wait_for_timeout(300)
    return ctx, pg, errs


def _ov(a, b):
    if a is None or b is None:
        return 0
    w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1])
    return round(max(0, w) * max(0, h), 1)


def md5file(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def img_diff(a, b, thr=24):
    """두 스크린샷에서 채널차 > thr 인 픽셀 비율(%) — 서로 '완전히 다른 화면'인지 픽셀로 확인."""
    A = np.asarray(Image.open(a).convert('RGB')).astype(np.int16)
    B = np.asarray(Image.open(b).convert('RGB')).astype(np.int16)
    if A.shape != B.shape:
        return 100.0
    d = np.abs(A - B).max(axis=2)
    return round(float((d > thr).mean()) * 100.0, 2)


def load_promo():
    return json.loads(PROMO_FILE.read_text(encoding='utf-8'))


# =============================================================================
# S0 — 정적 + 클린 스캔
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    ui = (PARTS / 'm3_ui_extra.js').read_text(encoding='utf-8')
    view = (PARTS / 'm3_view.js').read_text(encoding='utf-8')
    m664_p = (PARTS / 'm664_preview_gallery.js').read_text(encoding='utf-8')
    rank_p = (PARTS / 'm674_ranking.js').read_text(encoding='utf-8')
    att_p = (PARTS / 'm674_attendance.js').read_text(encoding='utf-8')
    m673_p = (PARTS / 'm673_patch_notes.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_7_7_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    idx_bytes = (ROOT / 'index.html').stat().st_size
    personal = [re.compile(r'강\s*동\s*명'), re.compile(r'동\s*명'), re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'),
                re.compile(r'(?<!\d)01[016789][-.\s]?\d{3,4}[-.\s]?\d{4}(?!\d)'), re.compile(r'kangdongmyeong', re.I)]
    p1 = ROOT / 'preview' / 'p1_play.jpg'; p2 = ROOT / 'preview' / 'p2_sky.jpg'
    promo = load_promo()
    promo_txt_ok = True
    promo_detail = []
    for i, exp in enumerate(PROMO_TEXT):
        e = promo[i] if i < len(promo) else {}
        d = {k: (e.get(k) == exp[k]) for k in ('kicker', 'title', 'body')}
        promo_detail.append(d)
        promo_txt_ok = promo_txt_ok and all(d.values())
    taps_ok = ([promo[0].get('show') is None] and promo[1].get('show', {}).get('tap') == ['#m664PreviewBtn']
               and promo[2].get('show', {}).get('tap') == ['#m664PreviewBtn', '#m664TabSky']
               and all(int(s.get('offset', 0)) == 0 for s in promo) and len(promo) == 3)
    lim_ok = all(len(s['kicker']) <= 24 and len(s['title']) <= 40 and len(s['body']) <= 80 for s in promo)
    phone_like = re.compile(r'(?<!\d)01[016789][-.\s]?\d{3,4}[-.\s]?\d{4}(?!\d)|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|(?<!\d)\d{6}[- ]?[1-8]\d{6}(?!\d)')
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html,
        'm3_boot_build': f"h3DiagSet('build', '{BUILD}')" in ui and f"build: '{BUILD}'" in ui and f"build: '{BUILD}'" in view,
        'part_build': all(f"var B = '{BUILD}';" in x for x in (m664_p, rank_p, att_p, m673_p)),
        'm664_injected': 'm664_preview_gallery' in bld and 'window.__HA_M664__ = {' in html and 'm664_preview_gallery' in html or 'M664_CAPTURE_BTN_ENABLED' in html,
        'capture_btn_tokens': all(t in m664_p for t in ['var M664_CAPTURE_BTN_ENABLED = true;', 'm664-capture-btn', "btn.id = BTN_ID;",
                                                          "btn.setAttribute('tabindex', '-1')", "btn.setAttribute('aria-hidden', 'true')",
                                                          'pointer-events:none!important', 'opacity:0!important', 'left:-9999px!important',
                                                          "document.querySelector('#m34Intro .m34-intro-card')"]),
        'old_visible_btn_flag_gone': 'M664_TITLE_BTN_ENABLED' not in m664_p and 'm664-preview-btn' not in m664_p,
        'gallery_ids_kept': all(t in m664_p for t in ['m664PreviewBtn', 'm664PreviewModal', 'm664PreviewImg', 'm664TabPlay', 'm664TabSky', 'm664CloseBtn']),
        'gallery_srcs': "'preview/p1_play.jpg'" in m664_p and "'preview/p2_sky.jpg'" in m664_p,
        'm664_no_state': all(t not in m664_p for t in ['localStorage', 'saveState', 'sessionStorage', 'newGame', 'restoreSnap', 'snapshot']),
        'm664_no_transition': ('transition' not in m664_p.split('st.textContent')[1].split('(document.head')[0]),
        'preview_files': p1.exists() and p2.exists() and p1.stat().st_size > 30000 and p2.stat().st_size > 30000
                         and (p1.read_bytes() == (PROJ / 'assets' / 'preview' / 'p1_play.jpg').read_bytes())
                         and (p2.read_bytes() == (PROJ / 'assets' / 'preview' / 'p2_sky.jpg').read_bytes()),
        'promo_file_exists': PROMO_FILE.exists() and len(promo) == 3,
        'promo_text_verbatim': promo_txt_ok,
        'promo_taps': taps_ok,
        'promo_limits': lim_ok,
        'promo_no_private': not phone_like.search(PROMO_FILE.read_text(encoding='utf-8')),
        'promo_same_as_store_json': PROMO_FILE.read_text(encoding='utf-8').strip() == (DATA / 'store_promo_screens.json').read_text(encoding='utf-8').strip(),
        'save_note_kept': NOTE_TXT in html,
        'flag_false': 'CITY_PUBLIC_ENABLED = false' in html,
        'index_under_3_8m': idx_bytes < 3_800_000,
        'no_spoiler_promo': all(s not in PROMO_FILE.read_text(encoding='utf-8') for s in SPOILER),
        'no_personal_m664': all(not rx.search(m664_p) for rx in personal),
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m677_promo_capture_qa.py' in readme and 'M6.7.7' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m677_promo_capture_qa.py' in roadmap and 'M6.7.7' in roadmap,
        'docs_notes': ('M6.7.7' in notes) and ('tests/m677_promo_capture_qa.py' in notes) and ('S1' in notes) and ('S2' in notes) and ('S3' in notes),
    }
    scan = m663qa.clean_scan()
    (DATA / 'm677_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 23
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count'], 'index_bytes': idx_bytes}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'promo_detail': promo_detail,
                    'scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']}, 'index_bytes': idx_bytes}


# =============================================================================
# S1 — 타이틀 384×824: 숨김 캡처 버튼 = 화면 0px, 타이틀 비주얼 그대로
# =============================================================================
TITLE_JS = r"""() => {
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left*10)/10, Math.round(r.top*10)/10, Math.round(r.right*10)/10, Math.round(r.bottom*10)/10]; };
  const q = s => document.querySelector(s);
  const card = q('#m34Intro .m34-intro-card');
  const b = q('#m664PreviewBtn');
  const cs = b ? getComputedStyle(b) : null;
  const br = b ? b.getBoundingClientRect() : null;
  const inVp = br ? (br.right > 0 && br.left < innerWidth && br.bottom > 0 && br.top < innerHeight) : false;
  // 타이틀 안에서 화면에 '보이는' 버튼/링크 중 '게임 미리보기' 문구를 가진 것 = 0
  const prevVisible = [...document.querySelectorAll('#m34Intro button, #m34Intro a')].filter(e => {
    if ((e.textContent || '').indexOf('게임 미리보기') < 0) return false;
    const c = getComputedStyle(e), r = e.getBoundingClientRect();
    return c.display !== 'none' && c.visibility !== 'hidden' && Number(c.opacity) > 0.01 && r.width > 2 && r.height > 2 && r.right > 0 && r.left < innerWidth && r.bottom > 0 && r.top < innerHeight;
  }).length;
  return {
    introOpen: __HA_M34__.isIntroOpen(), build: (window.__HA_DIAG__ || {}).build || null,
    vw: innerWidth, vh: innerHeight,
    btn: b ? { rect: R(b), inVp: inVp, w: br.width, h: br.height, opacity: cs.opacity, pe: cs.pointerEvents, visibility: cs.visibility,
               display: cs.display, fontSize: cs.fontSize, tabindex: b.getAttribute('tabindex'), ariaHidden: b.getAttribute('aria-hidden'),
               parent: b.parentElement ? (b.parentElement.className || b.parentElement.id) : null, cls: b.className, text: b.textContent } : null,
    prevVisible: prevVisible,
    card: R(card), cardScroll: [card.scrollHeight, card.clientHeight],
    studio: R(q('.m34-studio')), title: R(q('.m34-title')), copy: R(q('.m34-copy')), slotbox: R(q('.m34-slotbox')), start: R(q('#m34StartBtn')),
    note: R(q('#m671SaveNote')), cr: R(q('.m34-copyright')), notesBtn: R(q('#m673NotesBtn')), rankBtn: R(q('#m674TitleBtn')),
    banner: R(q('#m674EventBanner')), inline: R(q('#m674AttInline')),
    bannerState: q('#m674EventBanner') ? q('#m674EventBanner').getAttribute('data-state') : null,
    bannerTxt: q('#m674EventBanner') ? q('#m674EventBanner').innerText.replace(/\s+/g, ' ').trim() : '',
    headTxt: (q('#m674AttInline .m674a-inline-ttl') || {}).textContent || '',
    weekTxt: (q('#m674InWeek') || {}).textContent || '',
    cells: [...document.querySelectorAll('#m674AttInline .m674a-cell')].length,
    cell8Txt: (q('#m674InGrid .m674a-cell-info') || {}).innerText ? q('#m674InGrid .m674a-cell-info').innerText.replace(/\s+/g, ' ').trim() : '',
    noteTxt: (q('#m671SaveNote') || {}).textContent || '',
    rankText: (q('#m674TitleBtn') || {}).textContent || '', notesText: (q('#m673NotesBtn') || {}).textContent || '',
    cityPublic: __HA_M67__ ? __HA_M67__.cityPublic() : null,
    docScroll: [document.documentElement.scrollWidth, document.documentElement.scrollHeight]
  };
}"""


def scenario_s1_title(b, URL, report):
    ctx, pg, errs = boot_title(b, URL, tag='m677s1')
    pg.wait_for_timeout(250)
    t = pg.evaluate(TITLE_JS)
    print('[S1 title]', json.dumps({k: t[k] for k in ('build', 'btn', 'prevVisible', 'card', 'cardScroll', 'bannerState', 'headTxt', 'weekTxt', 'cell8Txt', 'cityPublic')}, ensure_ascii=False)[:1500])
    assert_true(t['introOpen'] is True, ('S1: 타이틀 열림', t['introOpen']))
    assert_true(t['build'] == BUILD, ('S1: BUILD=M6.7.7', t['build']))
    # 숨김 캡처 버튼: DOM 에 렌더되지만 화면 밖(오프스크린 1px · opacity 0 · 클릭 불가 · 포커스 불가)
    bn = t['btn']
    assert_true(bn is not None, ('S1: #m664PreviewBtn DOM 존재(렌더)', None))
    assert_true(bn['display'] != 'none' and bn['visibility'] == 'visible', ('S1: 숨김 버튼 렌더(display none/visibility hidden 아님)', bn))
    assert_true(bn['w'] == 1 and bn['h'] == 1, ('S1: 1×1px', bn['w'], bn['h']))
    assert_true(bn['inVp'] is False and (bn['rect'][2] <= 0 or bn['rect'][0] >= t['vw']), ('S1: 화면 밖(오프스크린)', bn['rect'], t['vw']))
    assert_true(bn['opacity'] == '0' and bn['pe'] == 'none', ('S1: opacity 0 · pointer-events none', bn['opacity'], bn['pe']))
    assert_true(bn['tabindex'] == '-1' and bn['ariaHidden'] == 'true', ('S1: tabindex -1 · aria-hidden', bn['tabindex'], bn['ariaHidden']))
    assert_true(bn['parent'] == 'm34-intro-card' and bn['cls'] == 'm664-capture-btn', ('S1: 타이틀 카드 안 · m664-capture-btn', bn['parent'], bn['cls']))
    assert_true(bn['text'] == '👀 게임 미리보기', ('S1: 버튼 라벨(캡처 계약 유지)', bn['text']))
    # 화면에 보이는 '게임 미리보기' 버튼 0개 (깔끔함 유지)
    assert_true(t['prevVisible'] == 0, ('S1: 타이틀에 보이는 게임 미리보기 버튼 0개', t['prevVisible']))
    # 실제 포인터로 숨김 버튼 자리(화면 왼쪽 밖)를 눌러도 갤러리 안 열림: elementFromPoint 전수 확인
    hits = pg.evaluate("""() => { let h = 0; for (let y = 2; y < innerHeight; y += 60) for (let x = 2; x < innerWidth; x += 60) { const e = document.elementFromPoint(x, y); if (e && (e.id === 'm664PreviewBtn' || (e.className || '').indexOf('m664-capture-btn') >= 0)) h++; } return h; }""")
    assert_true(hits == 0, ('S1: 화면 어느 지점도 숨김 버튼을 가리지 않음', hits))
    # 타이틀 비주얼 무손상 (M6.7.6 그대로)
    assert_true(t['cardScroll'][0] <= t['cardScroll'][1] + 1, ('S1: 384×824 카드 스크롤 없음', t['cardScroll']))
    assert_true(t['card'][1] >= 0 and t['card'][3] <= t['vh'], ('S1: 카드 화면 안', t['card'], t['vh']))
    assert_true(t['docScroll'] == [t['vw'], t['vh']], ('S1: 페이지 스크롤·가로 넘침 0', t['docScroll'], t['vw'], t['vh']))
    assert_true(t['banner'] is not None and t['bannerState'] == 'can' and 'EVENT' in t['bannerTxt'] and '출석 도장 찍고 매일 +1,000원!' in t['bannerTxt'], ('S1: 🎉 EVENT 배너 유지', t['bannerState'], t['bannerTxt']))
    assert_true(t['banner'][3] <= t['inline'][1] + 0.5 and t['inline'][1] - t['banner'][3] <= 12, ('S1: EVENT 배너가 출석판 바로 위', t['banner'], t['inline']))
    assert_true(t['headTxt'] == '🎁 주간 출석 도장' and t['cells'] == 8, ('S1: 인라인 7일 출석판 유지', t['headTxt'], t['cells']))
    assert_true(t['weekTxt'] == '1주차 · 0/7일' and t['cell8Txt'] == '1주차 7일 완주', ('S1: 1일차 배지·요약 칸 유지', t['weekTxt'], t['cell8Txt']))
    assert_true(t['noteTxt'] == NOTE_TXT, ('S1: 저장 안내 유지', t['noteTxt']))
    assert_true(t['rankText'] == '🏆 랭킹/인증' and t['notesText'] == '🆕 업데이트 소식', ('S1: 칩 2종 유지', t['rankText'], t['notesText']))
    for k in ('studio', 'title', 'copy', 'slotbox', 'start', 'banner', 'note', 'cr', 'notesBtn', 'rankBtn'):
        assert_true(_ov(t['inline'], t[k]) == 0, ('S1: 출석판 ↔ ' + k + ' 겹침 0px', t['inline'], t[k]))
    assert_true(t['cityPublic'] is False, ('S1: CITY_PUBLIC_ENABLED=false', t['cityPublic']))
    assert_true(len(errs) == 0, ('S1: 콘솔 오류 0', errs[:4]))
    shot = str(TMP / 'm677_title_with_hidden_btn.png')
    pg.screenshot(path=shot)
    print('[screenshot]', shot)
    report['S1'] = {'title': {k: t[k] for k in ('build', 'btn', 'prevVisible', 'card', 'cardScroll', 'banner', 'bannerState', 'headTxt', 'weekTxt', 'cell8Txt', 'noteTxt', 'rankText', 'notesText', 'cityPublic')}, 'shot': shot}
    ctx.close()


# =============================================================================
# S2 — 스토어 캡처 방식 그대로 3장 (새 복사본 → show.tap .click() → 2초 → 스크린샷)
# =============================================================================
CAP_JS = r"""() => {
  const modal = document.getElementById('m664PreviewModal');
  const img = document.getElementById('m664PreviewImg');
  const intro = document.getElementById('m34Intro');
  const b = document.getElementById('m664PreviewBtn');
  const mr = modal ? modal.getBoundingClientRect() : null;
  const mcs = modal ? getComputedStyle(modal) : null;
  return {
    introOpen: !!(window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()),
    m664Open: !!(window.__HA_M664__ && __HA_M664__.isOpen && __HA_M664__.isOpen()),
    modalHidden: modal ? modal.hidden : null, modalDisplay: mcs ? mcs.display : null, modalZ: mcs ? mcs.zIndex : null,
    modalRect: mr ? [Math.round(mr.left), Math.round(mr.top), Math.round(mr.right), Math.round(mr.bottom)] : null,
    modalTab: modal ? modal.getAttribute('data-tab') : null,
    imgSrc: img ? img.getAttribute('src') : null,
    imgNatural: img ? [img.naturalWidth, img.naturalHeight] : null, imgComplete: img ? !!img.complete : null,
    imgFit: img ? getComputedStyle(img).objectFit : null,
    tabPlayActive: !!(document.getElementById('m664TabPlay') && document.getElementById('m664TabPlay').classList.contains('active')),
    tabSkyActive: !!(document.getElementById('m664TabSky') && document.getElementById('m664TabSky').classList.contains('active')),
    btnInVp: (() => { if (!b) return null; const r = b.getBoundingClientRect(); return r.right > 0 && r.left < innerWidth && r.bottom > 0 && r.top < innerHeight; })(),
    stats: window.__HA_M664__ ? __HA_M664__.stats() : null
  };
}"""


def store_capture(b, URL, screen, out_path, tag):
    """스토어 캡처와 같은 순서: 새 복사본 → ~2초 대기 → show.tap 셀렉터를 JS .click() 로 차례로 → 2초 대기 → 스크린샷."""
    ctx, pg, errs = boot_title(b, URL, tag=tag)
    tap_log = []
    for sel in ((screen.get('show') or {}).get('tap') or []):
        r = pg.evaluate("(sel) => { const e = document.querySelector(sel); if (!e) return false; e.click(); return true; }", sel)
        tap_log.append({'sel': sel, 'found': bool(r)})
    pg.wait_for_timeout(2000)
    st = pg.evaluate(CAP_JS)
    pg.screenshot(path=str(out_path))
    assert_true(len(errs) == 0, ('S2: 콘솔 오류 0 (' + tag + ')', errs[:4]))
    ctx.close()
    return {'tap': tap_log, 'state': st, 'file': str(out_path), 'md5': md5file(out_path), 'size': Path(out_path).stat().st_size}


def scenario_s2_capture(b, URL, report):
    promo = load_promo()
    res = []
    for i, sc in enumerate(promo, 1):
        out = SHOTS / f'm677_promo_{i}.png'
        r = store_capture(b, URL, sc, out, tag=f'm677cap{i}')
        res.append(r)
        print('[S2 cap]', i, json.dumps({'tap': r['tap'], 'md5': r['md5'], 'size': r['size'],
                                          'st': {k: r['state'][k] for k in ('introOpen', 'm664Open', 'modalHidden', 'modalDisplay', 'modalZ', 'modalRect', 'modalTab', 'imgSrc', 'imgNatural', 'imgComplete', 'tabPlayActive', 'tabSkyActive')}}, ensure_ascii=False)[:1300])
    # 1번: 타이틀 (show 없음) — 갤러리 안 열림 · 숨김 버튼 화면 밖
    s1 = res[0]['state']
    assert_true(s1['introOpen'] is True and s1['m664Open'] is False and s1['modalHidden'] is True and s1['modalDisplay'] == 'none', ('S2-1: 1번은 타이틀 화면(모달 닫힘)', s1))
    assert_true(s1['btnInVp'] is False, ('S2-1: 숨김 버튼 화면 밖', s1['btnInVp']))
    # 2번: #m664PreviewBtn 클릭 → 갤러리 '1x & 확장 알림' (preview/p1_play.jpg) 전체 화면
    assert_true(res[1]['tap'] == [{'sel': '#m664PreviewBtn', 'found': True}], ('S2-2: #m664PreviewBtn 찾음·클릭', res[1]['tap']))
    s2 = res[1]['state']
    assert_true(s2['m664Open'] is True and s2['modalHidden'] is False and s2['modalDisplay'] == 'flex', ('S2-2: 갤러리 모달 열림', s2))
    assert_true(s2['modalZ'] is not None and int(s2['modalZ']) >= 10000, ('S2-2: 모달 z-index ≥ 10000', s2['modalZ']))
    assert_true(s2['modalRect'] == [0, 0, VW, VH], ('S2-2: 모달이 화면 전체(타이틀 위) 덮음', s2['modalRect']))
    assert_true(s2['imgSrc'] == 'preview/p1_play.jpg' and s2['imgComplete'] and s2['imgNatural'][0] > 0, ('S2-2: 1x & 확장 알림 이미지', s2['imgSrc'], s2['imgNatural']))
    assert_true(s2['modalTab'] == 'play' and s2['tabPlayActive'] is True and s2['tabSkyActive'] is False, ('S2-2: 첫 탭 = 1x & 확장 알림', s2['modalTab'], s2['tabPlayActive']))
    assert_true(s2['introOpen'] is True, ('S2-2: 타이틀은 그대로(뒤에 유지)', s2['introOpen']))
    # 3번: #m664PreviewBtn → #m664TabSky → 갤러리 '5F 스카이라운지' (preview/p2_sky.jpg)
    assert_true(res[2]['tap'] == [{'sel': '#m664PreviewBtn', 'found': True}, {'sel': '#m664TabSky', 'found': True}], ('S2-3: #m664PreviewBtn → #m664TabSky 찾음·클릭', res[2]['tap']))
    s3 = res[2]['state']
    assert_true(s3['m664Open'] is True and s3['modalHidden'] is False and s3['modalDisplay'] == 'flex', ('S2-3: 갤러리 모달 열림', s3))
    assert_true(s3['modalRect'] == [0, 0, VW, VH] and int(s3['modalZ']) >= 10000, ('S2-3: 모달 화면 전체', s3['modalRect'], s3['modalZ']))
    assert_true(s3['imgSrc'] == 'preview/p2_sky.jpg' and s3['imgComplete'] and s3['imgNatural'][0] > 0, ('S2-3: 5F 스카이라운지 이미지', s3['imgSrc'], s3['imgNatural']))
    assert_true(s3['modalTab'] == 'sky' and s3['tabSkyActive'] is True and s3['tabPlayActive'] is False, ('S2-3: 탭 전환 = 5F 스카이라운지', s3['modalTab'], s3['tabSkyActive']))
    # 3장 md5 모두 다름 + 픽셀도 서로 완전히 다른 화면
    md5s = [r['md5'] for r in res]
    assert_true(len(set(md5s)) == 3, ('S2: 3장 md5 모두 다름', md5s))
    files = [r['file'] for r in res]
    diffs = {'1v2': img_diff(files[0], files[1]), '1v3': img_diff(files[0], files[2]), '2v3': img_diff(files[1], files[2])}
    print('[S2 diff %]', diffs)
    assert_true(all(v >= 60.0 for v in diffs.values()), ('S2: 3장이 픽셀 단위로도 서로 완전히 다른 화면(차이 ≥60%)', diffs))
    # 참고: 예전처럼 같은 화면이면 md5 만 달라도 픽셀 차이 ~0% (before 실측 0.01~0.14%) — 회귀 방지
    report['S2'] = {'screens': res, 'md5': md5s, 'diffs_pct': diffs}
    return res


# =============================================================================
# S3 — 갤러리 동작 · 격리 (숨김 버튼 .click() → 모달 · 탭/닫기 · 저장값 무변화)
# =============================================================================
def scenario_s3_gallery(b, URL, report):
    ctx, pg, errs = boot_title(b, URL, tag='m677s3')
    pg.wait_for_timeout(250)
    ls0 = pg.evaluate("() => JSON.stringify(localStorage)")
    intro0 = pg.evaluate("() => ({ open: __HA_M34__.isIntroOpen(), hidden: document.getElementById('m34Intro').hidden })")
    # 1) 숨김 버튼 .click() → 즉시(같은 tick) 갤러리 열림 · 게임 시작 안 됨
    op = pg.evaluate("() => { const b = document.getElementById('m664PreviewBtn'); const t0 = performance.now(); b.click(); const dt = performance.now() - t0; const m = document.getElementById('m664PreviewModal'); return { dt: dt, open: __HA_M664__.isOpen(), hidden: m.hidden, display: getComputedStyle(m).display, tab: m.getAttribute('data-tab'), introOpen: __HA_M34__.isIntroOpen(), introHidden: document.getElementById('m34Intro').hidden, active: document.activeElement ? (document.activeElement.id || document.activeElement.tagName) : null, stats: __HA_M664__.stats() }; }")
    print('[S3 open]', json.dumps(op, ensure_ascii=False)[:600])
    assert_true(op['open'] is True and op['hidden'] is False and op['display'] == 'flex', ('S3: .click() 즉시 갤러리 열림', op))
    assert_true(op['dt'] < 120, ('S3: 동기 즉시 열림(트랜지션 대기 0)', op['dt']))
    assert_true(op['introOpen'] is True and op['introHidden'] is False, ('S3: 숨김 버튼 클릭으로 게임이 시작되지 않음(타이틀 유지)', op))
    assert_true(op['active'] != 'm664PreviewBtn', ('S3: 숨김 버튼은 포커스되지 않음', op['active']))
    assert_true(op['tab'] == 'play', ('S3: 기본 탭 play', op['tab']))
    # 2) 탭 전환
    pg.evaluate("() => document.getElementById('m664TabSky').click()")
    pg.wait_for_timeout(120)
    sky = pg.evaluate("() => ({ src: document.getElementById('m664PreviewImg').getAttribute('src'), tab: document.getElementById('m664PreviewModal').getAttribute('data-tab'), nat: [document.getElementById('m664PreviewImg').naturalWidth, document.getElementById('m664PreviewImg').naturalHeight], bg: document.getElementById('m664Bg').style.backgroundImage })")
    assert_true(sky['src'] == 'preview/p2_sky.jpg' and sky['nat'][0] > 0 and sky['tab'] == 'sky' and 'p2_sky.jpg' in sky['bg'], ('S3: #m664TabSky → p2_sky.jpg', sky))
    pg.evaluate("() => document.getElementById('m664TabPlay').click()")
    pg.wait_for_timeout(120)
    play = pg.evaluate("() => ({ src: document.getElementById('m664PreviewImg').getAttribute('src'), tab: document.getElementById('m664PreviewModal').getAttribute('data-tab') })")
    assert_true(play['src'] == 'preview/p1_play.jpg' and play['tab'] == 'play', ('S3: #m664TabPlay → p1_play.jpg', play))
    # 3) 닫기: 버튼 · 배경 · Escape
    pg.evaluate("() => document.getElementById('m664CloseBtn').click()")
    pg.wait_for_timeout(100)
    c1 = pg.evaluate("() => ({ open: __HA_M664__.isOpen(), hidden: document.getElementById('m664PreviewModal').hidden, by: __HA_M664__.lastCloseBy() })")
    assert_true(c1['open'] is False and c1['hidden'] is True and c1['by'] == 'button', ('S3: #m664CloseBtn 닫힘', c1))
    pg.evaluate("() => document.getElementById('m664PreviewBtn').click()")
    pg.wait_for_timeout(150)
    pg.evaluate("() => document.getElementById('m664Bg').click()")
    pg.wait_for_timeout(100)
    c2 = pg.evaluate("() => ({ open: __HA_M664__.isOpen(), hidden: document.getElementById('m664PreviewModal').hidden, by: __HA_M664__.lastCloseBy() })")
    assert_true(c2['open'] is False and c2['hidden'] is True and c2['by'] == 'backdrop', ('S3: 배경 클릭 닫힘', c2))
    pg.evaluate("() => document.getElementById('m664PreviewBtn').click()")
    pg.wait_for_timeout(150)
    pg.keyboard.press('Escape')
    pg.wait_for_timeout(100)
    c3 = pg.evaluate("() => ({ open: __HA_M664__.isOpen(), hidden: document.getElementById('m664PreviewModal').hidden, by: __HA_M664__.lastCloseBy() })")
    assert_true(c3['open'] is False and c3['hidden'] is True and c3['by'] == 'escape', ('S3: Escape 닫힘', c3))
    # 4) 300ms tick 후에도(타이틀 열림 유지) 모달 유지 · 타이틀 닫히면 자동 닫힘
    pg.evaluate("() => document.getElementById('m664PreviewBtn').click()")
    pg.wait_for_timeout(700)
    still = pg.evaluate("() => ({ open: __HA_M664__.isOpen(), hidden: document.getElementById('m664PreviewModal').hidden })")
    assert_true(still['open'] is True and still['hidden'] is False, ('S3: 700ms 후에도 갤러리 유지(타이틀 열림)', still))
    # 5) 저장값 무변화 · 상태 정상
    ls1 = pg.evaluate("() => JSON.stringify(localStorage)")
    assert_true(ls0 == ls1, ('S3: 갤러리 열고 닫아도 저장값 무변화', len(ls0), len(ls1)))
    st = pg.evaluate("() => ({ open: __HA_M664__.isOpen(), isIntroOpen: __HA_M34__.isIntroOpen(), intro: intro0 })") if False else pg.evaluate("() => ({ open: __HA_M664__.isOpen(), isIntroOpen: __HA_M34__.isIntroOpen() })")
    assert_true(st['isIntroOpen'] is True, ('S3: 타이틀 유지(게임 진입 0)', st))
    assert_true(intro0['open'] is True and intro0['hidden'] is False, ('S3: 초기 타이틀 열림', intro0))
    # 6) 갤러리 연 채 타이틀이 닫히면(게임 진입) 갤러리 자동 닫힘
    pg.evaluate("() => { try { __HA_M34__.enterGame(); } catch(e) { document.getElementById('m34Intro').hidden = true; } }")
    pg.wait_for_timeout(700)
    auto = pg.evaluate("() => ({ open: __HA_M664__.isOpen(), hidden: document.getElementById('m664PreviewModal').hidden, by: __HA_M664__.lastCloseBy() })")
    assert_true(auto['open'] is False and auto['hidden'] is True and auto['by'] == 'introHidden', ('S3: 타이틀 닫힘 → 갤러리 자동 닫힘', auto))
    assert_true(len(errs) == 0, ('S3: 콘솔 오류 0', errs[:4]))
    report['S3'] = {'open': op, 'sky': sky, 'play': play, 'close_button': c1, 'close_backdrop': c2, 'close_escape': c3, 'still_open_700ms': still, 'auto_close': auto}
    ctx.close()


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    SHOTS.mkdir(parents=True, exist_ok=True)
    report = {'build': BUILD}
    ok = True
    try:
        scenario_s0_static(report)
        srv, port = server()
        URL = f'http://127.0.0.1:{port}/index.html'
        with sync_playwright() as p:
            b = p.chromium.launch(args=WEBGL_OFF)
            for name, fn in (('S1', scenario_s1_title), ('S2', scenario_s2_capture), ('S3', scenario_s3_gallery)):
                t0 = time.time()
                try:
                    fn(b, URL, report)
                    print(f'[{name}] PASS ({time.time() - t0:.1f}s)', flush=True)
                except Exception as e:
                    ok = False
                    report[name + '_ERROR'] = str(e)[:1800]
                    print(f'[{name}] FAIL:', str(e)[:1400], flush=True)
                finally:
                    (DATA / 'm677_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
            b.close()
        srv.shutdown()
    except Exception as e:
        ok = False
        print('[FATAL]', str(e)[:1500])
    print('=== M6.7.7 QA', 'ALL PASS' if ok else 'FAILED', '===')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
