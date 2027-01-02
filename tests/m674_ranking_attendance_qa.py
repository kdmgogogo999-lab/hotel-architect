#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.4 QA — 「나홀로 호텔 키우기」
  ① 🏆 명예의 전당(자산 등급제 · 내 호텔 슬롯 TOP 10) & 📸 내 기록 인증 카드(PNG 저장 + 문구 복사)
  ② 📅 주간 출석 도장(1~7일) & 7일 완주 🎰 랜덤 직원 뽑기 (타이틀 인라인 출석판 · 확인 모달 · 진입 자동 팝업)

  S0  정적: BUILD=M6.7.4 · m674_ranking/m674_attendance 주입 · 타이틀 보조 버튼 4종 제거 · v6.7.4 소식 ·
      alert/confirm/prompt 0 · 개인정보 0 · 스포일러 0 · 클린 스캔 0건 · 3.8MB 이하 · 문서 3종
  S1  타이틀 384×824 + 🏆 명예의 전당: 겹침 0px · 인라인 7일 출석판 · 보조 버튼 4종 미표시 ·
      등급 배지/진행 막대(동→은 7,000원) · 슬롯 TOP 10(1개 안내 + 다중 슬롯 정렬·메달) · 스크린샷
  S2  📸 인증 카드: Canvas 1080×1080 PNG(naturalWidth>0) · <a download="hotel-record.png"> 실제 다운로드(PNG 1080²) ·
      문구 복사(클립보드 일치·체크섬·개인정보 0) · 정렬 탭 전환 · 스크린샷 m674_ranking_modal.png / m674_record_card.png
  S3  모바일 384×369 + 384×824 겹침 0px(타이틀·게임 상단 🏆) + 🆕 업데이트 소식 v6.7.4 노출
  S4  첫 진입 자동 출석판 → 1일차 칸 탭 → 확인 모달 "지금 선택한 호텔('○○○')에 적용할까요?" → [적용하기]
      → 쾅! 도장 + +1,000원 지급·저장 → 같은 날 중복 수령 차단 · 재진입 시 자동 팝업 없음
  S5  7일차(QA 날짜 훅) → 🎰 랜덤 직원 뽑기 → 슬롯 릴 1.8~2.2초 회전 → 실제 직원 명단 +1명·저장 유지 →
      결과 카드 → 다음 주 리셋 → reload 유지 → 다음 날 새 주차 1일차 도장 가능 · 스크린샷 m674_attendance_slot.png
