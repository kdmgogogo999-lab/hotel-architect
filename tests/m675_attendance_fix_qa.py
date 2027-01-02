#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.5 QA — 「나홀로 호텔 키우기」 1호점 도장 확인창 즉시 사라짐 수정 + 타이틀 이벤트 배너

  원인: m674_attendance.js tick() 이 타이틀이 열려 있으면(introVisible) 매 tick(300ms)마다
        확인 모달을 closeConfirm('introHidden') 으로 닫아, 타이틀 인라인 출석판에서 띄운
        "지금 선택한 호텔('○○○')에 적용할까요?" 가 즉시 사라졌다.

  S0  정적: BUILD=M6.7.5 · m674_attendance/m674_ranking 주입 · 이벤트 배너 토큰 · 확인 모달
      350ms 가드 · tick 전환 전용 닫힘 · v6.7.5 소식 · alert/confirm/prompt 0 · 개인정보 0 ·
      스포일러 0 · 클린 스캔 23파일 0건 · index < 3.8MB · 문서 3종
  S1  타이틀 384×824: 이벤트 배너 노출(#m674EventBanner) — 🎉 EVENT 칩 · 문구 · [오늘 가능] 배지,
      인라인 출석판 바로 위 · 기존 카드 요소/저장 안내와 겹침 0px · 잘림 0px · 카드 스크롤 없음 ·
      스크린샷 screenshots/m675_title_event_banner.png
  S2  핵심 회귀: 인라인 도장 칸을 실제 포인터(pointerdown→pointerup→click)로 탭 → 확인 모달
      "지금 선택한 호텔('○○○')에 적용할까요?" — 열림 직후 350ms 배경 탭 무시 · 3초 대기 후에도
      유지 · [취소] 지급 0 · 다시 탭 → [적용하기] → +1,000원 · 쾅! 도장 · 저장 · 배너 오늘 완료 전환 ·
      reload 유지 · 스크린샷 screenshots/m675_confirm_persists.png
  S3  이벤트 배너 자체를 탭 → 확인 모달 열림 · 3초 후에도 유지 · Escape 닫기 · 🆕 업데이트 소식
      최신 v6.7.5 · 384×369 짧은 화면 배너/출석판 겹침 0 · 콘솔 오류 0
"""
import os, sys, json, re, threading, http.server, socketserver, functools, time, struct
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
TMP = SHOTS / '_m675_tmp'
TMP.mkdir(parents=True, exist_ok=True)
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.7.15'  # M6.7.10에서 최신 빌드 태그 동기화
NOTE_TXT = '💾 원활한 게임 저장을 위해 미니앱에 받아서 플레이하세요'
SPOILER = ('도시 키우기', '도시')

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


def boot_title(b, URL, w=384, h=824, fresh_query=True):
    ctx, pg, errs = new_page(b, w, h)
    pg.goto(URL + '?qa_m675=' + str(int(time.time() * 1000) % 100000), wait_until='load')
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
    """실제 포인터 시퀀스 (move → down → up = pointerdown→pointerup→click) 로 탭한다."""
    box = pg.evaluate("""(sel) => { const e = document.querySelector(sel); if (!e) return null; const r = e.getBoundingClientRect();
      return { x: r.left + r.width / 2, y: r.top + r.height / 2, w: r.width, h: r.height }; }""", sel)
    assert_true(box is not None and box['w'] > 0 and box['h'] > 0, ('탭 대상 표시', sel, box))
    pg.mouse.move(box['x'], box['y'])
    pg.mouse.down()
    pg.mouse.up()
    return box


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
    m673_p = (PARTS / 'm673_patch_notes.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_7_5_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    idx_bytes = (ROOT / 'index.html').stat().st_size
    personal = [re.compile(r'강\s*동\s*명'), re.compile(r'동\s*명'), re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'),
                re.compile(r'(?<!\d)01[016789][-.\s]?\d{3,4}[-.\s]?\d{4}(?!\d)'), re.compile(r'kangdongmyeong', re.I)]
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html,
        'm3_boot_build': f"h3DiagSet('build', '{BUILD}')" in ui and f"build: '{BUILD}'" in ui and f"build: '{BUILD}'" in view,
        'm674_parts': 'm674_ranking' in bld and 'm674_attendance' in bld and 'window.__HA_M674__ = {' in html and 'window.__HA_M674_ATT__ = {' in html,
        'part_build': f"var B = '{BUILD}';" in att_p and f"var B = '{BUILD}';" in rank_p and f"var B = '{BUILD}';" in m673_p,
        'banner_tokens': all(t in att_p for t in ['m674EventBanner', '🎉 EVENT', '출석 도장 찍고 매일 +1,000원!', '7일 완주하면 🎰 랜덤 직원!',
                                                 '오늘 가능', '오늘 완료 · 내일 또 와요!', 'm674e-banner', 'm674EventStatus']),
        'banner_in_html': 'm674EventBanner' in html and 'm674e-banner' in html and '7일 완주하면 🎰 랜덤 직원!' in html,
        'confirm_350ms_guard': 'nowMs() - A.confirmOpenedAt < 350' in att_p and 'A.confirmOpenedAt = nowMs();' in att_p,
        'confirm_propagation_guard': all(t in att_p for t in ['.m674a-cf-card', "['pointerdown', 'pointerup', 'touchstart', 'touchend']"]),
        'tick_transition_only': "else if (iv && !A.introPrev)" in att_p and "if (A.confirmOpen && !A.rolling && introVisible()) closeConfirm('introHidden');" not in att_p,
        'intro_prev_boot': 'A.introPrev = introVisible();' in att_p,
        'banner_above_inline': "inline.parentNode.insertBefore(btn, inline);" in att_p,
        'notes_v675': all(t in m673_p for t in ["v: 'v6.7.5'", '확인창', '이벤트 배너', '랜덤 직원']) and m673_p.index("v: 'v6.7.5'") < m673_p.index("v: 'v6.7.4'") < m673_p.index("v: 'v6.7.3'"),
        'no_dialog_apis': all(t not in rank_p and t not in att_p for t in ['alert(', 'confirm(', 'prompt(']),
        'no_personal_new_parts': all(not rx.search(rank_p) and not rx.search(att_p) for rx in personal),
        'no_spoiler_new_parts': all(s not in rank_p and s not in att_p for s in SPOILER),
        'confirm_copy': all(t in att_p for t in ['지금 선택한 호텔(', '에 적용할까요?', '현금 +1,000원', '랜덤 직원 1명 뽑기', 'm674a-p', '쾅!']),
        'save_note_kept': NOTE_TXT in html,
        'flag_false': 'CITY_PUBLIC_ENABLED = false' in html,
        'index_under_3_8m': idx_bytes < 3_800_000,
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m675_attendance_fix_qa.py' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m675_attendance_fix_qa.py' in roadmap,
        'docs_notes': ('M6.7.5' in notes) and ('tests/m675_attendance_fix_qa.py' in notes) and ('S0' in notes) and ('S1' in notes) and ('S2' in notes) and ('S3' in notes),
    }
    scan = m663qa.clean_scan()
    (DATA / 'm675_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 23
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count'], 'index_bytes': idx_bytes}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']}, 'index_bytes': idx_bytes}


# =============================================================================
# S1 — 타이틀 384×824 이벤트 배너
# =============================================================================
TITLE_JS = """() => {
  """ + rect_js() + """
  const q = s => document.querySelector(s);
  const card = q('#m34Intro .m34-intro-card');
  const ban = q('#m674EventBanner');
  const banKids = ban ? [...ban.querySelectorAll('span')] : [];
  const cells = [...document.querySelectorAll('#m674AttInline .m674a-cell')];
  return {
    introOpen: window.__HA_M34__ ? __HA_M34__.isIntroOpen() : null,
    card: R(card), cardScroll: [card.scrollHeight, card.clientHeight],
    studio: R(q('.m34-studio')), title: R(q('.m34-title')), copy: R(q('.m34-copy')), slotbox: R(q('.m34-slotbox')), start: R(q('#m34StartBtn')),
    note: R(q('#m671SaveNote')), cr: R(q('.m34-copyright')), notesBtn: R(q('#m673NotesBtn')), rankBtn: R(q('#m674TitleBtn')),
    hint: R(q('.m46-intro-hint')), inline: R(q('#m674AttInline')), grid: R(q('#m674InGrid')),
    banner: R(ban), bannerCls: ban ? ban.className : null, bannerState: ban ? ban.getAttribute('data-state') : null,
    bannerTxt: ban ? ban.innerText.replace(/\\s+/g, ' ').trim() : '', bannerStatus: (q('#m674EventStatus') || {}).textContent || '',
    bannerSize: ban ? [ban.scrollWidth, ban.clientWidth, ban.scrollHeight, ban.clientHeight] : null,
    bannerKids: banKids.map(e => ({ cls: e.className, sw: e.scrollWidth, cw: e.clientWidth, sh: e.scrollHeight, ch: e.clientHeight, txt: e.textContent })),
    bannerZ: ban ? getComputedStyle(ban).zIndex : null,
    bannerBg: ban ? getComputedStyle(ban).backgroundImage : null,
    cells: cells.map(c => ({ id: c.id, tag: c.tagName, rect: R(c) })),
    removed: { gift: !!q('#m34GiftBtn'), branch: !!q('#m38IntroBranchBtn'), idea: !!q('#m34IdeaBtn'), prev: (() => { const e = q('#m664PreviewBtn'); if (!e) return false; const cs = getComputedStyle(e), r = e.getBoundingClientRect(); return !(cs.opacity === '0' && cs.pointerEvents === 'none' && (r.right <= 0 || r.left >= innerWidth || r.bottom <= 0 || r.top >= innerHeight)); })(), sub: !!q('.m34-sub-actions') },
    rankText: (q('#m674TitleBtn') || {}).textContent || '', notesText: (q('#m673NotesBtn') || {}).textContent || '',
    noteTxt: (q('#m671SaveNote') || {}).textContent || '', inlineTxt: (q('#m674AttInline') || {}).innerText || '',
    vw: innerWidth, vh: innerHeight, cityPublic: __HA_M67__ ? __HA_M67__.cityPublic() : null
  };
}"""


def scenario_s1_title_banner(b, URL, report):
    ctx, pg, errs = boot_title(b, URL)
    pg.wait_for_timeout(250)
    t = pg.evaluate(TITLE_JS)
    print('[S1 title]', json.dumps({k: t[k] for k in ('card', 'cardScroll', 'banner', 'bannerCls', 'bannerState', 'bannerStatus', 'bannerTxt', 'inline', 'note', 'cr')}, ensure_ascii=False)[:1200])
    assert_true(t['introOpen'] is True, ('S1: 타이틀 열림', t['introOpen']))
    assert_true(t['banner'] is not None, ('S1: 이벤트 배너 존재', t['banner']))
    assert_true('EVENT' in t['bannerTxt'] and '출석 도장 찍고 매일 +1,000원!' in t['bannerTxt'] and '7일 완주하면 🎰 랜덤 직원!' in t['bannerTxt'], ('S1: 배너 문구', t['bannerTxt']))
    assert_true(t['bannerState'] == 'can' and t['bannerStatus'] == '오늘 가능' and 'can' in (t['bannerCls'] or ''), ('S1: 오늘 가능 강조 배지', t['bannerState'], t['bannerStatus'], t['bannerCls']))
    assert_true('linear-gradient' in (t['bannerBg'] or ''), ('S1: 코랄/골드 강조 배경', (t['bannerBg'] or '')[:80]))
    # 인라인 출석판 바로 위
    assert_true(t['banner'][3] <= t['inline'][1] + 0.5 and t['inline'][1] - t['banner'][3] <= 12, ('S1: 배너가 출석판 바로 위', t['banner'], t['inline'], t['start']))
    assert_true(abs(t['banner'][0] - t['inline'][0]) <= 1 and abs(t['banner'][2] - t['inline'][2]) <= 1, ('S1: 배너 ↔ 출석판 좌우 폭 정렬', t['banner'], t['inline']))
    assert_true(t['banner'][3] - t['banner'][1] >= 44, ('S1: 배너 터치 44px+', t['banner']))
    assert_true(t['bannerSize'][0] <= t['bannerSize'][1] + 1 and t['bannerSize'][2] <= t['bannerSize'][3] + 1, ('S1: 배너 자체 잘림 0', t['bannerSize']))
    for k in t['bannerKids']:
        assert_true(k['sw'] <= k['cw'] + 1 and k['sh'] <= k['ch'] + 1, ('S1: 배너 내부 문구 잘림 0', k))
    # 기존 요소와 겹침 0
    for k in ('studio', 'title', 'copy', 'slotbox', 'start', 'inline', 'hint', 'note', 'cr', 'notesBtn', 'rankBtn'):
        assert_true(_ov(t['banner'], t[k]) == 0, ('S1: 배너 ↔ ' + k + ' 겹침 0px', t['banner'], t[k]))
    assert_true(t['banner'][0] >= t['card'][0] and t['banner'][2] <= t['card'][2], ('S1: 배너 카드 안', t['banner'], t['card']))
    assert_true(t['cardScroll'][0] <= t['cardScroll'][1] + 1, ('S1: 384×824 카드 스크롤 없음', t['cardScroll']))
    assert_true(t['card'][1] >= 0 and t['card'][3] <= t['vh'], ('S1: 카드 화면 안(잘림 0)', t['card'], t['vh']))
    assert_true(t['noteTxt'] == NOTE_TXT, ('S1: 저장 안내 문구 유지', t['noteTxt']))
    assert_true(all(_ov(t['banner'], c['rect']) == 0 for c in t['cells']), ('S1: 배너 ↔ 도장 칸 겹침 0', t['banner']))
    assert_true(not any(t['removed'].values()), ('S1: 타이틀 보조 버튼 4종 미표시 유지', t['removed']))
    assert_true(t['rankText'] == '🏆 랭킹/인증' and t['notesText'] == '🆕 업데이트 소식', ('S1: 기존 칩 유지', t['rankText'], t['notesText']))
    assert_true(t['cityPublic'] is False, ('S1: CITY_PUBLIC_ENABLED=false', t['cityPublic']))
    shot = str(SHOTS / 'm675_title_event_banner.png')
    pg.screenshot(path=shot)
    print('[screenshot]', shot)
    assert_true(len(errs) == 0, ('S1: 콘솔 오류 0', errs[:4]))
    report['S1'] = {'title': {k: t[k] for k in ('card', 'cardScroll', 'banner', 'bannerCls', 'bannerState', 'bannerStatus', 'bannerTxt', 'inline', 'note', 'cr', 'rankBtn', 'notesBtn')},
                    'shot': shot}
    ctx.close()


# =============================================================================
# S2 — 핵심 회귀: 인라인 도장 칸 실제 탭 → 확인 모달 3초 유지 → [적용하기] +1,000원
# =============================================================================
def scenario_s2_confirm_persists(b, URL, report):
    ctx, pg, errs = boot_title(b, URL)
    pg.wait_for_timeout(250)
    pg.evaluate("""() => { window.__m675ev = [];
      ['pointerdown','pointerup','click'].forEach(n => document.addEventListener(n, e => {
        const t = e.target; window.__m675ev.push({ n, id: t && t.id, cls: t && t.className && String(t.className).slice(0, 30), tag: t && t.tagName,
          inCell: !!(t && t.closest && t.closest('#m674InCell1')), inBanner: !!(t && t.closest && t.closest('#m674EventBanner')) });
      }, true)); }""")
    pre = pg.evaluate("""() => ({ cellTag: (document.getElementById('m674InCell1') || {}).tagName,
      state: __HA_M674_ATT__.state(), banner: __HA_M674_ATT__.bannerState(), status: document.getElementById('m674EventStatus').textContent,
      ls: localStorage.getItem('ha_m674_att'), cash: __HA.G.cash })""")
    print('[S2 pre]', json.dumps(pre, ensure_ascii=False))
    assert_true(pre['cellTag'] == 'BUTTON' and pre['banner'] == 'can' and pre['status'] == '오늘 가능', ('S2: 1일차 칸 버튼 · 오늘 가능 상태', pre))
    cash0 = pre['cash']
    assert_true(pre['ls'] is None, ('S2: 열기 전 ha_m674_att 생성 0', pre['ls']))

    # ① 실제 포인터로 도장 칸 탭
    tap_real(pg, '#m674InCell1')
    pg.wait_for_timeout(30)
    ev = pg.evaluate("() => window.__m675ev.slice(-8)")
    cf = pg.evaluate("""() => ({ open: __HA_M674_ATT__.isConfirmOpen(), hidden: document.getElementById('m674AttConfirm').hidden,
      msg: document.getElementById('m674AttConfirmMsg').textContent, title: document.getElementById('m674AttConfirmTitle').textContent,
      rew: document.getElementById('m674AttConfirmRew').textContent, cancel: document.getElementById('m674AttConfirmCancel').textContent,
      ok: document.getElementById('m674AttConfirmOk').textContent,
      rect: (() => { const r = document.getElementById('m674AttConfirm').getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; })(),
      z: getComputedStyle(document.getElementById('m674AttConfirm')).zIndex, stats: __HA_M674_ATT__.stats() })""")
    print('[S2 confirm open]', json.dumps(cf, ensure_ascii=False), json.dumps(ev, ensure_ascii=False))
    assert_true(any(e['n'] == 'pointerdown' and e.get('inCell') for e in ev) and any(e['n'] == 'pointerup' and e.get('inCell') for e in ev) and any(e['n'] == 'click' and e.get('inCell') for e in ev),
                ('S2: 실제 포인터 시퀀스(pointerdown→pointerup→click)로 탭', ev))
    assert_true(cf['open'] is True and cf['hidden'] is False and int(cf['z']) >= 10140, ('S2: 확인 모달 열림', cf))
    assert_true(cf['msg'] == "지금 선택한 호텔('나의 첫 호텔')에 적용할까요?", ('S2: 필수 문구 + 활성 호텔명', cf['msg']))
    assert_true('현금 +1,000원' in cf['rew'] and cf['cancel'] == '취소' and cf['ok'] == '적용하기', ('S2: 보상·버튼', cf['rew'], cf['cancel'], cf['ok']))
    assert_true(cf['rect'] == [0, 0, 384, 824], ('S2: 확인 모달 fixed inset 0', cf['rect']))

    # ② 열림 직후 350ms 내 배경 탭은 무시 (같은 탭/합성 클릭으로 닫히지 않음)
    pg.mouse.click(6, 410)
    pg.wait_for_timeout(60)
    early = pg.evaluate("() => ({ open: __HA_M674_ATT__.isConfirmOpen(), hidden: document.getElementById('m674AttConfirm').hidden, stats: __HA_M674_ATT__.stats() })")
    print('[S2 early backdrop]', json.dumps(early, ensure_ascii=False))
    assert_true(early['open'] is True and early['hidden'] is False and early['stats']['cancels'] == 0, ('S2: 열림 직후 350ms 배경 탭 무시', early))

    # ③ 3초 대기 후에도 그대로 유지 (이전 버그: tick 300ms 안에 사라짐)
    pg.wait_for_timeout(3000)
    late = pg.evaluate("""() => ({ open: __HA_M674_ATT__.isConfirmOpen(), hidden: document.getElementById('m674AttConfirm').hidden,
      msg: document.getElementById('m674AttConfirmMsg').textContent, stats: __HA_M674_ATT__.stats(),
      visible: (() => { const r = document.getElementById('m674AttConfirm').getBoundingClientRect(); return r.width > 0 && r.height > 0; })() })""")
    print('[S2 3s later]', json.dumps(late, ensure_ascii=False))
    assert_true(late['open'] is True and late['hidden'] is False and late['visible'] is True, ('S2: 3초 대기 후에도 확인 모달 유지', late))
    assert_true(late['msg'] == "지금 선택한 호텔('나의 첫 호텔')에 적용할까요?", ('S2: 3초 후 문구 그대로', late['msg']))
    assert_true(late['stats']['cancels'] == 0 and late['stats']['confirms'] == 1, ('S2: 자동 취소 0', late['stats']))
    shot = str(SHOTS / 'm675_confirm_persists.png')
    pg.screenshot(path=shot)
    print('[screenshot]', shot)

    # ④ [취소] → 지급 0
    pg.click('#m674AttConfirmCancel')
    pg.wait_for_timeout(120)
    c = pg.evaluate("() => ({ open: __HA_M674_ATT__.isConfirmOpen(), cash: __HA.G.cash, day: __HA_M674_ATT__.state().day, cancels: __HA_M674_ATT__.stats().cancels, ls: localStorage.getItem('ha_m674_att') })")
    assert_true(c['open'] is False and c['cash'] == cash0 and c['day'] == 0 and c['cancels'] == 1 and c['ls'] is None, ('S2: [취소] → 지급 0·상태 0', c))

    # ⑤ 다시 실제 탭 → [적용하기] → +1,000원 · 쾅! 도장
    tap_real(pg, '#m674InCell1')
    pg.wait_for_timeout(420)  # 350ms 가드 이후 [적용하기] 클릭
    assert_true(pg.evaluate("() => __HA_M674_ATT__.isConfirmOpen()"), ('S2: 재탭 확인 모달 열림', None))
    pg.click('#m674AttConfirmOk')
    pg.wait_for_timeout(180)
    done = pg.evaluate("""() => ({ open: __HA_M674_ATT__.isConfirmOpen(), hidden: document.getElementById('m674AttConfirm').hidden,
      cash: __HA.G.cash, state: __HA_M674_ATT__.state(), stats: __HA_M674_ATT__.stats(),
      bang: !!document.querySelector('#m674InCell1 .m674a-bang'), just: !!document.querySelector('#m674InCell1.just'),
      stamp: !!document.querySelector('#m674InCell1 .m674a-stamp'), particles: document.querySelectorAll('#m674InCell1 .m674a-p').length,
      inlineMsg: (document.getElementById('m674InMsg') || {}).textContent || '',
      bannerState: __HA_M674_ATT__.bannerState(), bannerStatus: (document.getElementById('m674EventStatus') || {}).textContent || '',
      bannerCls: document.getElementById('m674EventBanner').className,
      ls: localStorage.getItem('ha_m674_att') })""")
    print('[S2 applied]', json.dumps({'open': done['open'], 'cash': done['cash'], 'bang': done['bang'], 'just': done['just'], 'stamp': done['stamp'], 'particles': done['particles'], 'bannerState': done['bannerState'], 'bannerStatus': done['bannerStatus'], 'inlineMsg': done['inlineMsg'], 'state': done['state']}, ensure_ascii=False)[:900])
    assert_true(done['open'] is False and done['hidden'] is True, ('S2: [적용하기] 후 확인 모달 닫힘', done['open']))
    assert_true(done['cash'] == cash0 + 1000, ('S2: [적용하기] → 현금 +1,000원', cash0, done['cash']))
    assert_true(done['state']['day'] == 1 and done['state']['lastStampDate'] == pg.evaluate("() => __HA_M674_ATT__.today()"), ('S2: 1일차 도장 기록', done['state']))
    assert_true(done['bang'] and done['just'] and done['stamp'] and done['particles'] > 0, ('S2: 쾅! 도장 + 파티클', done['bang'], done['just'], done['stamp'], done['particles']))
    assert_true(done['ls'] is not None and '"day":1' in done['ls'], ('S2: ha_m674_att 저장', (done['ls'] or '')[:80]))
    assert_true(done['bannerState'] == 'done' and done['bannerStatus'] == '오늘 완료 · 내일 또 와요!' and 'done' in done['bannerCls'], ('S2: 배너 오늘 완료 표시', done['bannerState'], done['bannerStatus'], done['bannerCls']))
    assert_true('도장 완료' in done['inlineMsg'] or '완료' in done['inlineMsg'], ('S2: 출석판 완료 문구', done['inlineMsg']))

    # ⑥ 이미 찍은 날 배너 탭 → 차단(확인 모달 안 열림)
    taps0 = pg.evaluate("() => __HA_M674_ATT__.bannerTaps()")
    tap_real(pg, '#m674EventBanner')
    pg.wait_for_timeout(200)
    dup = pg.evaluate("() => ({ open: __HA_M674_ATT__.isConfirmOpen(), day: __HA_M674_ATT__.state().day, cash: __HA.G.cash, blocked: __HA_M674_ATT__.stats().blocked, taps: __HA_M674_ATT__.bannerTaps(), msg: (document.getElementById('m674InMsg') || {}).textContent || '' })")
    print('[S2 banner done tap]', json.dumps(dup, ensure_ascii=False))
    assert_true(dup['open'] is False and dup['day'] == 1 and dup['cash'] == cash0 + 1000 and dup['blocked'] >= 1 and dup['taps'] == taps0 + 1, ('S2: 오늘 완료 상태 배너 탭 → 차단', dup))

    # ⑦ reload 후에도 도장 상태 + 배너 오늘 완료 유지
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1800)
    if not pg.evaluate("() => __HA_M34__.isIntroOpen()"):
        pg.evaluate("() => { try { __HA_M34__.showIntro(); } catch(e){} }")
        pg.wait_for_timeout(350)
    rl = pg.evaluate("""() => ({ state: __HA_M674_ATT__.state(), banner: __HA_M674_ATT__.bannerState(),
      status: (document.getElementById('m674EventStatus') || {}).textContent || '', cash: __HA.G.cash,
      cell1Done: !!document.querySelector('#m674InCell1.done') })""")
    print('[S2 reload]', json.dumps(rl, ensure_ascii=False))
    assert_true(rl['state']['day'] == 1 and rl['banner'] == 'done' and rl['status'] == '오늘 완료 · 내일 또 와요!' and rl['cell1Done'] is True, ('S2: reload 후 도장·배너 상태 유지', rl))
    assert_true(len(errs) == 0, ('S2: 콘솔 오류 0', errs[:4]))
    report['S2'] = {'pre': pre, 'events': ev, 'confirm': cf, 'early_backdrop': early, 'after_3s': late, 'cancel': c,
                    'applied': {k: done[k] for k in ('open', 'cash', 'bang', 'just', 'stamp', 'particles', 'bannerState', 'bannerStatus', 'inlineMsg', 'state')},
                    'dup_banner': dup, 'reload': rl, 'shot': shot}
    ctx.close()


# =============================================================================
# S3 — 이벤트 배너 탭 → 확인 모달 유지 · v6.7.5 소식 · 384×369
# =============================================================================
def scenario_s3_banner_tap_and_notes(b, URL, report):
    ctx, pg, errs = boot_title(b, URL)
    pg.wait_for_timeout(250)
    # 배너 탭 → 확인 모달
    tap_real(pg, '#m674EventBanner')
    pg.wait_for_timeout(60)
    cf = pg.evaluate("""() => ({ open: __HA_M674_ATT__.isConfirmOpen(), hidden: document.getElementById('m674AttConfirm').hidden,
      msg: document.getElementById('m674AttConfirmMsg').textContent, rew: document.getElementById('m674AttConfirmRew').textContent,
      taps: __HA_M674_ATT__.bannerTaps(), stats: __HA_M674_ATT__.stats() })""")
    print('[S3 banner tap]', json.dumps(cf, ensure_ascii=False))
    assert_true(cf['open'] is True and cf['hidden'] is False and cf['taps'] == 1, ('S3: 배너 탭 → 확인 모달 열림', cf))
    assert_true(cf['msg'] == "지금 선택한 호텔('나의 첫 호텔')에 적용할까요?" and '현금 +1,000원' in cf['rew'], ('S3: 배너 확인 모달 문구', cf['msg'], cf['rew']))
    pg.wait_for_timeout(3000)
    late = pg.evaluate("() => ({ open: __HA_M674_ATT__.isConfirmOpen(), hidden: document.getElementById('m674AttConfirm').hidden, cancels: __HA_M674_ATT__.stats().cancels })")
    print('[S3 banner 3s]', json.dumps(late, ensure_ascii=False))
    assert_true(late['open'] is True and late['hidden'] is False and late['cancels'] == 0, ('S3: 배너로 연 확인 모달 3초 유지', late))
    # Escape → 닫힘 (지급 0)
    pg.keyboard.press('Escape')
    pg.wait_for_timeout(120)
    esc = pg.evaluate("() => ({ open: __HA_M674_ATT__.isConfirmOpen(), hidden: document.getElementById('m674AttConfirm').hidden, day: __HA_M674_ATT__.state().day })")
    assert_true(esc['open'] is False and esc['hidden'] is True and esc['day'] == 0, ('S3: Escape 로 확인 모달 닫힘', esc))

    # 배경 탭(350ms 이후) → 닫힘
    tap_real(pg, '#m674EventBanner')
    pg.wait_for_timeout(420)
    pg.mouse.click(6, 410)
    pg.wait_for_timeout(120)
    bd = pg.evaluate("() => ({ open: __HA_M674_ATT__.isConfirmOpen(), cancels: __HA_M674_ATT__.stats().cancels, openNow: __HA_M674_ATT__.isConfirmOpen() })")
    print('[S3 backdrop after 350ms]', json.dumps(bd, ensure_ascii=False))
    assert_true(bd['open'] is False and bd['cancels'] >= 1, ('S3: 350ms 이후 배경 탭으로 닫힘', bd))
    report['S3'] = {'banner_tap': cf, 'after_3s': late, 'escape': esc, 'backdrop': bd}

    # 🆕 업데이트 소식 v6.7.5
    pg.click('#m673NotesBtn')
    pg.wait_for_timeout(200)
    nt = pg.evaluate("""() => { const m = document.getElementById('m673NotesModal'); const list = document.getElementById('m673NotesList');
      const first = list.querySelector('[data-m673ver="v6.7.14"]'); const v675 = list.querySelector('[data-m673ver="v6.7.6"]');
      return { open: __HA_M673__.isOpen(), vers: [...m.querySelectorAll('[data-m673ver]')].map(e => e.getAttribute('data-m673ver')),
        firstTxt: first ? first.innerText.replace(/\\s+/g, ' ').trim() : '', latest: first ? !!first.querySelector('.m673-badge') : false,
        has675: !!v675, txt: list.innerText, ls: JSON.stringify(localStorage) }; }""")
    print('[S3 notes]', json.dumps({k: nt[k] for k in ('open', 'vers', 'firstTxt', 'latest', 'has675')}, ensure_ascii=False)[:800])
    assert_true(nt['open'] is True and nt['vers'][0] == 'v6.7.14' and nt['latest'] is True and nt['has675'] is True, ('S3: 최신 소식 v6.7.9 · v6.7.6 유지', nt['vers']))
    assert_true('회전문' in nt['firstTxt'] and '정문' in nt['firstTxt'] and '? 도움말' in nt['firstTxt'], ('S3: v6.7.14 항목 내용', nt['firstTxt']))
    assert_true('도시' not in nt['txt'], ('S3: 미공개 모드 스포일러 0', nt['txt'][:200]))
    pg.click('#m673NotesClose')
    pg.wait_for_timeout(120)
    assert_true(pg.evaluate("() => !__HA_M673__.isOpen()"), ('S3: 소식 닫기', None))
    report['S3']['notes'] = {k: nt[k] for k in ('open', 'vers', 'firstTxt', 'latest', 'has675')}

    # 384×369 짧은 화면: 배너·출석판 렌더 + 좌우 잘림 0 + 서로 겹침 0
    ctx2, pg2, errs2 = boot_title(b, URL, 384, 369)
    pg2.wait_for_timeout(250)
    s = pg2.evaluate("""() => { """ + rect_js() + """
      const ban = document.getElementById('m674EventBanner'); const inl = document.getElementById('m674AttInline');
      return { banner: R(ban), inline: R(inl), size: ban ? [ban.scrollWidth, ban.clientWidth, ban.scrollHeight, ban.clientHeight] : null,
        flow: ban && inl ? [ban.offsetTop + ban.offsetHeight, inl.offsetTop] : null,
        txt: ban ? ban.innerText.replace(/\\s+/g, ' ').trim() : '', status: (document.getElementById('m674EventStatus') || {}).textContent || '' }; }""")
    print('[S3 short 369]', json.dumps(s, ensure_ascii=False)[:500])
    assert_true(s['banner'] is not None and s['banner'][3] - s['banner'][1] >= 44, ('S3: 384×369 배너 표시', s['banner']))
    assert_true(s['flow'][0] <= s['flow'][1] + 1 and _ov(s['banner'], s['inline']) == 0, ('S3: 369 배너 ↔ 출석판 겹침 0', s['flow'], s['banner'], s['inline']))
    assert_true(s['size'][0] <= s['size'][1] + 1 and s['size'][2] <= s['size'][3] + 1, ('S3: 369 배너 잘림 0', s['size']))
    assert_true(s['status'] == '오늘 가능' and '7일 완주하면 🎰 랜덤 직원!' in s['txt'], ('S3: 369 배너 문구', s['txt']))
    shot_short = str(TMP / 'm675_short_369.png')
    pg2.screenshot(path=shot_short)
    assert_true(len(errs) == 0, ('S3: 콘솔 오류 0', errs[:4]))
    assert_true(len(errs2) == 0, ('S3: 369 콘솔 오류 0', errs2[:4]))
    report['S3']['short'] = {'banner': s['banner'], 'inline': s['inline'], 'size': s['size'], 'shot': shot_short}
    ctx.close()
    ctx2.close()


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
            for name, fn in (('S1', scenario_s1_title_banner), ('S2', scenario_s2_confirm_persists), ('S3', scenario_s3_banner_tap_and_notes)):
                t0 = time.time()
                try:
                    fn(b, URL, report)
                    print(f'[{name}] PASS ({time.time() - t0:.1f}s)', flush=True)
                except Exception as e:
                    ok = False
                    report[name + '_ERROR'] = str(e)[:1800]
                    print(f'[{name}] FAIL:', str(e)[:1400], flush=True)
                finally:
                    (DATA / 'm675_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
            b.close()
        srv.shutdown()
    except Exception as e:
        ok = False
        print('[FATAL]', str(e)[:1500])
    print('=== M6.7.5 QA', 'ALL PASS' if ok else 'FAILED', '===')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
