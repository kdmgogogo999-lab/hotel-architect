#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.6 QA — 「나홀로 호텔 키우기」 ✨ 1호점 '1일차' 배지 교체 + 💰 출석 보상 즉시 잔액 동기화

  동명님 #18348: "1호점 달력으로 하지 말고 1일차로 하는 거 아니야?"
    → Android/Chrome 노토 이모지 달력 글리프(July 17)가 크게 그려져 날짜로 오해되던 문제
  셋톡 P2 #621(뮤즈)·#622(GPT): 출석 보상 +1,000원 직후 타이틀 호텔 슬롯 카드 잔액이
    reload 전까지 옛 금액으로 남아 HUD 와 어긋나던 문제
  동명님 추가 확인 #18366: "7일차 되면 다시 1일차로 다시 리셋"

  S0  정적: BUILD=M6.7.6 · m674_attendance.js 내 📅 0건 · 커스텀 배지/동기화 토큰 ·
      __HA_M34__.refreshIntro · v6.7.6 소식(최신) · 클린 스캔 23파일 0건 · CITY_PUBLIC_ENABLED=false
  S1  타이틀 384×824: 출석판 헤더 🎁 주간 출석 도장 · 8번째 요약 칸 `1주차` / `7일 완주`
      커스텀 텍스트 배지(이모지 0) · 📅 0건 · 겹침 0px · 잘림 0px · 카드 스크롤 없음 ·
      스크린샷 screenshots/m676_title_no_july17.png
  S2  확인 모달: `1일차` / `DAY 1` 커스텀 둥근 배지 + 도장(체크) 아이콘 · 📅 0건 · 3초 유지 ·
      스크린샷 screenshots/m676_confirm_day1_badge.png → [적용하기] 직후 reload 없이
      HUD(#moneyPill)와 호텔 슬롯 카드 잔액이 동시에 +1,000원 일치 · 다음 날 2일차도 동일 ·
      reload 후 유지
  S3  7일차 완주 → 🎰 랜덤 직원 뽑기 종료 → 정확히 다음 주차 `1일차`로 리셋(#18366):
      주차/일차 상태 · UI 배지 · 8번째 요약 칸 `2주차` · 1일차 보상 수령 가능 상태(다음 날) ·
      같은 날 중복 차단 · reload 후 유지 · 새 주차 1일차 보상 후에도 HUD=슬롯 카드 동기화
"""
import os, sys, json, re, threading, http.server, socketserver, functools, time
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
TMP = SHOTS / '_m676_tmp'
TMP.mkdir(parents=True, exist_ok=True)
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.7.14'  # M6.7.10에서 최신 빌드 태그 동기화
NOTE_TXT = '💾 원활한 게임 저장을 위해 미니앱에 받아서 플레이하세요'
SPOILER = ('도시 키우기', '도시')
CAL = '📅'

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


def new_page(b, w=384, h=824):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR", accept_downloads=True)
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    return ctx, pg, errs


def boot_title(b, URL, w=384, h=824, tag='m676'):
    ctx, pg, errs = new_page(b, w, h)
    pg.goto(URL + '?qa_' + tag + '=' + str(int(time.time() * 1000) % 100000), wait_until='load')
    pg.wait_for_timeout(1600)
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


def rect_js():
    return """const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left*10)/10, Math.round(r.top*10)/10, Math.round(r.right*10)/10, Math.round(r.bottom*10)/10]; };"""


def tap_real(pg, sel):
    """실제 포인터 시퀀스 (pointerdown→pointerup→click) 로 탭한다."""
    box = pg.evaluate("""(sel) => { const e = document.querySelector(sel); if (!e) return null; const r = e.getBoundingClientRect();
      return { x: r.left + r.width / 2, y: r.top + r.height / 2, w: r.width, h: r.height }; }""", sel)
    assert_true(box is not None and box['w'] > 0 and box['h'] > 0, ('탭 대상 표시', sel, box))
    pg.mouse.move(box['x'], box['y'])
    pg.mouse.down()
    pg.mouse.up()
    return box


BAL_JS = r"""() => {
  const num = s => { const m = String(s || '').replace(/,/g, '').match(/(\d+)\s*원?/); return m ? Number(m[1]) : null; };
  const money = document.getElementById('moneyPill');
  const slot = document.querySelector('#m34SlotList .m34-slot.active small');
  const hudTxt = money ? money.textContent : '';
  const slotTxt = slot ? slot.textContent : '';
  const allSlots = [...document.querySelectorAll('#m34SlotList .m34-slot small')].map(e => e.textContent);
  return { hudTxt, slotTxt, allSlots,
    hudCash: num(hudTxt.replace('💰', '')),
    slotCash: slotTxt ? (slotTxt.match(/([\d,]+)원/) ? Number(slotTxt.match(/([\d,]+)원/)[1].replace(/,/g, '')) : null) : null,
    slotDay: slotTxt ? (slotTxt.match(/(\d+)일차/) ? Number(slotTxt.match(/(\d+)일차/)[1]) : null) : null,
    cash: __HA.G.cash, gday: __HA.G.day };
}"""


CONFIRM_JS = r"""() => {
  const el = document.getElementById('m674AttConfirm');
  const badge = document.getElementById('m674AttConfirmEmoji');
  const cs = badge ? getComputedStyle(badge) : null;
  const br = badge ? badge.getBoundingClientRect() : null;
  const card = el.querySelector('.m674a-cf-card');
  const cr = card.getBoundingClientRect();
  return { open: __HA_M674_ATT__.isConfirmOpen(), hidden: el.hidden,
    txt: el.innerText.replace(/\s+/g, ' ').trim(), html: el.innerHTML,
    title: document.getElementById('m674AttConfirmTitle').textContent,
    msg: document.getElementById('m674AttConfirmMsg').textContent,
    rew: document.getElementById('m674AttConfirmRew').textContent,
    badgeCls: badge ? badge.className : null,
    day: (document.getElementById('m674AttConfirmDay') || {}).textContent || '',
    en: (document.getElementById('m674AttConfirmDayEn') || {}).textContent || '',
    badgeTxt: badge ? badge.innerText.replace(/\s+/g, ' ').trim() : '',
    svg: badge ? badge.querySelectorAll('svg').length : 0,
    svgPath: badge && badge.querySelector('svg') ? badge.querySelector('svg').innerHTML.length : 0,
    radius: cs ? cs.borderRadius : null, bg: cs ? cs.backgroundImage : null, border: cs ? cs.borderTopColor : null,
    badgeRect: br ? [Math.round(br.left), Math.round(br.top), Math.round(br.right), Math.round(br.bottom)] : null,
    cardRect: [Math.round(cr.left), Math.round(cr.top), Math.round(cr.right), Math.round(cr.bottom)],
    badgeScroll: badge ? [badge.scrollWidth, badge.clientWidth, badge.scrollHeight, badge.clientHeight] : null,
    hasCal: el.innerText.indexOf('\uD83D\uDCC5') >= 0 };
}"""


# =============================================================================
# S0 — 정적 + 클린 스캔
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    ui = (PARTS / 'm3_ui_extra.js').read_text(encoding='utf-8')
    view = (PARTS / 'm3_view.js').read_text(encoding='utf-8')
    rank_p = (PARTS / 'm674_ranking.js').read_text(encoding='utf-8')
    att_p = (PARTS / 'm674_attendance.js').read_text(encoding='utf-8')
    m34_p = (PARTS / 'm34_extras.js').read_text(encoding='utf-8')
    m673_p = (PARTS / 'm673_patch_notes.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_7_6_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    idx_bytes = (ROOT / 'index.html').stat().st_size
    personal = [re.compile(r'강\s*동\s*명'), re.compile(r'동\s*명'), re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'),
                re.compile(r'(?<!\d)01[016789][-.\s]?\d{3,4}[-.\s]?\d{4}(?!\d)'), re.compile(r'kangdongmyeong', re.I)]
    v676_block = m673_p[m673_p.index("v: 'v6.7.6'"): m673_p.index("v: 'v6.7.5'")] if "v: 'v6.7.6'" in m673_p else ''
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html,
        'm3_boot_build': f"h3DiagSet('build', '{BUILD}')" in ui and f"build: '{BUILD}'" in ui and f"build: '{BUILD}'" in view,
        'part_build': f"var B = '{BUILD}';" in att_p and f"var B = '{BUILD}';" in rank_p and f"var B = '{BUILD}';" in m673_p,
        'no_calendar_emoji_in_attendance': CAL not in att_p,
        'day_badge_tokens': all(t in att_p for t in ['m674a-cf-badge', 'm674a-cf-ico', 'm674a-cf-day', 'm674a-cf-en', 'confirmBadgeHtml',
                                                      "'DAY ' + d", '완주 · DAY 7', 'm674AttConfirmDay', 'STAMP_SVG']),
        'no_old_calendar_icon_slot': 'm674a-cf-emoji' not in att_p and '>📅<' not in att_p and "'📅" not in att_p,
        'week_badge_tokens': all(t in att_p for t in ['m674a-wkbadge', 'm674a-wk-t', 'm674a-wk-s', '7일 완주', '뽑기 열림']),
        'header_badge': '🎁 주간 출석 도장' in att_p and '🎁 출석 도장' in att_p,
        'sync_fn': 'function refreshBalanceUi()' in att_p and att_p.count('refreshBalanceUi()') >= 3
                   and '__HA_M34__.refreshIntro' in att_p and 'refreshIntro:' in m34_p and 'function () { try { return m34RenderIntro(); }' in m34_p,
        'banner_kept': all(t in att_p for t in ['m674EventBanner', '🎉 EVENT', '출석 도장 찍고 매일 +1,000원!', '7일 완주하면 🎰 랜덤 직원!', '오늘 가능']),
        'rank_kept': 'window.__HA_M674__ = {' in html and 'm674TitleBtn' in html and '🏆 랭킹/인증' in html,
        'notes_676': all(t in v676_block for t in ['v6.7.6', '1일차', '잔액']) and ('v6.7.6' in html) and ("v: 'v6.7.6', latest: false" in m673_p) and ("v: 'v6.7.11', latest: false" in m673_p) and ("v: 'v6.7.12', latest: false" in m673_p) and ("v: 'v6.7.14', latest: true" in m673_p) and ("v: 'v6.7.13', latest: false" in m673_p) and ("v: 'v6.7.10', latest: false" in m673_p),
        'notes_676_no_cal': CAL not in v676_block,
        'notes_order': m673_p.index("v: 'v6.7.6'") < m673_p.index("v: 'v6.7.5'") < m673_p.index("v: 'v6.7.4'") < m673_p.index("v: 'v6.7.3'"),
        'notes_675_not_latest': "v: 'v6.7.5', latest: false" in m673_p,
        'no_dialog_apis': all(t not in rank_p and t not in att_p for t in ['alert(', 'confirm(', 'prompt(']),
        'no_personal_new_parts': all(not rx.search(rank_p) and not rx.search(att_p) for rx in personal),
        'no_spoiler_new_parts': all(s not in rank_p and s not in att_p for s in SPOILER),
        'confirm_copy': all(t in att_p for t in ['지금 선택한 호텔(', '에 적용할까요?', '현금 +1,000원', '랜덤 직원 1명 뽑기', 'm674a-p', '쾅!']),
        'save_note_kept': NOTE_TXT in html,
        'flag_false': 'CITY_PUBLIC_ENABLED = false' in html,
        'index_under_3_8m': idx_bytes < 3_800_000,
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m676_day_badge_sync_qa.py' in readme and 'M6.7.6' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m676_day_badge_sync_qa.py' in roadmap and 'M6.7.6' in roadmap,
        'docs_notes': ('M6.7.6' in notes) and ('tests/m676_day_badge_sync_qa.py' in notes) and ('S1' in notes) and ('S2' in notes) and ('S3' in notes),
    }
    scan = m663qa.clean_scan()
    (DATA / 'm676_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 23
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count'], 'index_bytes': idx_bytes}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']}, 'index_bytes': idx_bytes}


# =============================================================================
# S1 — 타이틀 384×824: 📅 없는 출석판 + `1주차` / `7일 완주` 커스텀 배지
# =============================================================================
TITLE_JS = r"""() => {
  """ + rect_js() + r"""
  const q = s => document.querySelector(s);
  const card = q('#m34Intro .m34-intro-card');
  const inline = q('#m674AttInline');
  const cells = [...document.querySelectorAll('#m674AttInline .m674a-cell')];
  const cell8 = q('#m674InGrid .m674a-cell-info');
  const wb = cell8 ? cell8.querySelector('.m674a-wkbadge') : null;
  return {
    introOpen: __HA_M34__.isIntroOpen(),
    build: (window.__HA_DIAG__ || {}).build || null,
    refreshIntro: typeof __HA_M34__.refreshIntro,
    card: R(card), cardScroll: [card.scrollHeight, card.clientHeight],
    studio: R(q('.m34-studio')), title: R(q('.m34-title')), copy: R(q('.m34-copy')), slotbox: R(q('.m34-slotbox')), start: R(q('#m34StartBtn')),
    note: R(q('#m671SaveNote')), cr: R(q('.m34-copyright')), notesBtn: R(q('#m673NotesBtn')), rankBtn: R(q('#m674TitleBtn')),
    banner: R(q('#m674EventBanner')), inline: R(inline), grid: R(q('#m674InGrid')),
    headTxt: (q('#m674AttInline .m674a-inline-ttl') || {}).textContent || '',
    weekTxt: (q('#m674InWeek') || {}).textContent || '',
    inlineTxt: inline ? inline.innerText : '',
    inlineHtml: inline ? inline.innerHTML : '',
    cells: cells.map(c => ({ id: c.id, tag: c.tagName, rect: R(c), text: c.innerText.replace(/\s+/g, ' ').trim(),
      sw: c.scrollWidth, cw: c.clientWidth, sh: c.scrollHeight, ch: c.clientHeight })),
    cell8: cell8 ? { txt: cell8.innerText.replace(/\s+/g, ' ').trim(),
      t: (cell8.querySelector('.m674a-wk-t') || {}).textContent || '', s: (cell8.querySelector('.m674a-wk-s') || {}).textContent || '',
      ico: cell8.querySelectorAll('.m674a-cico').length, oldSpans: cell8.querySelectorAll('.m674a-cday,.m674a-crew').length,
      sw: cell8.scrollWidth, cw: cell8.clientWidth, sh: cell8.scrollHeight, ch: cell8.clientHeight,
      bg: wb ? getComputedStyle(wb).backgroundImage : null, radius: wb ? getComputedStyle(wb).borderRadius : null,
      border: wb ? getComputedStyle(wb).borderTopColor : null,
      badgeRect: R(wb), cellRect: R(cell8),
      badgeScroll: wb ? [wb.scrollWidth, wb.clientWidth, wb.scrollHeight, wb.clientHeight] : null } : null,
    bannerTxt: q('#m674EventBanner') ? q('#m674EventBanner').innerText.replace(/\s+/g, ' ').trim() : '',
    bannerState: q('#m674EventBanner') ? q('#m674EventBanner').getAttribute('data-state') : null,
    noteTxt: (q('#m671SaveNote') || {}).textContent || '',
    rankText: (q('#m674TitleBtn') || {}).textContent || '', notesText: (q('#m673NotesBtn') || {}).textContent || '',
    vh: innerHeight, vw: innerWidth, cityPublic: __HA_M67__ ? __HA_M67__.cityPublic() : null
  };
}"""


def scenario_s1_title_board(b, URL, report):
    ctx, pg, errs = boot_title(b, URL, tag='m676s1')
    pg.wait_for_timeout(250)
    t = pg.evaluate(TITLE_JS)
    print('[S1 title]', json.dumps({k: t[k] for k in ('build', 'headTxt', 'weekTxt', 'cell8', 'card', 'cardScroll', 'bannerState')}, ensure_ascii=False)[:1400])
    assert_true(t['introOpen'] is True, ('S1: 타이틀 열림', t['introOpen']))
    assert_true(t['build'] == BUILD, ('S1: BUILD=M6.7.6', t['build']))
    assert_true(t['refreshIntro'] == 'function', ('S1: __HA_M34__.refreshIntro 노출', t['refreshIntro']))
    # 헤더: 🎁 주간 출석 도장 (달력 이모지 0)
    assert_true(t['headTxt'] == '🎁 주간 출석 도장', ('S1: 출석판 헤더 🎁 주간 출석 도장', t['headTxt']))
    assert_true(CAL not in t['inlineTxt'] and CAL not in t['inlineHtml'], ('S1: 인라인 출석판 📅 0건', t['inlineTxt'][:200]))
    assert_true('July' not in t['inlineTxt'], ('S1: July 문구 0', t['inlineTxt'][:200]))
    # 8칸 구성 유지 + 8번째 요약 칸 커스텀 배지
    assert_true(len(t['cells']) == 8, ('S1: 7일 칸 + 요약 칸 = 8', len(t['cells'])))
    c8 = t['cell8']
    assert_true(c8 is not None, ('S1: 8번째 요약 칸 존재', None))
    assert_true(c8['t'] == '1주차' and c8['s'] == '7일 완주', ('S1: 요약 칸 커스텀 배지 1주차 / 7일 완주', c8['t'], c8['s']))
    assert_true(c8['txt'] == '1주차 7일 완주', ('S1: 요약 칸 텍스트 = 커스텀 배지뿐(이모지 0)', c8['txt']))
    assert_true(c8['ico'] == 0 and c8['oldSpans'] == 0, ('S1: 요약 칸 옛 이모지 span 0', c8['ico'], c8['oldSpans']))
    assert_true('linear-gradient' in (c8['bg'] or '') and c8['radius'] not in (None, '0px'), ('S1: 요약 칸 크림/코랄 그라데이션 둥근 배지', c8['bg'], c8['radius']))
    assert_true(c8['sw'] <= c8['cw'] + 1 and c8['sh'] <= c8['ch'] + 1, ('S1: 요약 칸 잘림 0', c8['sw'], c8['cw'], c8['sh'], c8['ch']))
    bs = c8['badgeScroll']
    assert_true(bs[0] <= bs[1] + 1 and bs[2] <= bs[3] + 1, ('S1: 요약 배지 내부 잘림 0', bs))
    br, cr8 = c8['badgeRect'], c8['cellRect']
    assert_true(br[0] >= cr8[0] - 0.5 and br[2] <= cr8[2] + 0.5 and br[1] >= cr8[1] - 0.5 and br[3] <= cr8[3] + 0.5, ('S1: 요약 배지 칸 안', br, cr8))
    # 7개 도장 칸: 라벨 유지 · 잘림 0 · 터치 44px+
    for i, c in enumerate(t['cells'][:7]):
        d = i + 1
        assert_true(f'{d}일' in c['text'], ('S1: ' + str(d) + '일차 셀 라벨', c['text']))
        assert_true(c['rect'][3] - c['rect'][1] >= 44 and c['rect'][2] - c['rect'][0] >= 44, ('S1: ' + str(d) + '일차 터치 ≥44px', c['rect']))
        assert_true(c['sh'] <= c['ch'] + 1 and c['sw'] <= c['cw'] + 1, ('S1: ' + str(d) + '일차 문구 잘림 0', c['sw'], c['cw'], c['sh'], c['ch']))
    for i in range(len(t['cells'])):
        for j in range(i + 1, len(t['cells'])):
            assert_true(_ov(t['cells'][i]['rect'], t['cells'][j]['rect']) == 0, ('S1: 출석 칸끼리 겹침 0', i + 1, j + 1))
    # 384×824 겹침 0px
    for k in ('studio', 'title', 'copy', 'slotbox', 'start', 'banner', 'note', 'cr', 'notesBtn', 'rankBtn'):
        assert_true(_ov(t['inline'], t[k]) == 0, ('S1: 출석판 ↔ ' + k + ' 겹침 0px', t['inline'], t[k]))
    assert_true(t['banner'] is not None and t['banner'][3] <= t['inline'][1] + 0.5 and t['inline'][1] - t['banner'][3] <= 12, ('S1: EVENT 배너가 출석판 바로 위 유지', t['banner'], t['inline']))
    assert_true(t['bannerState'] == 'can' and 'EVENT' in t['bannerTxt'] and '출석 도장 찍고 매일 +1,000원!' in t['bannerTxt'], ('S1: EVENT 배너 유지', t['bannerState'], t['bannerTxt']))
    assert_true(t['cardScroll'][0] <= t['cardScroll'][1] + 1, ('S1: 384×824 카드 스크롤 없음', t['cardScroll']))
    assert_true(t['card'][1] >= 0 and t['card'][3] <= t['vh'], ('S1: 카드 화면 안(잘림 0)', t['card'], t['vh']))
    assert_true(t['noteTxt'] == NOTE_TXT, ('S1: 저장 안내 문구 유지', t['noteTxt']))
    assert_true(t['rankText'] == '🏆 랭킹/인증' and t['notesText'] == '🆕 업데이트 소식', ('S1: 기존 칩 유지', t['rankText'], t['notesText']))
    assert_true(t['cityPublic'] is False, ('S1: CITY_PUBLIC_ENABLED=false', t['cityPublic']))
    shot = str(SHOTS / 'm676_title_no_july17.png')
    pg.screenshot(path=shot)
    print('[screenshot]', shot)
    assert_true(len(errs) == 0, ('S1: 콘솔 오류 0', errs[:4]))
    report['S1'] = {'title': {k: t[k] for k in ('build', 'headTxt', 'weekTxt', 'cell8', 'card', 'cardScroll', 'banner', 'inline', 'bannerState', 'bannerTxt', 'note', 'cr', 'noteTxt', 'rankText', 'notesText')},
                    'cells': t['cells'], 'shot': shot}
    ctx.close()


# =============================================================================
# S2 — 확인 모달 `1일차` 배지 + [적용하기] 직후 HUD↔슬롯 카드 잔액 즉시 동기화
# =============================================================================
def scenario_s2_confirm_badge_and_sync(b, URL, report):
    ctx, pg, errs = boot_title(b, URL, tag='m676s2')
    pg.wait_for_timeout(250)
    pre = pg.evaluate(BAL_JS)
    st0 = pg.evaluate("() => ({ state: __HA_M674_ATT__.state(), ls: localStorage.getItem('ha_m674_att') })")
    print('[S2 pre]', json.dumps(pre, ensure_ascii=False), json.dumps(st0, ensure_ascii=False))
    assert_true(st0['state']['day'] == 0 and st0['ls'] is None, ('S2: 시작 전 출석 상태 0', st0))
    cash0 = pre['cash']
    assert_true(pre['hudCash'] == cash0, ('S2: 시작 HUD 잔액 = G.cash', pre['hudTxt'], cash0))

    # ① 실제 포인터로 1일차 칸 탭 → 확인 모달
    tap_real(pg, '#m674InCell1')
    pg.wait_for_timeout(60)
    cf = pg.evaluate(CONFIRM_JS)
    print('[S2 confirm]', json.dumps({k: cf[k] for k in ('open', 'day', 'en', 'badgeTxt', 'svg', 'radius', 'title', 'msg', 'rew', 'badgeRect', 'cardRect', 'badgeScroll')}, ensure_ascii=False))
    assert_true(cf['open'] is True and cf['hidden'] is False, ('S2: 확인 모달 열림', cf['open']))
    assert_true(cf['hasCal'] is False and CAL not in cf['txt'] and CAL not in cf['html'], ('S2: 확인 모달 📅 0건', cf['txt'][:200]))
    assert_true(cf['day'] == '1일차' and cf['en'] == 'DAY 1', ('S2: 커스텀 배지 1일차 / DAY 1', cf['day'], cf['en']))
    assert_true(cf['badgeTxt'] == '1일차 DAY 1', ('S2: 배지 텍스트', cf['badgeTxt']))
    assert_true('m674a-cf-badge' in (cf['badgeCls'] or '') and cf['svg'] >= 1 and cf['svgPath'] > 40, ('S2: 둥근 배지 + 도장(체크) 아이콘 SVG', cf['badgeCls'], cf['svg']))
    assert_true('linear-gradient' in (cf['bg'] or '') and cf['radius'] not in (None, '0px'), ('S2: 크림/코랄 그라데이션 둥근 배지', cf['bg'], cf['radius']))
    br, cr = cf['badgeRect'], cf['cardRect']
    assert_true(br[0] >= cr[0] and br[2] <= cr[2] and br[1] >= cr[1] and br[3] <= cr[3], ('S2: 배지 카드 안', br, cr))
    bsl = cf['badgeScroll']
    assert_true(bsl[0] <= bsl[1] + 1 and bsl[2] <= bsl[3] + 1, ('S2: 배지 문구 잘림 0', bsl))
    assert_true(cf['title'] == '1일차 출석 도장' and cf['msg'] == "지금 선택한 호텔('나의 첫 호텔')에 적용할까요?" and '현금 +1,000원' in cf['rew'],
                ('S2: 모달 문구 유지', cf['title'], cf['msg'], cf['rew']))

    # ② 3초 유지 확인 (M6.7.5 회귀)
    pg.wait_for_timeout(3000)
    late = pg.evaluate(CONFIRM_JS)
    print('[S2 3s]', json.dumps({k: late[k] for k in ('open', 'hidden', 'day', 'en', 'badgeTxt', 'hasCal')}, ensure_ascii=False))
    assert_true(late['open'] is True and late['hidden'] is False, ('S2: 3초 대기 후에도 확인 모달 유지', late['open']))
    assert_true(late['day'] == '1일차' and late['en'] == 'DAY 1' and late['hasCal'] is False, ('S2: 3초 후에도 1일차 배지 유지', late['day'], late['en']))
    shot = str(SHOTS / 'm676_confirm_day1_badge.png')
    pg.screenshot(path=shot)
    print('[screenshot]', shot)

    # ③ [적용하기] → reload 없이 HUD + 호텔 슬롯 카드 잔액 동시 +1,000원 일치
    pg.click('#m674AttConfirmOk')
    pg.wait_for_timeout(60)
    a1 = pg.evaluate(BAL_JS)
    a1st = pg.evaluate("() => ({ day: __HA_M674_ATT__.state().day, confirmOpen: __HA_M674_ATT__.isConfirmOpen() })")
    print('[S2 applied]', json.dumps(a1, ensure_ascii=False), json.dumps(a1st, ensure_ascii=False))
    assert_true(a1st['confirmOpen'] is False and a1st['day'] == 1, ('S2: 적용 후 모달 닫힘 · 1일차 기록', a1st))
    assert_true(a1['cash'] == cash0 + 1000, ('S2: [적용하기] → 현금 +1,000원', cash0, a1['cash']))
    assert_true(a1['hudCash'] == cash0 + 1000, ('S2: HUD 즉시 +1,000원', a1['hudTxt']))
    assert_true(a1['slotCash'] == cash0 + 1000, ('S2: reload 없이 슬롯 카드 잔액 즉시 +1,000원', a1['slotTxt']))
    assert_true(a1['hudCash'] == a1['slotCash'] == a1['cash'], ('S2: HUD = 슬롯 카드 = G.cash 일치', a1['hudCash'], a1['slotCash'], a1['cash']))
    assert_true(a1['slotDay'] == a1['gday'], ('S2: 슬롯 카드 일차 = 게임 일차', a1['slotTxt'], a1['gday']))
    assert_true(a1['slotTxt'] == f"{a1['gday']}일차 · {cash0 + 1000:,}원", ('S2: 슬롯 카드 문구', a1['slotTxt']))
    # 출석 칸/배지도 즉시 1일차 완료
    done_ui = pg.evaluate("""() => ({ cell1Done: !!document.querySelector('#m674InCell1.done'), stamp: !!document.querySelector('#m674InCell1 .m674a-stamp'),
      bannerState: document.getElementById('m674EventBanner').getAttribute('data-state'), msg: (document.getElementById('m674InMsg') || {}).textContent || '' })""")
    assert_true(done_ui['cell1Done'] is True and done_ui['stamp'] is True and done_ui['bannerState'] == 'done', ('S2: 1일차 도장·배너 즉시 완료 표시', done_ui))

    # ④ reload → 잔액·출석 유지
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1800)
    if not pg.evaluate("() => __HA_M34__.isIntroOpen()"):
        pg.evaluate("() => { try { __HA_M34__.showIntro(); } catch(e){} }")
        pg.wait_for_timeout(350)
    rl = pg.evaluate(BAL_JS)
    rls = pg.evaluate("() => ({ state: __HA_M674_ATT__.state(), cell1Done: !!document.querySelector('#m674InCell1.done') })")
    print('[S2 reload]', json.dumps(rl, ensure_ascii=False), rls['state']['day'])
    assert_true(rl['cash'] == cash0 + 1000 and rl['hudCash'] == cash0 + 1000 and rl['slotCash'] == cash0 + 1000 and rl['hudCash'] == rl['slotCash'], ('S2: reload 후 HUD·슬롯 잔액 일치', rl['hudTxt'], rl['slotTxt']))
    assert_true(rls['state']['day'] == 1 and rls['cell1Done'] is True, ('S2: reload 후 1일차 유지', rls['state']['day'], rls['cell1Done']))

    # ⑤ 다음 날 2일차: 이미 요약이 있는(진행 중) 호텔에서도 카드가 옛 금액으로 남지 않는다
    pg.evaluate("() => { const s = __HA_M674_ATT__.state(); const d = new Date((s.lastStampDate || '2027-01-01') + 'T00:00:00Z'); d.setUTCDate(d.getUTCDate() + 1); __HA_M674_ATT__.setTodayForQA(d.toISOString().slice(0, 10)); }")   # 실제 오늘 기준 '다음 날'(날짜 하드코딩 제거)
    pg.wait_for_timeout(200)
    tap_real(pg, '#m674InCell2')
    pg.wait_for_timeout(60)
    cf2 = pg.evaluate(CONFIRM_JS)
    print('[S2 day2 confirm]', json.dumps({k: cf2[k] for k in ('open', 'day', 'en', 'badgeTxt', 'hasCal')}, ensure_ascii=False))
    assert_true(cf2['open'] is True and cf2['day'] == '2일차' and cf2['en'] == 'DAY 2' and cf2['badgeTxt'] == '2일차 DAY 2', ('S2: 2일차 커스텀 배지', cf2['day'], cf2['en']))
    assert_true(cf2['hasCal'] is False and CAL not in cf2['txt'], ('S2: 2일차 모달 📅 0건', cf2['txt'][:160]))
    before2 = pg.evaluate(BAL_JS)
    assert_true(before2['hudCash'] == before2['slotCash'] == cash0 + 1000 and before2['slotTxt'].startswith(f"{before2['gday']}일차 · "), ('S2: 2일차 전 HUD = 슬롯 카드', before2['hudTxt'], before2['slotTxt']))
    pg.click('#m674AttConfirmOk')
    pg.wait_for_timeout(60)
    a2 = pg.evaluate(BAL_JS)
    print('[S2 day2 applied]', json.dumps(a2, ensure_ascii=False))
    assert_true(a2['cash'] == cash0 + 2000 and a2['hudCash'] == cash0 + 2000 and a2['slotCash'] == cash0 + 2000, ('S2: 2일차 즉시 +1,000원 · HUD = 슬롯 카드', a2['hudTxt'], a2['slotTxt']))
    assert_true(a2['hudCash'] == a2['slotCash'], ('S2: 2일차도 동시 일치', a2['hudCash'], a2['slotCash']))
    assert_true(a2['slotTxt'] == f"{a2['gday']}일차 · {cash0 + 2000:,}원", ('S2: 2일차 슬롯 카드 문구', a2['slotTxt']))
    assert_true(len(errs) == 0, ('S2: 콘솔 오류 0', errs[:4]))
    report['S2'] = {'pre': pre, 'confirm': cf, 'after_3s': late, 'applied': a1, 'done_ui': done_ui, 'reload': rl,
                    'confirm2': cf2, 'applied2': a2, 'shot': shot}
    ctx.close()


# =============================================================================
# S3 — 7일차 완주 → 🎰 뽑기 종료 → 다음 주차 `1일차` 리셋 (#18366)
# =============================================================================
BOARD_JS = r"""() => {
  const q = s => document.querySelector(s);
  const cell8 = q('#m674AttBoard .m674a-cell-info');
  const in8 = q('#m674AttInline .m674a-cell-info');
  const b8 = (el) => el ? { txt: el.innerText.replace(/\s+/g, ' ').trim(), t: (el.querySelector('.m674a-wk-t') || {}).textContent || '',
    s: (el.querySelector('.m674a-wk-s') || {}).textContent || '', ready: !!(el.querySelector('.m674a-wkbadge') && el.querySelector('.m674a-wkbadge').classList.contains('ready')) } : null;
  const cellInfo = (sel) => { const c = q(sel); if (!c) return null; return { tag: c.tagName, txt: c.innerText.replace(/\s+/g, ' ').trim(),
    done: c.classList.contains('done'), next: c.classList.contains('next'), ready: c.classList.contains('ready'),
    stamp: !!c.querySelector('.m674a-stamp'), ico: (c.querySelector('.m674a-cico') || {}).textContent || '' }; };
  return { modalOpen: !document.getElementById('m674AttModal').hidden,
    week: (q('#m674AttWeek') || {}).textContent || '', inlineWeek: (q('#m674InWeek') || {}).textContent || '',
    cell8: b8(cell8), inlineCell8: b8(in8),
    m1: cellInfo('#m674AttCell1'), m7: cellInfo('#m674AttCell7'), i1: cellInfo('#m674InCell1'), i7: cellInfo('#m674InCell7'),
    action: (q('#m674AttAction') || {}).textContent || '', actionMode: q('#m674AttAction') ? q('#m674AttAction').getAttribute('data-mode') : null,
    actionDis: q('#m674AttAction') ? q('#m674AttAction').disabled : null, msg: (q('#m674AttMsg') || {}).textContent || '',
    inlineMsg: (q('#m674InMsg') || {}).textContent || '',
    banner: q('#m674EventBanner') ? q('#m674EventBanner').getAttribute('data-state') : null,
    status: (q('#m674EventStatus') || {}).textContent || '',
    inlineTxt: (q('#m674AttInline') || {}).innerText || '', modalTxt: (q('#m674AttModal') || {}).innerText || '' };
}"""


def scenario_s3_week_reset(b, URL, report):
    ctx, pg, errs = boot_title(b, URL, tag='m676s3')
    pg.wait_for_timeout(250)
    days = []
    # 1~6일차: 날짜 훅으로 하루씩, 실제 탭 → 확인 모달(배지) → [적용하기]
    for d in range(1, 7):
        date = f'2027-01-{d:02d}'
        pg.evaluate(f"() => __HA_M674_ATT__.setTodayForQA('{date}')")
        pg.wait_for_timeout(120)
        c0 = pg.evaluate("() => __HA.G.cash")
        tap_real(pg, f'#m674InCell{d}')
        pg.wait_for_timeout(80)
        cf = pg.evaluate(CONFIRM_JS)
        assert_true(cf['open'] is True and cf['day'] == f'{d}일차' and cf['en'] == f'DAY {d}', (f'S3: {d}일차 확인 모달 배지', cf['day'], cf['en']))
        assert_true(cf['hasCal'] is False, (f'S3: {d}일차 모달 📅 0건', cf['txt'][:120]))
        pg.click('#m674AttConfirmOk')
        pg.wait_for_timeout(110)
        c1 = pg.evaluate("() => __HA.G.cash")
        st = pg.evaluate("() => __HA_M674_ATT__.state()")
        assert_true(c1 == c0 + 1000 and st['day'] == d, (f'S3: {d}일차 +1,000원', c0, c1, st['day']))
        days.append({'d': d, 'cash': c1, 'diff': c1 - c0})

    # 7일차: 완주 → drawReady → 확인 모달 배지 `7일차` / `완주 · DAY 7`
    pg.evaluate("() => __HA_M674_ATT__.setTodayForQA('2027-01-07')")
    pg.wait_for_timeout(120)
    cash6 = pg.evaluate("() => __HA.G.cash")
    tap_real(pg, '#m674InCell7')
    pg.wait_for_timeout(80)
    cf7 = pg.evaluate(CONFIRM_JS)
    print('[S3 day7 confirm]', json.dumps({k: cf7[k] for k in ('open', 'day', 'en', 'badgeTxt', 'rew', 'hasCal')}, ensure_ascii=False))
    assert_true(cf7['open'] is True and cf7['day'] == '7일차' and cf7['en'] == '완주 · DAY 7', ('S3: 7일차 배지', cf7['day'], cf7['en']))
    assert_true('랜덤 직원 1명 뽑기' in cf7['rew'] and cf7['hasCal'] is False, ('S3: 7일차 보상 문구 · 📅 0', cf7['rew']))
    pg.click('#m674AttConfirmOk')
    pg.wait_for_timeout(380)
    st7 = pg.evaluate("() => ({ state: __HA_M674_ATT__.state(), modalOpen: !document.getElementById('m674AttModal').hidden, cash: __HA.G.cash })")
    b7 = pg.evaluate(BOARD_JS)
    print('[S3 day7 stamped]', json.dumps({'day': st7['state']['day'], 'drawReady': st7['state']['drawReady'], 'cash': st7['cash'] - cash6, 'action': b7['action'], 'cell8': b7['cell8'], 'modalOpen': st7['modalOpen']}, ensure_ascii=False))
    assert_true(st7['state']['day'] == 7 and st7['state']['drawReady'] is True and st7['cash'] == cash6, ('S3: 7일차 완주 · 현금 대신 뽑기 활성', st7['state']['day'], st7['state']['drawReady']))
    assert_true(st7['modalOpen'] is True and b7['actionMode'] == 'draw' and '랜덤 직원 뽑기' in b7['action'], ('S3: 7일차 모달 · 뽑기 버튼', b7['actionMode'], b7['action']))
    assert_true(b7['cell8']['t'] == '7일 완주' and b7['cell8']['s'] == '뽑기 열림' and b7['cell8']['ready'] is True, ('S3: 완주 요약 배지 7일 완주 / 뽑기 열림', b7['cell8']))

    # 🎰 뽑기 → 회전 → 종료(finishNow) → 정확히 다음 주차 1일차로 리셋
    staff_before = pg.evaluate("() => ({ n: __HA.G.staff.length, ids: __HA.G.staff.map(s => s.id) })")
    pg.click('#m674AttAction')
    pg.wait_for_timeout(220)
    roll = pg.evaluate("() => ({ rolling: __HA_M674_ATT__.rolling(), dur: __HA_M674_ATT__._A.rollDur })")
    assert_true(roll['rolling'] is True and 1800 <= roll['dur'] <= 2199, ('S3: 슬롯 릴 회전 시작', roll))
    fin = pg.evaluate("() => ({ fin: __HA_M674_ATT__.finishNow() })")
    pg.wait_for_timeout(300)
    rs = pg.evaluate("""() => ({ state: __HA_M674_ATT__.state(), rolling: __HA_M674_ATT__.rolling(), stats: __HA_M674_ATT__.stats(),
      staffN: __HA.G.staff.length, lastDraw: __HA_M674_ATT__.lastResult(), ls: localStorage.getItem('ha_m674_att') })""")
    rst = rs['state']
    print('[S3 reset state]', json.dumps({k: rst[k] for k in ('week', 'day', 'dates', 'drawReady', 'lastStampDate')}, ensure_ascii=False),
          'totals', json.dumps(rst['totals'], ensure_ascii=False), 'staff', staff_before['n'], '->', rs['staffN'])
    assert_true(fin['fin'] is True and rs['rolling'] is False, ('S3: 뽑기 종료', fin))
    assert_true(rs['staffN'] == staff_before['n'] + 1, ('S3: 직원 +1명', staff_before['n'], rs['staffN']))
    assert_true(rst['week'] == 2 and rst['day'] == 0 and rst['dates'] == [] and rst['drawReady'] is False, ('S3: 뽑기 종료 → 다음 주차(Day 1)로 리셋', rst['week'], rst['day'], rst['drawReady']))
    assert_true(rst['lastStampDate'] == '2027-01-07' and rst['lastDraw'] and rst['lastDraw']['name'], ('S3: 완주일·당첨 기록 유지', rst['lastStampDate'], (rst['lastDraw'] or {}).get('name')))
    assert_true(rst['totals']['weeks'] == 1 and rst['totals']['draws'] == 1 and rst['totals']['stamps'] == 7, ('S3: 누적 기록', rst['totals']))
    assert_true(rs['ls'] and '"week":2' in rs['ls'] and '"day":0' in rs['ls'], ('S3: ha_m674_att 새 주차 저장', (rs['ls'] or '')[:90]))

    # 리셋 직후 UI: 2주차 · 1일차부터 (멈춤 없음)
    r = pg.evaluate(BOARD_JS)
    print('[S3 reset ui]', json.dumps({k: r[k] for k in ('week', 'inlineWeek', 'cell8', 'inlineCell8', 'm1', 'i1', 'action', 'actionMode', 'actionDis', 'msg', 'inlineMsg', 'banner', 'status')}, ensure_ascii=False)[:1500])
    assert_true(r['week'] == '2주차 · 0/7일' and r['inlineWeek'] == '2주차 · 0/7일', ('S3: 주차 라벨 2주차 · 0/7일', r['week'], r['inlineWeek']))
    assert_true(r['cell8']['t'] == '2주차' and r['cell8']['s'] == '7일 완주' and r['cell8']['ready'] is False, ('S3: 8번째 요약 칸 2주차 배지', r['cell8']))
    assert_true(r['inlineCell8']['t'] == '2주차' and r['inlineCell8']['s'] == '7일 완주', ('S3: 타이틀 인라인 요약 칸 2주차 배지', r['inlineCell8']))
    assert_true(r['m1']['tag'] == 'DIV' and r['m1']['done'] is False and r['m1']['stamp'] is False, ('S3: 1일차 칸 완료 해제(새 주차)', r['m1']))
    assert_true(r['i1']['tag'] == 'DIV' and r['i1']['done'] is False and r['i1']['stamp'] is False and r['i1']['ico'] == '🎁', ('S3: 타이틀 1일차 칸 새 주차 상태', r['i1']))
    assert_true(r['m7']['done'] is False and r['i7']['done'] is False, ('S3: 7일차 칸 완료 해제', r['m7'], r['i7']))
    assert_true(r['actionMode'] == 'done' and r['actionDis'] is True and '내일부터' in r['action'], ('S3: 완주 완료 · 내일부터 새 주차 버튼', r['action'], r['actionDis']))
    assert_true('새 주차 도장은 내일부터' in r['msg'] and '새 주차 도장은 내일부터' in r['inlineMsg'], ('S3: 내일부터 새 주차 안내', r['msg'], r['inlineMsg']))
    assert_true(r['banner'] == 'done' and r['status'] == '오늘 완료 · 내일 또 와요!', ('S3: 배너 오늘 완료', r['banner'], r['status']))
    assert_true(CAL not in r['inlineTxt'] and CAL not in r['modalTxt'] and '2주차' in r['inlineTxt'], ('S3: 리셋 후 화면 📅 0건 · 2주차 표시', None))
    # 멈춤 없음: 뽑기 재호출 차단 · 같은 날 새 주차 도장 차단
    guards = pg.evaluate("""() => ({ draw: __HA_M674_ATT__.draw(), stamp: __HA_M674_ATT__.applyStamp(1),
      day: __HA_M674_ATT__.state().day, week: __HA_M674_ATT__.state().week })""")
    print('[S3 guards]', json.dumps(guards, ensure_ascii=False))
    assert_true(guards['draw']['ok'] is False and guards['draw']['reason'] == 'notReady', ('S3: 리셋 후 뽑기 재호출 차단(멈춤 없음)', guards['draw']))
    assert_true(guards['stamp']['ok'] is False and guards['stamp']['reason'] == 'already' and guards['day'] == 0 and guards['week'] == 2, ('S3: 완주한 날 같은 날 새 주차 도장 차단', guards['stamp']))

    # 모달 닫고 reload → 리셋 상태·lastDraw 유지
    pg.click('#m674AttClose')
    pg.wait_for_timeout(150)
    assert_true(pg.evaluate("() => document.getElementById('m674AttModal').hidden"), ('S3: 출석판 닫기', None))
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1800)
    if not pg.evaluate("() => __HA_M34__.isIntroOpen()"):
        pg.evaluate("() => { try { __HA_M34__.showIntro(); } catch(e){} }")
        pg.wait_for_timeout(350)
    pg.evaluate("() => __HA_M674_ATT__.setTodayForQA('2027-01-07')")   # 완주한 날 그대로 reload 한 상황
    pg.wait_for_timeout(200)
    rl = pg.evaluate("() => ({ state: __HA_M674_ATT__.state(), staffN: __HA.G.staff.length })")
    rlui = pg.evaluate(BOARD_JS)
    print('[S3 reload same day]', json.dumps({'week': rl['state']['week'], 'day': rl['state']['day'], 'drawReady': rl['state']['drawReady'], 'lastStampDate': rl['state']['lastStampDate'], 'inlineWeek': rlui['inlineWeek'], 'inlineCell8': rlui['inlineCell8'], 'i1': rlui['i1'], 'banner': rlui['banner']}, ensure_ascii=False))
    assert_true(rl['state']['week'] == 2 and rl['state']['day'] == 0 and rl['state']['drawReady'] is False and rl['state']['lastStampDate'] == '2027-01-07', ('S3: reload 후 리셋 상태 유지', rl['state']))
    assert_true(rl['state']['lastDraw'] and rl['state']['lastDraw']['name'] and rl['staffN'] == staff_before['n'] + 1, ('S3: reload 후 당첨 직원·기록 유지', rl['staffN']))
    assert_true(rlui['inlineWeek'] == '2주차 · 0/7일' and rlui['inlineCell8']['t'] == '2주차' and rlui['inlineCell8']['s'] == '7일 완주', ('S3: reload 후 2주차 배지 유지', rlui['inlineWeek'], rlui['inlineCell8']))
    assert_true(rlui['i1']['tag'] == 'DIV' and rlui['i1']['done'] is False and rlui['banner'] == 'done', ('S3: reload(같은 날) 후 1일차는 아직 잠김 · 배너 오늘 완료', rlui['i1'], rlui['banner']))

    # 다음 날(2027-01-08): 새 주차 1일차 보상 수령 가능 → +1,000원 · HUD = 슬롯 카드 즉시 일치
    pg.evaluate("() => __HA_M674_ATT__.setTodayForQA('2027-01-08')")
    pg.wait_for_timeout(220)
    nx = pg.evaluate(BOARD_JS)
    print('[S3 next day]', json.dumps({'inlineWeek': nx['inlineWeek'], 'i1': nx['i1'], 'banner': nx['banner'], 'status': nx['status']}, ensure_ascii=False))
    assert_true(nx['i1']['tag'] == 'BUTTON' and nx['i1']['next'] is True and '오늘' in nx['i1']['txt'] and nx['i1']['ico'] == '👆', ('S3: 다음 날 1일차 칸이 오늘 도장 대상 버튼', nx['i1']))
    assert_true(nx['banner'] == 'can' and nx['status'] == '오늘 가능', ('S3: 다음 날 배너 오늘 가능', nx['banner'], nx['status']))
    bal0 = pg.evaluate(BAL_JS)
    tap_real(pg, '#m674InCell1')
    pg.wait_for_timeout(80)
    cfw = pg.evaluate(CONFIRM_JS)
    print('[S3 week2 day1 confirm]', json.dumps({k: cfw[k] for k in ('open', 'day', 'en', 'badgeTxt', 'rew', 'hasCal', 'title')}, ensure_ascii=False))
    assert_true(cfw['open'] is True and cfw['day'] == '1일차' and cfw['en'] == 'DAY 1' and cfw['badgeTxt'] == '1일차 DAY 1', ('S3: 새 주차 1일차 배지 1일차 / DAY 1', cfw['day'], cfw['en']))
    assert_true(cfw['title'] == '1일차 출석 도장' and '현금 +1,000원' in cfw['rew'] and cfw['hasCal'] is False, ('S3: 새 주차 1일차 확인 모달 문구', cfw['title'], cfw['rew']))
    pg.click('#m674AttConfirmOk')
    pg.wait_for_timeout(70)
    w2 = pg.evaluate(BAL_JS)
    w2st = pg.evaluate("() => __HA_M674_ATT__.state()")
    print('[S3 week2 day1 applied]', json.dumps({'cash': w2['cash'], 'hud': w2['hudTxt'], 'slot': w2['slotTxt'], 'week': w2st['week'], 'day': w2st['day']}, ensure_ascii=False))
    assert_true(w2st['week'] == 2 and w2st['day'] == 1 and w2['cash'] == bal0['cash'] + 1000, ('S3: 새 주차 1일차 +1,000원', w2st['week'], w2st['day'], w2['cash'] - bal0['cash']))
    assert_true(w2['hudCash'] == w2['slotCash'] == w2['cash'], ('S3: 새 주차 1일차 보상도 HUD = 슬롯 카드 즉시 일치', w2['hudTxt'], w2['slotTxt']))
    assert_true(w2['slotTxt'] == f"{w2['gday']}일차 · {w2['cash']:,}원", ('S3: 새 주차 1일차 슬롯 카드 문구', w2['slotTxt']))
    ui2 = pg.evaluate(BOARD_JS)
    assert_true(ui2['inlineCell8']['t'] == '2주차' and ui2['inlineWeek'] == '2주차 · 1/7일' and ui2['i1']['done'] is True, ('S3: 2주차 1/7일 진행 표시', ui2['inlineWeek'], ui2['inlineCell8'], ui2['i1']))

    # 한 번 더 reload → 2주차 1일차 유지
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1800)
    if not pg.evaluate("() => __HA_M34__.isIntroOpen()"):
        pg.evaluate("() => { try { __HA_M34__.showIntro(); } catch(e){} }")
        pg.wait_for_timeout(350)
    pg.evaluate("() => __HA_M674_ATT__.setTodayForQA('2027-01-08')")
    pg.wait_for_timeout(200)
    rl2 = pg.evaluate("() => ({ state: __HA_M674_ATT__.state() })")
    rl2ui = pg.evaluate(BOARD_JS)
    rl2bal = pg.evaluate(BAL_JS)
    print('[S3 reload day1]', json.dumps({'week': rl2['state']['week'], 'day': rl2['state']['day'], 'inlineWeek': rl2ui['inlineWeek'], 'i1': rl2ui['i1'], 'hud': rl2bal['hudTxt'], 'slot': rl2bal['slotTxt']}, ensure_ascii=False))
    assert_true(rl2['state']['week'] == 2 and rl2['state']['day'] == 1, ('S3: reload 후 2주차 1일차 유지', rl2['state']['week'], rl2['state']['day']))
    assert_true(rl2ui['inlineWeek'] == '2주차 · 1/7일' and rl2ui['i1']['done'] is True and rl2ui['i1']['stamp'] is True, ('S3: reload 후 1일차 도장 유지', rl2ui['inlineWeek'], rl2ui['i1']))
    assert_true(rl2bal['hudCash'] == rl2bal['slotCash'] == w2['cash'], ('S3: reload 후 HUD = 슬롯 카드', rl2bal['hudTxt'], rl2bal['slotTxt']))
    assert_true(len(errs) == 0, ('S3: 콘솔 오류 0', errs[:4]))
    report['S3'] = {'days': days, 'confirm7': {k: cf7[k] for k in ('day', 'en', 'rew')}, 'stamp7': {k: st7['state'][k] for k in ('week', 'day', 'drawReady')},
                    'roll': roll, 'reset_state': {k: rst[k] for k in ('week', 'day', 'dates', 'drawReady', 'lastStampDate', 'totals')},
                    'reset_ui': {k: r[k] for k in ('week', 'inlineWeek', 'cell8', 'inlineCell8', 'm1', 'i1', 'action', 'actionMode', 'actionDis', 'msg', 'inlineMsg', 'banner', 'status')},
                    'guards': guards, 'reload_same_day': {'state': {k: rl['state'][k] for k in ('week', 'day', 'drawReady', 'lastStampDate')}, 'ui': {k: rlui[k] for k in ('inlineWeek', 'inlineCell8', 'i1', 'banner')}},
                    'next_day': {'confirm': {k: cfw[k] for k in ('day', 'en', 'badgeTxt', 'rew', 'title')}, 'applied': {'week': w2st['week'], 'day': w2st['day'], 'cash': w2['cash'], 'hud': w2['hudTxt'], 'slot': w2['slotTxt']},
                                 'ui': {k: ui2[k] for k in ('inlineWeek', 'inlineCell8', 'i1')}},
                    'reload_day1': {'state': {k: rl2['state'][k] for k in ('week', 'day')}, 'ui': {k: rl2ui[k] for k in ('inlineWeek', 'i1')}}}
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
            for name, fn in (('S1', scenario_s1_title_board), ('S2', scenario_s2_confirm_badge_and_sync), ('S3', scenario_s3_week_reset)):
                t0 = time.time()
                try:
                    fn(b, URL, report)
                    print(f'[{name}] PASS ({time.time() - t0:.1f}s)', flush=True)
                except Exception as e:
                    ok = False
                    report[name + '_ERROR'] = str(e)[:1800]
                    print(f'[{name}] FAIL:', str(e)[:1400], flush=True)
                finally:
                    (DATA / 'm676_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
            b.close()
        srv.shutdown()
    except Exception as e:
        ok = False
        print('[FATAL]', str(e)[:1500])
    print('=== M6.7.6 QA', 'ALL PASS' if ok else 'FAILED', '===')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