"""
import os, sys, json, re, threading, http.server, socketserver, functools, time, base64, struct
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
TMP = SHOTS / '_m674_tmp'
TMP.mkdir(parents=True, exist_ok=True)
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.7.14'  # M6.7.10에서 최신 빌드 태그 동기화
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
    ctx.grant_permissions(['clipboard-read', 'clipboard-write'])
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    return ctx, pg, errs


def boot_title(b, URL, w=384, h=824):
    ctx, pg, errs = new_page(b, w, h)
    pg.goto(URL + '?qa_m674=' + str(int(time.time() * 1000) % 100000), wait_until='load')
    pg.wait_for_timeout(1600)
    ok = pg.evaluate("() => !!(window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen())")
    if not ok:
        pg.evaluate("() => { try { __HA_M49__.suppressPending(); } catch(e){} try { __HA_M46__.guide.ok(); } catch(e){} try { __HA_M34__.showIntro(); } catch(e){} }")
        pg.wait_for_timeout(300)
    return ctx, pg, errs


def enter_game(pg):
    pg.evaluate("""() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){}
      try { __HA_M49__.suppressPending(); } catch(e){}
      try { __HA_M46__.guide.ok(); } catch(e){}
      try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} }""")


def _ov(a, b):
    if a is None or b is None:
        return 0
    w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1])
    return round(max(0, w) * max(0, h), 1)


def png_size(path):
    b = Path(path).read_bytes()
    assert_true(b[:8] == b'\x89PNG\r\n\x1a\n', 'PNG 시그니처', str(path))
    w, h = struct.unpack('>II', b[16:24])
    return w, h, len(b)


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
    m664_p = (PARTS / 'm664_preview_gallery.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_7_4_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    idx_bytes = (ROOT / 'index.html').stat().st_size
    personal = [re.compile(r'강\s*동\s*명'), re.compile(r'동\s*명'), re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'),
                re.compile(r'(?<!\d)01[016789][-.\s]?\d{3,4}[-.\s]?\d{4}(?!\d)'), re.compile(r'kangdongmyeong', re.I)]
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html,
        'm3_boot_build': f"h3DiagSet('build', '{BUILD}')" in ui and f"build: '{BUILD}'" in ui and f"build: '{BUILD}'" in view,
        'm674_parts': 'm674_ranking' in bld and 'm674_attendance' in bld and 'window.__HA_M674__ = {' in html and 'window.__HA_M674_ATT__ = {' in html,
        'm674_ids': all(t in html for t in ['m674TitleBtn', 'm674RankModal', 'm674CardCanvas', 'm674SaveLink', 'm674CopyBtn', 'm674AttInline', 'm674AttModal', 'm674AttConfirm', 'm674ReelCanvas']),
        'title_buttons_removed': all(f'id="{x}"' not in html for x in ['m34GiftBtn', 'm38IntroBranchBtn', 'm34IdeaBtn']) and '.m34-sub-actions">' not in html and 'var M664_CAPTURE_BTN_ENABLED = true' in m664_p and 'btn.className = \'m664-capture-btn\'' in m664_p,
        'notes_v674': all(t in m673_p for t in ["v: 'v6.7.4'", '주간 출석 도장', '랜덤 직원 뽑기', '명예의 전당']) and m673_p.index("v: 'v6.7.4'") < m673_p.index("v: 'v6.7.3'"),
        'no_dialog_apis': all(t not in rank_p and t not in att_p for t in ['alert(', 'confirm(', 'prompt(']),
        'no_personal_new_parts': all(not rx.search(rank_p) and not rx.search(att_p) for rx in personal),
        'no_spoiler_new_parts': all(s not in rank_p and s not in att_p for s in SPOILER),
        'confirm_copy': all(t in att_p for t in ['지금 선택한 호텔(', '에 적용할까요?', '현금 +1,000원', '랜덤 직원 1명 뽑기', 'm674a-p', '쾅!']),
        'save_note_kept': NOTE_TXT in html,
        'flag_false': 'CITY_PUBLIC_ENABLED = false' in html,
        'index_under_3_8m': idx_bytes < 3_800_000,
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m674_ranking_attendance_qa.py' in readme and 'tests/qa_m674.py' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m674_ranking_attendance_qa.py' in roadmap,
        'docs_notes': ('M6.7.4' in notes) and ('tests/m674_ranking_attendance_qa.py' in notes) and ('S4' in notes) and ('S5' in notes),
    }
    scan = m663qa.clean_scan()
    (DATA / 'm674_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 23
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count'], 'index_bytes': idx_bytes}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']}, 'index_bytes': idx_bytes}


# =============================================================================
# S1 — 타이틀 384×824 + 🏆 명예의 전당 (등급·진행 막대·TOP 10)
# =============================================================================
TITLE_JS = """() => {
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left*10)/10, Math.round(r.top*10)/10, Math.round(r.right*10)/10, Math.round(r.bottom*10)/10]; };
  const q = s => document.querySelector(s);
  const card = q('#m34Intro .m34-intro-card');
  const cells = [...document.querySelectorAll('#m674AttInline .m674a-cell')];
  return {
    card: R(card), cardScroll: [card.scrollHeight, card.clientHeight],
    studio: R(q('.m34-studio')), title: R(q('.m34-title')), copy: R(q('.m34-copy')), slotbox: R(q('.m34-slotbox')), start: R(q('#m34StartBtn')),
    note: R(q('#m671SaveNote')), cr: R(q('.m34-copyright')), notesBtn: R(q('#m673NotesBtn')), rankBtn: R(q('#m674TitleBtn')),
    inline: R(q('#m674AttInline')), grid: R(q('#m674InGrid')),
    cells: cells.map(c => ({ id: c.id, tag: c.tagName, rect: R(c), text: c.innerText.replace(/\\s+/g, ' ').trim(), sh: c.scrollHeight, ch: c.clientHeight })),
    removed: { gift: !!q('#m34GiftBtn'), branch: !!q('#m38IntroBranchBtn'), idea: !!q('#m34IdeaBtn'), prev: (() => { const e = q('#m664PreviewBtn'); if (!e) return false; const cs = getComputedStyle(e), r = e.getBoundingClientRect(); return !(cs.opacity === '0' && cs.pointerEvents === 'none' && (r.right <= 0 || r.left >= innerWidth || r.bottom <= 0 || r.top >= innerHeight)); })(), sub: !!q('.m34-sub-actions') },
    rankText: (q('#m674TitleBtn') || {}).textContent || '', notesText: (q('#m673NotesBtn') || {}).textContent || '',
    noteTxt: (q('#m671SaveNote') || {}).textContent || '', crText: (q('.m34-copyright') || {}).textContent || '',
    rankSize: q('#m674TitleBtn') ? [q('#m674TitleBtn').scrollWidth, q('#m674TitleBtn').clientWidth, q('#m674TitleBtn').scrollHeight, q('#m674TitleBtn').clientHeight] : null,
    vw: innerWidth, vh: innerHeight, cityPublic: __HA_M67__ ? __HA_M67__.cityPublic() : null,
    introOpen: window.__HA_M34__ ? __HA_M34__.isIntroOpen() : null,
    tier: __HA_M674__.tierOf(3000), tiers: __HA_M674__.tiers().map(t => t.name + ':' + t.min),
    inlineTxt: (q('#m674AttInline') || {}).innerText || ''
  };
}"""


def scenario_s1_title_and_ranking(b, URL, report):
    ctx, pg, errs = boot_title(b, URL)
    pg.wait_for_timeout(200)
    t = pg.evaluate(TITLE_JS)
    print('[S1 title]', json.dumps({k: t[k] for k in ('card', 'cardScroll', 'rankBtn', 'studio', 'notesBtn', 'inline', 'removed', 'cityPublic')}, ensure_ascii=False)[:900])
    assert_true(t['introOpen'] is True, ('S1: 타이틀 열림', t['introOpen']))
    assert_true(not any(t['removed'].values()), ('S1: 타이틀 보조 버튼 4종(이달의 선물/지점 이적/아이디어/게임 미리보기) 제거', t['removed']))
    assert_true(t['rankBtn'] is not None and t['rankText'] == '🏆 랭킹/인증', ('S1: 타이틀 🏆 랭킹/인증 칩', t['rankText'], t['rankBtn']))
    assert_true(t['notesBtn'] is not None and t['notesText'] == '🆕 업데이트 소식', ('S1: 🆕 업데이트 소식 칩 유지', t['notesText']))
    r = t['rankBtn']
    for k in ('studio', 'notesBtn', 'title', 'copy', 'slotbox', 'start', 'inline', 'note', 'cr'):
        assert_true(_ov(r, t[k]) == 0, ('S1: 🏆 칩 ↔ ' + k + ' 겹침 0px', r, t[k]))
    assert_true(r[0] - t['studio'][0] < 0 and t['studio'][0] - r[2] >= 8, ('S1: DM소프트 왼쪽 · 간격 ≥8px', r, t['studio']))
    assert_true(t['rankSize'][0] <= t['rankSize'][1] + 1 and t['rankSize'][2] <= t['rankSize'][3] + 1, ('S1: 칩 문구 잘림 0', t['rankSize']))
    assert_true(t['notesBtn'][2] <= t['card'][2] and t['rankBtn'][0] >= t['card'][0], ('S1: 칩 카드 안', t['rankBtn'], t['notesBtn'], t['card']))
    assert_true(t['cardScroll'][0] <= t['cardScroll'][1] + 1, ('S1: 384×824 카드 스크롤 없음(하단 안 잘림)', t['cardScroll']))
    assert_true(t['card'][1] >= 0 and t['card'][3] <= t['vh'], ('S1: 카드 화면 안', t['card'], t['vh']))
    # 인라인 7일 출석판
    assert_true(t['inline'] is not None, ('S1: 인라인 출석판 존재', None))
    assert_true(len(t['cells']) == 8, ('S1: 7일 칸 + 주차 타일 = 8', len(t['cells'])))
    for i, c in enumerate(t['cells'][:7]):
        d = i + 1
        assert_true(d == 1 or (f'{d}일' in c['text']), ('S1: ' + str(d) + '일차 셀 라벨', c['text']))
        assert_true(c['rect'][3] - c['rect'][1] >= 44 and c['rect'][2] - c['rect'][0] >= 44, ('S1: ' + str(d) + '일차 터치 영역 ≥44px', c['rect']))
        assert_true(c['sh'] <= c['ch'] + 1, ('S1: ' + str(d) + '일차 문구 잘림 0', c['sh'], c['ch']))
        if d <= 6:
            assert_true('+1,000' in c['text'], ('S1: 1~6일차 +1,000원 표시', c['text']))
        else:
            assert_true('직원 뽑기' in c['text'], ('S1: 7일차 🎰 직원 뽑기 표시', c['text']))
    for i in range(len(t['cells'])):
        for j in range(i + 1, len(t['cells'])):
            assert_true(_ov(t['cells'][i]['rect'], t['cells'][j]['rect']) == 0, ('S1: 출석 칸끼리 겹침 0', i + 1, j + 1))
    assert_true(_ov(t['inline'], t['note']) == 0 and _ov(t['inline'], t['cr']) == 0 and _ov(t['inline'], t['start']) == 0, ('S1: 출석판 ↔ 시작버튼/저장안내/저작권 겹침 0', t['inline'], t['note'], t['cr'], t['start']))
    assert_true(t['noteTxt'] == NOTE_TXT, ('S1: 저장 안내 문구 유지', t['noteTxt']))
    assert_true(t['cityPublic'] is False, ('S1: CITY_PUBLIC_ENABLED=false', t['cityPublic']))
    assert_true(t['tiers'] == ['동:0', '은:10000', '금:50000', '다이아:200000', '재벌:500000'], ('S1: 등급 임계값', t['tiers']))
    assert_true(t['tier']['name'] == '동' and t['tier']['next']['name'] == '은' and t['tier']['remain'] == 7000, ('S1: 3,000원 → 동 등급 · 은까지 7,000원', t['tier']))
    shot_title = str(SHOTS / 'm674_title_inline_attendance.png')
    pg.screenshot(path=shot_title)

    # 🏆 모달 열기
    pg.evaluate("() => __HA_M674__.resetStats()")
    pg.click('#m674TitleBtn')
    st = pg.evaluate("""() => {
      const m = document.getElementById('m674RankModal'); const cs = getComputedStyle(m); const mr = m.getBoundingClientRect();
      const card = m.querySelector('.m674-card'); const cr = card.getBoundingClientRect();
      const rows = [...m.querySelectorAll('#m674List .m674-row')].map(e => e.innerText.replace(/\\s+/g, ' ').trim());
      const fill = document.getElementById('m674TierFill');
      return { open: __HA_M674__.isOpen(), hidden: m.hidden, display: cs.display, pos: cs.position, z: cs.zIndex,
        rect: [Math.round(mr.left), Math.round(mr.top), Math.round(mr.width), Math.round(mr.height)],
        cardRect: [Math.round(cr.left), Math.round(cr.top), Math.round(cr.right), Math.round(cr.bottom)],
        tierTxt: document.getElementById('m674TierBody').innerText.replace(/\\s+/g, ' ').trim(),
        fillW: fill ? fill.style.width : null, rows,
        sorts: [...m.querySelectorAll('[data-m674sort]')].map(e => e.textContent),
        hint: (document.getElementById('m674MoreHint') || {}).textContent || '',
        stats: __HA_M674__.stats(), vw: innerWidth, vh: innerHeight };
    }""")
    print('[S1 modal]', json.dumps({k: st[k] for k in ('open', 'display', 'rect', 'cardRect', 'fillW', 'rows', 'hint', 'sorts')}, ensure_ascii=False)[:900])
    assert_true(st['open'] is True and st['hidden'] is False and st['display'] == 'flex', ('S1: 클릭 즉시 모달 열림', st['open'], st['display']))
    assert_true(st['pos'] == 'fixed' and st['rect'] == [0, 0, 384, 824], ('S1: fixed inset 0', st['rect']))
    assert_true(int(st['z']) >= 10100, ('S1: z-index ≥ 10100', st['z']))
    assert_true('동 등급' in st['tierTxt'] and '보유 자산 3,000원' in st['tierTxt'] and '최고 자산 3,000원' in st['tierTxt'], ('S1: 등급 배지·자산 표시', st['tierTxt'][:200]))
    assert_true('다음 등급' in st['tierTxt'] and '은' in st['tierTxt'] and '7,000원' in st['tierTxt'], ('S1: 다음 등급까지 남은 금액', st['tierTxt'][:240]))
    assert_true(st['fillW'] is not None and 25 <= float(str(st['fillW']).replace('%', '')) <= 35, ('S1: 진행 막대 30%', st['fillW']))
    assert_true(st['sorts'] == ['최고 자산', '보유 자산', '일 매출'], ('S1: 정렬 탭 3종', st['sorts']))
    assert_true(len(st['rows']) == 1 and '🥇' in st['rows'][0] and '나의 첫 호텔' in st['rows'][0] and '사용 중' in st['rows'][0], ('S1: 1개 호텔 TOP10 1위 행', st['rows']))
    assert_true('새 호텔을 만들어 기록을 겨뤄 보세요' in st['hint'], ('S1: 호텔 1개 안내 문구', st['hint']))
    assert_true(not any(s in st['tierTxt'] + ''.join(st['rows']) + st['hint'] for s in SPOILER), ('S1: 미공개 모드 스포일러 0', st['tierTxt'][:100]))
    pg.keyboard.press('Escape')
    pg.wait_for_timeout(150)
    assert_true(pg.evaluate("() => !__HA_M674__.isOpen() && document.getElementById('m674RankModal').hidden && __HA_M674__.lastCloseBy() === 'escape'"), ('S1: Escape 닫기', None))

    # 다중 슬롯 TOP 10 정렬: 새 호텔(65,000원) 추가 후 다시 열기
    pg.evaluate("""() => { const s = __HA_M34__.createSlot('은빛 별관'); __HA.G.cash = 65000; __HA_M34__.save(); __HA_M34__.showIntro(); }""")
    pg.wait_for_timeout(500)
    pg.click('#m674TitleBtn')
    pg.wait_for_timeout(200)
    multi = pg.evaluate("""() => { const rows = [...document.querySelectorAll('#m674List .m674-row')].map(e => e.innerText.replace(/\\s+/g, ' ').trim());
      __HA_M674__.setSort('rev'); const rowsRev = [...document.querySelectorAll('#m674List .m674-row')].map(e => e.innerText.replace(/\\s+/g, ' ').trim());
      __HA_M674__.setSort('cash'); const rowsCash = [...document.querySelectorAll('#m674List .m674-row')].map(e => e.innerText.replace(/\\s+/g, ' ').trim());
      __HA_M674__.setSort('best');
      return { rows, rowsRev, rowsCash, stats: __HA_M674__.stats(), rec: __HA_M674__.record() }; }""")
    print('[S1 multi]', json.dumps(multi, ensure_ascii=False)[:900])
    assert_true(len(multi['rows']) == 2, ('S1: 슬롯 2개 TOP10', multi['rows']))
    assert_true('🥇' in multi['rows'][0] and '은빛 별관' in multi['rows'][0] and '65,000원' in multi['rows'][0] and '금 등급' in multi['rows'][0], ('S1: 최고 자산 1위 은빛 별관 65,000원 금 등급', multi['rows'][0]))
    assert_true('🥈' in multi['rows'][1] and '나의 첫 호텔' in multi['rows'][1], ('S1: 2위 메달', multi['rows'][1]))
    assert_true(all('일 매출' in r for r in multi['rowsRev']) and all('보유 자산' in r for r in multi['rowsCash']), ('S1: 일 매출·보유 자산 정렬 전환', multi['rowsRev'], multi['rowsCash']))
    pg.click('#m674RankClose')
    pg.wait_for_timeout(150)
    assert_true(pg.evaluate("() => !__HA_M674__.isOpen()"), ('S1: 닫기 버튼', None))
    assert_true(len(errs) == 0, ('S1: 콘솔 오류 0', errs[:4]))
    report['S1'] = {'title': {k: t[k] for k in ('card', 'cardScroll', 'rankBtn', 'studio', 'notesBtn', 'inline', 'removed')}, 'tier': t['tier'], 'tiers': t['tiers'],
                    'modal': {k: st[k] for k in ('rect', 'cardRect', 'fillW', 'rows', 'hint', 'sorts', 'z')}, 'multi': multi, 'shot': shot_title}
    ctx.close()


# =============================================================================
# S2 — 📸 인증 카드 PNG(다운로드) · 문구 복사 · 정렬 · 스크린샷
# =============================================================================
def scenario_s2_cert_card(b, URL, report):
    ctx, pg, errs = boot_title(b, URL)
    pg.wait_for_timeout(200)
    # 2개 슬롯 세팅(정렬·랭킹 확인 겸)
    pg.evaluate("""() => { const s = __HA_M34__.createSlot('별빛 스위트'); __HA.G.cash = 234000; __HA.G.day = 12; __HA.G.rep = { clean: 62, wait: 55, grade: 60, kind: 58, price: 55 }; __HA.G.daily.rev.room = 6000; __HA.G.daily.rev.restaurant = 2100; __HA_M34__.save(); __HA_M34__.showIntro(); }""")
    pg.wait_for_timeout(500)
    pg.click('#m674TitleBtn')
    pg.wait_for_timeout(400)
    rec = pg.evaluate("() => __HA_M674__.record()")
    print('[S2 rec]', json.dumps(rec, ensure_ascii=False)[:600])
    assert_true(rec['name'] == '별빛 스위트' and rec['asset'] == 234000 and rec['best'] == 234000, ('S2: 호명·자산', rec['name'], rec['asset'], rec['best']))
    assert_true(rec['tier']['name'] == '다이아' and rec['next'] and rec['next']['name'] == '재벌' and rec['remain'] == 266000, ('S2: 234,000원 → 다이아 등급 · 재벌까지 266,000원', rec['tier']['name'], rec['remain']))
    assert_true(rec['day'] == 12 and rec['rev'] == 8100, ('S2: 12일차 · 일 매출 8,100원', rec['day'], rec['rev']))
    assert_true(len(rec['code']) == 4 and re.match(r'^[0-9A-F]{4}$', rec['code']), ('S2: 체크섬 4자리', rec['code']))
    assert_true(rec['date'].count('.') == 2 and len(rec['date']) == 10, ('S2: 날짜 YYYY.MM.DD', rec['date']))

    # Canvas PNG (1080×1080) + naturalWidth
    cv = pg.evaluate("""() => new Promise(res => {
      const cv = document.getElementById('m674CardCanvas'); const url = cv.toDataURL('image/png');
      const img = new Image();
      img.onload = () => res({ w: cv.width, h: cv.height, len: url.length, nw: img.naturalWidth, nh: img.naturalHeight, prefix: url.slice(0, 22) });
      img.onerror = () => res({ err: 'img', w: cv.width, h: cv.height, len: url.length });
      img.src = url;
    })""")
    print('[S2 canvas]', json.dumps(cv, ensure_ascii=False))
    assert_true(cv.get('w') == 1080 and cv.get('h') == 1080 and cv.get('nw') == 1080 and cv.get('nh') == 1080, ('S2: 캔버스 1080×1080 · naturalWidth 1080', cv))
    assert_true(cv.get('len', 0) > 20000 and str(cv.get('prefix', '')).startswith('data:image/png;base64'), ('S2: PNG dataURL size > 0', cv.get('len')))

    # 저장 링크 (<a download="hotel-record.png"> blob:)
    pg.wait_for_timeout(1500)
    link = pg.evaluate("() => { const a = document.getElementById('m674SaveLink'); return { href: a.getAttribute('href') || '', dl: a.getAttribute('download'), text: a.textContent.trim(), stats: __HA_M674__.stats() }; }")
    print('[S2 link]', json.dumps({k: link[k] for k in ('dl', 'text', 'stats')}, ensure_ascii=False), (link['href'] or '')[:40])
    assert_true(link['href'].startswith('blob:') or link['href'].startswith('data:image/png'), ('S2: 저장 링크 blob:/data:', (link['href'] or '')[:60]))
    assert_true(link['dl'] == 'hotel-record.png' and '이미지 저장' in link['text'], ('S2: <a download> 호텔 기록 PNG', link['dl'], link['text']))
    pg.evaluate("() => { document.getElementById('m674SaveLink').scrollIntoView({ block: 'center' }); }")
    pg.wait_for_timeout(150)
    with pg.expect_download(timeout=8000) as dl_info:
        pg.click('#m674SaveLink')
    dl = dl_info.value
    card_path = SHOTS / 'm674_record_card.png'
    dl.save_as(str(card_path))
    w, h, sz = png_size(card_path)
    print('[S2 download]', dl.suggested_filename, w, h, sz)
    assert_true(dl.suggested_filename == 'hotel-record.png', ('S2: 다운로드 파일명 hotel-record.png', dl.suggested_filename))
    assert_true(w == 1080 and h == 1080 and sz > 20000, ('S2: 다운로드 PNG 1080×1080 · size > 0', w, h, sz))

    # 문구 복사
    pg.evaluate("() => { document.getElementById('m674CopyBtn').scrollIntoView({ block: 'center' }); }")
    pg.wait_for_timeout(100)
    pg.click('#m674CopyBtn')
    pg.wait_for_timeout(400)
    cp = pg.evaluate("""() => new Promise(async res => {
      let clip = null; try { clip = await navigator.clipboard.readText(); } catch(e) { clip = 'ERR:' + e.message; }
      res({ clip, sentence: __HA_M674__.sentence(), status: document.getElementById('m674CopyStatus').textContent, fbHidden: document.getElementById('m674CopyFallback').hidden, stats: __HA_M674__.stats() });
    })""")
    print('[S2 copy]', json.dumps({'status': cp['status'], 'clip': (cp['clip'] or '')[:160], 'sentence': cp['sentence'][:160], 'fbHidden': cp['fbHidden'], 'ok': cp['stats']['copyOk'], 'fail': cp['stats']['copyFail']}, ensure_ascii=False))
    assert_true(cp['clip'] == cp['sentence'], ('S2: 클립보드 = 문구', (cp['clip'] or '')[:80], cp['sentence'][:80]))
    sent = cp['sentence']
    assert_true(sent.startswith("🏆 [나홀로 호텔 키우기] '별빛 스위트' 다이아 등급! 자산 234,000원"), ('S2: 문구 형식(호텔명·등급·자산)', sent[:120]))
    assert_true('일 매출 8,100원' in sent and '★' in sent and '(12일차)' in sent and ('#' + rec['code']) in sent, ('S2: 일매출·별점·일차·체크섬', sent))
    for rx in (r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', r'(?<!\d)01[016789][-.\s]?\d{3,4}[-.\s]?\d{4}(?!\d)', r'강\s*동\s*명', r'동\s*명'):
        assert_true(not re.search(rx, sent), ('S2: 복사 문구 개인정보 0', rx, sent))
    assert_true(cp['fbHidden'] is True and cp['stats']['copyOk'] >= 1, ('S2: 클립보드 성공 · fallback 숨김', cp['fbHidden'], cp['stats']))

    # 체크섬 결정성/민감도
    ck = pg.evaluate("() => ({ a: __HA_M674__.checksumFor('A', 1000, 1), b: __HA_M674__.checksumFor('B', 1000, 1), c: __HA_M674__.checksumFor('A', 1001, 1) })")
    assert_true(ck['a'] != ck['b'] and ck['a'] != ck['c'], ('S2: 체크섬 민감도', ck))

    # 정렬 탭(다중 슬롯) + 스크린샷 2패널(상단/인증 카드)
    pg.evaluate("() => { __HA_M674__.setSort('일 매출'); const body = document.getElementById('m674RankBody'); body.scrollTop = 0; }")
    pg.wait_for_timeout(150)
    pg.evaluate("() => { document.querySelector('[data-m674sort=\"best\"]').click(); }")
    pg.wait_for_timeout(150)
    pg.evaluate("() => { document.getElementById('m674RankBody').scrollTop = 0; }")
    pg.wait_for_timeout(150)
    s_top = str(TMP / 'm674_modal_top.png')
    pg.screenshot(path=s_top)
    pg.evaluate("() => { const b = document.getElementById('m674RankBody'); b.scrollTop = b.scrollHeight; }")
    pg.wait_for_timeout(200)
    s_cert = str(TMP / 'm674_modal_cert.png')
    pg.screenshot(path=s_cert)
    m663qa.compose([s_top, s_cert],
                   'M6.7.4 🏆 명예의 전당 · 📸 내 기록 인증 카드 — 나홀로 호텔 키우기',
                   '자산 등급(동→은→금→다이아→재벌) · 내 호텔 슬롯 TOP 10 · 1080×1080 PNG 인증 카드(이미지 저장 + 문구 복사)',
                   ['명예의 전당 — 등급 배지·진행 막대·TOP 10 정렬(최고 자산/보유 자산/일 매출)',
                    '인증 카드 — Canvas 1080×1080 · 📸 이미지 저장 · 📋 문구 복사(체크섬 #' + rec['code'] + ')'],
                   f'BUILD={BUILD} · tests/m674_ranking_attendance_qa.py · 384×824 · 개인정보 0 · 문구/이미지에 호텔명·숫자만',
                   SHOTS / 'm674_ranking_modal.png', panel_w=300)
    print('[screenshots] m674_ranking_modal.png · m674_record_card.png')
    assert_true(len(errs) == 0, ('S2: 콘솔 오류 0', errs[:4]))
    report['S2'] = {'rec': rec, 'canvas': cv, 'link': {'dl': link['dl'], 'text': link['text']}, 'download': {'name': dl.suggested_filename, 'w': w, 'h': h, 'bytes': sz},
                    'copy': {'status': cp['status'], 'ok': cp['stats']['copyOk'], 'sentence': sent}, 'checksum': ck,
                    'shots': {'card': str(card_path), 'modal': str(SHOTS / 'm674_ranking_modal.png')}}
    ctx.close()


# =============================================================================
# S3 — 384×369 짧은 화면 · 겹침 0px · 🆕 업데이트 소식 v6.7.4
# =============================================================================
def scenario_s3_short_and_notes(b, URL, report):
    ctx, pg, errs = boot_title(b, URL, 384, 369)
    pg.wait_for_timeout(200)
    t = pg.evaluate(TITLE_JS)
    print('[S3 short]', json.dumps({'rankBtn': t['rankBtn'], 'studio': t['studio'], 'notesBtn': t['notesBtn'], 'card': t['card'], 'inline': t['inline']}, ensure_ascii=False)[:700])
    assert_true(t['rankBtn'][1] >= 0 and t['rankBtn'][3] <= t['vh'] and t['rankBtn'][0] >= 0 and t['rankBtn'][2] <= t['vw'], ('S3: 369 짧은 화면에서도 🏆 칩 보임', t['rankBtn'], t['vh']))
    assert_true(_ov(t['rankBtn'], t['studio']) == 0 and _ov(t['rankBtn'], t['title']) == 0 and _ov(t['rankBtn'], t['notesBtn']) == 0, ('S3: 🏆 칩 겹침 0', t['rankBtn'], t['studio'], t['notesBtn']))
    assert_true(t['rankSize'][0] <= t['rankSize'][1] + 1, ('S3: 🏆 칩 문구 잘림 0', t['rankSize']))
    assert_true(t['inline'] is not None and len(t['cells']) == 8, ('S3: 369에서도 인라인 출석판 8칸 렌더', len(t['cells'])))
    # 🆕 업데이트 소식 v6.7.4
    pg.click('#m673NotesBtn')
    nt = pg.evaluate("""() => { const m = document.getElementById('m673NotesModal'); const list = document.getElementById('m673NotesList');
      const first = list.querySelector('[data-m673ver="v6.7.14"]'); const v678b = list.querySelector('[data-m673ver="v6.7.8"]'); const v675 = list.querySelector('[data-m673ver="v6.7.5"]');
      return { open: __HA_M673__.isOpen(), vers: [...m.querySelectorAll('[data-m673ver]')].map(e => e.getAttribute('data-m673ver')),
        firstTxt: first ? first.innerText.replace(/\\s+/g, ' ').trim() : '', latest: first ? !!first.querySelector('.m673-badge') : false,
        has675: !!v675, has678: !!v678b, txt: list.innerText }; }""")
    print('[S3 notes]', json.dumps({k: nt[k] for k in ('open', 'vers', 'firstTxt', 'latest')}, ensure_ascii=False)[:600])
    assert_true(nt['open'] is True and nt['vers'][0] == 'v6.7.14' and nt['latest'] is True and nt.get('has675') is True and nt.get('has678') is True, ('S3: 🆕 업데이트 소식 최신 v6.7.9 (v6.7.8·v6.7.6·v6.7.5 유지)', nt['vers']))
    assert_true('회전문' in nt['firstTxt'] and '정문' in nt['firstTxt'] and '? 도움말' in nt['firstTxt'], ('S3: v6.7.14 항목 내용', nt['firstTxt']))
    pg.click('#m673NotesClose')
    pg.wait_for_timeout(150)
    # 🏆 모달 384×369
    pg.click('#m674TitleBtn')
    pg.wait_for_timeout(300)
    m = pg.evaluate("""() => { const m = document.getElementById('m674RankModal'); const card = m.querySelector('.m674-card').getBoundingClientRect();
      const cb = document.getElementById('m674RankClose').getBoundingClientRect(); const body = document.getElementById('m674RankBody');
      return { open: __HA_M674__.isOpen(), card: [Math.round(card.left), Math.round(card.top), Math.round(card.right), Math.round(card.bottom)],
        close: [Math.round(cb.left), Math.round(cb.top), Math.round(cb.right), Math.round(cb.bottom)], bodyScroll: body.scrollHeight, bodyClient: body.clientHeight, vh: innerHeight }; }""")
    print('[S3 rank modal]', json.dumps(m, ensure_ascii=False))
    assert_true(m['open'] is True and m['card'][1] >= 0 and m['card'][3] <= m['vh'] and m['card'][0] >= 0 and m['card'][2] <= 384, ('S3: 369 모달 카드 화면 안', m['card'], m['vh']))
    assert_true(m['close'][3] <= m['vh'] and m['close'][3] >= m['close'][1] + 30, ('S3: 닫기 버튼 항상 보임', m['close']))
    assert_true(m['bodyScroll'] > m['bodyClient'], ('S3: 내용 내부 스크롤', m['bodyScroll'], m['bodyClient']))
    pg.click('#m674RankClose')
    assert_true(len(errs) == 0, ('S3: 콘솔 오류 0', errs[:4]))
    report['S3'] = {'title': {k: t[k] for k in ('rankBtn', 'studio', 'notesBtn', 'card', 'rankSize')}, 'notes': {k: nt[k] for k in ('vers', 'firstTxt', 'latest')}, 'modal': m}
    ctx.close()


# =============================================================================
# S4 — 첫 진입 자동 출석판 → 1일차 도장 → +1,000원 · 중복 차단
# =============================================================================
GAME_BTN_JS = """() => {
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left*10)/10, Math.round(r.top*10)/10, Math.round(r.right*10)/10, Math.round(r.bottom*10)/10]; };
  const b = document.getElementById('m674RankBtn'); const q = s => document.querySelector(s);
  return { btn: R(b), disp: b ? getComputedStyle(b).display : null, txt: b ? b.textContent.trim() : '',
    speed: R(q('.speed-group')), season: R(q('#seasonPill')), goal: R(q('#goalChip')), toprow2: R(q('.toprow2')),
    vw: innerWidth, vh: innerHeight };
}"""


def scenario_s4_auto_attendance_day1(b, URL, report):
    ctx, pg, errs = boot_title(b, URL)
    pg.wait_for_timeout(200)
    # 진입 전에는 자동 팝업 없음(타이틀)
    assert_true(pg.evaluate("() => !__HA_M674_ATT__.isOpen() && document.getElementById('m674AttModal').hidden"), ('S4: 타이틀에서는 자동 팝업 없음', None))
    enter_game(pg)
    pg.evaluate("() => { try { __HA.setSpeed(0); } catch(e){} }")
    pg.wait_for_timeout(2400)
    auto = pg.evaluate("""() => ({ open: __HA_M674_ATT__.isOpen(), hidden: document.getElementById('m674AttModal').hidden, stats: __HA_M674_ATT__.stats(),
      state: __HA_M674_ATT__.state(), cells: [...document.querySelectorAll('#m674AttBoard .m674a-cell')].length,
      cell1Tag: (document.getElementById('m674AttCell1') || {}).tagName, action: (document.getElementById('m674AttAction') || {}).textContent || '',
      lsAtt: localStorage.getItem('ha_m674_att'), lsKeys: Object.keys(localStorage).length })""")
    print('[S4 auto]', json.dumps({k: auto[k] for k in ('open', 'hidden', 'stats', 'cells', 'cell1Tag', 'action', 'lsAtt')}, ensure_ascii=False)[:700])
    assert_true(auto['open'] is True and auto['hidden'] is False and auto['stats']['autoOpens'] == 1, ('S4: 게임 진입 시 출석판 자동 오픈', auto['stats']))
    assert_true(auto['cells'] == 8 and auto['cell1Tag'] == 'BUTTON', ('S4: 1일차 칸이 오늘 탭 대상 버튼', auto['cells'], auto['cell1Tag']))
    assert_true(auto['lsAtt'] is None, ('S4: 열기만으로는 저장값 생성 0', auto['lsAtt']))

    # 게임 안 상단 🏆 버튼: 표시 + 겹침 0px (384×824)
    gbtn = pg.evaluate(GAME_BTN_JS)
    print('[S4 topbtn]', json.dumps(gbtn, ensure_ascii=False)[:500])
    assert_true(gbtn['disp'] == 'flex' and gbtn['btn'] is not None and gbtn['txt'] == '🏆', ('S4: 게임 안 상단 🏆 버튼 표시', gbtn['disp'], gbtn['txt']))
    for k in ('speed', 'season', 'goal', 'toprow2'):
        assert_true(_ov(gbtn['btn'], gbtn[k]) == 0 or k == 'toprow2', ('S4: 상단 🏆 ↔ ' + k + ' 겹침 0px', gbtn['btn'], gbtn[k]))
    assert_true(gbtn['btn'][2] <= gbtn['toprow2'][2] + 1 and gbtn['btn'][3] <= gbtn['toprow2'][3] + 1, ('S4: 상단 🏆 버튼 row2 안', gbtn['btn'], gbtn['toprow2']))

    # 1일차 칸 탭 → 확인 모달 (필수 문구)
    pg.click('#m674AttCell1')
    pg.wait_for_timeout(200)
    cf = pg.evaluate("""() => ({ open: __HA_M674_ATT__.isConfirmOpen(), hidden: document.getElementById('m674AttConfirm').hidden,
      msg: document.getElementById('m674AttConfirmMsg').textContent, rew: document.getElementById('m674AttConfirmRew').textContent,
      title: document.getElementById('m674AttConfirmTitle').textContent,
      cancel: (document.getElementById('m674AttConfirmCancel') || {}).textContent, ok: (document.getElementById('m674AttConfirmOk') || {}).textContent,
      z: getComputedStyle(document.getElementById('m674AttConfirm')).zIndex })""")
    print('[S4 confirm]', json.dumps(cf, ensure_ascii=False))
    assert_true(cf['open'] is True and cf['hidden'] is False and int(cf['z']) >= 10140, ('S4: 확인 모달 열림', cf))
    assert_true(cf['msg'] == "지금 선택한 호텔('나의 첫 호텔')에 적용할까요?", ('S4: 필수 문구 + 활성 호텔명', cf['msg']))
    assert_true('현금 +1,000원' in cf['rew'] and cf['cancel'] == '취소' and cf['ok'] == '적용하기', ('S4: 보상·[취소]/[적용하기]', cf['rew'], cf['cancel'], cf['ok']))
    s_confirm = str(TMP / 'm674_confirm.png')
    pg.screenshot(path=s_confirm)
    # 즉시 지급 아님(취소 시 변화 0)
    cash0 = pg.evaluate("() => __HA.G.cash")
    pg.click('#m674AttConfirmCancel')
    pg.wait_for_timeout(200)
    cancel = pg.evaluate("() => ({ open: __HA_M674_ATT__.isConfirmOpen(), cash: __HA.G.cash, day: __HA_M674_ATT__.state().day, cancels: __HA_M674_ATT__.stats().cancels, ls: localStorage.getItem('ha_m674_att') })")
    assert_true(cancel['open'] is False and cancel['cash'] == cash0 and cancel['day'] == 0 and cancel['cancels'] == 1 and cancel['ls'] is None, ('S4: [취소] → 지급 0·상태 0', cancel))

    # 다시 탭 → [적용하기] → +1,000원 · 쾅! 도장
    pg.click('#m674AttCell1')
    pg.wait_for_timeout(150)
    pg.click('#m674AttConfirmOk')
    pg.wait_for_timeout(180)
    mid = pg.evaluate("""() => ({ cash: __HA.G.cash, day: __HA_M674_ATT__.state().day, cOpen: __HA_M674_ATT__.isConfirmOpen(),
      bang: !!document.querySelector('#m674AttCell1 .m674a-bang'), just: !!document.querySelector('#m674AttCell1.just'),
      stamp: !!document.querySelector('#m674AttCell1 .m674a-stamp'), particles: document.querySelectorAll('#m674AttCell1 .m674a-p').length,
      ls: localStorage.getItem('ha_m674_att') })""")
    print('[S4 stamped]', json.dumps({k: mid[k] for k in ('cash', 'day', 'cOpen', 'bang', 'just', 'stamp', 'particles')}, ensure_ascii=False))
    assert_true(mid['cash'] == cash0 + 1000, ('S4: [적용하기] → 현금 +1,000원', cash0, mid['cash']))
    assert_true(mid['day'] == 1 and mid['cOpen'] is False, ('S4: 1일차 도장 · 확인 모달 닫힘', mid['day']))
    assert_true(mid['bang'] and mid['just'] and mid['stamp'] and mid['particles'] > 0, ('S4: 쾅! 도장 탄성 연출 + 파티클', mid['bang'], mid['just'], mid['stamp'], mid['particles']))
    st = pg.evaluate("() => ({ state: __HA_M674_ATT__.state(), action: document.getElementById('m674AttAction').textContent, dis: document.getElementById('m674AttAction').disabled, cell1Tag: document.getElementById('m674AttCell1').tagName, ls: localStorage.getItem('ha_m674_att') })")
    assert_true(st['state']['lastStampDate'] == pg.evaluate("() => __HA_M674_ATT__.today()") and st['state']['dates'] == [st['state']['lastStampDate']], ('S4: 오늘 날짜 1회 도장 기록', st['state']))
    assert_true(st['dis'] is True and '오늘 출석 완료' in st['action'] and st['cell1Tag'] == 'DIV', ('S4: 도장 후 오늘 칸 비활성', st['action'], st['cell1Tag']))
    assert_true(st['ls'] is not None and '"day":1' in st['ls'], ('S4: ha_m674_att 저장', st['ls'][:80]))
    # 같은 날 재수령 차단
    dup = pg.evaluate("""() => { const r1 = __HA_M674_ATT__.applyStamp(2); const r2 = __HA_M674_ATT__.applyStamp(1);
      return { r1, r2, cash: __HA.G.cash, day: __HA_M674_ATT__.state().day, blocked: __HA_M674_ATT__.stats().blocked }; }""")
    print('[S4 dup]', json.dumps(dup, ensure_ascii=False))
    assert_true(dup['r1']['ok'] is False and dup['r2']['ok'] is False and dup['cash'] == cash0 + 1000 and dup['day'] == 1 and dup['blocked'] >= 2, ('S4: 같은 날 중복 수령 차단', dup))
    shot_modal = str(SHOTS / 'm674_attendance_popup.png')
    pg.screenshot(path=shot_modal)

    # 타이틀로 → 재진입: 오늘 이미 찍었으니 자동 팝업 없음
    pg.evaluate("() => { try { __HA_M34__.showIntro(); } catch(e){} }")
    pg.wait_for_timeout(500)
    enter_game(pg)
    pg.wait_for_timeout(1900)
    re = pg.evaluate("() => ({ open: __HA_M674_ATT__.isOpen(), auto: __HA_M674_ATT__.stats().autoOpens, hidden: document.getElementById('m674AttModal').hidden })")
    print('[S4 reenter]', json.dumps(re, ensure_ascii=False))
    assert_true(re['open'] is False and re['auto'] == 1 and re['hidden'] is True, ('S4: 이미 출석한 날 재진입 → 자동 팝업 없음', re))

    # 타이틀 인라인 출석판에도 오늘 완료 표시
    title_st = pg.evaluate("""() => ({ msg: (document.getElementById('m674InMsg') || {}).textContent || '', cell1Done: !!(document.querySelector('#m674InCell1.done')), cell2Tag: (document.getElementById('m674InCell2') || {}).tagName })""")
    print('[S4 title after]', json.dumps(title_st, ensure_ascii=False))
    assert_true(title_st['cell1Done'] is True and '도장 완료' in title_st['msg'], ('S4: 타이틀 인라인 보드 오늘 완료 표시', title_st))
    assert_true(len(errs) == 0, ('S4: 콘솔 오류 0', errs[:4]))
    report['S4'] = {'auto': {k: auto[k] for k in ('open', 'stats', 'cells', 'cell1Tag')}, 'topbtn': gbtn, 'confirm': cf, 'cancel': cancel, 'stamped': mid,
                    'dup': dup, 'reenter': re, 'title_after': title_st, 'shots': {'popup': shot_modal, 'confirm': s_confirm}}
    ctx.close()


# =============================================================================
# S5 — 7일차 완주 → 🎰 랜덤 직원 뽑기 → 직원 +1 · 저장 유지 · 다음 주 리셋
# =============================================================================
def scenario_s5_week7_slot_draw(b, URL, report):
    ctx, pg, errs = boot_title(b, URL)
    pg.wait_for_timeout(200)
    enter_game(pg)
    pg.evaluate("() => { try { __HA.setSpeed(0); } catch(e){} }")
    pg.wait_for_timeout(2300)
    assert_true(pg.evaluate("() => __HA_M674_ATT__.isOpen()"), ('S5: 자동 출석판', None))
    pg.evaluate("() => __HA_M674_ATT__.resetStats()")

    # 1~6일차: 날짜 훅으로 하루씩
    days = []
    for d in range(1, 7):
        date = f'2027-01-{d:02d}'
        pg.evaluate(f"() => __HA_M674_ATT__.setTodayForQA('{date}')")
        pg.wait_for_timeout(80)
        if pg.evaluate("() => document.getElementById('m674AttModal').hidden"):
            pg.evaluate("() => __HA_M674_ATT__.open('qa')")
            pg.wait_for_timeout(80)
        c0 = pg.evaluate("() => __HA.G.cash")
        pg.click(f'#m674AttCell{d}')
        pg.wait_for_timeout(120)
        cfm = pg.evaluate("() => ({ open: __HA_M674_ATT__.isConfirmOpen(), msg: document.getElementById('m674AttConfirmMsg').textContent, rew: document.getElementById('m674AttConfirmRew').textContent })")
        assert_true(cfm['open'] is True and cfm['msg'] == "지금 선택한 호텔('나의 첫 호텔')에 적용할까요?" and '현금 +1,000원' in cfm['rew'], (f'S5: {d}일차 확인 모달', cfm))
        pg.click('#m674AttConfirmOk')
        pg.wait_for_timeout(150)
        c1 = pg.evaluate("() => __HA.G.cash")
        days.append({'d': d, 'cash': c1, 'diff': c1 - c0})
        assert_true(c1 == c0 + 1000, (f'S5: {d}일차 +1,000원', c0, c1))
    st6 = pg.evaluate("() => __HA_M674_ATT__.state()")
    assert_true(st6['day'] == 6 and st6['drawReady'] is False and st6['totals']['stamps'] == 6, ('S5: 6일차까지 진행', st6['day'], st6['totals']))
    # 같은 날 중복 차단
    dup6 = pg.evaluate("() => __HA_M674_ATT__.applyStamp(7)")
    assert_true(dup6['ok'] is False and dup6['reason'] == 'already', ('S5: 6일차 같은 날 추가 도장 차단', dup6))

    # 7일차
    pg.evaluate("() => __HA_M674_ATT__.setTodayForQA('2027-01-07')")
    pg.wait_for_timeout(100)
    pg.click('#m674AttCell7')
    pg.wait_for_timeout(150)
    cf7 = pg.evaluate("""() => ({ open: __HA_M674_ATT__.isConfirmOpen(), msg: document.getElementById('m674AttConfirmMsg').textContent,
      rew: document.getElementById('m674AttConfirmRew').textContent, title: document.getElementById('m674AttConfirmTitle').textContent })""")
    print('[S5 day7 confirm]', json.dumps(cf7, ensure_ascii=False))
    assert_true(cf7['open'] is True and '랜덤 직원 1명 뽑기' in cf7['rew'] and cf7['msg'].startswith("지금 선택한 호텔('나의 첫 호텔')"), ('S5: 7일차 확인 모달(랜덤 직원 1명 뽑기)', cf7))
    s_confirm7 = str(TMP / 'm674_confirm_day7.png')
    pg.screenshot(path=s_confirm7)
    cash6 = pg.evaluate("() => __HA.G.cash")
    pg.click('#m674AttConfirmOk')
    pg.wait_for_timeout(400)
    st7 = pg.evaluate("""() => ({ state: __HA_M674_ATT__.state(), cash: __HA.G.cash, action: document.getElementById('m674AttAction').textContent,
      mode: document.getElementById('m674AttAction').getAttribute('data-mode'), dis: document.getElementById('m674AttAction').disabled,
      modalOpen: __HA_M674_ATT__.isOpen(), bang: !!document.querySelector('#m674AttCell7 .m674a-bang, #m674InCell7 .m674a-bang') })""")
    print('[S5 day7 stamp]', json.dumps({k: st7[k] for k in ('cash', 'action', 'mode', 'dis', 'modalOpen', 'bang')}, ensure_ascii=False), st7['state']['day'], st7['state']['drawReady'])
    assert_true(st7['state']['day'] == 7 and st7['state']['drawReady'] is True, ('S5: 7일차 완주 · drawReady', st7['state']))
    assert_true(st7['cash'] == cash6, ('S5: 7일차는 현금 대신 뽑기 활성화', cash6, st7['cash']))
    assert_true(st7['mode'] == 'draw' and '랜덤 직원 뽑기' in st7['action'] and st7['dis'] is False, ('S5: 🎰 랜덤 직원 뽑기 버튼 활성', st7['action'], st7['mode']))
    assert_true(st7['bang'] is True, ('S5: 7일차 쾅! 도장 표시', st7['bang']))
    assert_true(st7['modalOpen'] is True, ('S5: 7일차 도장 후 출석판 모달', st7['modalOpen']))
    pg.wait_for_timeout(1050)
    s_ready = str(TMP / 'm674_day7_ready.png')
    pg.screenshot(path=s_ready)

    staff_before = pg.evaluate("() => ({ n: __HA.G.staff.length, ids: __HA.G.staff.map(s => s.id), names: __HA.G.staff.map(s => s.name) })")
    st7b = pg.evaluate("() => __HA_M674_ATT__.state()")
    # 🎰 클릭 → 슬롯 회전
    pg.click('#m674AttAction')
    pg.wait_for_timeout(250)
    roll = pg.evaluate("() => ({ rolling: __HA_M674_ATT__.rolling(), dur: __HA_M674_ATT__._A.rollDur, draws: __HA_M674_ATT__.stats().draws })")
    print('[S5 roll]', json.dumps(roll, ensure_ascii=False))
    assert_true(roll['rolling'] is True and 1800 <= roll['dur'] <= 2199, ('S5: 슬롯 릴 회전 시작 · 1.8~2.2초', roll))
    dup_draw = pg.evaluate("() => ({ r: __HA_M674_ATT__.draw(), blocked: __HA_M674_ATT__.stats().drawBlocked, draws: __HA_M674_ATT__.stats().draws, btnDis: document.getElementById('m674AttAction').disabled })")
    assert_true(dup_draw['r']['ok'] is False and dup_draw['r']['reason'] == 'rolling' and dup_draw['blocked'] == 1 and dup_draw['draws'] == 1 and dup_draw['btnDis'] is True, ('S5: 회전 중 중복 클릭 방지', dup_draw))
    # 회전 연출 스크린샷: 캡처(약 1.1초) 동안 릴이 끝나지 않도록 QA 에서만 회전 시간을 늘린 뒤, finishNow 로 마무리
    pg.evaluate("() => { const A = __HA_M674_ATT__._A; try { clearTimeout(A.rollTimer); } catch(e){} A.rollDur = 7000; A.rollStart = performance.now() - 300; try { A.rollTimer = setTimeout(function(){ try { if (A.rolling) __HA_M674_ATT__.finishNow(); } catch(e){} }, 7240); } catch(e){} }")
    pg.wait_for_timeout(120)
    s_roll = str(TMP / 'm674_rolling.png')
    pg.screenshot(path=s_roll)
    roller = pg.evaluate("() => ({ stillRolling: __HA_M674_ATT__.rolling(), finish: __HA_M674_ATT__.finishNow() })")
    print('[S5 rollshot]', json.dumps(roller, ensure_ascii=False))
    assert_true(roller['stillRolling'] is True and roller['finish'] is True, ('S5: 회전 중 릴 스크린샷 캡처 후 종료', roller))
    pg.wait_for_timeout(350)
    fin = pg.evaluate("""() => { const G = __HA.G; const s = G.staff[G.staff.length - 1];
      return { rolling: __HA_M674_ATT__.rolling(), stats: __HA_M674_ATT__.stats(), staffN: G.staff.length, ids: G.staff.map(x => x.id),
        last: s ? { id: s.id, name: s.name, role: s.role, skill: s.skill, wage: s.wagePerDay, stats: s.stats, x: s.x, y: s.y } : null,
        state: __HA_M674_ATT__.state(), lastResult: __HA_M674_ATT__.lastResult(),
        resVisible: !document.getElementById('m674AttResult').hidden, resTxt: document.getElementById('m674AttResult').innerText.replace(/\\s+/g, ' ').trim(),
        action: document.getElementById('m674AttAction').textContent, dis: document.getElementById('m674AttAction').disabled,
        ls: localStorage.getItem('ha_m674_att') }; }""")
    print('[S5 finish]', json.dumps({k: fin[k] for k in ('rolling', 'staffN', 'last', 'action', 'resVisible', 'resTxt')}, ensure_ascii=False)[:900])
    assert_true(fin['rolling'] is False and fin['stats']['finished'] == 1, ('S5: 슬롯 회전 종료', fin['stats']))
    assert_true(fin['staffN'] == staff_before['n'] + 1, ('S5: 실제 직원 명단 +1명', staff_before['n'], fin['staffN']))
    assert_true(len(set(fin['ids'])) == len(fin['ids']) and fin['last']['id'] not in staff_before['ids'], ('S5: 직원 uid 중복 0', fin['ids']))
    assert_true(fin['last']['name'] and fin['last']['role'] and 1 <= fin['last']['skill'] <= 5 and fin['last']['wage'] > 0, ('S5: 새 직원 역할·등급·일당', fin['last']))
    assert_true(all(k in (fin['last']['stats'] or {}) for k in ('cook', 'kind', 'clean', 'repair', 'manage')), ('S5: 새 직원 5스탯', fin['last']['stats']))
    lr = fin['lastResult']
    assert_true(lr and lr['name'] == fin['last']['name'] and lr['roleLabel'] and lr['star'] == fin['last']['skill'], ('S5: 결과 카드 데이터 = 실제 직원', lr))
    assert_true(fin['resVisible'] is True and fin['last']['name'] in fin['resTxt'] and lr['roleLabel'] in fin['resTxt'] and '합류' in fin['resTxt'], ('S5: 당첨 결과 카드 표시', fin['resTxt'][:160]))
    stf = fin['state']
    assert_true(stf['week'] == 2 and stf['day'] == 0 and stf['dates'] == [] and stf['drawReady'] is False, ('S5: 완료 후 다음 주(Day 1)로 리셋', stf['week'], stf['day'], stf['drawReady']))
    assert_true(stf['totals']['weeks'] == 1 and stf['totals']['draws'] == 1 and stf['totals']['stamps'] == 7 and stf['lastDraw'] and stf['lastDraw']['name'] == fin['last']['name'], ('S5: 누적 기록·lastDraw 저장', stf['totals']))
    assert_true(fin['ls'] and '"week":2' in fin['ls'], ('S5: ha_m674_att 새 주차 저장', (fin['ls'] or '')[:80]))
    assert_true(fin['dis'] is True, ('S5: 완료 후 오늘 버튼 비활성', fin['action']))
    s_res = str(TMP / 'm674_result.png')
    pg.screenshot(path=s_res)

    # 스크린샷 합성: 7일 완주 도장판+회전 / 당첨 결과
    m663qa.compose([s_roll, s_res],
                   'M6.7.4 📅 주간 출석 도장 · 7일 완주 🎰 랜덤 직원 뽑기 — 나홀로 호텔 키우기',
                   '1~6일차 +1,000원 · 쾅! 도장 → 7일차 슬롯 릴 1.8~2.2초 회전 → 실제 직원 +1명 합류 → 다음 주 리셋',
                   ['7일 완주 도장판 + 🎰 슬롯 릴 회전(1.8~2.2초)', '당첨 결과 카드 — 등급·이름·역할·5스탯 · 직원 명단 +1명 저장'],
                   f'BUILD={BUILD} · tests/m674_ranking_attendance_qa.py · 384×824 · 확인 모달 "지금 선택한 호텔(\'○○○\')에 적용할까요?"',
                   SHOTS / 'm674_attendance_slot.png', panel_w=300)
    print('[screenshots] m674_attendance_slot.png')
    assert_true(len(errs) == 0, ('S5: 콘솔 오류 0', errs[:4]))

    # reload 후 직원·출석 상태 유지
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1900)
    rl = pg.evaluate("""() => ({ staffN: __HA.G.staff.length, ids: __HA.G.staff.map(x => x.id), last: (() => { const g=__HA.G.staff; const s=g[g.length-1]; return { id: s.id, name: s.name, role: s.role, skill: s.skill }; })(),
      state: __HA_M674_ATT__.state() })""")
    print('[S5 reload]', json.dumps({'staffN': rl['staffN'], 'last': rl['last'], 'week': rl['state']['week'], 'day': rl['state']['day'], 'lastDraw': (rl['state']['lastDraw'] or {}).get('name')}, ensure_ascii=False))
    assert_true(rl['staffN'] == staff_before['n'] + 1 and rl['last']['id'] == fin['last']['id'] and rl['last']['name'] == fin['last']['name'], ('S5: reload 후에도 직원 +1 유지', rl))
    assert_true(rl['state']['week'] == 2 and rl['state']['day'] == 0 and rl['state']['lastDraw'] and rl['state']['lastDraw']['name'] == fin['last']['name'], ('S5: reload 후 출석 상태·lastDraw 유지', rl['state']))
    # 같은 날(01-07) 새 주차 도장은 여전히 차단 → 다음 날(01-08) 1일차 도장 가능
    pg.evaluate("() => __HA_M674_ATT__.setTodayForQA('2027-01-07')")
    same = pg.evaluate("() => __HA_M674_ATT__.applyStamp(1)")
    assert_true(same['ok'] is False and same['reason'] == 'already', ('S5: 완주한 날 같은 날 새 주차 도장 차단', same))
    pg.evaluate("() => __HA_M674_ATT__.setTodayForQA('2027-01-08')")
    # enterGame 후 자동 팝업(오늘 미출석) → 1일차 도장
    pg.evaluate("() => { try { __HA_M49__.suppressPending(); } catch(e){} __HA_M34__.enterGame(); }")
    pg.wait_for_timeout(2300)
    wk2 = pg.evaluate("() => ({ open: __HA_M674_ATT__.isOpen(), auto: __HA_M674_ATT__.stats().autoOpens, action: document.getElementById('m674AttAction').textContent, mode: document.getElementById('m674AttAction').getAttribute('data-mode') })")
    print('[S5 week2]', json.dumps(wk2, ensure_ascii=False))
    assert_true(wk2['open'] is True and wk2['mode'] == 'stamp', ('S5: 다음 날 자동 출석판 · 새 주차 1일차 도장 가능', wk2))
    c_a = pg.evaluate("() => __HA.G.cash")
    pg.click('#m674AttCell1')
    pg.wait_for_timeout(150)
    pg.click('#m674AttConfirmOk')
    pg.wait_for_timeout(200)
    wk2b = pg.evaluate("() => ({ state: __HA_M674_ATT__.state(), cash: __HA.G.cash })")
    assert_true(wk2b['state']['week'] == 2 and wk2b['state']['day'] == 1 and wk2b['cash'] == c_a + 1000, ('S5: 새 주차 1일차 +1,000원', wk2b['state']['week'], wk2b['state']['day'], wk2b['cash'] - c_a))
    assert_true(len(errs) == 0, ('S5: 콘솔 오류 0', errs[:4]))
    report['S5'] = {'days': days, 'state6': st6, 'confirm7': cf7, 'stamp7': {k: st7[k] for k in ('cash', 'action', 'mode')}, 'roll': roll, 'dup_draw': dup_draw,
                    'finish': {'staffBefore': staff_before['n'], 'staffAfter': fin['staffN'], 'newStaff': fin['last'], 'state': fin['state'], 'resultTxt': fin['resTxt']},
                    'reload': {'staffN': rl['staffN'], 'last': rl['last'], 'week': rl['state']['week'], 'day': rl['state']['day']},
                    'week2': {'auto': wk2, 'state': wk2b['state']},
                    'shots': {'slot': str(SHOTS / 'm674_attendance_slot.png'), 'ready': s_ready, 'confirm7': s_confirm7}}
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
            for name, fn in (('S1', scenario_s1_title_and_ranking), ('S2', scenario_s2_cert_card), ('S3', scenario_s3_short_and_notes),
                             ('S4', scenario_s4_auto_attendance_day1), ('S5', scenario_s5_week7_slot_draw)):
                t0 = time.time()
                try:
                    fn(b, URL, report)
                    print(f'[{name}] PASS ({time.time() - t0:.1f}s)', flush=True)
                except Exception as e:
                    ok = False
                    report[name + '_ERROR'] = str(e)[:1800]
                    print(f'[{name}] FAIL:', str(e)[:1400], flush=True)
                finally:
                    (DATA / 'm674_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
            b.close()
        srv.shutdown()
    except Exception as e:
        ok = False
        print('[FATAL]', str(e)[:1500])
    print('=== M6.7.4 QA', 'ALL PASS' if ok else 'FAILED', '===')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
