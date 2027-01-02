#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.8 QA — 「나홀로 호텔 키우기」 💬 댓글·한줄평 유도 3종 세트 (BUILD=M6.7.9)

  동명님 #18739 "1호점 댓글유도 어떻게할까?" · #18744 "그럼 3가지 다해서 업데이트해줘"
         #18756 "근데 너무 방해되지 않게 해야돼"

  S0  정적: BUILD=M6.7.9 · m678 파트 주입 · 문구(2층/5층 축하·응원 한 줄·투표 질문·선택지 3개) ·
      저장 키 ha_m678_review 1개뿐 · m674 댓글 자랑 CTA·복사 완료 문구·투표 진입 · m673 v6.7.8 최신 ·
      M6.7.7 숨김 캡처 버튼·홍보 화면 JSON 무손상 · CITY_PUBLIC_ENABLED=false · 클린 스캔 0건 · 3.8MB 이하 · 문서
  S1  슬림 미니 카드(가운데 덮는 모달 아님 · 딤/블러 0 · 하단 여백(독 바로 위)):
      타이틀·게임 메인 화면에 새 버튼/배너 0 → 2층 해금 순간(f1) 하단 슬림 카드 표시(제목 '🎉 2층 오픈 축하해요!' ·
      응원 한 줄 본문 · 별 5점/보상 강요 문구 0 · role=status · fixed 좌우 10px · 높이 ≤ 110px ·
      중앙 캔버스·상단바·독·층 레일 겹침 0px) → 약 7초 뒤 자동 닫힘(auto) → 한 번 보면 다시 0
      · 모달 열려 있으면 그 위에 안 띄움(모달 닫힌 뒤에만) → [다시 안 보기] never=1 → reload·재진입·2층 재해금에도 0
      · 5층 완공 순간(f4) 슬림 카드 '🎉 5층 완공 축하해요!' (같은 본문)
  S2  다음 업데이트 투표 (인게임): 슬림 카드 [🗳️ 투표하기] → 투표 모달(크림/우드 · z 10130 ·
      "다음 업데이트, 어떤 걸 먼저 볼까요?" · 1. 🧖 카피바라 온천 / 2. 🐧 펭귄 젤라또 / 3. 🐱 고양이 북카페) →
      탭 → 클립보드 원터치 복사("1번 카피바라 온천") + 토스트 "1번 카피바라 온천 투표! 피클 스토어 댓글에 '1'만 톡
      남겨 주세요!" + 선택 하이라이트(.on · aria-pressed) · 2번/3번 선택지도 각각 다른 문구 · 닫기(버튼·배경·Escape) ·
      다시 열면 선택 상태 유지 · 저장 키 ha_m678_review 1개만
  S3  🏆 랭킹/인증: 인증 카드 [📋 문구 복사] 바로 아래 한 줄 CTA "스토어 댓글에 그대로 붙여넣어 자랑해 보세요!" ·
      [문구 복사] → 상태 문구 "복사 완료! 스토어 댓글에 붙여넣어 보세요" · 클립보드 = 문구(체크섬 #XXXX · 링크 0 ·
      개인정보 0) · 모달 하단 [🗳️ 다음 업데이트 투표하기] → 투표 모달 열림(랭킹 모달은 닫힘 · voteFrom rank)
  S4  384×824 타이틀 무손상(🎉 EVENT · 인라인 7일 출석판 · 저장 안내 · 🏆·🆕 칩 · 카드 스크롤 0 · 겹침 0 ·
      숨김 캡처 버튼 오프스크린 1px 유지 · 보이는 투표/새 버튼 0) · 384×824 / 384×369 카드·투표 모달 화면 안 ·
      스크린샷 2장: screenshots/m678_review_and_vote_modal.png · screenshots/m678_ranking_comment_cta.png
