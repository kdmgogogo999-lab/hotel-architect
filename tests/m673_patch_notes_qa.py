#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.3 QA — 「나홀로 호텔 키우기」 인게임 [🆕 업데이트 소식] 공지 팝업 (스토어 1호점 전용)
  S0  정적: BUILD=M6.7.3 · m673 파트 주입 · 최신 버전부터 4개(v6.7.3·v6.7.2·v6.7.1·v6.6.5) · 미공개 모드 스포일러 0 ·
      저장값 무접촉 · 클린 스캔 23파일 0건 · 3.8MB 이하 · 문서(README/ROADMAP/NOTES)
  S1  타이틀 칩 버튼 (384×824): #m673NotesBtn · '🆕 업데이트 소식' · 카드 우측 상단 · DM소프트/타이틀/게임 미리보기/저장 안내 등
      기존 요소와 겹침 0px · 문구 잘림 0 · 모달 숨김 · CITY_PUBLIC_ENABLED=false · 스크린샷
  S2  모달 열기·내용·닫기 (순수 click 즉시): 클릭 즉시 모달(fixed inset 0 · z≥10000) · v6.7.3 최신 → v6.7.2 투숙객/유지비 문구 →
      v6.7.1 → v6.6.5 순서 · '도시 키우기' 스포일러 0 · 닫기 버튼 · 배경 탭 · ✕ · Escape · 저장값 무변화 · 콘솔 오류 0
  S3  384×369 인앱 뷰포트: 칩 버튼 잘림/겹침 0 · 모달 카드 화면 안 · 최신 소식 먼저 · 목록 스크롤 · 닫기 버튼 항상 보임
  S4  무간섭: 칩 더블탭으로 게임 즉시 시작 안 됨 · 모달 연 채 타이틀 닫히면 자동 닫힘 · 게임 화면 격리(display:none) ·
      기존 타이틀 버튼(👀 게임 미리보기) 정상 동작 · 콘솔 오류 0
