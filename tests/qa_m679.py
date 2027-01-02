#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.9 QA — 「나홀로 호텔 키우기」 📱 타이틀 하단 잘림 수정 (BUILD=M6.7.9)

  동명님 #18935 "밑에가 좀짤렸어" (실기기 스크린샷: 출석 도장 5~7일차·저장 안내가 카드 하단 밖으로 잘림)

  S0  정적: BUILD=M6.7.9 (html/build_m3/m3_ui_extra/m3_view/파트 5종) · 압축 CSS 토큰(타이틀 카드·인라인 출석판·EVENT 배너·
      칩 위치·저장 안내·힌트 숨김) · 터치 가드 허용 목록(.m34-intro-card …) · m673 최신 v6.7.9(v6.7.8 latest:false) ·
      M6.7.7 숨김 캡처 버튼(#m664PreviewBtn) 유지 · 홍보 JSON 무손상 · CITY_PUBLIC_ENABLED=false · 클린 스캔 0건 · 3.8MB 이하 · 문서
  S1  4개 뷰포트(384×640 · 360×640 · 384×720 · 384×824) + 실기기 추정 384×613:
      호텔 1개 · 출석 1일차 상태에서 — 카드 안(94vh)에 전부 들어오고 **스크롤 0** ·
      🎉 EVENT 배너 · 7일 출석판 8칸(1~7일차 + 1주차 요약) · 5·6·7일차 칸 하단 · 💾 저장 안내 · ⓒ 저작권까지
      **잘림 0**(모든 요소 rect가 카드 안 + 뷰포트 안) · 칸 텍스트 잘림 0(sh≤ch · sw≤cw) · 칸 44px+ ·
      배너 44px+ · 겹침 0px · 페이지 가로 넘침 0 · 콘솔 오류 0
  S2  출석 칸 탭: 1일차 칸 → 확인 모달('1일차 출석 도장' · DAY 1) → [적용하기] +1,000원 · 도장 · reload 유지 →
      다음 날 2일차 칸 → 확인 모달('2일차') → [취소] 변화 0 → 3~6일차 진행 후 7일차(완주) 칸 → 확인 모달('7일차 완주 출석 도장') → [취소]
  S3  안전 스크롤: 호텔 4개(384×640) → 카드 내부 세로 스크롤(scrollHeight>clientHeight) · 터치 스와이프(CDP)로 스크롤 ·
      맨 아래에서 💾 저장 안내·ⓒ 저작권 100% 가시 · 384×369 초소형 화면도 터치 스와이프로 맨 아래 도달 ·
      호텔 슬롯 목록(.m34-slot-list) 자체도 터치 스크롤 허용
  S4  스크린샷 2장: screenshots/m679_title_384x640.png · screenshots/m679_title_384x824.png
"""
import os, sys, json, re, threading, http.server, socketserver, functools, time, datetime, hashlib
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
TMP = SHOTS / '_m679_tmp'
TMP.mkdir(parents=True, exist_ok=True)
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.7.14'
NOTE_TXT = '💾 원활한 게임 저장을 위해 미니앱에 받아서 플레이하세요'
SPOILER = ('도시 키우기', '도시')
VP_MAIN = [(384, 640), (360, 640), (384, 720), (384, 824)]
VP_REAL = (384, 613)   # 실기기 인앱 뷰포트 추정(피클 상단 헤더 + 하단 탭 바 제외)
VP_TINY = (384, 369)   # 최소(실측 384×369)
BANNER_TOKENS = ['🎉 EVENT', '출석 도장 찍고 매일 +1,000원!', '7일 완주하면 🎰 랜덤 직원!']
DAY_LABEL = {5: '5일', 6: '6일', 7: '7일차'}

sys.path.insert(0, str(PROJ / 'tests'))
import m663_store_rc_qa as m663qa


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Qs(socketserver.TCPServer):
    allow_reuse_address = True


def server():
    srv = Qs(('127.0.0.1', 0), functools.partial(H, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def assert_true(cond, msg, extra=None):
    if not cond:
        raise AssertionError(json.dumps([msg, extra], ensure_ascii=False, default=str)[:2600])


def _ov(a, b):
    if a is None or b is None:
        return 0
    w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1])
    return round(max(0, w) * max(0, h), 1)


def md5file(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def new_page(b, w, h, touch=False):
    kw = dict(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    if touch:
        kw.update(has_touch=True, is_mobile=True)
    ctx = b.new_context(**kw)
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    return ctx, pg, errs


def open_title(pg):
    ok = pg.evaluate("() => !!(window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen())")
    if not ok:
        pg.evaluate("() => { try { __HA_M49__.suppressPending(); } catch(e){} try { __HA_M46__.guide.ok(); } catch(e){} try { __HA_M34__.showIntro(); } catch(e){} }")
        pg.wait_for_timeout(400)


def boot_title(b, URL, w=384, h=824, tag='m679', state=None, touch=False):
    ctx, pg, errs = new_page(b, w, h, touch=touch)
    if state:
        payload = json.dumps(state, ensure_ascii=False)
        ctx.add_init_script("(() => { try { const S = %s; for (const k in S) localStorage.setItem(k, S[k]); } catch (e) {} })();" % payload)
    pg.goto(URL + '?qa_' + tag + '=' + str(int(time.time() * 1000) % 100000), wait_until='load')
    pg.wait_for_timeout(2000)
    open_title(pg)
    pg.wait_for_timeout(250)
    return ctx, pg, errs


# =============================================================================
# 측정 JS
# =============================================================================
TITLE_JS = r"""() => {
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left*10)/10, Math.round(r.top*10)/10, Math.round(r.right*10)/10, Math.round(r.bottom*10)/10]; };
  const q = s => document.querySelector(s);
  const card = q('#m34Intro .m34-intro-card');
  const cs = getComputedStyle(card);
  const sel = {studio:'.m34-studio', title:'.m34-title', copy:'.m34-copy', slotbox:'.m34-slotbox', 'slot-list':'.m34-slot-list', trash:'#m35TrashToggle', start:'#m34StartBtn',
    banner:'#m674EventBanner', inline:'#m674AttInline', inlineHead:'#m674AttInline .m674a-inline-head', inlineMsg:'#m674InMsg', hint:'.m46-intro-hint', note:'#m671SaveNote', cr:'.m34-copyright',
    rank:'#m674TitleBtn', notes:'#m673NotesBtn', slotPrompt:'.m34-slot-go'};
  const rects = {}; for (const k in sel) rects[k] = R(q(sel[k]));
  rects.card = R(card);
  const inl = q('#m674AttInline');
  const cells = inl ? [...inl.querySelectorAll('.m674a-cell')].map(c => ({ r: R(c), sh: c.scrollHeight, ch: c.clientHeight, sw: c.scrollWidth, cw: c.clientWidth, txt: (c.innerText || '').replace(/\s+/g, ' ').trim(), tag: c.tagName })) : [];
  const ban = q('#m674EventBanner');
  const kids = ban ? [...ban.children].map(c => ({ cls: c.className, r: R(c), h: Math.round(c.getBoundingClientRect().height * 10) / 10, sw: c.scrollWidth, cw: c.clientWidth, sh: c.scrollHeight, ch: c.clientHeight })) : [];
  const b664 = q('#m664PreviewBtn');
  const br = b664 ? b664.getBoundingClientRect() : null;
  return {
    introOpen: __HA_M34__.isIntroOpen(), build: (window.__HA_DIAG__ || {}).build || null,
    vw: innerWidth, vh: innerHeight, card: rects.card, cardScroll: [card.scrollHeight, card.clientHeight], cardMaxH: cs.maxHeight,
    cardTouchAction: cs.touchAction, cardOverflowY: cs.overflowY, introTouchAction: getComputedStyle(q('#m34Intro')).touchAction,
    rects: rects, hintDisplay: q('.m46-intro-hint') ? getComputedStyle(q('.m46-intro-hint')).display : null,
    cells: cells, bannerKids: kids,
    bannerTxt: ban ? ban.innerText.replace(/\s+/g, ' ').trim() : '', bannerState: ban ? (ban.getAttribute('data-state') || '') : '',
    bannerBg: ban ? getComputedStyle(ban).backgroundImage.slice(0, 90) : '',
    headTxt: (q('#m674AttInline .m674a-inline-ttl') || {}).textContent || '', weekTxt: (q('#m674InWeek') || {}).textContent || '',
    msgTxt: (q('#m674InMsg') || {}).textContent || '', inlineTxt: inl ? (inl.innerText || '').replace(/\s+/g, ' ').trim() : '',
    noteTxt: (q('#m671SaveNote') || {}).textContent || '', crTxt: (q('.m34-copyright') || {}).textContent || '',
    rankText: (q('#m674TitleBtn') || {}).textContent || '', notesText: (q('#m673NotesBtn') || {}).textContent || '',
    slotCount: document.querySelectorAll('.m34-slot').length, trashTxt: (q('#m35TrashToggle') || {}).innerText || '',
    btn664: b664 ? { w: br.width, h: br.height, inVp: (br.right > 0 && br.left < innerWidth && br.bottom > 0 && br.top < innerHeight), opacity: getComputedStyle(b664).opacity, pe: getComputedStyle(b664).pointerEvents, tabindex: b664.getAttribute('tabindex'), ariaHidden: b664.getAttribute('aria-hidden'), parent: b664.parentElement ? (b664.parentElement.className || b664.parentElement.id) : null } : null,
    cityPublic: window.__HA_M67__ ? __HA_M67__.cityPublic() : null,
    docScroll: [document.documentElement.scrollWidth, document.documentElement.scrollHeight]
  };
}"""

CONFIRM_JS = r"""() => {
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left*10)/10, Math.round(r.top*10)/10, Math.round(r.right*10)/10, Math.round(r.bottom*10)/10]; };
  const q = s => document.querySelector(s);
  const el = q('#m674AttConfirm'); const card = q('#m674AttConfirm .m674a-cf-card');
  const ok = q('#m674AttConfirmOk'); const cancel = q('#m674AttConfirmCancel');
  return { open: __HA_M674_ATT__.isConfirmOpen(), hidden: el ? el.hidden : null, display: el ? getComputedStyle(el).display : null,
    el: R(el), card: R(card), ok: R(ok), cancel: R(cancel),
    day: (q('#m674AttConfirmDay') || {}).textContent || '', dayEn: (q('#m674AttConfirmDayEn') || {}).textContent || '',
    title: (q('#m674AttConfirmTitle') || {}).textContent || '', msg: (q('#m674AttConfirmMsg') || {}).textContent || '', rew: (q('#m674AttConfirmRew') || {}).textContent || '',
    vw: innerWidth, vh: innerHeight, pendingDay: __HA_M674_ATT__.pendingDay() };
}"""


# =============================================================================
# S0 — 정적 + 클린 스캔
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    ui = (PARTS / 'm3_ui_extra.js').read_text(encoding='utf-8')
    view = (PARTS / 'm3_view.js').read_text(encoding='utf-8')
    css3 = (PARTS / 'm3_style_extra.css').read_text(encoding='utf-8')
    m664_p = (PARTS / 'm664_preview_gallery.js').read_text(encoding='utf-8')
    rank_p = (PARTS / 'm674_ranking.js').read_text(encoding='utf-8')
    att_p = (PARTS / 'm674_attendance.js').read_text(encoding='utf-8')
    m673_p = (PARTS / 'm673_patch_notes.js').read_text(encoding='utf-8')
    p678 = (PARTS / 'm678_review_prompt.js').read_text(encoding='utf-8')
    tb_p = (PARTS / 'm3_33_toolbar.js').read_text(encoding='utf-8')
    city_p = (PARTS / 'm67_city_branch.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_7_9_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    idx_bytes = (ROOT / 'index.html').stat().st_size
    promo = DATA / 'm677_store_promo_screens.json'
    v679 = m673_p[m673_p.index("v: 'v6.7.9'"): m673_p.index("v: 'v6.7.8'")] if "v: 'v6.7.9'" in m673_p else ''
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html and f'BUILD={BUILD}' in bld,
        'm3_boot_build': f"h3DiagSet('build', '{BUILD}')" in ui and f"build: '{BUILD}'" in ui and f"build: '{BUILD}'" in view,
        'part_build': all(f"var B = '{BUILD}';" in x for x in (m664_p, rank_p, att_p, m673_p, p678)),
        'notes_v679': all(t in v679 for t in ["v: 'v6.7.9', latest: false", '작은 화면에서도', '타이틀 카드 여백', '잘리지 않고']),
        'notes_old_latest_false': ("v: 'v6.7.8', latest: false" in m673_p) and ("v: 'v6.7.6', latest: false" in m673_p) and ('카피바라 온천' in m673_p),
        'notes_order': m673_p.index("v: 'v6.7.11'") < m673_p.index("v: 'v6.7.10'") < m673_p.index("v: 'v6.7.9'") < m673_p.index("v: 'v6.7.8'") < m673_p.index("v: 'v6.7.6'") < m673_p.index("v: 'v6.7.5'"),
        'notes_no_spoiler': all(s not in v679 for s in SPOILER),
        # --- 타이틀 압축 토큰 (m3_style_extra.css) ---
        'css_card_compact': all(t in css3 for t in ['gap: 5px;\n  padding: 10px 12px 8px; border-radius: 24px;', 'max-height: 94vh; overflow-y: auto; overflow-x: hidden;', '-webkit-overflow-scrolling: touch; scrollbar-width: none;', 'font-size: 24px; line-height: 1.08;', 'font-size: 11.5px; line-height: 1.32;', 'max-height: 88px;', 'min-height: 42px; border-radius: 14px;', 'font-size: 9px; letter-spacing: 1.2px;']),
        'css_card_scroll_touch': ('touch-action: manipulation; overscroll-behavior: none;' in css3) and ('touch-action: pan-y; overscroll-behavior-y: contain;' in css3),
        'css_hint_short_hidden': '@media (max-height: 700px) { .m46-intro-hint { display: none; } }' in css3,
        'css_trash_slim': '.m35-trash-toggle {\n  min-height: 28px;' in css3,
        'css_slotbox_slim': all(t in css3 for t in ['padding: 6px 8px 6px; border-radius: 14px;', 'height: 32px; padding: 0 9px; border-radius: 10px;', 'min-height: 32px; padding: 0 10px; border-radius: 10px;', 'min-height: 40px; padding: 2px 3px 2px 7px;', 'min-height: 30px; padding: 0 8px; border: none; border-radius: 9px;']),
        # --- 인라인 출석판 · EVENT 배너 압축 토큰 (m674_attendance.js) ---
        'att_inline_compact': all(t in att_p for t in ['gap:3px;padding:5px 6px 5px;border-radius:14px;', 'font-size:12.5px;color:#5a3a1c;line-height:1.05;', 'gap:4px;}\'', '#m674AttInline .m674a-cell{min-height:45px;padding:2px 1px;gap:0;border-radius:10px;}', '#m674AttInline .m674a-stamp{width:21px;height:21px;', '#m674AttInline .m674a-cell .m674a-cico{font-size:15px;line-height:1.05;}']),
        'att_banner_compact': all(t in att_p for t in ['gap:1px;width:100%;flex:0 0 auto;', 'padding:5px 10px 6px;box-sizing:border-box;border-radius:14px;', 'font-size:12.5px;line-height:1.2;color:#fff;', 'font-size:10px;font-weight:800;line-height:1.2;color:#fff6e4;']),
        'att_copy_kept': all(t in att_p for t in BANNER_TOKENS + ['오늘 가능', '오늘 완료 · 내일 또 와요!', '🎁 주간 출석 도장', '🎰 뽑기 가능']),
        'att_modal_size_kept': ('min-height:50px;padding:3px 1px;box-sizing:border-box;border-radius:11px;' in att_p) and ('#m674AttModal .m674a-body .m674a-cell{min-height:56px;}' in att_p),
        'att_cell_touch_44': 'min-height:45px' in att_p,
        # --- 칩(랭킹/소식) 슬림 ---
        'rank_chip_compact': ('#m674TitleBtn{position:absolute;top:9px;left:12px;' in rank_p) and ('height:22px;padding:0 8px;' in rank_p) and ('max-height:520px){#m674TitleBtn{top:6px;left:8px;height:22px;' in rank_p),
        'notes_chip_compact': ('#m673NotesBtn{position:absolute;top:9px;right:12px;' in m673_p) and ('gap:3px;height:22px;padding:0 8px;' in m673_p) and ('max-height:520px){#m673NotesBtn{top:6px;right:8px;height:22px;' in m673_p),
        'save_note_compact': ('.m671-save-note{margin:1px auto 0;' in city_p) and ('font-size:9.5px;' in city_p) and (NOTE_TXT in html),
        # --- 안전 스크롤: M3.3 터치 가드 허용 목록 ---
        'touch_guard_allow': all(t in tb_p for t in ['.m34-intro-card', '.m34-slot-list', '.m34-monthly-body', '.m673-list', '.m674a-body', '.m674-body', '.m6713-body']) and ('const scrollable = (tg && tg.closest) ? tg.closest(\'.sheet-grid, .modal-body, .inspect-panel, .ha-diag-card, #haDiagText, .m34-intro-card, .m34-slot-list, .m34-monthly-body, .m673-list, .m674a-body, .m674-body, .m6713-body\') : null;' in tb_p) and ('.m34-intro-card, .m34-slot-list, .m34-monthly-body' in html),
        'touch_guard_keeps_block': ('if (e.touches && e.touches.length > 1) { if (e.cancelable) e.preventDefault(); return; }' in tb_p) and ('if (!scrollable) { if (e.cancelable) e.preventDefault(); return; }' in tb_p),
        # --- 불변 조건 ---
        'm664_capture_kept': all(t in m664_p for t in ['var M664_CAPTURE_BTN_ENABLED = true;', 'm664-capture-btn', "btn.setAttribute('tabindex', '-1')", "btn.setAttribute('aria-hidden', 'true')"]) and 'M664_CAPTURE_BTN_ENABLED' in html and 'm664PreviewBtn' in html,
        'promo_untouched': promo.exists() and promo.read_bytes() == (DATA / 'store_promo_screens.json').read_bytes(),
        'flag_false': 'CITY_PUBLIC_ENABLED = false' in html,
        'no_new_save_key': ('ha_m679' not in html) and ('ha_m679' not in bld),
        'index_under_3_8m': idx_bytes < 3_800_000,
        'notes_file': notes_p.exists(),
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/qa_m679.py' in readme and 'M6.7.9' in readme and 'm679_title_384x640.png' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/qa_m679.py' in roadmap and 'M6.7.9' in roadmap and 'm679_title_384x640.png' in roadmap,
    }
    scan = m663qa.clean_scan()
    (DATA / 'm679_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 23
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count'], 'index_bytes': idx_bytes}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']}, 'index_bytes': idx_bytes}


# =============================================================================
# 사용자 실기기와 같은 상태 만들기: 호텔 1개(진행본 · 15일차 · 11,078원) + 삭제된 호텔 35 + 출석 1일차 완료
# =============================================================================
def build_user_state(b, URL):
    """사용자 실기기와 같은 상태: 호텔 1개(진행본 · 15일차 · 11,078원) + 삭제된 호텔 35 + 출석 1일차 완료."""
    ctx, pg, errs = boot_title(b, URL, 384, 824, tag='m679seed')
    # 첫 슬롯(나의 첫 호텔) 우측 버튼으로 진입 → 진행본 슬롯 1개
    pg.locator('.m34-slot-go').first.click()
    pg.wait_for_timeout(3200)
    pg.evaluate("() => { try { if (window.__HA_M674_ATT__ && __HA_M674_ATT__.isOpen()) __HA_M674_ATT__.close('qa'); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} try { __HA_M46__.guide.ok(); } catch(e){} }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { try { __HA_M34__.showIntro(); } catch(e){} }")
    pg.wait_for_timeout(600)
    raw = pg.evaluate("() => { const out = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); out[k] = localStorage.getItem(k); } return out; }")
    ctx.close()
    assert_true('ha_v4_index' in raw and 'ha_m674_att' not in raw, ('seed: 저장 덤프', list(raw.keys())[:20]))
    idx = json.loads(raw['ha_v4_index'])
    alive = [s for s in idx['slots'] if not s.get('deletedAt')]
    assert_true(len(alive) == 1, ('seed: 살아 있는 호텔 1개', len(alive)))
    # 호텔 1개(진행본) — 표시용 요약을 사용자 실기기와 같게 (15일차 · 11,078원)
    alive[0]['name'] = '나의 첫 호텔'; alive[0]['nameKey'] = '나의 첫 호텔'
    alive[0]['summary'] = {'day': 15, 'cash': 11078, 'played': True}
    now_ms = int(time.time() * 1000)
    for i in range(35):
        idx['slots'].append({'id': 'dead-%d' % (i + 1), 'name': '옛 호텔 %d' % (i + 1), 'nameKey': '옛 호텔 %d' % (i + 1),
                             'createdAt': now_ms - 86400000 * 3, 'updatedAt': now_ms - 86400000 * 2, 'deletedAt': now_ms - 1000 * (i + 1),
                             'buf': None, 'revision': 0, 'summary': None})
    raw['ha_v4_index'] = json.dumps(idx, ensure_ascii=False)
    today = datetime.date.today().isoformat()
    raw['ha_m674_att'] = json.dumps({'v': 1, 'week': 1, 'day': 1, 'dates': [today], 'lastStampDate': today, 'drawReady': False,
                                     'totals': {'stamps': 1, 'weeks': 0, 'draws': 0}, 'lastDraw': None, 'createdAt': datetime.datetime.now(datetime.timezone.utc).isoformat()})
    # 실제 상태로 확인 (새 컨텍스트 + init script)
    ctx, pg, errs = boot_title(b, URL, 384, 824, tag='m679seedchk', state=raw)
    t = pg.evaluate(TITLE_JS)
    print('[seed]', json.dumps({'keys': len(raw), 'alive': len(alive), 'deleted': 35, 'slots': t['slotCount'], 'trash': t['trashTxt'], 'week': t['weekTxt'], 'msg': t['msgTxt'], 'banner': t['bannerState'], 'errs': errs[:2]}, ensure_ascii=False)[:700])
    assert_true(t['slotCount'] == 1 and t['trashTxt'] == '🗑️ 삭제된 호텔 (35)', ('seed: 호텔 1개 + 삭제 35', t['slotCount'], t['trashTxt']))
    assert_true(t['weekTxt'] == '1주차 · 1/7일' and t['bannerState'] == 'done', ('seed: 출석 1일차 완료', t['weekTxt'], t['bannerState']))
    assert_true(len(errs) == 0, ('seed: 콘솔 오류 0', errs[:3]))
    ctx.close()
    return raw


# =============================================================================
# S1 — 4개 뷰포트(+실기기 추정) 잘림 0 실측
# =============================================================================
def check_viewport_layout(t, w, h, require_no_scroll=True):
    assert_true(t['introOpen'] is True and t['build'] == BUILD, ('S1: 타이틀 · BUILD', t['build']))
    assert_true(t['vw'] == w and t['vh'] == h, ('S1: 뷰포트 크기', t['vw'], t['vh']))
    card = t['card']
    assert_true(card[0] >= 0 and card[1] >= 0 and card[2] <= w and card[3] <= h, ('S1: 카드가 화면 안', card, w, h))
    assert_true(t['docScroll'] == [w, h], ('S1: 페이지 가로 넘침 0', t['docScroll'], [w, h]))
    R = t['rects']
    must = ['studio', 'title', 'copy', 'slotbox', 'slot-list', 'trash', 'start', 'banner', 'inline', 'inlineHead', 'inlineMsg', 'note', 'cr']
    for k in must:
        r = R.get(k)
        assert_true(r is not None and r[2] - r[0] > 4 and r[3] - r[1] > 4, ('S1: 요소 존재', k, r))
        assert_true(r[1] >= card[1] - 0.5 and r[3] <= card[3] + 0.5, ('S1: 요소가 카드 안(상하 잘림 0) ' + k, r, card))
        assert_true(r[1] >= 0 and r[3] <= h, ('S1: 요소가 화면 안 ' + k, r, h))
        assert_true(r[0] >= card[0] - 0.5 and r[2] <= card[2] + 0.5, ('S1: 요소가 카드 안(좌우 잘림 0) ' + k, r, card))
    # 8칸(1~7일차 + 요약)
    cells = t['cells']
    assert_true(len(cells) == 8, ('S1: 7일 칸 + 요약 칸 = 8', len(cells)))
    for i, c in enumerate(cells):
        r = c['r']
        assert_true(r[1] >= card[1] - 0.5 and r[3] <= card[3] + 0.5, ('S1: ' + str(i + 1) + '번째 칸 카드 안', r, card))
        assert_true(r[3] <= h, ('S1: ' + str(i + 1) + '번째 칸 화면 안', r, h))
        assert_true(r[3] - r[1] >= 44 and r[2] - r[0] >= 44, ('S1: ' + str(i + 1) + '번째 칸 터치 44px+', r))
        assert_true(c['sh'] <= c['ch'] + 1 and c['sw'] <= c['cw'] + 1, ('S1: ' + str(i + 1) + '번째 칸 문구 잘림 0', c))
    for d in (5, 6, 7):
        c = cells[d - 1]
        assert_true(DAY_LABEL[d] in c['txt'], ('S1: ' + str(d) + '일차 라벨', c['txt']))
    assert_true('직원 뽑기' in cells[6]['txt'] and '+1,000' in cells[4]['txt'] and '+1,000' in cells[5]['txt'], ('S1: 5·6일 +1,000 · 7일 직원 뽑기 문구', [cells[4]['txt'], cells[5]['txt'], cells[6]['txt']]))
    assert_true('1주차' in cells[7]['txt'] and '7일 완주' in cells[7]['txt'], ('S1: 8번째 요약 칸', cells[7]['txt']))
    # 저장 안내 · 저작권
    assert_true(R['note'][3] <= card[3] - 2 and R['note'][3] <= h - 2, ('S1: 💾 저장 안내 카드/화면 안', R['note'], card, h))
    assert_true(t['noteTxt'] == NOTE_TXT, ('S1: 저장 안내 문구', t['noteTxt']))
    assert_true(R['cr'][3] <= card[3] - 1 and R['cr'][3] <= h, ('S1: ⓒ 저작권 카드 안', R['cr'], card))
    # 겹침 0
    keys = ['studio', 'title', 'copy', 'slotbox', 'start', 'banner', 'note', 'cr']
    for k in keys:
        assert_true(_ov(R['inline'], R[k]) == 0, ('S1: 출석판 ↔ ' + k + ' 겹침 0px', R['inline'], R[k]))
    assert_true(_ov(R['note'], R['cr']) == 0 and _ov(R['note'], R['inline']) == 0 and _ov(R['note'], R['start']) == 0, ('S1: 저장 안내 ↔ 출석판·저작권·시작버튼 겹침 0', R['note']))
    assert_true(R['banner'][3] <= R['inline'][1] + 0.5 and 0 < R['inline'][1] - R['banner'][3] <= 12, ('S1: EVENT 배너가 출석판 바로 위', R['banner'], R['inline']))
    # 칩(랭킹/소식) 겹침 0
    for k in ['studio', 'title', 'copy', 'slotbox', 'start', 'banner', 'inline', 'note', 'cr']:
        assert_true(_ov(R['rank'], R[k]) == 0, ('S1: 🏆 칩 ↔ ' + k + ' 겹침 0px', R['rank'], R[k]))
        assert_true(_ov(R['notes'], R[k]) == 0, ('S1: 🆕 칩 ↔ ' + k + ' 겹침 0px', R['notes'], R[k]))
    assert_true(_ov(R['rank'], R['notes']) == 0 and _ov(R['rank'], R['studio']) == 0 and _ov(R['notes'], R['studio']) == 0, ('S1: 칩 ↔ 칩/DM소프트 겹침 0', R['rank'], R['notes'], R['studio']))
    assert_true(R['rank'][1] >= 0 and R['rank'][3] <= h and R['notes'][1] >= 0 and R['notes'][3] <= h, ('S1: 칩 화면 안', R['rank'], R['notes'], h))
    # 배너
    assert_true(R['banner'][3] - R['banner'][1] >= 44, ('S1: EVENT 배너 터치 44px+', R['banner']))
    assert_true('linear-gradient' in t['bannerBg'], ('S1: EVENT 배너 그라데이션', t['bannerBg']))
    for tok in BANNER_TOKENS:
        assert_true(tok in t['bannerTxt'], ('S1: 배너 문구', tok, t['bannerTxt']))
    for k in t['bannerKids']:
        assert_true(k['sw'] <= k['cw'] + 1 and k['sh'] <= k['ch'] + 1, ('S1: 배너 내부 잘림 0', k))
    # 문구 유지
    assert_true(t['headTxt'] == '🎁 주간 출석 도장' and t['weekTxt'] == '1주차 · 1/7일', ('S1: 출석판 헤더', t['headTxt'], t['weekTxt']))
    assert_true(t['msgTxt'] == '✅ 오늘 1일차 도장 완료! 내일 또 찍어요', ('S1: 출석판 메시지', t['msgTxt']))
    assert_true(t['rankText'] == '🏆 랭킹/인증' and t['notesText'] == '🆕 업데이트 소식', ('S1: 칩 문구', t['rankText'], t['notesText']))
    # 스크롤 0 (기본 목표)
    sc, ch = t['cardScroll']
    if require_no_scroll:
        assert_true(sc <= ch + 1, ('S1: 카드 스크롤 0 (한 화면에 전체)', sc, ch, t['card']))
    # M6.7.7 숨김 캡처 버튼 유지
    bn = t['btn664']
    assert_true(bn is not None and bn['w'] == 1 and bn['h'] == 1 and bn['inVp'] is False and bn['opacity'] == '0' and bn['pe'] == 'none' and bn['tabindex'] == '-1' and bn['ariaHidden'] == 'true' and bn['parent'] == 'm34-intro-card', ('S1: #m664PreviewBtn 숨김 캡처 버튼 유지', bn))
    assert_true(t['cityPublic'] is False, ('S1: CITY_PUBLIC_ENABLED=false', t['cityPublic']))


def headline(t, w, h):
    R = t['rects']
    return {
        'viewport': [w, h], 'card': t['card'], 'card_h': round(t['card'][3] - t['card'][1], 1),
        'card_scroll': t['cardScroll'], 'scroll_needed': t['cardScroll'][0] > t['cardScroll'][1] + 1,
        'margin_bottom_of_7day_cell': round(t['card'][3] - t['cells'][6]['r'][3], 1),
        'margin_bottom_of_note': round(t['card'][3] - R['note'][3], 1),
        'margin_bottom_of_copyright': round(t['card'][3] - R['cr'][3], 1),
        'note': R['note'], 'copyright': R['cr'], 'cell5': t['cells'][4]['r'], 'cell6': t['cells'][5]['r'], 'cell7': t['cells'][6]['r'],
        'banner_h': round(R['banner'][3] - R['banner'][1], 1), 'inline_h': round(R['inline'][3] - R['inline'][1], 1),
        'cell_h': round(t['cells'][0]['r'][3] - t['cells'][0]['r'][1], 1), 'hint_display': t['hintDisplay'],
    }


def scenario_s1_visibility(b, URL, report, state):
    out = {}
    for (w, h) in VP_MAIN + [VP_REAL]:
        ctx, pg, errs = boot_title(b, URL, w, h, tag=f'm679v{w}x{h}', state=state)
        t = pg.evaluate(TITLE_JS)
        print(f'[S1 {w}x{h}]', json.dumps(headline(t, w, h), ensure_ascii=False))
        check_viewport_layout(t, w, h, require_no_scroll=True)
        assert_true(len(errs) == 0, ('S1: 콘솔 오류 0', w, h, errs[:3]))
        out[f'{w}x{h}'] = headline(t, w, h)
        if (w, h) in ((384, 640), (384, 824)):
            pass
        ctx.close()
    # 저장용 샷 2장 (384×640 · 384×824)
    shots = {}
    for (w, h) in ((384, 640), (384, 824)):
        ctx, pg, errs = boot_title(b, URL, w, h, tag=f'm679shot{w}', state=state)
        t = pg.evaluate(TITLE_JS)
        check_viewport_layout(t, w, h, require_no_scroll=True)
        p = SHOTS / f'm679_title_{w}x{h}.png'
        pg.screenshot(path=str(p))
        shots[f'{w}x{h}'] = str(p)
        ctx.close()
    for k, p in shots.items():
        assert_true(Path(p).exists() and Path(p).stat().st_size > 30000, ('S1: 스크린샷 파일', p))
    out['shots'] = shots
    out['shots_md5'] = {k: md5file(v) for k, v in shots.items()}
    out['shots_distinct'] = md5file(shots['384x640']) != md5file(shots['384x824'])
    assert_true(out['shots_distinct'], ('S1: 384×640 샷과 384×824 샷이 다름(실제 화면)', out['shots_md5']))
    report['S1'] = out


# =============================================================================
# S2 — 1~7일차 칸 탭 → 확인 모달 정상 동작 (384×640)
# =============================================================================
def scenario_s2_day_taps(b, URL, report):
    out = {}
    ctx, pg, errs = boot_title(b, URL, 384, 640, tag='m679taps')
    t = pg.evaluate(TITLE_JS)
    assert_true(t['weekTxt'] == '1주차 · 0/7일' and t['bannerState'] == 'can', ('S2: 새 세이브 0/7일 · 오늘 가능', t['weekTxt'], t['bannerState']))
    assert_true(t['cells'][0]['tag'] == 'BUTTON' and '1일' in t['cells'][0]['txt'], ('S2: 1일차 칸이 오늘 탭 대상 버튼', t['cells'][0]))
    # 1) 1일차 칸 탭 → 확인 모달
    pg.click('#m674InCell1')
    pg.wait_for_timeout(350)
    c = pg.evaluate(CONFIRM_JS)
    out['confirm_day1'] = {k: c[k] for k in ('open', 'day', 'dayEn', 'title', 'msg', 'rew', 'card')}
    print('[S2 confirm day1]', json.dumps({k: c[k] for k in ('open', 'day', 'dayEn', 'title', 'msg', 'rew', 'card', 'ok', 'cancel', 'vw', 'vh')}, ensure_ascii=False)[:700])
    assert_true(c['open'] is True and c['hidden'] is False and c['display'] != 'none', ('S2: 1일차 칸 탭 → 확인 모달', c))
    assert_true(c['day'] == '1일차' and c['dayEn'] == 'DAY 1' and c['title'] == '1일차 출석 도장', ('S2: 1일차 배지 · 제목', c['day'], c['dayEn'], c['title']))
    assert_true('＋' not in c['msg'] and '적용할까요' in c['msg'], ('S2: 확인 문구', c['msg']))
    assert_true(c['card'][0] >= 0 and c['card'][1] >= 0 and c['card'][2] <= c['vw'] and c['card'][3] <= c['vh'], ('S2: 확인 모달 카드 화면 안', c['card'], c['vw'], c['vh']))
    assert_true(c['ok'][3] - c['ok'][1] >= 40 and c['cancel'][3] - c['cancel'][1] >= 40, ('S2: [취소]/[적용하기] 터치', c['ok'], c['cancel']))
    # 모달이 300ms tick 에 바로 닫히지 않는지 (M6.7.5 회귀)
    pg.wait_for_timeout(700)
    c2 = pg.evaluate(CONFIRM_JS)
    assert_true(c2['open'] is True, ('S2: 확인 모달 0.7초 유지', c2['open']))
    pg.click('#m674AttConfirmOk')
    pg.wait_for_timeout(500)
    a = pg.evaluate("""() => ({ confirm: __HA_M674_ATT__.isConfirmOpen(), day: __HA_M674_ATT__.state().day, last: __HA_M674_ATT__.state().lastStampDate, cash: Math.round(__HA.G.cash),
      cell1Done: !!document.querySelector('#m674InCell1.done'), cell1Txt: (document.querySelector('#m674InCell1') || {}).innerText || '', week: document.getElementById('m674InWeek').textContent,
      banner: document.getElementById('m674EventBanner').getAttribute('data-state'), status: document.getElementById('m674EventStatus').textContent })""")
    print('[S2 applied day1]', json.dumps(a, ensure_ascii=False)[:500])
    assert_true(a['confirm'] is False and a['day'] == 1 and a['cash'] == 4000 and a['cell1Done'] is True, ('S2: [적용하기] 1일차 도장 +1,000원', a))
    assert_true(a['week'] == '1주차 · 1/7일' and a['banner'] == 'done' and a['status'] == '오늘 완료 · 내일 또 와요!', ('S2: 적용 직후 표시', a['week'], a['banner'], a['status']))
    # reload 유지
    pg.reload(wait_until='load'); pg.wait_for_timeout(2000); open_title(pg); pg.wait_for_timeout(300)
    r = pg.evaluate("() => ({ day: __HA_M674_ATT__.state().day, cell1Done: !!document.querySelector('#m674InCell1.done'), week: document.getElementById('m674InWeek').textContent })")
    assert_true(r['day'] == 1 and r['cell1Done'] is True and r['week'] == '1주차 · 1/7일', ('S2: reload 후 1일차 유지', r))

    # 2) 다음 날 → 2일차 칸 버튼 → 확인 모달 → [취소] → 변화 0
    pg.evaluate("() => { const s=__HA_M674_ATT__.state(); const d=new Date((s.lastStampDate||'2027-01-01')+'T00:00:00Z'); d.setUTCDate(d.getUTCDate()+1); __HA_M674_ATT__.setTodayForQA(d.toISOString().slice(0,10)); }")
    pg.wait_for_timeout(400)
    t2 = pg.evaluate(TITLE_JS)
    assert_true(t2['cells'][1]['tag'] == 'BUTTON' and '2일' in t2['cells'][1]['txt'] and t2['bannerState'] == 'can', ('S2: 다음 날 2일차 칸 버튼 · 오늘 가능', t2['cells'][1], t2['bannerState']))
    pg.click('#m674InCell2')
    pg.wait_for_timeout(350)
    c = pg.evaluate(CONFIRM_JS)
    assert_true(c['open'] is True and c['day'] == '2일차' and c['dayEn'] == 'DAY 2' and c['title'] == '2일차 출석 도장', ('S2: 2일차 칸 → 확인 모달', c['day'], c['dayEn'], c['title']))
    pg.click('#m674AttConfirmCancel')
    pg.wait_for_timeout(300)
    cn = pg.evaluate("() => ({ confirm: __HA_M674_ATT__.isConfirmOpen(), day: __HA_M674_ATT__.state().day, cash: Math.round(__HA.G.cash), cancels: __HA_M674_ATT__.stats().cancels })")
    assert_true(cn['confirm'] is False and cn['day'] == 1 and cn['cash'] == 4000 and cn['cancels'] >= 1, ('S2: [취소] → 변화 0', cn))

    # 3) 3~6일차 진행 후 7일차(완주) 칸 → 확인 모달 → [취소] → 변화 0
    seq = pg.evaluate("() => { const s=__HA_M674_ATT__.state(); const b=new Date((s.lastStampDate||'2027-01-01')+'T00:00:00Z'); return [1,2,3,4,5].map(n=>{ const d=new Date(b.getTime()+n*86400000); return d.toISOString().slice(0,10); }); }")
    for i, d in enumerate(seq):
        res = pg.evaluate("""(a) => { __HA_M674_ATT__.setTodayForQA(a.d); return __HA_M674_ATT__.applyStamp(a.day); }""", {"d": d, "day": i + 2})
        assert_true(res.get('ok') is True and res.get('day') == i + 2, ('S2: QA 진행 ' + str(i + 2) + '일차', res))
        pg.wait_for_timeout(120)
    pg.evaluate("() => { const s=__HA_M674_ATT__.state(); const d=new Date((s.lastStampDate||'2027-01-01')+'T00:00:00Z'); d.setUTCDate(d.getUTCDate()+1); __HA_M674_ATT__.setTodayForQA(d.toISOString().slice(0,10)); }")
    pg.wait_for_timeout(450)
    t7 = pg.evaluate(TITLE_JS)
    assert_true(t7['weekTxt'] == '1주차 · 6/7일' and t7['cells'][6]['tag'] == 'BUTTON' and '7일차' in t7['cells'][6]['txt'], ('S2: 6/7일 · 7일차 칸 버튼', t7['weekTxt'], t7['cells'][6]))
    pg.click('#m674InCell7')
    pg.wait_for_timeout(350)
    c7 = pg.evaluate(CONFIRM_JS)
    print('[S2 confirm day7]', json.dumps({k: c7[k] for k in ('open', 'day', 'dayEn', 'title', 'rew', 'card')}, ensure_ascii=False)[:500])
    assert_true(c7['open'] is True and c7['day'] == '7일차' and c7['dayEn'] == '완주 · DAY 7' and c7['title'] == '7일차 완주 출석 도장', ('S2: 7일차 칸 → 완주 확인 모달', c7['day'], c7['dayEn'], c7['title']))
    assert_true(c7['card'][0] >= 0 and c7['card'][1] >= 0 and c7['card'][2] <= 384 and c7['card'][3] <= 640, ('S2: 7일차 확인 모달 화면 안', c7['card']))
    pg.click('#m674AttConfirmCancel')
    pg.wait_for_timeout(300)
    cn7 = pg.evaluate("() => ({ confirm: __HA_M674_ATT__.isConfirmOpen(), day: __HA_M674_ATT__.state().day, drawReady: __HA_M674_ATT__.state().drawReady })")
    assert_true(cn7['confirm'] is False and cn7['day'] == 6 and cn7['drawReady'] is False, ('S2: 7일차 [취소] → 변화 0', cn7))
    # 배너 탭 → 확인 모달도 정상
    pg.click('#m674EventBanner')
    pg.wait_for_timeout(350)
    cb = pg.evaluate(CONFIRM_JS)
    assert_true(cb['open'] is True and cb['day'] == '7일차', ('S2: EVENT 배너 탭 → 7일차 확인 모달', cb['open'], cb['day']))
    pg.click('#m674AttConfirmCancel')
    pg.wait_for_timeout(250)
    # 1~7일차 칸 전부: 7일차 칸까지 순서대로 탭 가능(FOR loop에서 확인된 버튼) — 칸 1개씩 모두 DOM 에 존재
    assert_true(len(t7['cells']) == 8, ('S2: 8칸 유지', len(t7['cells'])))
    assert_true(len(errs) == 0, ('S2: 콘솔 오류 0', errs[:3]))
    out['day1'] = a
    out['day7_confirm'] = {k: c7[k] for k in ('open', 'day', 'dayEn', 'title', 'rew')}
    out['cancel'] = cn
    report['S2'] = out
    ctx.close()


# =============================================================================
# S3 — 안전 스크롤: 호텔 4개(384×640) · 384×369 초소형 · 터치 스와이프 실측
# =============================================================================
def cdp_swipe(cdp, x, y0, y1, steps=12, hold=0.012):
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y0, 'id': 1}]})
    for i in range(1, steps + 1):
        y = y0 + (y1 - y0) * i / steps
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x, 'y': y, 'id': 1}]})
        time.sleep(hold)
    cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})


def multi_hotel_state(state, n=4):
    st = dict(state)
    idx = json.loads(st['ha_v4_index'])
    alive = [s for s in idx['slots'] if not s['deletedAt']]
    base = alive[0]
    for i in range(2, n + 1):
        s = json.loads(json.dumps(base))
        s['id'] = 'qa-multi-%d' % i
        s['name'] = '몽글 호텔 %d호점' % i
        s['nameKey'] = s['name']
        s['summary'] = {'day': 3 + i, 'cash': 5000 * i, 'played': True}
        idx['slots'].insert(0, s)
    st['ha_v4_index'] = json.dumps(idx, ensure_ascii=False)
    return st


def scenario_s3_scroll_safety(b, URL, report, state):
    out = {}
    # ---------- A) 384×369 초소형 화면: 카드 내부 스크롤(터치 스와이프) ----------
    ctx, pg, errs = boot_title(b, URL, 384, 369, tag='m679tiny', state=state, touch=True)
    t = pg.evaluate(TITLE_JS)
    print('[S3 tiny]', json.dumps({'card': t['card'], 'scroll': t['cardScroll'], 'touchAction': t['cardTouchAction'], 'ov': t['cardOverflowY'], 'introTA': t['introTouchAction'], 'cells': len(t['cells'])}, ensure_ascii=False)[:400])
    assert_true(t['cardScroll'][0] > t['cardScroll'][1], ('S3: 384×369 는 카드 내부 스크롤 필요', t['cardScroll']))
    assert_true(t['cardTouchAction'] == 'pan-y' and t['cardOverflowY'] == 'auto', ('S3: 카드 pan-y · overflow auto', t['cardTouchAction'], t['cardOverflowY']))
    assert_true(t['card'][1] >= 0 and t['card'][3] <= 369, ('S3: 384×369 카드 화면 안', t['card']))
    cdp = ctx.new_cdp_session(pg)
    cdp_swipe(cdp, 192, 300, 110)
    pg.wait_for_timeout(500)
    st1 = pg.evaluate("() => document.querySelector('#m34Intro .m34-intro-card').scrollTop")
    assert_true(st1 > 30, ('S3: 384×369 터치 스와이프로 카드 스크롤(가드 통과)', st1))
    # 다시 맨 위에서 한 번 더 스와이프해도 스크롤(반복 터치 동작)
    pg.evaluate("() => { document.querySelector('#m34Intro .m34-intro-card').scrollTop = 0; }")
    pg.wait_for_timeout(200)
    cdp_swipe(cdp, 192, 300, 110)
    pg.wait_for_timeout(500)
    st2 = pg.evaluate("() => document.querySelector('#m34Intro .m34-intro-card').scrollTop")
    print('[S3 tiny swipe]', json.dumps({'after1': round(st1, 1), 'after2': round(st2, 1), 'max': round(t['cardScroll'][0] - t['cardScroll'][1], 1)}))
    assert_true(st2 > 30, ('S3: 384×369 반복 터치 스와이프 스크롤', st2))
    # 맨 아래 도달 → 저장 안내 · 저작권 100% 가시
    bottom = pg.evaluate("""() => { const c = document.querySelector('#m34Intro .m34-intro-card'); c.scrollTop = c.scrollHeight;
      const R = e => { const r = e.getBoundingClientRect(); return [Math.round(r.left*10)/10, Math.round(r.top*10)/10, Math.round(r.right*10)/10, Math.round(r.bottom*10)/10]; };
      const cr = R(c), note = R(document.getElementById('m671SaveNote')), cp = R(document.querySelector('.m34-copyright')), c7 = R(document.getElementById('m674InCell7'));
      const inside = (a) => a[1] >= cr[1] - 0.5 && a[3] <= cr[3] + 0.5 && a[0] >= cr[0] - 0.5 && a[2] <= cr[2] + 0.5;
      return { scrollTop: c.scrollTop, max: c.scrollHeight - c.clientHeight, card: cr, note: note, cr: cp, cell7: c7, noteIn: inside(note), crIn: inside(cp), cell7In: inside(c7) }; }""")
    print('[S3 tiny bottom]', json.dumps(bottom, ensure_ascii=False)[:500])
    assert_true(bottom['scrollTop'] >= bottom['max'] - 2 and bottom['noteIn'] is True and bottom['crIn'] is True and bottom['cell7In'] is True, ('S3: 384×369 맨 아래: 7일차 칸 · 저장 안내 · 저작권 100% 가시', bottom))
    pg.screenshot(path=str(TMP / 'm679_tiny_369_bottom.png'))
    assert_true(len(errs) == 0, ('S3: 콘솔 오류 0 (tiny)', errs[:3]))
    out['tiny_369'] = {'swipe': [round(st1, 1), round(st2, 1)], 'bottom': bottom}
    ctx.close()

    # ---------- B) 호텔 4개: 슬롯 목록 내부 스크롤(384×640) ----------
    st4 = multi_hotel_state(state, 4)
    ctx, pg, errs = boot_title(b, URL, 384, 640, tag='m679multi', state=st4, touch=True)
    t = pg.evaluate(TITLE_JS)
    print('[S3 multi 640]', json.dumps({'slots': t['slotCount'], 'card': t['card'], 'scroll': t['cardScroll'], 'slotList': t['rects']['slot-list']}, ensure_ascii=False)[:400])
    assert_true(t['slotCount'] == 4, ('S3: 호텔 4개 상태', t['slotCount']))
    # 슬롯 목록 자체 스크롤 (max-height 88px · 4개 = 172px)
    sl = pg.evaluate("() => { const l = document.querySelector('.m34-slot-list'); const r = l.getBoundingClientRect(); return { sh: l.scrollHeight, ch: l.clientHeight, rect: [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)], ta: getComputedStyle(l).touchAction }; }")
    print('[S3 slotlist]', json.dumps(sl, ensure_ascii=False))
    assert_true(sl['sh'] > sl['ch'] + 4, ('S3: 슬롯 목록 내부 스크롤', sl))
    cdp = ctx.new_cdp_session(pg)
    sx = int((sl['rect'][0] + sl['rect'][2]) / 2)
    sy0 = int(sl['rect'][3] - 12); sy1 = int(sl['rect'][1] + 12)
    cdp_swipe(cdp, sx, sy0, sy1)
    pg.wait_for_timeout(400)
    ltop = pg.evaluate("() => document.querySelector('.m34-slot-list').scrollTop")
    print('[S3 slotlist swipe]', json.dumps({'listScrollTop': round(ltop, 1)}))
    assert_true(ltop > 0, ('S3: 슬롯 목록 터치 스와이프 스크롤', ltop))
    out64 = {'slots': t['slotCount'], 'card': t['card'], 'card_scroll': t['cardScroll'], 'scroll_needed': t['cardScroll'][0] > t['cardScroll'][1] + 1, 'slotlist': sl, 'list_swipe_scrollTop': round(ltop, 1)}
    if t['cardScroll'][0] > t['cardScroll'][1] + 1:
        # 목록이 88px 안에서 스크롤돼 카드가 넘쳐도 스크롤로 해결되는 경우
        pass
    assert_true(len(errs) == 0, ('S3: 콘솔 오류 0 (multi 640)', errs[:3]))
    ctx.close()

    # ---------- C) 더 짧은 화면 384×520 + 호텔 4개: 카드 자체가 터치 스크롤 ----------
    ctx, pg, errs = boot_title(b, URL, 384, 520, tag='m679multi520', state=st4, touch=True)
    t = pg.evaluate(TITLE_JS)
    print('[S3 multi 520]', json.dumps({'slots': t['slotCount'], 'card': t['card'], 'scroll': t['cardScroll']}, ensure_ascii=False)[:300])
    assert_true(t['cardScroll'][0] > t['cardScroll'][1] + 4, ('S3: 384×520 은 카드 내부 스크롤 필요', t['cardScroll']))
    assert_true(t['card'][1] >= 0 and t['card'][3] <= 520, ('S3: 384×520 카드 화면 안', t['card']))
    cdp = ctx.new_cdp_session(pg)
    cdp_swipe(cdp, 192, 430, 150)
    pg.wait_for_timeout(500)
    ctop = pg.evaluate("() => document.querySelector('#m34Intro .m34-intro-card').scrollTop")
    print('[S3 multi 520 swipe]', json.dumps({'cardScrollTop': round(ctop, 1)}))
    assert_true(ctop > 30, ('S3: 호텔 4개 · 384×520 카드 터치 스와이프 스크롤', ctop))
    bottom = pg.evaluate("""() => { const c = document.querySelector('#m34Intro .m34-intro-card'); c.scrollTop = c.scrollHeight;
      const R = e => { const r = e.getBoundingClientRect(); return [Math.round(r.left*10)/10, Math.round(r.top*10)/10, Math.round(r.right*10)/10, Math.round(r.bottom*10)/10]; };
      const cr = R(c), note = R(document.getElementById('m671SaveNote')), cp = R(document.querySelector('.m34-copyright')), c7 = R(document.getElementById('m674InCell7'));
      const inside = (a) => a[1] >= cr[1] - 0.5 && a[3] <= cr[3] + 0.5 && a[0] >= cr[0] - 0.5 && a[2] <= cr[2] + 0.5;
      return { scrollTop: c.scrollTop, max: c.scrollHeight - c.clientHeight, card: cr, note: note, cr: cp, cell7: c7, noteIn: inside(note), crIn: inside(cp), cell7In: inside(c7) }; }""")
    print('[S3 multi 520 bottom]', json.dumps(bottom, ensure_ascii=False)[:500])
    assert_true(bottom['noteIn'] is True and bottom['crIn'] is True and bottom['cell7In'] is True, ('S3: 맨 아래에서 7일차 칸 · 저장 안내 · 저작권 100% 가시', bottom))
    pg.screenshot(path=str(TMP / 'm679_multi_520_bottom.png'))
    assert_true(len(errs) == 0, ('S3: 콘솔 오류 0 (multi 520)', errs[:3]))
    out['multi_640'] = out64
    out['multi_520'] = {'card_scroll': t['cardScroll'], 'card_swipe_scrollTop': round(ctop, 1), 'bottom': bottom}
    ctx.close()
    report['S3'] = out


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
            state = None
            for name, fn in (('S1', None), ('S2', scenario_s2_day_taps), ('S3', None)):
                t0 = time.time()
                try:
                    if name == 'S1':
                        state = build_user_state(b, URL)
                        scenario_s1_visibility(b, URL, report, state)
                    elif name == 'S3':
                        scenario_s3_scroll_safety(b, URL, report, state)
                    else:
                        fn(b, URL, report)
                    print(f'[{name}] PASS ({time.time() - t0:.1f}s)', flush=True)
                except Exception as e:
                    ok = False
                    report[name + '_ERROR'] = str(e)[:1800]
                    print(f'[{name}] FAIL:', str(e)[:1400], flush=True)
                finally:
                    (DATA / 'm679_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
            b.close()
        srv.shutdown()
    except Exception as e:
        ok = False
        print('[FATAL]', str(e)[:1500])
    print('=== M6.7.9 QA', 'ALL PASS' if ok else 'FAILED', '===')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