"""
import os, sys, json, re, threading, http.server, socketserver, functools, time, hashlib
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
TMP = SHOTS / '_m678_tmp'
TMP.mkdir(parents=True, exist_ok=True)
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.7.16'
NOTE_TXT = '💾 원활한 게임 저장을 위해 미니앱에 받아서 플레이하세요'
SPOILER = ('도시 키우기', '도시')
KEY = 'ha_m678_review'
VW, VH = 384, 824

T2 = '🎉 2층 오픈 축하해요!'
T5 = '🎉 5층 완공 축하해요!'
BODY = '재밌게 키우고 계시면 피클 스토어 댓글에 응원 한 줄만 남겨 주세요. 다음 업데이트에 큰 힘이 돼요!'
Q = '다음 업데이트, 어떤 걸 먼저 볼까요?'
OPTS = ['1. 🧖 카피바라 온천', '2. 🐧 펭귄 젤라또', '3. 🐱 고양이 북카페']
VOTE_TXT = {1: '1번 카피바라 온천', 2: '2번 펭귄 젤라또', 3: '3번 고양이 북카페'}
VOTE_MSG = {n: f"{VOTE_TXT[n]} 투표! 피클 스토어 댓글에 '{n}'만 톡 남겨 주세요!" for n in (1, 2, 3)}
CTA = '스토어 댓글에 그대로 붙여넣어 자랑해 보세요!'
COPY_DONE = '복사 완료! 스토어 댓글에 붙여넣어 보세요'
# 별점 강요·보상 조건·리뷰 대가 문구 금지
FORCE_WORDS = ['별 5점', '별5점', '별점', '★5', '★ 5', '5점', '보상', '리워드', '사례', '리워드', '쿠폰 지급']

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


def new_page(b, w=VW, h=VH):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR", accept_downloads=True)
    ctx.grant_permissions(['clipboard-read', 'clipboard-write'])
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    return ctx, pg, errs


def boot_title(b, URL, w=VW, h=VH, tag='m678'):
    ctx, pg, errs = new_page(b, w, h)
    pg.goto(URL + '?qa_' + tag + '=' + str(int(time.time() * 1000) % 100000), wait_until='load')
    pg.wait_for_timeout(2000)
    ok = pg.evaluate("() => !!(window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen())")
    if not ok:
        pg.evaluate("() => { try { __HA_M49__.suppressPending(); } catch(e){} try { __HA_M46__.guide.ok(); } catch(e){} try { __HA_M34__.showIntro(); } catch(e){} }")
        pg.wait_for_timeout(300)
    return ctx, pg, errs


ENTER_JS = """() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){}
  try { __HA_M49__.suppressPending(); } catch(e){}
  try { __HA_M46__.guide.ok(); } catch(e){}
  try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} }"""


def enter_game(pg, wait_att=2600):
    """게임 화면 진입 → 첫 진입 자동 출석판(m674AttModal)이 뜨면 닫아 게임 화면을 깨끗하게."""
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(wait_att)
    if pg.evaluate("() => !!(window.__HA_M674_ATT__ && __HA_M674_ATT__.isOpen && __HA_M674_ATT__.isOpen())"):
        pg.evaluate("() => { try { __HA_M674_ATT__.close('qa'); } catch(e){} }")
        pg.wait_for_timeout(500)
    # 혹시 남은 다른 모달(가이드 접기 등)이 있으면 닫기
    pg.evaluate("() => { try { if (window.__HA_M61__ && __HA_M61__.modalState && __HA_M61__.modalState().hidden === false) __HA_M61__.closeModal(); } catch(e){} }")
    pg.wait_for_timeout(300)


def _ov(a, b):
    if a is None or b is None:
        return 0
    w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1])
    return round(max(0, w) * max(0, h), 1)


def md5file(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def unlock(pg, f, cash=200000):
    """QA 에서 층 해금 순간을 실제로 만든다 (해금 API 그대로 · 가드만 force)."""
    return pg.evaluate("""(a) => { try { __HA.G.cash = Math.max(__HA.G.cash || 0, a.cash); } catch(e){}
      const r = __HA_M61__.unlock(a.f, {force:true}); return { r: r, floors: __HA_M61__.floors().map(x => !!x.unlocked) }; }""",
                       {"f": f, "cash": cash})


def wait_card(pg, ms=2500, want=True):
    t0 = time.time()
    while (time.time() - t0) * 1000 < ms:
        c = pg.evaluate("() => __HA_M678__.card()")
        if bool(c['open']) == want:
            return c
        pg.wait_for_timeout(120)
    return pg.evaluate("() => __HA_M678__.card()")


CARD_JS = r"""() => {
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left*10)/10, Math.round(r.top*10)/10, Math.round(r.right*10)/10, Math.round(r.bottom*10)/10]; };
  const q = s => document.querySelector(s);
  const card = q('#m678ReviewCard');
  const cs = card ? getComputedStyle(card) : null;
  const cr = card ? card.getBoundingClientRect() : null;
  const cx = innerWidth / 2, cy = innerHeight / 2;
  const centerHit = (cr && cx >= cr.left && cx <= cr.right && cy >= cr.top && cy <= cr.bottom);
  const centerEl = document.elementFromPoint(cx, cy);
  const inside = (sel) => { const e = q(sel); if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const dimLike = card ? [...card.querySelectorAll('*')].filter(e => { const c = getComputedStyle(e); return (c.position === 'fixed' && (c.inset === '0px' || c.width === innerWidth + 'px')) || c.backdropFilter !== 'none' || (c.filter && c.filter.indexOf('blur') >= 0); }).length : 0;
  const visibleVote = [...document.querySelectorAll('button, a')].filter(e => {
    if (!e.textContent || e.textContent.indexOf('투표') < 0) return false;
    const c = getComputedStyle(e), r = e.getBoundingClientRect();
    return c.display !== 'none' && c.visibility !== 'hidden' && Number(c.opacity) > 0.01 && r.width > 2 && r.height > 2 && r.right > 0 && r.left < innerWidth && r.bottom > 0 && r.top < innerHeight;
  }).map(e => ({ id: e.id, txt: (e.textContent || '').trim().slice(0, 30) }));
  return {
    exists: !!card,
    open: window.__HA_M678__.card().open,
    kind: window.__HA_M678__.card().kind,
    api: window.__HA_M678__.card(),
    hidden: card ? card.hidden : null,
    display: cs ? cs.display : null, vis: cs ? cs.visibility : null, pos: cs ? cs.position : null, z: cs ? cs.zIndex : null,
    bgImg: cs ? cs.backgroundImage.slice(0, 120) : null, backdrop: cs ? cs.backdropFilter : null, filter: cs ? cs.filter : null,
    pe: cs ? cs.pointerEvents : null,
    role: card ? card.getAttribute('role') : null, ariaModal: card ? card.getAttribute('aria-modal') : null,
    rect: R(card), h: cr ? Math.round(cr.height * 10) / 10 : null, w: cr ? Math.round(cr.width * 10) / 10 : null,
    title: (q('#m678ReviewTitle') || {}).textContent || '', body: (q('#m678ReviewBody') || {}).textContent || '',
    text: card ? (card.innerText || '').replace(/\s+/g, ' ').trim() : '',
    voteTxt: (q('#m678ReviewVote') || {}).textContent || '', neverTxt: (q('#m678ReviewNever') || {}).textContent || '',
    xBtn: !!q('#m678ReviewX'),
    childCount: card ? card.children.length : 0, dimLike: dimLike,
    centerHit: centerHit, centerEl: centerEl ? (centerEl.id || centerEl.className || centerEl.tagName).toString().slice(0, 30) : null,
    topbar: R(q('.topbar')), dock: R(q('.dock')), rail: R(q('#m61FloorRail')), vp: R(q('#viewport')),
    vw: innerWidth, vh: innerHeight,
    visibleVote: visibleVote,
    ls: localStorage.getItem('ha_m678_review'), stats: window.__HA_M678__.stats()
  };
}"""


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
    p678 = PARTS / 'm678_review_prompt.js'
    p678_t = p678.read_text(encoding='utf-8') if p678.exists() else ''
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_7_8_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    idx_bytes = (ROOT / 'index.html').stat().st_size
    promo = DATA / 'm677_store_promo_screens.json'
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html,
        'm3_boot_build': f"h3DiagSet('build', '{BUILD}')" in ui and f"build: '{BUILD}'" in ui and f"build: '{BUILD}'" in view,
        'part_build': all(f"var B = '{BUILD}';" in x for x in (m664_p, rank_p, att_p, m673_p, p678_t)),
        'm678_part_exists': p678.exists() and 'm678_review_prompt' in bld and 'window.__HA_M678__ = {' in html and 'M6.7.9' in html,
        'm678_ids': all(t in html for t in ['m678ReviewCard', 'm678ReviewTitle', 'm678ReviewBody', 'm678ReviewX', 'm678ReviewVote', 'm678ReviewNever',
                                            'm678VoteModal', 'm678VoteOpts', 'm678VoteQ', 'm678VoteStatus', 'm678VoteClose', 'm678Toast']),
        'm678_copy': all(t in p678_t for t in [T2, T5, BODY, Q, OPTS[0], OPTS[1], OPTS[2], "KEY = 'ha_m678_review'", 'AUTO_MS = 7000', '다시 안 보기', '🗳️ 투표하기']),
        'm678_vote_toast_tpl': ("' 투표! 피클 스토어 댓글에 \\'' + o.n + '\\'만 톡 남겨 주세요!'" in p678_t),
        'm678_single_key': p678_t.count("'ha_m678_review'") == 1 and 'localStorage.setItem(' in p678_t and p678_t.count('localStorage.getItem(') == 1,
        'm678_no_state_fn': all(t not in p678_t for t in ['saveState(', 'newGame(', 'restoreSnap(', 'snapshot(']),
        'm678_no_alert': all(t not in p678_t for t in ['alert(', 'confirm(', 'prompt(']),
        'm678_no_transition': ('transition' not in p678_t) and ('animation' not in p678_t.split('st.textContent')[1].split('(document.head')[0]),
        'm678_no_title_entry': ('m674TitleBtn' not in p678_t) and ('m34-intro-card' not in p678_t),
        'm678_no_spoiler': all(s not in p678_t for s in SPOILER),
        'm678_injected_verbatim': p678_t[:2500].replace('동명님', '기획').replace('동명', '기획') in html,
        'rank_cta': ('m674-store-cta' in rank_p and CTA in rank_p and 'm674StoreCta' in rank_p and 'm674StoreCta' in html),
        'rank_copy_done': (COPY_DONE in rank_p) and ('📋 문구를 복사했어요' not in rank_p) and (COPY_DONE in html),
        'rank_vote_btn': ('m674VoteBtn' in rank_p and '다음 업데이트 투표하기' in rank_p and '__HA_M678__.openVote' in rank_p and 'm674VoteBtn' in html),
        'rank_sentence_kept': ("'🏆 [나홀로 호텔 키우기] \\''" in rank_p and "#' + rec.code" in rank_p),
        'notes_v678': ("v: 'v6.7.8', latest: false" in m673_p) and ("v: 'v6.7.6', latest: false" in m673_p) and ('카피바라 온천' in m673_p) and ("v: 'v6.7.11', latest: false" in m673_p) and ("v: 'v6.7.12', latest: false" in m673_p) and ("v: 'v6.7.14', latest: true" in m673_p) and ("v: 'v6.7.13', latest: false" in m673_p) and ("v: 'v6.7.10', latest: false" in m673_p),
        'm664_capture_kept': all(t in m664_p for t in ['var M664_CAPTURE_BTN_ENABLED = true;', 'm664-capture-btn', "btn.setAttribute('tabindex', '-1')", "btn.setAttribute('aria-hidden', 'true')"]) and 'M664_CAPTURE_BTN_ENABLED' in html,
        'title_tokens_kept': all(t in html for t in ['m674EventBanner', 'm674AttInline', 'm671SaveNote', 'm674TitleBtn', 'm673NotesBtn', NOTE_TXT, 'm664PreviewBtn']),
        'flag_false': 'CITY_PUBLIC_ENABLED = false' in html,
        'promo_untouched': promo.exists() and promo.read_bytes() == (DATA / 'store_promo_screens.json').read_bytes(),
        'index_under_3_8m': idx_bytes < 3_800_000,
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m678_review_prompt_qa.py' in readme and 'M6.7.8' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m678_review_prompt_qa.py' in roadmap and 'M6.7.8' in roadmap,
        'docs_notes': ('M6.7.8' in notes) and ('tests/m678_review_prompt_qa.py' in notes) and ('S1' in notes) and ('S2' in notes) and ('S3' in notes) and ('S4' in notes),
    }
    scan = m663qa.clean_scan()
    (DATA / 'm678_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 23
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count'], 'index_bytes': idx_bytes}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']}, 'index_bytes': idx_bytes}


# =============================================================================
# S1 — 슬림 미니 카드: 2층 해금(f1) · 자동 닫힘 · 다시 안 보기 · 5층 완공(f4)
# =============================================================================
def scenario_s1_slim_card(b, URL, report):
    out = {}
    # ---------- A) 2층 해금 순간 → 슬림 카드 (새 복사본) ----------
    ctx, pg, errs = boot_title(b, URL, tag='m678s1a')
    pg.wait_for_timeout(250)
    # 타이틀: m678 새 버튼/배너 0 (투표 문구 보이는 버튼 0)
    t0 = pg.evaluate("""() => { const vis = [...document.querySelectorAll('#m34Intro button, #m34Intro a')].filter(e => {
        const c = getComputedStyle(e), r = e.getBoundingClientRect();
        return c.display !== 'none' && c.visibility !== 'hidden' && Number(c.opacity) > 0.01 && r.width > 2 && r.height > 2; });
      return { ids: vis.map(e => e.id), vote: vis.filter(e => (e.textContent || '').indexOf('투표') >= 0).length,
               m678: [...document.querySelectorAll('[id^="m678"]')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 2 && r.height > 2 && !e.hidden; }).length,
               introOpen: __HA_M34__.isIntroOpen() }; }""")
    print('[S1 title]', json.dumps(t0, ensure_ascii=False)[:400])
    assert_true(t0['introOpen'] is True and t0['vote'] == 0 and t0['m678'] == 0, ('S1: 타이틀에 새 투표 버튼/배너 0', t0))
    # 타이틀에서 2층 해금(타이틀에서는 카드 안 뜸)
    r_title = unlock(pg, 1)
    assert_true(r_title['r'].get('ok') is True and r_title['floors'][1] is True, ('S1: 타이틀에서 2층 해금', r_title))
    pg.wait_for_timeout(1200)
    ct = pg.evaluate("() => ({ card: __HA_M678__.card(), stats: __HA_M678__.stats(), ls: localStorage.getItem('ha_m678_review') })")
    assert_true(ct['card']['open'] is False and ct['stats']['shows'] == 0 and ct['ls'] is None, ('S1: 타이틀에서는 슬림 카드 0 (게임 화면에서만)', ct))

    # 게임 화면 진입 (2층은 이미 해금된 세이브 · 전환 없음 → 카드 0)
    enter_game(pg)
    pg.wait_for_timeout(700)
    g0 = pg.evaluate(CARD_JS)
    assert_true(g0['open'] is False and g0['stats']['shows'] == 0, ('S1: 이미 2층 열린 세이브 로드 · 카드 반복 노출 0', g0['stats']))
    assert_true(len(g0['visibleVote']) == 0, ('S1: 게임 화면에 새 투표 버튼 0 (평소 화면 깔끔)', g0['visibleVote']))
    ctx.close()

    # 새 복사본으로 실제 해금 순간 재현
    ctx, pg, errs = boot_title(b, URL, tag='m678s1b')
    enter_game(pg)
    pre = pg.evaluate(CARD_JS)
    assert_true(pre['open'] is False and pre['stats']['shows'] == 0 and len(pre['visibleVote']) == 0, ('S1: 해금 전 카드 0 · 새 버튼 0', pre['stats'], pre['visibleVote']))
    assert_true(pg.evaluate("() => __HA_M678__.anyModalOpen()") is False, ('S1: 해금 전 게임 화면 깨끗(다른 모달 0)', None))
    ru = unlock(pg, 1)
    assert_true(ru['r'].get('ok') is True and ru['floors'][1] is True, ('S1: 2층 해금', ru))
    c = wait_card(pg, 2500, True)
    t_shown = time.time()  # 카드가 뜬 직후부터 자동 닫힘까지 실측 (≈ 7초)
    st = pg.evaluate(CARD_JS)
    print('[S1 card 2F]', json.dumps({k: st[k] for k in ('open', 'kind', 'title', 'body', 'rect', 'h', 'w', 'z', 'role', 'centerHit', 'childCount', 'dimLike', 'topbar', 'dock', 'rail', 'stats')}, ensure_ascii=False)[:1100])
    assert_true(st['open'] is True and st['kind'] == 'f1' and st['hidden'] is False, ('S1: 2층 해금 → 슬림 카드 표시', st['open'], st['kind']))
    assert_true(st['title'] == T2 and st['body'] == BODY, ('S1: 2층 축하 문구 그대로', st['title'], st['body']))
    assert_true(st['voteTxt'] == '🗳️ 투표하기' and st['neverTxt'] == '다시 안 보기' and st['xBtn'] is True, ('S1: 투표하기·다시 안 보기·✕', st['voteTxt'], st['neverTxt']))
    # 별 5점·보상 강요 문구 0
    badw = [w for w in FORCE_WORDS if w in (st['text'] or '')]
    assert_true(not badw, ('S1: 별점 요구·보상 조건 문구 0건', badw, st['text']))
    # 슬림 토스트/미니 카드 (가운데 덮는 모달 아님 · 딤/블러 없음 · role=status)
    assert_true(st['role'] == 'status' and st['ariaModal'] is None, ('S1: role=status (모달 아님)', st['role'], st['ariaModal']))
    assert_true(st['pos'] == 'fixed' and st['display'] == 'flex' or st['display'] == 'block', ('S1: fixed 슬림 카드', st['pos'], st['display']))
    assert_true(st['backdrop'] in ('none', '') and st['filter'] in ('none', '') and st['dimLike'] == 0, ('S1: 배경 딤/블러 0', st['backdrop'], st['filter'], st['dimLike']))
    assert_true(st['childCount'] <= 6, ('S1: 슬림 마크업(자식 ≤ 6)', st['childCount']))
    assert_true(st['h'] <= 110 and st['w'] <= st['vw'] - 16 and st['w'] >= 340, ('S1: 슬림 카드 크기(높이 ≤110 · 좌우 여백)', st['w'], st['h']))
    assert_true(st['rect'][0] >= 8 and st['rect'][2] <= st['vw'] - 8 and st['rect'][1] >= 80 and st['rect'][3] <= st['vh'] - 80, ('S1: 화면 하단 여백 안', st['rect']))
    assert_true(st['centerHit'] is False and st['centerEl'] not in ('m678ReviewCard',), ('S1: 중앙 캔버스(192,412) 가리지 않음', st['centerHit'], st['centerEl']))
    assert_true(_ov(st['rect'], st['topbar']) == 0 and _ov(st['rect'], st['dock']) == 0, ('S1: 상단바·독 겹침 0px', st['rect'], st['topbar'], st['dock']))
    assert_true(_ov(st['rect'], st['rail']) == 0, ('S1: 층 전환 레일 겹침 0px', st['rect'], st['rail']))
    assert_true(st['rect'][3] <= st['dock'][1] and st['dock'][1] - st['rect'][3] <= 12, ('S1: 독 바로 위 하단 여백', st['rect'], st['dock']))
    assert_true(int(st['z']) < 80, ('S1: 모달(z≥80)보다 아래 레이어', st['z']))
    shot_card = str(TMP / 'm678_card_2f.png')
    pg.screenshot(path=shot_card)
    # 7초 자동 닫힘
    closed = None
    while time.time() - t_shown < 10.5:
        pg.wait_for_timeout(200)
        cc = pg.evaluate("() => ({ open: __HA_M678__.card().open, by: __HA_M678__.card().lastCloseBy, stats: __HA_M678__.stats() })")
        if not cc['open']:
            closed = cc
            break
    dt = round(time.time() - t_shown, 2)
    print('[S1 auto close]', json.dumps({'after_s': dt, 'closed': closed}, ensure_ascii=False)[:400])
    assert_true(closed is not None and closed['by'] == 'auto' and closed['stats']['autos'] == 1, ('S1: 약 7초 자동 닫힘', dt, closed))
    assert_true(6.3 <= dt <= 8.6, ('S1: 자동 닫힘 ≈ 7초 (5.5~8.6초)', dt))
    c2 = pg.evaluate(CARD_JS)
    assert_true(c2['hidden'] is True and c2['display'] == 'none', ('S1: 닫힌 뒤 display none', c2['hidden'], c2['display']))
    # 한 번 보면 다시 0 — 3·4·5층 해금(5F 전환)에도 재노출 없음
    for f in (2, 3, 4):
        unlock(pg, f)
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(1200)
    c3 = pg.evaluate(CARD_JS)
    assert_true(c3['open'] is False and c3['stats']['shows'] == 1, ('S1: 한 번 본 뒤 5층 완공에도 반복 노출 0', c3['stats']))
    assert_true(len(errs) == 0, ('S1: 콘솔 오류 0 (A)', errs[:4]))
    out['A_2f'] = {k: st[k] for k in ('open', 'kind', 'title', 'body', 'rect', 'h', 'w', 'z', 'role', 'centerHit', 'childCount', 'dimLike', 'topbar', 'dock', 'rail')}
    out['A_auto'] = {'after_s': dt, 'by': closed['by'] if closed else None}
    ctx.close()

    # ---------- B) 다른 모달 열려 있으면 그 위에 안 띄움 → 모달 닫힌 뒤에만 ----------
    ctx, pg, errs = boot_title(b, URL, tag='m678s1c')
    enter_game(pg)
    pg.evaluate("() => { __HA_M674__.open('game'); }")
    pg.wait_for_timeout(250)
    m_open = pg.evaluate("() => ({ rank: __HA_M674__.isOpen(), any: __HA_M678__.anyModalOpen() })")
    assert_true(m_open['rank'] is True and m_open['any'] is True, ('S1-B: 랭킹 모달 열림(다른 모달)', m_open))
    unlock(pg, 1)
    pg.wait_for_timeout(900)
    b1 = pg.evaluate("() => ({ card: __HA_M678__.card(), stats: __HA_M678__.stats() })")
    print('[S1-B modal skip]', json.dumps(b1, ensure_ascii=False)[:400])
    assert_true(b1['card']['open'] is False and b1['stats']['shows'] == 0 and b1['card']['pending'] == 'f1', ('S1-B: 다른 모달 위에 안 띄움(스킵)', b1))
    pg.evaluate("() => { __HA_M674__.close('qa'); }")
    cb = wait_card(pg, 2000, True)
    assert_true(cb['open'] is True and cb['kind'] == 'f1', ('S1-B: 모달이 닫힌 뒤에만 슬림 카드', cb))
    pg.click('#m678ReviewX')
    pg.wait_for_timeout(200)
    x1 = pg.evaluate("() => ({ card: __HA_M678__.card(), stats: __HA_M678__.stats() })")
    assert_true(x1['card']['open'] is False and x1['card']['lastCloseBy'] == 'x' and x1['stats']['xs'] == 1, ('S1-B: ✕ 닫기', x1))
    assert_true(x1['stats']['shows'] == 1, ('S1-B: ✕ 닫아도 그 1회로 끝', x1['stats']))
    assert_true(len(errs) == 0, ('S1: 콘솔 오류 0 (B)', errs[:4]))
    out['B_modal'] = {'while_modal': b1['card'], 'after_close': cb, 'x_close': x1['card']}
    ctx.close()

    # ---------- C) 다시 안 보기 → 영구 비표시 (reload · 재진입 · 2층 재해금에도 0) ----------
    ctx, pg, errs = boot_title(b, URL, tag='m678s1d')
    enter_game(pg)
    unlock(pg, 1)
    c = wait_card(pg, 2500, True)
    assert_true(c['open'] is True, ('S1-C: 카드 표시', c))
    pg.click('#m678ReviewNever')
    pg.wait_for_timeout(250)
    n1 = pg.evaluate("() => ({ card: __HA_M678__.card(), stats: __HA_M678__.stats(), state: __HA_M678__.state(), ls: localStorage.getItem('ha_m678_review') })")
    print('[S1-C never]', json.dumps(n1, ensure_ascii=False)[:500])
    assert_true(n1['card']['open'] is False and n1['stats']['nevers'] == 1 and int(n1['state'].get('never') or 0) == 1 and int(n1['state'].get('shown') or 0) == 1, ('S1-C: 다시 안 보기 → never=1', n1['state'], n1['stats']))
    pg.reload(wait_until='load')
    pg.wait_for_timeout(2000)
    pg.evaluate("() => { try { __HA_M49__.suppressPending(); } catch(e){} try { __HA_M46__.guide.ok(); } catch(e){} }")
    enter_game(pg)
    rl = pg.evaluate("() => ({ state: __HA_M678__.state(), keys: Object.keys(localStorage).filter(k => k.indexOf('m678') >= 0) })")
    assert_true(int(rl['state'].get('never') or 0) == 1 and rl['keys'] == [KEY], ('S1-C: reload 후에도 never=1 · 새 키는 ha_m678_review 1개뿐', rl))
    # 2층은 이미 열려 있음 → 3·4·5층 해금 전환에도 카드 0
    for f in (2, 3, 4):
        unlock(pg, f)
        pg.wait_for_timeout(150)
    pg.wait_for_timeout(1200)
    rl2 = pg.evaluate("() => ({ card: __HA_M678__.card(), stats: __HA_M678__.stats() })")
    assert_true(rl2['card']['open'] is False and rl2['stats']['shows'] == 0 and rl2['stats']['pendingSet'] == 0, ('S1-C: 다시 안 보기 후 재진입 → 미표시', rl2))
    assert_true(len(errs) == 0, ('S1: 콘솔 오류 0 (C)', errs[:4]))
    out['C_never'] = {'state': n1['state'], 'after_reload': rl2['card'], 'stats': rl2['stats']}
    ctx.close()

    # ---------- D) 5층 완공 순간(f4) → '🎉 5층 완공 축하해요!' ----------
    ctx, pg, errs = boot_title(b, URL, tag='m678s1e')
    pg.wait_for_timeout(200)
    for f in (1, 2, 3):  # 타이틀에서 미리 2~4층 해금 (타이틀에서는 카드 0)
        unlock(pg, f)
        pg.wait_for_timeout(80)
    pre_d = pg.evaluate("() => __HA_M678__.card()")
    assert_true(pre_d['open'] is False, ('S1-D: 타이틀에서 2~4층 해금 · 카드 0', pre_d))
    enter_game(pg)
    pg.wait_for_timeout(500)
    rd = unlock(pg, 4)
    assert_true(rd['r'].get('ok') is True and rd['floors'][4] is True, ('S1-D: 5층 해금(완공 순간)', rd))
    cd = wait_card(pg, 2500, True)
    st5 = pg.evaluate(CARD_JS)
    print('[S1 card 5F]', json.dumps({k: st5[k] for k in ('open', 'kind', 'title', 'body', 'rect', 'h')}, ensure_ascii=False)[:500])
    assert_true(st5['open'] is True and st5['kind'] == 'f4', ('S1-D: 5층 완공 순간 카드', st5['open'], st5['kind']))
    assert_true(st5['title'] == T5 and st5['body'] == BODY, ('S1-D: 5층 완공 축하 문구', st5['title'], st5['body']))
    assert_true(not [w for w in FORCE_WORDS if w in (st5['text'] or '')], ('S1-D: 별점·보상 강요 문구 0', st5['text']))
    shot_5f = str(TMP / 'm678_card_5f.png')
    pg.screenshot(path=shot_5f)
    assert_true(len(errs) == 0, ('S1: 콘솔 오류 0 (D)', errs[:4]))
    out['D_5f'] = {k: st5[k] for k in ('open', 'kind', 'title', 'body', 'rect', 'h')}
    out['shots'] = {'card_2f': shot_card, 'card_5f': shot_5f}
    ctx.close()
    report['S1'] = out


# =============================================================================
# S2 — 다음 업데이트 투표 (인게임 · 슬림 카드 [투표하기] → 투표 모달 → 원터치 복사)
# =============================================================================
VOTE_JS = r"""() => {
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left*10)/10, Math.round(r.top*10)/10, Math.round(r.right*10)/10, Math.round(r.bottom*10)/10]; };
  const m = document.getElementById('m678VoteModal'); const cs = m ? getComputedStyle(m) : null;
  const card = m ? m.querySelector('.m678v-card') : null;
  const opts = [...document.querySelectorAll('#m678VoteModal .m678v-opt')].map(e => ({ id: e.id, txt: e.textContent, on: /\bon\b/.test(e.className), aria: e.getAttribute('aria-pressed'), r: R(e) }));
  const toast = document.getElementById('m678Toast');
  return {
    open: __HA_M678__.isVoteOpen(), hidden: m ? m.hidden : null, display: cs ? cs.display : null, pos: cs ? cs.position : null, z: cs ? cs.zIndex : null,
    rect: R(m), cardRect: R(card), q: (document.getElementById('m678VoteQ') || {}).textContent || '',
    opts: opts, status: (document.getElementById('m678VoteStatus') || {}).textContent || '', statusCls: (document.getElementById('m678VoteStatus') || {}).className || '',
    toast: toast ? toast.textContent : '', toastHidden: toast ? toast.hidden : null,
    voteFrom: window.__HA_M678__._M.voteFrom, lastVote: __HA_M678__.lastVote(), stats: __HA_M678__.stats(),
    ls: localStorage.getItem('ha_m678_review'), keys678: Object.keys(localStorage).filter(k => k.indexOf('m678') >= 0), vw: innerWidth, vh: innerHeight
  };
}"""


def read_clip(pg):
    return pg.evaluate("() => new Promise(async res => { let c = null; try { c = await navigator.clipboard.readText(); } catch(e) { c = 'ERR:' + e.message; } res(c); })")


def scenario_s2_vote(b, URL, report):
    out = {}
    ctx, pg, errs = boot_title(b, URL, tag='m678s2')
    enter_game(pg)
    unlock(pg, 1)
    c = wait_card(pg, 2500, True)
    assert_true(c['open'] is True, ('S2: 슬림 카드 표시', c))
    # 슬림 카드 [🗳️ 투표하기] → 투표 모달
    pg.click('#m678ReviewVote')
    pg.wait_for_timeout(250)
    v = pg.evaluate(VOTE_JS)
    print('[S2 vote open]', json.dumps({k: v[k] for k in ('open', 'display', 'z', 'rect', 'cardRect', 'q', 'voteFrom')} | {'opts': [o['txt'] for o in v['opts']]}, ensure_ascii=False)[:900])
    assert_true(v['open'] is True and v['hidden'] is False and v['display'] == 'flex', ('S2: 투표 모달 열림', v['open'], v['display']))
    assert_true(v['pos'] == 'fixed' and v['rect'] == [0, 0, VW, VH], ('S2: fixed inset 0', v['rect']))
    assert_true(int(v['z']) >= 10000, ('S2: z-index ≥ 10000', v['z']))
    assert_true(v['voteFrom'] == 'card', ('S2: 슬림 카드에서 열림', v['voteFrom']))
    assert_true(pg.evaluate("() => __HA_M678__.card().open") is False, ('S2: 투표를 열면 슬림 카드는 닫힘', None))
    assert_true(v['q'] == Q, ('S2: 질문 문구', v['q']))
    assert_true([o['txt'] for o in v['opts']] == OPTS, ('S2: 선택지 3개 문구', [o['txt'] for o in v['opts']]))
    cr = v['cardRect']
    assert_true(cr[0] >= 0 and cr[1] >= 0 and cr[2] <= VW and cr[3] <= VH, ('S2: 모달 카드 화면 안', cr))
    assert_true(all(o['r'][0] >= cr[0] and o['r'][2] <= cr[2] for o in v['opts']), ('S2: 선택지 카드 안', [o['r'] for o in v['opts']]))
    assert_true(all(o['on'] is False and o['aria'] == 'false' for o in v['opts']), ('S2: 처음엔 선택 0', v['opts']))

    # 1번 탭 → 클립보드 + 토스트 + 하이라이트
    pg.click('#m678VoteOpt1')
    pg.wait_for_timeout(450)
    v1 = pg.evaluate(VOTE_JS)
    clip1 = read_clip(pg)
    print('[S2 vote 1]', json.dumps({'clip': clip1, 'status': v1['status'], 'toast': v1['toast'], 'lastVote': v1['lastVote'], 'on': [o['on'] for o in v1['opts']], 'ls': v1['ls']}, ensure_ascii=False)[:900])
    assert_true(clip1 == VOTE_TXT[1] == pg.evaluate("() => __HA_M678__.voteText(1)"), ('S2: 1번 클립보드 문구 일치', clip1))
    assert_true(v1['status'] == VOTE_MSG[1] and v1['toast'] == VOTE_MSG[1] and v1['toastHidden'] is False, ('S2: 1번 토스트 문구', v1['status'], v1['toast'], v1['toastHidden']))
    assert_true(v1['lastVote'] and v1['lastVote']['n'] == 1 and v1['lastVote']['copied'] is True and v1['lastVote']['text'] == VOTE_TXT[1] and v1['lastVote']['msg'] == VOTE_MSG[1], ('S2: lastVote 기록', v1['lastVote']))
    assert_true(v1['opts'][0]['on'] is True and v1['opts'][0]['aria'] == 'true' and v1['opts'][1]['on'] is False and v1['opts'][2]['on'] is False, ('S2: 1번 선택 하이라이트', [o['on'] for o in v1['opts']]))
    assert_true(v1['stats']['voteCopyOk'] == 1 and v1['stats']['voteCopyFail'] == 0 and v1['stats']['voteClicks'] == 1, ('S2: 복사 성공 통계', v1['stats']))
    assert_true('vote' in json.loads(v1['ls']) and json.loads(v1['ls'])['vote'] == 1 and v1['keys678'] == [KEY], ('S2: ha_m678_review 1개 키에 선택 저장', v1['ls'], v1['keys678']))
    shot_vote1 = str(TMP / 'm678_vote_1.png')
    pg.screenshot(path=shot_vote1)

    # 3번 탭 → 문구·하이라이트 이동
    pg.click('#m678VoteOpt3')
    pg.wait_for_timeout(450)
    v3 = pg.evaluate(VOTE_JS); clip3 = read_clip(pg)
    print('[S2 vote 3]', json.dumps({'clip': clip3, 'status': v3['status'], 'on': [o['on'] for o in v3['opts']]}, ensure_ascii=False)[:500])
    assert_true(clip3 == VOTE_TXT[3] and v3['status'] == VOTE_MSG[3] and v3['toast'] == VOTE_MSG[3], ('S2: 3번 클립보드·토스트 문구', clip3, v3['status']))
    assert_true(v3['opts'][2]['on'] is True and v3['opts'][0]['on'] is False and v3['opts'][2]['aria'] == 'true', ('S2: 3번 선택 하이라이트', [o['on'] for o in v3['opts']]))
    assert_true(json.loads(v3['ls'])['vote'] == 3, ('S2: 선택 상태 저장(3)', v3['ls']))
    shot_vote3 = str(TMP / 'm678_vote_3.png')
    pg.screenshot(path=shot_vote3)

    # 2번 탭 → 문구
    pg.click('#m678VoteOpt2')
    pg.wait_for_timeout(450)
    v2 = pg.evaluate(VOTE_JS); clip2 = read_clip(pg)
    assert_true(clip2 == VOTE_TXT[2] and v2['status'] == VOTE_MSG[2] and v2['toast'] == VOTE_MSG[2] and v2['opts'][1]['on'] is True, ('S2: 2번 클립보드·토스트 문구', clip2, v2['status'], [o['on'] for o in v2['opts']]))
    assert_true(v2['stats']['voteCopyOk'] == 3, ('S2: 3번 모두 복사 성공', v2['stats']))
    # 토스트 자동 숨김 (2.6초)
    pg.wait_for_timeout(2900)
    th = pg.evaluate("() => { const t = document.getElementById('m678Toast'); return { hidden: t.hidden, txt: t.textContent }; }")
    assert_true(th['hidden'] is True, ('S2: 토스트 2.6초 뒤 자동 숨김', th))

    # 닫기: 버튼 · 배경 · Escape · 다시 열면 선택 상태 유지
    pg.click('#m678VoteClose')
    pg.wait_for_timeout(150)
    c1 = pg.evaluate("() => ({ open: __HA_M678__.isVoteOpen(), hidden: document.getElementById('m678VoteModal').hidden, by: __HA_M678__.lastVoteCloseBy(), bg: !!window.__HA_M678__._M.voteOpen })")
    assert_true(c1['open'] is False and c1['hidden'] is True, ('S2: [닫기] 버튼', c1))
    pg.evaluate("() => __HA_M678__.openVote('qa')")
    pg.wait_for_timeout(200)
    v_re = pg.evaluate(VOTE_JS)
    assert_true(v_re['open'] is True and v_re['opts'][1]['on'] is True and v_re['opts'][0]['on'] is False, ('S2: 다시 열면 선택 상태(2번) 유지', [o['on'] for o in v_re['opts']]))
    pg.mouse.click(6, 420)
    pg.wait_for_timeout(150)
    c2 = pg.evaluate("() => ({ open: __HA_M678__.isVoteOpen(), by: __HA_M678__.lastVoteCloseBy() })")
    assert_true(c2['open'] is False and c2['by'] == 'backdrop', ('S2: 배경 탭 닫기', c2))
    pg.evaluate("() => __HA_M678__.openVote('qa')")
    pg.wait_for_timeout(150)
    pg.keyboard.press('Escape')
    pg.wait_for_timeout(150)
    c3 = pg.evaluate("() => ({ open: __HA_M678__.isVoteOpen(), by: __HA_M678__.lastVoteCloseBy() })")
    assert_true(c3['open'] is False and c3['by'] == 'escape', ('S2: Escape 닫기', c3))
    assert_true(len(errs) == 0, ('S2: 콘솔 오류 0', errs[:4]))
    out = {'open': {k: v[k] for k in ('open', 'display', 'z', 'rect', 'cardRect', 'q', 'voteFrom')}, 'opts': [o['txt'] for o in v['opts']],
           'copies': {str(n): {'clip': c, 'toast': VOTE_MSG[n]} for n, c in ((1, clip1), (2, clip2), (3, clip3))},
           'stats': v2['stats'], 'close': {'button': c1['open'], 'backdrop': c2, 'escape': c3}, 'reopen_highlight': [o['on'] for o in v_re['opts']],
           'shots': {'vote1': shot_vote1, 'vote3': shot_vote3}}
    report['S2'] = out
    ctx.close()


# =============================================================================
# S3 — 🏆 랭킹/인증: 댓글 자랑 CTA + [문구 복사] 완료 토스트 + 하단 투표 진입
# =============================================================================
RANK_JS = r"""() => {
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left*10)/10, Math.round(r.top*10)/10, Math.round(r.right*10)/10, Math.round(r.bottom*10)/10]; };
  const q = s => document.querySelector(s);
  const cta = q('#m674StoreCta'), cb = q('#m674CopyBtn'), btns = q('#m674RankModal .m674-btns'), st = q('#m674CopyStatus');
  const votes = [...document.querySelectorAll('button, a')].filter(e => {
    if (!e.textContent || e.textContent.indexOf('투표') < 0) return false;
    const c = getComputedStyle(e), r = e.getBoundingClientRect();
    return c.display !== 'none' && c.visibility !== 'hidden' && Number(c.opacity) > 0.01 && r.width > 2 && r.height > 2 && r.right > 0 && r.left < innerWidth && r.bottom > 0 && r.top < innerHeight;
  }).map(e => ({ id: e.id, txt: (e.textContent || '').trim() }));
  return {
    rankOpen: __HA_M674__.isOpen(), modalHidden: q('#m674RankModal').hidden,
    ctaExists: !!cta, ctaText: cta ? cta.textContent : '', ctaRect: R(cta), ctaScrollW: cta ? cta.scrollWidth : null, ctaClientW: cta ? cta.clientWidth : null,
    ctaDisplay: cta ? getComputedStyle(cta).display : null, ctaFS: cta ? getComputedStyle(cta).fontSize : null, ctaColor: cta ? getComputedStyle(cta).color : null,
    btnsRect: R(btns), copyRect: R(cb), statusRect: R(st), statusText: st ? st.textContent : '', statusCls: st ? st.className : '',
    voteBtn: q('#m674VoteBtn') ? { txt: q('#m674VoteBtn').textContent, rect: R(q('#m674VoteBtn')), hidden: q('#m674VoteBtn').hidden, h: q('#m674VoteBtn').getBoundingClientRect().height } : null,
    closeRect: R(q('#m674RankClose')), cardRect: R(q('#m674RankModal .m674-card')), bodyRect: R(q('#m674RankBody')),
    visibleVoteOutsideRank: votes.filter(v => v.id !== 'm674VoteBtn'),
    vw: innerWidth, vh: innerHeight, stats: __HA_M674__.stats()
  };
}"""


def scenario_s3_rank(b, URL, report):
    out = {}
    ctx, pg, errs = boot_title(b, URL, tag='m678s3')
    pg.wait_for_timeout(250)
    # 타이틀에서 투표 문구 보이는 버튼 0 (새 진입 버튼 없음)
    t0 = pg.evaluate("""() => [...document.querySelectorAll('#m34Intro button, #m34Intro a')].filter(e => {
        const c = getComputedStyle(e), r = e.getBoundingClientRect();
        return c.display !== 'none' && c.visibility !== 'hidden' && Number(c.opacity) > 0.01 && r.width > 2 && r.height > 2 && (e.textContent || '').indexOf('투표') >= 0; }).length""")
    assert_true(t0 == 0, ('S3: 타이틀에 새 투표 버튼 0', t0))
    # 🏆 랭킹/인증 모달 열기 (타이틀 칩)
    pg.click('#m674TitleBtn')
    pg.wait_for_timeout(500)
    pg.evaluate("() => { const b = document.getElementById('m674RankBody'); b.scrollTop = b.scrollHeight; }")
    pg.wait_for_timeout(350)
    r = pg.evaluate(RANK_JS)
    print('[S3 rank]', json.dumps({k: r[k] for k in ('rankOpen', 'ctaText', 'ctaRect', 'btnsRect', 'copyRect', 'voteBtn', 'closeRect', 'cardRect')}, ensure_ascii=False)[:1100])
    assert_true(r['rankOpen'] is True and r['modalHidden'] is False, ('S3: 랭킹/인증 모달 열림', r['rankOpen']))
    # CTA 한 줄 — [문구 복사] 바로 근처 · 잘림 0
    assert_true(r['ctaExists'] is True and r['ctaDisplay'] != 'none' and CTA in r['ctaText'], ('S3: 스토어 댓글 자랑 한 줄 안내', r['ctaText']))
    assert_true(r['ctaScrollW'] <= r['ctaClientW'] + 1, ('S3: CTA 한 줄 잘림 0', r['ctaScrollW'], r['ctaClientW']))
    assert_true(r['ctaRect'][1] >= r['btnsRect'][3] - 2 and r['ctaRect'][1] - r['btnsRect'][3] <= 12, ('S3: [문구 복사] 버튼 바로 아래', r['ctaRect'], r['btnsRect']))
    assert_true(r['copyRect'][3] <= r['ctaRect'][1] + 1 and r['ctaRect'][3] <= r['cardRect'][3], ('S3: CTA 위치(버튼 아래 · 카드 안)', r['copyRect'], r['ctaRect'], r['cardRect']))
    # 모달 하단 투표 버튼 — 본문 아래 · 닫기 버튼 위 · 카드 안
    vb = r['voteBtn']
    assert_true(vb is not None and vb['hidden'] is False and '다음 업데이트 투표하기' in vb['txt'], ('S3: 모달 하단 투표 버튼', vb))
    assert_true(vb['rect'][1] >= r['bodyRect'][3] - 1 and r['closeRect'][1] >= vb['rect'][3] - 1, ('S3: 투표 버튼 = 본문 아래·닫기 위 (모달 하단)', vb['rect'], r['bodyRect'], r['closeRect']))
    assert_true(vb['rect'][0] >= r['cardRect'][0] and vb['rect'][2] <= r['cardRect'][2] and vb['rect'][3] <= r['cardRect'][3] and vb['rect'][3] <= r['vh'], ('S3: 투표 버튼 카드/화면 안', vb['rect'], r['cardRect']))
    assert_true(vb['h'] >= 34, ('S3: 투표 버튼 터치 높이', vb['h']))
    # [문구 복사] → 상태 문구 · 클립보드 = 문구 (체크섬 · 링크 0 · 개인정보 0)
    pg.click('#m674CopyBtn')
    pg.wait_for_timeout(500)
    r2 = pg.evaluate(RANK_JS)
    clip = read_clip(pg)
    sent = pg.evaluate("() => __HA_M674__.sentence()")
    print('[S3 copy]', json.dumps({'status': r2['statusText'], 'clip': (clip or '')[:140]}, ensure_ascii=False)[:500])
    assert_true(r2['statusText'] == COPY_DONE, ('S3: 복사 완료 문구 친절하게', r2['statusText']))
    assert_true(clip == sent, ('S3: 클립보드 = 인증 문구', (clip or '')[:80], sent[:80]))
    assert_true(re.search(r'#[0-9A-F]{4}$', sent or '') is not None, ('S3: 체크섬 #XXXX 유지', sent))
    assert_true('http' not in (sent or '') and 'www.' not in (sent or ''), ('S3: 링크 남발 0', sent))
    assert_true(sent.count('🏆') == 1 and sent.count('\n') == 0, ('S3: 깔끔한 한 줄 문구', sent))
    for rx in (r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', r'(?<!\\d)01[016789][-.\\s]?\\d{3,4}[-.\\s]?\\d{4}(?!\\d)', r'강\\s*동\\s*명', r'동\\s*명'):
        assert_true(not re.search(rx, sent or ''), ('S3: 복사 문구 개인정보 0', rx, sent))
    shot_cert = str(TMP / 'm678_rank_cta_toast.png')
    pg.screenshot(path=shot_cert)

    # 모달 하단 [🗳️ 다음 업데이트 투표하기] → 랭킹 모달 닫힘 + 투표 모달 열림
    pg.click('#m674VoteBtn')
    pg.wait_for_timeout(350)
    v = pg.evaluate(VOTE_JS)
    rk = pg.evaluate("() => ({ rankOpen: __HA_M674__.isOpen(), rankHidden: document.getElementById('m674RankModal').hidden, by: __HA_M674__.lastCloseBy() })")
    print('[S3 vote from rank]', json.dumps({'voteOpen': v['open'], 'q': v['q'], 'voteFrom': v['voteFrom'], 'rank': rk}, ensure_ascii=False)[:500])
    assert_true(v['open'] is True and v['display'] == 'flex' and v['q'] == Q and [o['txt'] for o in v['opts']] == OPTS, ('S3: 랭킹 모달 하단 → 투표 모달', v['open'], v['q']))
    assert_true(v['voteFrom'] == 'rank' and rk['rankOpen'] is False and rk['rankHidden'] is True, ('S3: 랭킹 모달은 닫히고 투표 모달만', v['voteFrom'], rk))
    shot_rank_vote = str(TMP / 'm678_vote_from_rank.png')
    pg.screenshot(path=shot_rank_vote)
    # 투표 → 복사 → 닫기 → 랭킹 모달로 돌아오지 않음(깔끔)
    pg.click('#m678VoteOpt1')
    pg.wait_for_timeout(450)
    clip_v = read_clip(pg)
    sv = pg.evaluate(VOTE_JS)
    assert_true(clip_v == VOTE_TXT[1] and sv['status'] == VOTE_MSG[1] and sv['toast'] == VOTE_MSG[1], ('S3: 랭킹 경유 투표도 동일 복사·토스트', clip_v, sv['status']))
    shot_rank_vote = str(TMP / 'm678_vote_from_rank.png')
    pg.screenshot(path=shot_rank_vote)
    pg.click('#m678VoteClose')
    pg.wait_for_timeout(200)
    close = pg.evaluate("() => ({ vote: __HA_M678__.isVoteOpen(), rank: __HA_M674__.isOpen(), keys678: Object.keys(localStorage).filter(k => k.indexOf('m678') >= 0) })")
    assert_true(close['vote'] is False and close['rank'] is False, ('S3: 투표 닫기 후 게임/타이틀 화면', close))
    assert_true(close['keys678'] == [KEY], ('S3: 새 저장 키는 ha_m678_review 1개만', close['keys678']))
    assert_true(len(errs) == 0, ('S3: 콘솔 오류 0', errs[:4]))
    out = {'cta': {'text': r['ctaText'].strip(), 'rect': r['ctaRect'], 'btns': r['btnsRect'], 'copy': r['copyRect'], 'fs': r['ctaFS']},
           'copy': {'status': r2['statusText'], 'clip': clip, 'sentence': sent},
           'voteBtn': vb, 'from_rank': {'voteOpen': v['open'], 'q': v['q'], 'opts': [o['txt'] for o in v['opts']], 'voteFrom': v['voteFrom'], 'rankClosed': rk},
           'vote_copy': {'clip': clip_v, 'status': sv['status']}, 'shots': {'cert': shot_cert, 'rank_vote': shot_rank_vote}}
    report['S3'] = out
    ctx.close()


# =============================================================================
# S4 — 384×824 타이틀 무손상 · 384×369 · 스크린샷 2장 합성
# =============================================================================
TITLE_JS = r"""() => {
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left*10)/10, Math.round(r.top*10)/10, Math.round(r.right*10)/10, Math.round(r.bottom*10)/10]; };
  const q = s => document.querySelector(s);
  const card = q('#m34Intro .m34-intro-card');
  const b664 = q('#m664PreviewBtn');
  const br = b664 ? b664.getBoundingClientRect() : null;
  const prevVisible = [...document.querySelectorAll('#m34Intro button, #m34Intro a')].filter(e => {
    if ((e.textContent || '').indexOf('게임 미리보기') < 0) return false;
    const c = getComputedStyle(e), r = e.getBoundingClientRect();
    return c.display !== 'none' && c.visibility !== 'hidden' && Number(c.opacity) > 0.01 && r.width > 2 && r.height > 2 && r.right > 0 && r.left < innerWidth && r.bottom > 0 && r.top < innerHeight;
  }).length;
  const visBtns = [...document.querySelectorAll('#m34Intro button, #m34Intro a')].filter(e => {
    const c = getComputedStyle(e), r = e.getBoundingClientRect();
    return c.display !== 'none' && c.visibility !== 'hidden' && Number(c.opacity) > 0.01 && r.width > 2 && r.height > 2 && r.right > 0 && r.left < innerWidth && r.bottom > 0 && r.top < innerHeight;
  });
  return {
    introOpen: __HA_M34__.isIntroOpen(), build: (window.__HA_DIAG__ || {}).build || null, vw: innerWidth, vh: innerHeight,
    card: R(card), cardScroll: [card.scrollHeight, card.clientHeight],
    banner: R(q('#m674EventBanner')), bannerTxt: q('#m674EventBanner') ? q('#m674EventBanner').innerText.replace(/\s+/g, ' ').trim() : '',
    inline: R(q('#m674AttInline')), headTxt: (q('#m674AttInline .m674a-inline-ttl') || {}).textContent || '',
    weekTxt: (q('#m674InWeek') || {}).textContent || '', cells: document.querySelectorAll('#m674AttInline .m674a-cell').length,
    note: R(q('#m671SaveNote')), noteTxt: (q('#m671SaveNote') || {}).textContent || '',
    rankText: (q('#m674TitleBtn') || {}).textContent || '', notesText: (q('#m673NotesBtn') || {}).textContent || '',
    studio: R(q('.m34-studio')), title: R(q('.m34-title')), copy: R(q('.m34-copy')), slotbox: R(q('.m34-slotbox')), start: R(q('#m34StartBtn')), cr: R(q('.m34-copyright')),
    btn664: b664 ? { rect: R(b664), w: br.width, h: br.height, inVp: (br.right > 0 && br.left < innerWidth && br.bottom > 0 && br.top < innerHeight), opacity: getComputedStyle(b664).opacity, pe: getComputedStyle(b664).pointerEvents, visibility: getComputedStyle(b664).visibility, display: getComputedStyle(b664).display, tabindex: b664.getAttribute('tabindex'), ariaHidden: b664.getAttribute('aria-hidden'), parent: b664.parentElement ? (b664.parentElement.className || b664.parentElement.id) : null } : null,
    prevVisible: prevVisible,
    voteBtns: visBtns.filter(e => (e.textContent || '').indexOf('투표') >= 0).length,
    m678Visible: [...document.querySelectorAll('[id^="m678"]')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 2 && r.height > 2 && !e.hidden && getComputedStyle(e).display !== 'none' && Number(getComputedStyle(e).opacity) > 0.01; }).length,
    cityPublic: window.__HA_M67__ ? __HA_M67__.cityPublic() : null,
    docScroll: [document.documentElement.scrollWidth, document.documentElement.scrollHeight]
  };
}"""


def scenario_s4_layout(b, URL, report):
    out = {}
    # ---------- 타이틀 384×824 무손상 ----------
    ctx, pg, errs = boot_title(b, URL, tag='m678s4')
    pg.wait_for_timeout(300)
    t = pg.evaluate(TITLE_JS)
    print('[S4 title]', json.dumps({k: t[k] for k in ('build', 'card', 'cardScroll', 'bannerTxt', 'headTxt', 'weekTxt', 'cells', 'noteTxt', 'rankText', 'notesText', 'prevVisible', 'voteBtns', 'm678Visible', 'btn664', 'cityPublic', 'docScroll')}, ensure_ascii=False)[:1400])
    assert_true(t['introOpen'] is True and t['build'] == BUILD, ('S4: 타이틀 · BUILD', t['build']))
    assert_true(t['cardScroll'][0] <= t['cardScroll'][1] + 1 and t['card'][1] >= 0 and t['card'][3] <= t['vh'], ('S4: 384×824 카드 스크롤 0', t['cardScroll'], t['card']))
    assert_true(t['docScroll'] == [t['vw'], t['vh']], ('S4: 페이지 스크롤·가로 넘침 0', t['docScroll']))
    assert_true(t['banner'] is not None and 'EVENT' in t['bannerTxt'], ('S4: 🎉 EVENT 배너 유지', t['bannerTxt']))
    assert_true(t['banner'][3] <= t['inline'][1] + 0.5 and t['inline'][1] - t['banner'][3] <= 12, ('S4: EVENT 배너가 출석판 바로 위', t['banner'], t['inline']))
    assert_true(t['headTxt'] == '🎁 주간 출석 도장' and t['cells'] == 8 and t['weekTxt'] == '1주차 · 0/7일', ('S4: 인라인 7일 출석판 유지', t['headTxt'], t['cells'], t['weekTxt']))
    assert_true(t['noteTxt'] == NOTE_TXT, ('S4: 저장 안내 유지', t['noteTxt']))
    assert_true(t['rankText'] == '🏆 랭킹/인증' and t['notesText'] == '🆕 업데이트 소식', ('S4: 칩 2종 유지', t['rankText'], t['notesText']))
    for k in ('studio', 'title', 'copy', 'slotbox', 'start', 'banner', 'note', 'cr'):
        assert_true(_ov(t['inline'], t[k]) == 0, ('S4: 출석판 ↔ ' + k + ' 겹침 0px', t['inline'], t[k]))
    # M6.7.7 숨김 캡처 버튼 유지 (화면 0px · 포커스 불가 · 보이는 버튼 0)
    bn = t['btn664']
    assert_true(bn is not None and bn['w'] == 1 and bn['h'] == 1 and bn['inVp'] is False and bn['opacity'] == '0' and bn['pe'] == 'none' and bn['tabindex'] == '-1' and bn['ariaHidden'] == 'true' and bn['parent'] == 'm34-intro-card', ('S4: #m664PreviewBtn 숨김 캡처 버튼 유지', bn))
    assert_true(t['prevVisible'] == 0, ('S4: 보이는 게임 미리보기 버튼 0', t['prevVisible']))
    assert_true(t['voteBtns'] == 0 and t['m678Visible'] == 0, ('S4: 타이틀에 투표/새 버튼 0', t['voteBtns'], t['m678Visible']))
    assert_true(t['cityPublic'] is False, ('S4: CITY_PUBLIC_ENABLED=false', t['cityPublic']))
    assert_true(len(errs) == 0, ('S4: 콘솔 오류 0 (title)', errs[:4]))
    shot_title = str(TMP / 'm678_title_intact.png')
    pg.screenshot(path=shot_title)
    out['title'] = {k: t[k] for k in ('build', 'cardScroll', 'bannerTxt', 'headTxt', 'weekTxt', 'cells', 'noteTxt', 'rankText', 'notesText', 'prevVisible', 'voteBtns', 'm678Visible', 'cityPublic')}
    ctx.close()

    # ---------- 384×369 짧은 화면: 슬림 카드 · 투표 모달 화면 안 ----------
    ctx, pg, errs = boot_title(b, URL, 384, 369, tag='m678s4s')
    enter_game(pg, wait_att=2200)
    unlock(pg, 1)
    c = wait_card(pg, 2500, True)
    st = pg.evaluate(CARD_JS)
    print('[S4 short card]', json.dumps({k: st[k] for k in ('open', 'rect', 'h', 'dock', 'topbar', 'vh', 'vw')}, ensure_ascii=False)[:500])
    assert_true(st['open'] is True, ('S4: 384×369 슬림 카드 표시', st['open']))
    assert_true(st['rect'][0] >= 0 and st['rect'][1] >= 0 and st['rect'][2] <= st['vw'] and st['rect'][3] <= st['vh'], ('S4: 384×369 카드 화면 안', st['rect'], st['vw'], st['vh']))
    assert_true(_ov(st['rect'], st['topbar']) == 0 and _ov(st['rect'], st['dock']) == 0, ('S4: 384×369 상단바·독 겹침 0px', st['rect'], st['topbar'], st['dock']))
    pg.click('#m678ReviewVote')
    pg.wait_for_timeout(300)
    v = pg.evaluate(VOTE_JS)
    print('[S4 short vote]', json.dumps({'open': v['open'], 'cardRect': v['cardRect'], 'vh': v['vh'], 'vw': v['vw']}, ensure_ascii=False)[:400])
    assert_true(v['open'] is True, ('S4: 384×369 투표 모달 열림', v['open']))
    cr = v['cardRect']
    assert_true(cr[0] >= 0 and cr[1] >= 0 and cr[2] <= 384 and cr[3] <= 369, ('S4: 384×369 투표 모달 카드 화면 안', cr))
    assert_true(all(o['r'][1] >= cr[1] and o['r'][3] <= cr[3] for o in v['opts']), ('S4: 384×369 선택지 잘림 0', [o['r'] for o in v['opts']], cr))
    assert_true(len(errs) == 0, ('S4: 콘솔 오류 0 (short)', errs[:4]))
    out['short'] = {'card': st['rect'], 'voteCard': cr}
    ctx.close()

    # ---------- 스크린샷 2장 ----------
    shot_card = str(TMP / 'm678_card_2f.png')
    shot_vote = str(TMP / 'm678_vote_1.png')
    shot_cert = str(TMP / 'm678_rank_cta_toast.png')
    shot_rank_vote = str(TMP / 'm678_vote_from_rank.png')
    for p in (shot_card, shot_vote, shot_cert, shot_rank_vote):
        assert_true(Path(p).exists() and Path(p).stat().st_size > 20000, ('S4: 스크린샷 원본 존재', p))
    p1 = SHOTS / 'm678_review_and_vote_modal.png'
    m663qa.compose([shot_card, shot_vote],
                   'M6.7.8 💬 댓글·한줄평 유도 3종 세트 — 슬림 미니 카드 & 다음 업데이트 투표 — 나홀로 호텔 키우기',
                   '2층 오픈·5층 완공 순간 하단 여백 슬림 카드(자동 닫힘 7초 · ✕ · 다시 안 보기 · 투표하기) → 투표 1/2/3 탭 → 클립보드 복사 + 토스트',
                   ['2층 해금 → 하단 슬림 카드 (딤 0 · 중앙 안 가림 · 7초 자동 닫힘)',
                    '1번 탭 → "1번 카피바라 온천" 복사 + 토스트 + 선택 하이라이트'],
                   f'BUILD={BUILD} · tests/m678_review_prompt_qa.py · 384×824 · 별 5점 요구/보상 조건 0 · 2층·5층 중 딱 1회 · 새 키 ha_m678_review 1개',
                   p1, panel_w=300)
    p2 = SHOTS / 'm678_ranking_comment_cta.png'
    m663qa.compose([shot_cert, shot_rank_vote],
                   'M6.7.8 🏆 랭킹/인증 — 인증 카드 문구를 스토어 댓글에 붙여넣어 자랑해 보세요! + 모달 하단 다음 업데이트 투표',
                   '[📋 문구 복사] 바로 아래 한 줄 안내 → 복사 완료 문구 → 모달 하단 [🗳️ 다음 업데이트 투표하기] → 투표 모달',
                   ['[📋 문구 복사] 아래 댓글 자랑 CTA · 복사 완료 문구',
                    '모달 하단 [🗳️ 다음 업데이트 투표하기] → 투표 1/2/3'],
                   f'BUILD={BUILD} · tests/m678_review_prompt_qa.py · 384×824 · 체크섬 #XXXX 유지 · 링크 0 · 개인정보 0',
                   p2, panel_w=300)
    out['screenshots'] = {'review_and_vote_modal': str(p1), 'ranking_comment_cta': str(p2)}
    out['siz'] = {p1.name: p1.stat().st_size, p2.name: p2.stat().st_size}
    print('[S4 screenshots]', json.dumps(out['screenshots'], ensure_ascii=False))
    report['S4'] = out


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
            for name, fn in (('S1', scenario_s1_slim_card), ('S2', scenario_s2_vote), ('S3', scenario_s3_rank), ('S4', scenario_s4_layout)):
                t0 = time.time()
                try:
                    fn(b, URL, report)
                    print(f'[{name}] PASS ({time.time() - t0:.1f}s)', flush=True)
                except Exception as e:
                    ok = False
                    report[name + '_ERROR'] = str(e)[:1800]
                    print(f'[{name}] FAIL:', str(e)[:1400], flush=True)
                finally:
                    (DATA / 'm678_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
            b.close()
        srv.shutdown()
    except Exception as e:
        ok = False
        print('[FATAL]', str(e)[:1500])
    print('=== M6.7.9 QA', 'ALL PASS' if ok else 'FAILED', '===')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