"""
import os, sys, json, threading, http.server, socketserver, functools, time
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
TMP = SHOTS / '_m673_tmp'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.7.16'  # M6.7.10에서 최신 빌드 태그 동기화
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
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    return ctx, pg, errs


def boot_title(b, URL, w=384, h=824):
    ctx, pg, errs = new_page(b, w, h)
    pg.goto(URL + '?qa_m673=' + str(int(time.time() * 1000) % 100000), wait_until='load')
    pg.wait_for_timeout(1400)
    ok = pg.evaluate("() => !!(window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen())")
    if not ok:
        pg.evaluate("() => { try { __HA_M49__.suppressPending(); } catch(e){} try { __HA_M46__.guide.ok(); } catch(e){} try { __HA_M34__.showIntro(); } catch(e){} }")
        pg.wait_for_timeout(250)
    return ctx, pg, errs


# =============================================================================
# S0 — 정적 + 클린 스캔
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    part = (PARTS / 'm673_patch_notes.js').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    ui = (PARTS / 'm3_ui_extra.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_7_3_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    idx_bytes = (ROOT / 'index.html').stat().st_size
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html,
        'm3_boot_build': f"h3DiagSet('build', '{BUILD}')" in ui and f"build: '{BUILD}'" in ui,
        'm673_part': (PARTS / 'm673_patch_notes.js').exists() and 'm673_patch_notes' in bld and 'window.__HA_M673__ = {' in html,
        'm673_ids': all(t in html for t in ['m673NotesBtn', 'm673NotesModal', 'm673NotesList', 'm673NotesClose', 'm673NotesX']),
        'm673_copy': all(t in part for t in ['🆕 업데이트 소식', 'v6.7.14', '회전문을 건물 정문', '? 도움말 버튼이', 'v6.7.13', '? 도움말', '아이콘 · 화면 설명서', '상단 상태 바', '오른쪽 툴바', '하단 버튼', 'v6.7.12', '지점 이적', '4성급 호텔 업그레이드', '회전문', '스카이라운지', '호텔 2호점 내기', '저장되지 않았어요', 'v6.7.11', '입구 체크인 병목 수리', '서빙 병렬 응대', 'v6.7.10', '한또니 님 제보 반영 감사', '땅 확장 시 복도', 'v6.7.9', '작은 화면에서도', 'v6.7.8', '응원 한 줄', '다음 업데이트 투표', '카피바라 온천', '펭귄 젤라또', '고양이 북카페', 'v6.7.6', '배지로 변경', '잔액', 'v6.7.5', '확인창', '이벤트 배너', 'v6.7.4', '주간 출석 도장', '랜덤 직원 뽑기', '명예의 전당', 'v6.7.3', 'v6.7.2', 'v6.7.1', 'v6.6.5', '투숙객 북적북적 2.39배', '스카이라운지 9배', '소모품·시설 유지비 균형 반영', '댄스홀·스카이라운지 정산 복구', '원활한 저장을 위한 앱 다운로드 안내', '5단계 목표 조건 개선', '무료 직원 지급 오류 수정']),
        'm673_no_spoiler_part': all(s not in part for s in SPOILER),
        'm673_injected_verbatim': part.split('window.__HA_M673__ = {')[0][:2000] in html,
        'm673_no_state': all(t not in part for t in ['localStorage', 'sessionStorage', 'saveState', 'newGame', 'restoreSnap', 'snapshot']),
        'm673_no_transition': ('transition' not in part) and ('animation' not in part.split('st.textContent')[1].split('(document.head')[0]),
        'm673_latest_first': part.index("v: 'v6.7.16'") < part.index("v: 'v6.7.15'") < part.index("v: 'v6.7.14'") < part.index("v: 'v6.7.13'") < part.index("v: 'v6.7.12'") < part.index("v: 'v6.7.11'") < part.index("v: 'v6.7.10'") < part.index("v: 'v6.7.9'") < part.index("v: 'v6.7.8'") < part.index("v: 'v6.7.6'") < part.index("v: 'v6.7.5'") < part.index("v: 'v6.7.4'") < part.index("v: 'v6.7.3'") < part.index("v: 'v6.7.2'") < part.index("v: 'v6.7.1'") < part.index("v: 'v6.6.5'"),
        'save_note_kept': NOTE_TXT in html,
        'flag_false': 'CITY_PUBLIC_ENABLED = false' in html,
        'index_under_3_8m': idx_bytes < 3_800_000,
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m673_patch_notes_qa.py' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m673_patch_notes_qa.py' in roadmap,
        'docs_notes': ('M6.7.3' in notes) and ('tests/m673_patch_notes_qa.py' in notes),
    }
    scan = m663qa.clean_scan()
    (DATA / 'm673_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 23
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count'], 'index_bytes': idx_bytes}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']}, 'index_bytes': idx_bytes}


# =============================================================================
# S1 — 타이틀 칩 버튼 (384×824)
# =============================================================================
S1_JS = """() => {
  const b = document.getElementById('m673NotesBtn');
  const R = e => { if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left*10)/10, Math.round(r.top*10)/10, Math.round(r.right*10)/10, Math.round(r.bottom*10)/10]; };
  const cs = e => e ? getComputedStyle(e) : null;
  const q = s => document.querySelector(s);
  const modal = document.getElementById('m673NotesModal');
  return {
    exists: !!b, count: document.querySelectorAll('#m673NotesBtn').length,
    parentCls: b && b.parentElement ? b.parentElement.className : null,
    inCard: !!(b && b.closest('#m34Intro .m34-intro-card')),
    cls: b ? b.className : '', text: b ? b.textContent.trim() : '', aria: b ? b.getAttribute('aria-controls') : null,
    rect: R(b), studio: R(q('#m34Intro .m34-studio')), title: R(q('#m34Intro .m34-title')), copy: R(q('#m34Intro .m34-copy')),
    slotbox: R(q('#m34Intro .m34-slotbox')), start: R(q('#m34Intro #m34StartBtn')), sub: R(q('#m34Intro .m34-sub-actions')),
    idea: R(q('#m34IdeaBtn')), gift: R(q('#m34GiftBtn')), branch: R(q('#m38IntroBranchBtn')), prev: R(q('#m664PreviewBtn')),
    note: R(q('#m671SaveNote')), cr: R(q('#m34Intro .m34-copyright')), card: R(q('#m34Intro .m34-intro-card')),
    vw: innerWidth, vh: innerHeight,
    scrollW: b ? b.scrollWidth : null, clientW: b ? b.clientWidth : null, scrollH: b ? b.scrollHeight : null, clientH: b ? b.clientHeight : null,
    fs: b ? cs(b).fontSize : null, fw: b ? cs(b).fontWeight : null, radius: b ? cs(b).borderRadius : null,
    modalExists: !!modal, modalHidden: modal ? modal.hidden : null, modalDisplay: modal ? cs(modal).display : null,
    introOpen: window.__HA_M34__ ? __HA_M34__.isIntroOpen() : null,
    cityPublic: window.__HA_M67__ ? __HA_M67__.cityPublic() : null,
    noteTxt: (q('#m671SaveNote') || {}).textContent || null,
    cardScrollH: q('#m34Intro .m34-intro-card') ? q('#m34Intro .m34-intro-card').scrollHeight : null,
    cardClientH: q('#m34Intro .m34-intro-card') ? q('#m34Intro .m34-intro-card').clientHeight : null
  };
}"""


def _ov(a, b):
    if a is None or b is None:
        return 0
    w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1])
    return round(max(0, w) * max(0, h), 1)


def scenario_s1_title(b, URL, report):
    ctx, pg, errs = boot_title(b, URL)
    pg.wait_for_timeout(250)
    info = pg.evaluate(S1_JS)
    print('[S1 title]', json.dumps(info, ensure_ascii=False))
    assert_true(info['exists'] and info['count'] == 1 and info['inCard'], ('S1: #m673NotesBtn 카드 안 1개', info))
    assert_true(info['text'] == '🆕 업데이트 소식', ('S1: 문구 🆕 업데이트 소식', info['text']))
    assert_true(info['aria'] == 'm673NotesModal', ('S1: aria-controls', info['aria']))
    r = info['rect']
    assert_true(r is not None and r[2] - r[0] >= 80 and r[3] - r[1] >= 22, ('S1: 칩 버튼 크기', r))
    for k in ('studio', 'title', 'copy', 'slotbox', 'start', 'sub', 'idea', 'gift', 'branch', 'prev', 'note', 'cr'):
        assert_true(_ov(r, info[k]) == 0, ('S1: 칩 버튼 ↔ ' + k + ' 겹침 0px', r, info[k]))
    assert_true(info['studio'] is not None and r[0] - info['studio'][2] >= 4, ('S1: DM소프트와 간격 ≥4px', r, info['studio']))
    c = info['card']
    assert_true(r[0] >= c[0] and r[2] <= c[2] and r[1] >= c[1] and r[3] <= c[3], ('S1: 카드 경계 안', r, c))
    assert_true(r[1] >= 0 and r[3] <= info['vh'] and r[0] >= 0 and r[2] <= info['vw'], ('S1: 첫 화면 안', r, info['vh']))
    assert_true(info['scrollW'] <= info['clientW'] + 1 and info['scrollH'] <= info['clientH'] + 1, ('S1: 칩 문구 잘림 0', info['scrollW'], info['clientW'], info['scrollH'], info['clientH']))
    assert_true(info['cardScrollH'] <= info['cardClientH'] + 1, ('S1: 카드 스크롤 없이 전체 표시', info['cardScrollH'], info['cardClientH']))
    assert_true(info['modalExists'] and info['modalHidden'] is True and info['modalDisplay'] == 'none', ('S1: 닫힌 모달 display:none', info))
    assert_true(info['introOpen'] is True, ('S1: 타이틀 열림', info['introOpen']))
    assert_true(info['cityPublic'] is False, ('S1: CITY_PUBLIC_ENABLED=false 유지', info['cityPublic']))
    assert_true(info['noteTxt'] == NOTE_TXT, ('S1: 타이틀 저장 안내 문구 그대로', info['noteTxt']))
    assert_true(len(errs) == 0, ('S1: 콘솔 오류 0', errs[:4]))
    shot = str(TMP / 'm673_title_btn.png')
    pg.screenshot(path=shot)
    report['S1'] = {'info': info, 'shot': shot}
    ctx.close()


# =============================================================================
# S2 — 모달 열기 · 내용 · 닫기 (즉시)
# =============================================================================
OPEN_JS = """() => {
  const m = document.getElementById('m673NotesModal'); const cs = getComputedStyle(m); const mr = m.getBoundingClientRect();
  const card = m.querySelector('.m673-card'); const cr = card.getBoundingClientRect();
  const list = document.getElementById('m673NotesList');
  const vers = [...m.querySelectorAll('[data-m673ver]')].map(e => e.getAttribute('data-m673ver'));
  const lis = [...m.querySelectorAll('.m673-ul li')].map(e => ({ t: e.textContent, sw: e.scrollWidth, cw: e.clientWidth }));
  const txt = card.innerText;
  const closeBtn = document.getElementById('m673NotesClose').getBoundingClientRect();
  return { open: __HA_M673__.isOpen(), hidden: m.hidden, display: cs.display, position: cs.position, z: cs.zIndex,
    rect: [Math.round(mr.left), Math.round(mr.top), Math.round(mr.width), Math.round(mr.height)],
    cardRect: [Math.round(cr.left), Math.round(cr.top), Math.round(cr.right), Math.round(cr.bottom)],
    listScroll: list.scrollHeight, listClient: list.clientHeight,
    vers, lis, text: txt, closeBtn: [Math.round(closeBtn.left), Math.round(closeBtn.top), Math.round(closeBtn.right), Math.round(closeBtn.bottom)],
    vh: innerHeight, vw: innerWidth, stats: __HA_M673__.stats(), ls: JSON.stringify(localStorage) };
}"""


def scenario_s2_modal(b, URL, report):
    ctx, pg, errs = boot_title(b, URL)
    pg.wait_for_timeout(250)
    ls0 = pg.evaluate("() => JSON.stringify(localStorage)")
    pg.evaluate("() => __HA_M673__.resetStats()")
    pg.click('#m673NotesBtn')
    st = pg.evaluate(OPEN_JS)
    print('[S2 open]', json.dumps({k: st[k] for k in ('open', 'hidden', 'display', 'position', 'z', 'rect', 'cardRect', 'vers', 'listScroll', 'listClient', 'stats')}, ensure_ascii=False))
    assert_true(st['open'] is True and st['hidden'] is False and st['display'] == 'flex', ('S2: 클릭 즉시 모달 열림', st))
    assert_true(st['position'] == 'fixed' and st['rect'] == [0, 0, 384, 824], ('S2: fixed inset 0', st['rect']))
    assert_true(int(st['z']) >= 10000, ('S2: z-index ≥ 10000', st['z']))
    assert_true(st['vers'] == ['v6.7.16', 'v6.7.15', 'v6.7.14', 'v6.7.13', 'v6.7.12', 'v6.7.11', 'v6.7.10', 'v6.7.9', 'v6.7.8', 'v6.7.6', 'v6.7.5', 'v6.7.4', 'v6.7.3', 'v6.7.2', 'v6.7.1', 'v6.6.5'], ('S2: 최신 v6.7.9 → v6.7.8 → v6.7.6 → v6.7.5 → v6.7.4 → v6.7.3 → v6.7.2 → v6.7.1 → v6.6.5 순서', st['vers']))
    txt = st['text']
    for tok in ['🆕 업데이트 소식', 'v6.7.16', '레스토랑', '칵테일', '댄스홀은 컬러 스포트라이트', 'v6.7.15', '스파 테라피스트', 'v6.7.14', '회전문을 건물 정문', '? 도움말 버튼이', 'v6.7.13', '? 도움말', '아이콘 · 화면 설명서', 'v6.7.12', '지점 이적', '4성급 호텔 업그레이드', '회전문', '스카이라운지', '호텔 2호점 내기', '저장되지 않았어요', 'v6.7.11', '입구 체크인 병목 수리', '서빙 병렬 응대', 'v6.7.10', '한또니 님 제보 반영 감사', '땅 확장 시 복도', '경고 표시를 누르면', 'v6.7.9', '작은 화면에서도', '타이틀 카드 여백', 'v6.7.8', '응원 한 줄', '다음 업데이트 투표', '카피바라 온천', '펭귄 젤라또', '고양이 북카페', 'v6.7.6', '배지로 변경', '잔액', 'v6.7.5', '확인창', '이벤트 배너', 'v6.7.4', '주간 출석 도장', '랜덤 직원 뽑기', '명예의 전당', '최신', 'v6.7.3', '업데이트 소식 창 추가', 'v6.7.2', '투숙객 북적북적 2.39배', '스카이라운지 9배',
                '소모품·시설 유지비 균형 반영', '댄스홀·스카이라운지 정산 복구', 'v6.7.1', '앱 다운로드 안내 추가',
                'v6.6.5', '5단계 목표 조건 개선', '무료 직원 지급 오류 수정', '닫기']:
        assert_true(tok in txt, ('S2: 모달 문구', tok, txt[:400]))
    assert_true('도시 키우기' not in txt and '도시' not in txt, ('S2: 미공개 모드 스포일러 0', txt[:400]))
    assert_true(all(l['sw'] <= l['cw'] + 1 for l in st['lis']), ('S2: 소식 줄바꿈 정상(가로 잘림 0)', [l for l in st['lis'] if l['sw'] > l['cw'] + 1]))
    assert_true(st['listScroll'] >= st['listClient'] and st['listClient'] >= 450, ('S2: 824 화면에서 6개 버전 내부 스크롤 목록(최신 v6.7.5·v6.7.4·v6.7.3 노출)', st['listScroll'], st['listClient']))
    cr = st['cardRect']
    assert_true(cr[0] >= 0 and cr[1] >= 0 and cr[2] <= st['vw'] and cr[3] <= st['vh'], ('S2: 카드 화면 안', cr, st['vh']))
    cb = st['closeBtn']
    assert_true(cb[1] >= cr[1] and cb[3] <= cr[3] and cb[3] - cb[1] >= 44, ('S2: 닫기 버튼 카드 안 · 터치 44px+', cb))
    assert_true(st['stats']['opens'] == 1 and st['stats']['clicks'] == 1, ('S2: 통계', st['stats']))
    shot = str(TMP / 'm673_modal_open.png')
    pg.screenshot(path=shot)

    # 닫기 버튼
    pg.click('#m673NotesClose')
    c1 = pg.evaluate("() => ({open: __HA_M673__.isOpen(), hidden: document.getElementById('m673NotesModal').hidden, display: getComputedStyle(document.getElementById('m673NotesModal')).display, by: __HA_M673__.lastCloseBy(), stats: __HA_M673__.stats()})")
    assert_true(c1['open'] is False and c1['hidden'] is True and c1['display'] == 'none' and c1['by'] == 'button', ('S2: [닫기] 버튼', c1))

    # 배경 탭
    pg.click('#m673NotesBtn')
    assert_true(pg.evaluate("() => __HA_M673__.isOpen()"), ('S2: 재열기', None))
    pg.mouse.click(6, 420)
    c2 = pg.evaluate("() => ({open: __HA_M673__.isOpen(), by: __HA_M673__.lastCloseBy(), stats: __HA_M673__.stats()})")
    assert_true(c2['open'] is False and c2['by'] == 'backdrop' and c2['stats']['backdropCloses'] == 1, ('S2: 배경 탭 닫기', c2))

    # ✕ 버튼
    pg.click('#m673NotesBtn')
    pg.click('#m673NotesX')
    c3 = pg.evaluate("() => ({open: __HA_M673__.isOpen(), by: __HA_M673__.lastCloseBy(), stats: __HA_M673__.stats()})")
    assert_true(c3['open'] is False and c3['by'] == 'x' and c3['stats']['xCloses'] == 1, ('S2: ✕ 닫기', c3))

    # Escape
    pg.click('#m673NotesBtn')
    pg.keyboard.press('Escape')
    c4 = pg.evaluate("() => ({open: __HA_M673__.isOpen(), by: __HA_M673__.lastCloseBy(), stats: __HA_M673__.stats()})")
    assert_true(c4['open'] is False and c4['by'] == 'escape' and c4['stats']['escCloses'] == 1 and c4['stats']['closes'] == 4, ('S2: Escape 닫기', c4))

    # 저장값 무변화
    pg.wait_for_timeout(300)
    ls1 = pg.evaluate("() => JSON.stringify(localStorage)")
    assert_true(ls0 == ls1, ('S2: 열고 닫아도 저장값 무변화', len(ls0), len(ls1)))
    assert_true(len(errs) == 0, ('S2: 콘솔 오류 0', errs[:4]))
    report['S2'] = {'open': {k: st[k] for k in ('rect', 'cardRect', 'vers', 'listScroll', 'listClient', 'z', 'stats')}, 'close': c1, 'backdrop': c2, 'x': c3, 'escape': c4,
                    'ls_same': ls0 == ls1, 'spoiler': 0, 'shot': shot}
    ctx.close()


# =============================================================================
# S3 — 384×369 인앱 뷰포트
# =============================================================================
def scenario_s3_short(b, URL, report):
    ctx, pg, errs = boot_title(b, URL, 384, 369)
    pg.wait_for_timeout(250)
    s0 = pg.evaluate(S1_JS)
    r = s0['rect']
    print('[S3 short title]', json.dumps({'btn': r, 'studio': s0['studio'], 'title': s0['title'], 'card': s0['card'], 'cut': [s0['scrollW'], s0['clientW']], 'vh': s0['vh']}, ensure_ascii=False))
    assert_true(r[1] >= 0 and r[3] <= s0['vh'] and r[0] >= 0 and r[2] <= s0['vw'], ('S3: 짧은 화면에서도 칩 버튼 스크롤 없이 보임', r, s0['vh']))
    assert_true(_ov(r, s0['studio']) == 0 and _ov(r, s0['title']) == 0, ('S3: 겹침 0', r, s0['studio'], s0['title']))
    assert_true(s0['scrollW'] <= s0['clientW'] + 1, ('S3: 문구 잘림 0', s0['scrollW'], s0['clientW']))
    shot_title = str(TMP / 'm673_short_title.png')
    pg.screenshot(path=shot_title)

    pg.click('#m673NotesBtn')
    st = pg.evaluate(OPEN_JS)
    print('[S3 short modal]', json.dumps({k: st[k] for k in ('open', 'cardRect', 'listScroll', 'listClient', 'vers', 'closeBtn')}, ensure_ascii=False))
    assert_true(st['open'] is True, ('S3: 짧은 화면 모달 열림', st))
    cr = st['cardRect']
    assert_true(cr[0] >= 0 and cr[1] >= 0 and cr[2] <= st['vw'] and cr[3] <= st['vh'], ('S3: 모달 카드 384×369 화면 안', cr, st['vh']))
    cb = st['closeBtn']
    assert_true(cb[1] >= cr[1] and cb[3] <= cr[3] and cb[3] <= st['vh'], ('S3: 닫기 버튼 항상 보임', cb, st['vh']))
    assert_true(st['vers'][0] == 'v6.7.16' and st['vers'][1] == 'v6.7.15' and st['vers'][2] == 'v6.7.14', ('S3: 최신 소식 먼저', st['vers']))
    assert_true(st['listScroll'] > st['listClient'], ('S3: 목록 스크롤 가능(전체 4개)', st['listScroll'], st['listClient']))
    # 첫 화면에 v6.7.3·v6.7.2 투숙객/유지비 문구 보임
    vis = pg.evaluate("""() => {
      const list = document.getElementById('m673NotesList'); const lr = list.getBoundingClientRect();
      const els = [...list.querySelectorAll('[data-m673ver]')];
      const out = {};
      for (const e of els) { const r = e.getBoundingClientRect(); out[e.getAttribute('data-m673ver')] = { top: Math.round(r.top), bottom: Math.round(r.bottom), vis: r.top < lr.bottom - 8 && r.bottom > lr.top + 8 }; }
      return { lr: [Math.round(lr.top), Math.round(lr.bottom)], out, txt: list.innerText };
    }""")
    print('[S3 short visible]', json.dumps(vis['out'], ensure_ascii=False))
    assert_true(vis['out']['v6.7.16']['vis'] and 'v6.7.15' in vis['txt'], ('S3: 첫 화면에 최신 v6.7.16 보임 + 이전 소식은 스크롤 목록에 있음', list(vis['out'].items())[:3]))
    assert_true('4성급 호텔 업그레이드' in vis['txt'] and '지점 이적' in vis['txt'], ('S3: v6.7.12 문구', vis['txt'][:300]))
    shot_modal = str(TMP / 'm673_short_modal.png')
    pg.screenshot(path=shot_modal)
    # 스크롤 끝까지 → v6.6.5 확인
    pg.evaluate("() => { const l = document.getElementById('m673NotesList'); l.scrollTop = l.scrollHeight; }")
    pg.wait_for_timeout(80)
    assert_true(pg.evaluate("() => { const l = document.getElementById('m673NotesList'); const r = l.getBoundingClientRect(); const e = l.querySelector('[data-m673ver=\"v6.6.5\"]'); const er = e.getBoundingClientRect(); return er.bottom <= r.bottom + 2 && er.top >= r.top - 2; }"),
                ('S3: 스크롤 시 v6.6.5 표시', None))
    pg.click('#m673NotesClose')
    assert_true(pg.evaluate("() => !__HA_M673__.isOpen() && document.getElementById('m673NotesModal').hidden"), ('S3: 짧은 화면 닫기', None))
    assert_true(len(errs) == 0, ('S3: 콘솔 오류 0', errs[:4]))
    report['S3'] = {'btn': r, 'cardRect': cr, 'closeBtn': cb, 'listScroll': st['listScroll'], 'listClient': st['listClient'],
                    'shot_title': shot_title, 'shot_modal': shot_modal}
    ctx.close()


# =============================================================================
# S4 — 무간섭: 더블탭 시작 차단 · 타이틀 닫힘 자동 닫힘 · 게임 화면 격리 · 기존 버튼 정상
# =============================================================================
def scenario_s4_isolation(b, URL, report):
    ctx, pg, errs = boot_title(b, URL)
    pg.wait_for_timeout(250)
    ls0 = pg.evaluate("() => JSON.stringify(localStorage)")
    # 1) 칩 버튼 더블클릭 → 모달 열림/닫힘만, 게임 즉시 시작 안 됨
    pg.click('#m673NotesBtn')
    pg.click('#m673NotesClose')
    pg.click('#m673NotesBtn')
    pg.wait_for_timeout(200)
    d = pg.evaluate("() => ({open: __HA_M673__.isOpen(), introOpen: __HA_M34__.isIntroOpen(), introHidden: document.getElementById('m34Intro').hidden, modalHidden: document.getElementById('m673NotesModal').hidden})")
    print('[S4 doubletap]', json.dumps(d, ensure_ascii=False))
    assert_true(d['open'] is True and d['introOpen'] is True and d['introHidden'] is False, ('S4: 칩 연타로 게임이 시작되지 않음', d))
    # 2) 모달 연 채 타이틀 닫힘(게임 진입) → 자동 닫힘
    pg.evaluate("() => { try { __HA_M34__.enterGame(); } catch(e) { document.getElementById('m34Intro').hidden = true; } }")
    pg.wait_for_timeout(700)
    a = pg.evaluate("""() => ({ open: __HA_M673__.isOpen(), hidden: document.getElementById('m673NotesModal').hidden,
      display: getComputedStyle(document.getElementById('m673NotesModal')).display, introHidden: document.getElementById('m34Intro').hidden,
      by: __HA_M673__.lastCloseBy(), auto: __HA_M673__.stats().autoCloses })""")
    print('[S4 auto-close]', json.dumps(a, ensure_ascii=False))
    assert_true(a['open'] is False and a['hidden'] is True and a['display'] == 'none' and a['auto'] == 1, ('S4: 타이틀 닫힘 → 모달 자동 닫힘', a))
    g = pg.evaluate("""() => {
      const m = document.getElementById('m673NotesModal'), b = document.getElementById('m673NotesBtn');
      const at = document.elementFromPoint(innerWidth/2, innerHeight/2);
      return { modalDisplay: getComputedStyle(m).display, modalHidden: m.hidden,
        btnVisible: !!(b && b.offsetParent), cityPublic: __HA_M67__.cityPublic(), sw: !!document.getElementById('m67Switch'),
        centerEl: at ? (at.id || at.className || at.tagName) : null };
    }""")
    print('[S4 in-game]', json.dumps(g, ensure_ascii=False))
    assert_true(g['modalDisplay'] == 'none' and g['modalHidden'] is True and g['btnVisible'] is False, ('S4: 게임 화면에서 모달/버튼 비표시', g))
    assert_true(g['cityPublic'] is False and g['sw'] is False, ('S4: CITY_PUBLIC_ENABLED=false · 도시 스위처 비노출', g))
    assert_true('m673' not in str(g['centerEl']), ('S4: 화면 중앙 터치 대상이 모달 아님', g['centerEl']))
    pg.wait_for_timeout(300)
    assert_true(len(errs) == 0, ('S4: 콘솔 오류 0', errs[:4]))
    report['S4'] = {'doubletap': d, 'auto': a, 'ingame': g}
    ctx.close()

    # 3) 별도 컨텍스트: 모달 닫은 뒤 기존 타이틀 버튼(👀 게임 미리보기) 정상 · 저장값 무변화
    ctx, pg, errs = boot_title(b, URL)
    pg.wait_for_timeout(250)
    lsA = pg.evaluate("() => JSON.stringify(localStorage)")
    pg.click('#m673NotesBtn')
    pg.click('#m673NotesClose')
    # M6.7.4 (#18037): 타이틀 [👀 게임 미리보기] 버튼은 화면에서 제거(인라인 출석판으로 대체) — 갤러리 모달 API 는 유지
    # M6.7.7 (#18399·#18411·#18474): 스토어 캡처용 클릭 대상 #m664PreviewBtn 만 오프스크린 숨김 버튼으로 DOM 에 복구(화면 0px)
    ok = pg.evaluate("() => { const b = document.getElementById('m664PreviewBtn'); const cs = b ? getComputedStyle(b) : null; const r = b ? b.getBoundingClientRect() : null; return { btnHidden: !b ? true : (cs.opacity === '0' && cs.pointerEvents === 'none' && (r.right <= 0 || r.left >= innerWidth || r.bottom <= 0 || r.top >= innerHeight) && b.getAttribute('tabindex') === '-1' && b.getAttribute('aria-hidden') === 'true'), m664: __HA_M664__.open('play'), m673: __HA_M673__.isOpen(), m673Display: getComputedStyle(document.getElementById('m673NotesModal')).display }; }")
    print('[S4 other btn]', json.dumps(ok, ensure_ascii=False))
    assert_true(ok['btnHidden'] is True and ok['m664'] is True and ok['m673'] is False and ok['m673Display'] == 'none', ('S4: 타이틀 미리보기 버튼 숨김(화면 0px) + 갤러리 모달 API 유지', ok))
    pg.click('#m664CloseBtn')
    pg.wait_for_timeout(300)
    lsB = pg.evaluate("() => JSON.stringify(localStorage)")
    assert_true(lsA == lsB, ('S4: 저장값 무변화', len(lsA), len(lsB)))
    assert_true(len(errs) == 0, ('S4: 콘솔 오류 0', errs[:4]))
    report['S4']['other_btn'] = ok
    ctx.close()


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
                    print(f'[{name}] PASS ({time.time() - t0:.1f}s)', flush=True)
                except Exception as e:
                    ok = False
                    report[name + '_ERROR'] = str(e)[:1800]
                    print(f'[{name}] FAIL:', str(e)[:1200], flush=True)
                finally:
                    (DATA / 'm673_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
            b.close()
        srv.shutdown()
        if ok:
            m663qa.compose([report['S1']['shot'], report['S2']['shot']],
                           'M6.7.3 타이틀 🆕 업데이트 소식 공지 팝업 — 스토어 1호점 전용',
                           '타이틀 우측 상단 🆕 업데이트 소식 칩 → 크림/우드 톤 팝업 (최신 v6.7.3부터 · 닫기/배경 탭/Escape · 겹침 0px)',
                           ['타이틀 칩 버튼 업데이트 소식 (DM소프트 옆 · 겹침 0px)', '팝업 — 최신 v6.7.3 · v6.7.2 투숙객·유지비·정산 복구'],
                           f'BUILD={BUILD} · tests/m673_patch_notes_qa.py · 384×824 · 순수 click 즉시 열기/닫기 · hidden 시 display:none 격리',
                           SHOTS / 'm673_patch_notes_modal.png', panel_w=300)
            print('[screenshots] m673_patch_notes_modal.png')
    except Exception as e:
        ok = False
        print('[FATAL]', str(e)[:1500])
    print('=== M6.7.3 QA', 'ALL PASS' if ok else 'FAILED', '===')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
