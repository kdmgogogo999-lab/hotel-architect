#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.13 QA — 「나홀로 호텔 키우기」 ❓ 아이콘 · 화면 설명서

  동명님 #20366 "그리고 ?아이콘하나만들어서 각 모든 아이콘 ui설명해주는거 있어?"
  동명님 #20371 "그렇게해 1호점은 어느정도 완성된게임이니까 알아서 잘할수있지?"

  S0  정적: BUILD=M6.7.13 · m6713_help_guide 주입 · 토큰(섹션 4개·30항목) · 저장값 무사용(새 저장 키 0) ·
      m673 v6.7.13 최신(+v6.7.12 latest:false) · CITY_PUBLIC_ENABLED=false · #m664PreviewBtn 유지 · 홍보 JSON 무변경 ·
      3.8MB 이하 · 클린 스캔 0 · 문서(README/ROADMAP/NOTES)
  S1  상단 ? 버튼 배치: 360×640 · 384×640 · 384×824 에서 크기 ≥ 44px · 화면/뷰포트 안 · 상단 바·알림·우측 툴바·도크 등 겹침 0건 ·
      경고 알림이 2줄로 늘어도 버튼이 그 아래로 내려가 겹침 0건 · 스크린샷 m6713_help_button_hud.png
  S2  ? 탭 → 「❓ 아이콘 · 화면 설명서」 모달: 오픈 · 섹션 4개/30항목 · 주요 문구 전부 노출 · 스포일러 0 ·
      스크롤 가능(위→아래) · 모달 열림 중에도 게임 계속 진행(일시방해 0) · 스크린샷 m6713_help_modal_open.png
  S3  닫기: ✕ · 바깥(딤) 탭 · [닫기] 버튼 · Escape 모두 정상 닫힘 · 콘솔 오류 0
  S4  저장·reload 영향 0건: 열고 닫아도 localStorage 키 변화 0(새 저장 키 0) · reload 후 상태 그대로 · 게임 조작 정상(⚠ 목록·💰 카드) ·
      ⚠ 목록 팝업이 ? 버튼을 가리지 않음
  S5  [뮤즈 #693 P2] 로드맵 6단계: 잔액 ≥ 50,000원 & 미오픈 → '✨ 준비 완료' 배지(🔥 진행 중 아님 · 5단계 🔒 예정 유지) ·
      4단계 진행도 '평판 4.4/4.0' 소수점 표기('평판 44/40' 0건)
  S6  [GPT #694] 4성급 이적 결제(50,000원) 직후 추가 조작·대기 없이 바로 reload → 잔액(−50,000)·직원(−1/+1)·4성급(스냅샷+슬롯 메타) 동시 보존 ·
      대상 호텔로 전환해도 4성급 연출 유지 · 설명서 4성급 항목에 '첫 이적만 50,000원 / 다시 이적하면 무료' · '✨ 준비 완료 vs ✅ 완료' 명시
"""
import os, sys, json, threading, http.server, socketserver, functools, time, datetime, hashlib, re, shutil
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.insert(0, '/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright

PROJ = Path('/workspace/hotel-architect-project')
ROOT = Path('/workspace/mini-apps/hotel-tycoon')
DATA = PROJ / 'data'
SHOTS = PROJ / 'screenshots'
PARTS = PROJ / 'm2_parts'
TMP = SHOTS / '_m6713_tmp'
TMP.mkdir(parents=True, exist_ok=True)
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.7.14'
SPOILER = ('도시 키우기', '도시')

sys.path.insert(0, str(PROJ / 'tests'))
import m663_store_rc_qa as m663qa
import qa_m6712 as q


def assert_true(cond, msg, extra=None):
    if not cond:
        raise AssertionError(json.dumps([msg, extra], ensure_ascii=False, default=str)[:2600])


def fixture_ls():
    return json.loads((DATA / 'm6711_fixture.json').read_text(encoding='utf-8'))['ls']


# =============================================================================
# S0 — 정적 + 클린 스캔
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    ui = (PARTS / 'm3_ui_extra.js').read_text(encoding='utf-8')
    view = (PARTS / 'm3_view.js').read_text(encoding='utf-8')
    part = (PARTS / 'm6713_help_guide.js').read_text(encoding='utf-8')
    m673 = (PARTS / 'm673_patch_notes.js').read_text(encoding='utf-8')
    m6712 = (PARTS / 'm6712_fixes.js').read_text(encoding='utf-8')
    cssx = (PARTS / 'm3_style_extra.css').read_text(encoding='utf-8')
    m664 = (PARTS / 'm664_preview_gallery.js').read_text(encoding='utf-8')
    m674 = (PARTS / 'm674_attendance.js').read_text(encoding='utf-8')
    m678 = (PARTS / 'm678_review_prompt.js').read_text(encoding='utf-8')
    toolbar = (PARTS / 'm3_33_toolbar.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_7_13_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    idx_bytes = (ROOT / 'index.html').stat().st_size
    v6713 = m673[m673.index("v: 'v6.7.13'"): m673.index("v: 'v6.7.12'")] if "v: 'v6.7.13'" in m673 else ''
    v6712 = m673[m673.index("v: 'v6.7.12'"): m673.index("v: 'v6.7.11'")] if "v: 'v6.7.12'" in m673 else ''
    promo = DATA / 'm677_store_promo_screens.json'
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html and f'BUILD={BUILD}' in bld,
        'm3_boot_build': f"h3DiagSet('build', '{BUILD}')" in ui and f"build: '{BUILD}'" in ui and f"build: '{BUILD}'" in view,
        'm6713_injected': ('m6713help' in bld) and ('m6713_help_guide.js' in bld) and ('window.__HA_M6713__' in html) and ('m6713HelpBtn' in html) and ('m6713HelpModal' in html),
        'm6713_tokens': all(t in part for t in [
            '❓ 아이콘 · 화면 설명서', '상단 상태 바', '오른쪽 툴바', '하단 버튼', '특수 표시 · 핵심 시스템',
            '날짜 · 시간', '보유 코인', '평판', '객실 · 투숙객 · 대기 팀', '일시정지 · 1배속', '계절', '단계 로드맵 배지',
            '명예의 전당', '부지 확장', '소리', '업데이트 소식', '도움말',
            '확대 · 축소', '호텔 (중앙)', '타이틀', '확장', '점검', '라벨', '더보기', '층 전환', '1F~5F',
            '＋ 방', '시설', '직원', '장기 목표 · 접기',
            '경고 구역', '문 자동 달기', '대기 중', '불만', '단골', '4성급 호텔 2호점 (지점 이적)', '첫 이적만 50,000원', '다시 이적하면 무료', '회전문', '2배 프런트', '스카이라운지', '✨ 준비 완료', '✅ 완료',
            '주간 출석 도장', '7일째', '랜덤 직원'
        ]),
        'm6713_button_style': all(t in part for t in ['#m6713HelpBtn', 'width:44px;height:44px', 'border-radius:50%', 'top:30px', 'left:8px']),
        'm6713_no_storage': all(t not in part for t in ['localStorage', 'sessionStorage', 'saveState', 'newGame', 'restoreSnap']),
        'm6713_no_dialog_apis': all(t not in part for t in ['alert(', 'confirm(', 'prompt(']),
        'no_new_save_key': ('ha_m6713' not in html) and ('ha_m6713' not in part) and ('ha_m6713' not in m673),
        'no_spoiler_part': all(s not in part for s in SPOILER),
        'no_spoiler_notes': all(s not in v6713 for s in SPOILER),
        'notes_v6713': all(t in v6713 for t in ["v: 'v6.7.13', latest: false", '? 도움말', '아이콘 · 화면 설명서', '상단 상태 바', '오른쪽 툴바', '하단 버튼']),
        'notes_v6712_latest_false': "v: 'v6.7.12', latest: false" in v6712 and "v: 'v6.7.12', latest: false" in m673,
        'notes_order': m673.index("v: 'v6.7.14'") < m673.index("v: 'v6.7.13'") < m673.index("v: 'v6.7.12'") < m673.index("v: 'v6.7.11'") < m673.index("v: 'v6.7.10'") < m673.index("v: 'v6.7.9'"),
        'roadmap_p2_ready': all(t in m6712 for t in ['✨ 준비 완료', 'ready6', 'toFixed(1)', '평판']) and ('.m6712-rm-badge.ready' in cssx) and ('.m6712-rm-row.ready' in cssx),
        'm674_modal_guard': '#m6713HelpModal:not([hidden])' in m674,
        'm678_modal_guard': "'#m6713HelpModal'" in m678,
        'toolbar_scroll_allow': '.m6713-body' in toolbar,
        'm664_capture_kept': all(t in m664 for t in ['var M664_CAPTURE_BTN_ENABLED = true;', 'm664-capture-btn', "btn.setAttribute('tabindex', '-1')", "btn.setAttribute('aria-hidden', 'true')"]) and 'm664PreviewBtn' in html,
        'promo_untouched': promo.exists() and promo.read_bytes() == (DATA / 'store_promo_screens.json').read_bytes(),
        'flag_false': 'CITY_PUBLIC_ENABLED = false' in html,
        'index_under_3_8m': idx_bytes < 3_800_000,
        'before_index_exists': (DATA / 'm6713_before_index.html').exists() and 'data-build-end="M6.7.12"' in (DATA / 'm6713_before_index.html').read_text(encoding='utf-8'),
        'notes_file': notes_p.exists() and ('M6.7.13' in notes) and ('tests/qa_m6713.py' in notes) and ('m6713_help_button_hud.png' in notes) and ('m6713_help_modal_open.png' in notes),
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/qa_m6713.py' in readme and 'M6.7.13' in readme and 'm6713_help_button_hud.png' in readme and 'm6713_help_modal_open.png' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/qa_m6713.py' in roadmap and 'M6.7.13' in roadmap and 'm6713_help_button_hud.png' in roadmap and 'm6713_help_modal_open.png' in roadmap,
    }
    scan = m663qa.clean_scan()
    (DATA / 'm6713_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 23
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count'], 'index_bytes': idx_bytes}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'index_bytes': idx_bytes, 'clean_scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']}}


# =============================================================================
# S1 — ? 버튼 위치 · 겹침 0건 (360×640 · 384×640 · 384×824)
# =============================================================================
OVERLAP_JS = """() => {
  const btn = document.getElementById('m6713HelpBtn');
  const r = btn.getBoundingClientRect();
  const br = { l: r.left, t: r.top, r: r.right, b: r.bottom, w: r.width, h: r.height };
  const sels = ['.topbar', '#dayPill', '#moneyPill', '#starPill', '#guestPill', '#expandBtn', '#muteBtn',
    '#seasonPill', '#goalChip', '#m674RankBtn', '.speed-group', '#alertStrip', '#m50AlertPill', '#m66MissionChip',
    '.side-tools', '.side-tools .icon-btn', '.m61-rail', '.m61-rail-btn', '.dock', '#m601DockHead', '#m601RoadmapPill', '#m601DockToggle',
    '.m63-btn', '#inspectPanel.show', '#m50AlertPop:not([hidden])', '#m34CtxBar:not([hidden])', '#hireHint.show', '#guidePill.show',
    '#toast.show', '#m43Cancel:not([hidden])', '#m44SelX:not([hidden])', '#m46Bubble', '#m46FoldChip'];
  const hits = [];
  for (const s of sels) {
    for (const el of document.querySelectorAll(s)) {
      const cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity || '1') < 0.05) continue;
      const q = el.getBoundingClientRect();
      if (q.width < 1 || q.height < 1) continue;
      const ox = Math.min(br.r, q.right) - Math.max(br.l, q.left);
      const oy = Math.min(br.b, q.bottom) - Math.max(br.t, q.top);
      if (ox > 0.5 && oy > 0.5) hits.push({ sel: s, id: el.id || el.className, ov: [Math.round(ox), Math.round(oy)] });
    }
  }
  const vp = document.getElementById('viewport').getBoundingClientRect();
  return { rect: [Math.round(br.l), Math.round(br.t), Math.round(br.w), Math.round(br.h)], hits,
    inViewport: br.l >= vp.left - 0.5 && br.t >= vp.top - 0.5 && br.r <= vp.right + 0.5 && br.b <= vp.bottom + 0.5,
    inScreen: br.l >= 0 && br.t >= 0 && br.r <= innerWidth + 0.5 && br.b <= innerHeight + 0.5,
    vw: innerWidth, vh: innerHeight, vp: [Math.round(vp.left), Math.round(vp.top), Math.round(vp.right), Math.round(vp.bottom)],
    fontSize: getComputedStyle(btn).fontSize, label: btn.getAttribute('aria-label') };
}"""


def scenario_s1_button(b, URL, report):
    res = {}
    for (w, h) in [(360, 640), (384, 640), (384, 824)]:
        ctx, pg, errs = q.boot_game(b, URL, fixture_ls(), w=w, h=h, speed='1')
        pg.wait_for_timeout(700)
        m = pg.evaluate(OVERLAP_JS)
        assert_true(m['rect'][2] >= 40 and m['rect'][2] == m['rect'][3], ('S1: ? 버튼 터치 영역 ≥ 40~44px', w, h, m['rect']))
        assert_true(m['rect'][2] >= 44, ('S1: ? 버튼 44px', w, h, m['rect']))
        assert_true(m['inViewport'] and m['inScreen'], ('S1: ? 버튼이 뷰포트/화면 안', w, h, m))
        assert_true(len(m['hits']) == 0, ('S1: 상단 바·알림·툴바·도크와 겹침 0건', w, h, m['hits']))
        assert_true('설명서' in (m['label'] or ''), ('S1: 접근성 라벨', m['label']))
        if (w, h) == (384, 640):
            pg.screenshot(path=str(SHOTS / 'm6713_help_button_hud.png'))
        # 경고 알림 칩이 2줄로 늘어나도 ? 버튼이 그 아래로 내려가 겹침 0 (같은 JS 턴에서 측정 — HUD 틱이 칩을 지우기 전)
        m2 = pg.evaluate("""(prevTop) => {
          const s = document.getElementById('alertStrip');
          for (let i = 0; i < 3; i++) {
            const d = document.createElement('div'); d.className = 'alert-badge m601-chip m601-quest-chip';
            d.textContent = '🍂 가을 손님 5팀 +300원 ' + (i + 1); s.appendChild(d);
          }
          const sr = s.getBoundingClientRect();
          __HA_M6713__.layoutBtn();
          const b = document.getElementById('m6713HelpBtn').getBoundingClientRect();
          const ox = Math.min(b.right, sr.right) - Math.max(b.left, sr.left), oy = Math.min(b.bottom, sr.bottom) - Math.max(b.top, sr.top);
          const out = { rect: [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)], stripH: Math.round(sr.height),
            overlapStrip: (ox > 0.5 && oy > 0.5), movedDown: b.top > prevTop };
          s.querySelectorAll('.m601-chip').forEach(e => e.remove()); __HA_M6713__.layoutBtn();
          return out;
        }""", m['rect'][1])
        assert_true(m2['stripH'] > 30, ('S1: 경고 알림 칩 2줄 확장 재현', w, h, m2['stripH']))
        assert_true(m2['overlapStrip'] is False and m2['movedDown'] is True, ('S1: 경고 알림 2줄 확장 시에도 겹침 0건·아래로 이동', w, h, m2, m['rect']))
        assert_true(m2['rect'][1] + m2['rect'][3] <= m['vp'][3], ('S1: 이동 후에도 뷰포트 안', w, h, m2, m['vp']))
        assert_true(len(errs) == 0, ('S1: 콘솔 오류 0', w, h, errs[:4]))
        res[f'{w}x{h}'] = {'rect': m['rect'], 'hits': 0, 'wrappedRect': m2['rect'], 'stripH': m2['stripH']}
        ctx.close()
    assert_true((SHOTS / 'm6713_help_button_hud.png').exists() and (SHOTS / 'm6713_help_button_hud.png').stat().st_size > 20000, ('S1: 스크린샷', None))
    report['S1'] = res
    print('[S1 OK] ? 버튼 배치·겹침 0건', json.dumps(res, ensure_ascii=False))


# =============================================================================
# S2 — ? 탭 → 설명서 모달 오픈 · 내용 · 스크롤 · 게임 계속 진행
# =============================================================================
REQUIRED_TOKENS = ['❓ 아이콘 · 화면 설명서', '상단 상태 바', '오른쪽 툴바', '하단 버튼', '특수 표시 · 핵심 시스템',
    '날짜 · 시간', '보유 코인', '평판', '객실 · 투숙객 · 대기 팀', '일시정지 · 1배속', '계절', '단계 로드맵 배지',
    '명예의 전당', '부지 확장', '소리', '업데이트 소식', '도움말',
    '확대 · 축소', '호텔 (중앙)', '타이틀', '확장', '점검', '라벨', '더보기', '층 전환', '1F~5F',
    '＋ 방', '시설', '직원', '장기 목표 · 접기',
    '경고 구역', '문 자동 달기', '대기 중', '불만', '단골', '4성급 호텔 2호점 (지점 이적)', '첫 이적만 50,000원', '다시 이적하면 무료', '회전문', '2배 프런트', '스카이라운지', '✨ 준비 완료', '✅ 완료',
    '주간 출석 도장', '7일째', '랜덤 직원', '닫기']


def scenario_s2_open_scroll(b, URL, report):
    ctx, pg, errs = q.boot_game(b, URL, fixture_ls(), w=384, h=640, speed='1')
    pg.wait_for_timeout(600)
    t0 = pg.evaluate("() => ({ gt: __HA.G.gameTime, day: __HA.G.day, cash: __HA.G.cash, staff: __HA.G.staff.length })")
    pg.click('#m6713HelpBtn')
    pg.wait_for_timeout(350)
    st = pg.evaluate("""() => {
      const m = document.getElementById('m6713HelpModal');
      const cs = getComputedStyle(m);
      const body = document.getElementById('m6713HelpBody');
      const items = [...m.querySelectorAll('.m6713-item')].map(x => x.innerText.replace(/\\s+/g,' ').trim());
      const secs = [...m.querySelectorAll('.m6713-sec')].map(x => x.getAttribute('data-m6713sec'));
      const last = m.querySelector('[data-m6713item="special-6"]');
      return Object.assign({}, __HA_M6713__.state(), { display: cs.display, z: cs.position + ':' + getComputedStyle(m).zIndex,
        position: cs.position, text: m.innerText, itemsText: items, secs, lastText: last ? last.innerText.replace(/\\s+/g,' ') : null,
        stats: __HA_M6713__.getStats() });
    }""")
    assert_true(st['open'] is True and st['hidden'] is False and st['display'] == 'flex', ('S2: ? 탭 → 모달 열림', st['open'], st['hidden']))
    assert_true(st['position'] == 'fixed' and st['rect'] == [0, 0, 384, 640], ('S2: 모달 fixed inset 0', st['rect']))
    assert_true(st['title'] == '❓ 아이콘 · 화면 설명서', ('S2: 제목 ❓ 아이콘 · 화면 설명서', st['title']))
    assert_true(st['secs'] == ['top', 'side', 'bottom', 'special'], ('S2: 섹션 4개', st['secs']))
    assert_true(st['items'] == 30, ('S2: 항목 30개(12+8+4+6)', st['items']))
    for tok in REQUIRED_TOKENS:
        assert_true(tok in st['text'], ('S2: 모달 문구', tok))
    assert_true(all(s not in st['text'] for s in SPOILER), ('S2: 미공개 모드 스포일러 0', st['text'][:200]))
    # 카드가 화면 안에 들어옴
    cr = st['cardRect']
    assert_true(cr[0] >= 0 and cr[1] >= 0 and cr[2] <= 384 and cr[3] <= 640, ('S2: 모달 카드 384×640 화면 안', cr))
    # 스크롤 가능
    assert_true(st['bodyScroll'] > st['bodyClient'] and st['bodyClient'] >= 250, ('S2: 설명 본문 내부 스크롤', st['bodyScroll'], st['bodyClient']))
    pg.screenshot(path=str(SHOTS / 'm6713_help_modal_open.png'))
    pg.evaluate("() => { const b = document.getElementById('m6713HelpBody'); b.scrollTop = b.scrollHeight; }")
    pg.wait_for_timeout(300)
    sc = pg.evaluate("""() => {
      const b = document.getElementById('m6713HelpBody'); const lr = b.getBoundingClientRect();
      const last = document.querySelector('[data-m6713item="special-6"]').getBoundingClientRect();
      return { scrollTop: b.scrollTop, max: b.scrollHeight - b.clientHeight, lastVisible: last.top < lr.bottom && last.bottom > lr.top };
    }""")
    assert_true(sc['scrollTop'] > 0 and sc['scrollTop'] >= sc['max'] - 2 and sc['lastVisible'], ('S2: 끝까지 스크롤 → 마지막 항목 노출', sc))
    pg.screenshot(path=str(TMP / 'm6713_help_modal_bottom.png'))
    # 모달 열림 중에도 게임 계속 진행 (일시방해 0)
    pg.wait_for_timeout(900)
    t1 = pg.evaluate("() => ({ gt: __HA.G.gameTime, day: __HA.G.day, cash: __HA.G.cash, staff: __HA.G.staff.length })")
    assert_true(t1['gt'] > t0['gt'], ('S2: 모달 열림 중 게임 시간 계속 진행', t0['gt'], t1['gt']))
    assert_true(t1['day'] == t0['day'] and t1['staff'] == t0['staff'], ('S2: 모달이 게임 상태를 바꾸지 않음', t0, t1))
    assert_true(len(errs) == 0, ('S2: 콘솔 오류 0', errs[:4]))
    report['S2'] = {'title': st['title'], 'sections': st['secs'], 'items': st['items'], 'bodyScroll': st['bodyScroll'], 'bodyClient': st['bodyClient'],
                    'scroll': sc, 'gameTime0': t0['gt'], 'gameTime1': t1['gt'], 'screenshot': str(SHOTS / 'm6713_help_modal_open.png')}
    print('[S2 OK] 모달 오픈 · 섹션4/항목30 · 스크롤 · 게임 계속 진행')
    ctx.close()


# =============================================================================
# S3 — 닫기: ✕ · 바깥 탭 · [닫기] · Escape
# =============================================================================
def scenario_s3_close(b, URL, report):
    ctx, pg, errs = q.boot_game(b, URL, fixture_ls(), w=384, h=640, speed='0')
    pg.wait_for_timeout(500)
    pg.evaluate("() => __HA_M6713__.resetStats()")
    out = {}
    # ✕
    pg.click('#m6713HelpBtn'); pg.wait_for_timeout(250)
    pg.click('#m6713HelpX'); pg.wait_for_timeout(200)
    s = pg.evaluate("() => ({ open: __HA_M6713__.isOpen, by: __HA_M6713__.state().lastCloseBy })")
    assert_true(s['open'] is False and s['by'] == 'x', ('S3: ✕ 닫기', s)); out['x'] = s
    # [닫기] 버튼
    pg.click('#m6713HelpBtn'); pg.wait_for_timeout(250)
    pg.click('#m6713HelpClose'); pg.wait_for_timeout(200)
    s = pg.evaluate("() => ({ open: __HA_M6713__.isOpen, by: __HA_M6713__.state().lastCloseBy })")
    assert_true(s['open'] is False and s['by'] == 'button', ('S3: [닫기] 버튼', s)); out['button'] = s
    # 바깥(딤) 탭 — 카드 바깥 위쪽 여백
    pg.click('#m6713HelpBtn'); pg.wait_for_timeout(250)
    pg.mouse.click(192, 12); pg.wait_for_timeout(200)
    s = pg.evaluate("() => ({ open: __HA_M6713__.isOpen, by: __HA_M6713__.state().lastCloseBy })")
    assert_true(s['open'] is False and s['by'] == 'backdrop', ('S3: 바깥 탭 닫기', s)); out['backdrop'] = s
    # Escape
    pg.click('#m6713HelpBtn'); pg.wait_for_timeout(250)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    s = pg.evaluate("() => ({ open: __HA_M6713__.isOpen, by: __HA_M6713__.state().lastCloseBy })")
    assert_true(s['open'] is False and s['by'] == 'escape', ('S3: Escape 닫기', s)); out['escape'] = s
    stats = pg.evaluate("() => __HA_M6713__.getStats()")
    assert_true(stats['opens'] == 4 and stats['closes'] == 4 and stats['xCloses'] == 1 and stats['backdropCloses'] == 1 and stats['buttonCloses'] == 1 and stats['escCloses'] == 1, ('S3: 닫기 통계', stats))
    assert_true(stats['errors'] == 0, ('S3: 내부 오류 0', stats))
    assert_true(len(errs) == 0, ('S3: 콘솔 오류 0', errs[:4]))
    report['S3'] = {'closes': out, 'stats': stats}
    print('[S3 OK] 닫기 4종(✕·닫기·바깥탭·Escape) 정상')
    ctx.close()


# =============================================================================
# S4 — 저장·reload 영향 0건 · 게임 조작 정상 · ⚠ 목록이 ? 버튼을 가리지 않음
# =============================================================================
def scenario_s4_no_side_effect(b, URL, report):
    ctx, pg, errs = q.boot_game(b, URL, fixture_ls(), w=384, h=640, speed='0')
    pg.wait_for_timeout(600)
    before = pg.evaluate("""() => ({ keys: Object.keys(localStorage).sort(), day: __HA.G.day, cash: Math.round(__HA.G.cash), staff: __HA.G.staff.length,
      slots: __HA_M34__.slots().length })""")
    pg.click('#m6713HelpBtn'); pg.wait_for_timeout(300)
    pg.click('#m6713HelpX'); pg.wait_for_timeout(300)
    after = pg.evaluate("() => ({ keys: Object.keys(localStorage).sort(), day: __HA.G.day, cash: Math.round(__HA.G.cash), staff: __HA.G.staff.length })")
    assert_true(before['keys'] == after['keys'], ('S4: 열고 닫아도 localStorage 키 변화 0', len(before['keys']), len(after['keys'])))
    assert_true(not any('m6713' in k for k in after['keys']), ('S4: 새 저장 키 0', [k for k in after['keys'] if 'm6713' in k]))
    assert_true(before['day'] == after['day'] and before['staff'] == after['staff'], ('S4: 게임 상태 그대로', before, after))
    # reload 후에도 그대로 (reload 영향 0)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(2000)
    pg.evaluate(q.CLEAN_JS); pg.wait_for_timeout(300)
    rl = pg.evaluate("() => ({ day: __HA.G.day, cash: Math.round(__HA.G.cash), staff: __HA.G.staff.length, btn: __HA_M6713__.btnState().visible, open: __HA_M6713__.isOpen, keys: Object.keys(localStorage).length })")
    assert_true(rl['day'] == before['day'] and rl['staff'] == before['staff'], ('S4: reload 후 게임 상태 그대로', before, rl))
    assert_true(rl['btn'] is True and rl['open'] is False, ('S4: reload 후 ? 버튼 유지 · 모달은 닫힘 상태', rl))
    # 게임 조작 정상: ⚠ 목록 팝업 ( ? 버튼과 겹침 0 )
    if pg.evaluate("() => !!document.getElementById('m50AlertPill')"):
        pg.click('#m50AlertPill'); pg.wait_for_timeout(350)
        pop = pg.evaluate("""() => {
          const p = document.getElementById('m50AlertPop'); const b = document.getElementById('m6713HelpBtn');
          if (!p || p.hidden) return null;
          const pr = p.getBoundingClientRect(), br = b.getBoundingClientRect();
          const ox = Math.min(br.right, pr.right) - Math.max(br.left, pr.left), oy = Math.min(br.bottom, pr.bottom) - Math.max(br.top, pr.top);
          return { rect: [Math.round(pr.left), Math.round(pr.top), Math.round(pr.width), Math.round(pr.height)], overlapBtn: (ox > 0.5 && oy > 0.5), text: p.innerText.slice(0, 120) };
        }""")
        assert_true(pop is not None and pop['overlapBtn'] is False, ('S4: ⚠ 목록 팝업이 ? 버튼을 가리지 않음', pop))
        pg.click('#m50AlertPill'); pg.wait_for_timeout(200)
    else:
        pop = None
    # 💰 카드 → 정보 카드 정상 (게임 UI 살아 있음)
    pg.click('#moneyPill'); pg.wait_for_timeout(350)
    mc = pg.evaluate("() => { const w = document.getElementById('m6710InfoWrap'); return w ? { open: !w.hidden, text: w.innerText.slice(0, 60) } : null; }")
    assert_true(mc is not None and mc['open'] is True, ('S4: 💰 정보 카드 정상', mc))
    pg.evaluate("() => { try { __HA_M6710__.closeInfo(); } catch(e){} }")
    assert_true(len(errs) == 0, ('S4: 콘솔 오류 0', errs[:4]))
    report['S4'] = {'keys': len(before['keys']), 'reload': rl, 'alertPop': pop, 'moneyCard': mc}
    print('[S4 OK] 저장·reload 영향 0건 · 키 %d개 유지 · ⚠ 목록 겹침 0 · 💰 카드 정상' % len(before['keys']))
    ctx.close()


# =============================================================================
# S5 — [뮤즈 #693 P2] 로드맵 6단계 '✨ 준비 완료' 배지 · 4단계 평판 소수점 표기
# =============================================================================
def scenario_s5_roadmap_p2(b, URL, report):
    ctx, pg, errs = q.boot_game(b, URL, fixture_ls(), w=384, h=640, speed='0')
    pg.wait_for_timeout(600)
    def road(cash):
        return pg.evaluate("""(cash) => {
          if (cash !== null) { __HA.G.cash = cash; }
          const html = __HA_M6712__.roadmapHtml();
          const div = document.createElement('div'); div.innerHTML = html;
          const r4 = div.querySelector('[data-m6712stage=\"4\"]');
          const r5 = div.querySelector('[data-m6712stage=\"5\"]');
          const r6 = div.querySelector('[data-m6712stage=\"6\"]');
          return { cash: Math.round(__HA.G.cash), row4: r4 ? r4.innerText.replace(/\\s+/g, ' ') : '', cls4: r4 ? r4.className : '',
            cls5: r5 ? r5.className : '', cls6: r6 ? r6.className : '', row6: r6 ? r6.innerText.replace(/\\s+/g, ' ') : '',
            badge6: r6 && r6.querySelector('.m6712-rm-badge') ? r6.querySelector('.m6712-rm-badge').textContent : '' };
        }""", cash)
    r_low = road(None)   # 픽스처 잔액 2,697원
    assert_true('평판 3.7/4.0' in r_low['row4'], ('S5: 4단계 평판 소수점 표기 (3.7/4.0)', r_low['row4']))
    assert_true(re.search(r'평판 \d\.\d/\d\.\d', r_low['row4']) is not None, ('S5: 평판 x.x/y.y', r_low['row4']))
    assert_true('평판 37/40' not in r_low['row4'] and '평판 44/40' not in r_low['row4'], ('S5: 구 표기 평판 44/40 0건', r_low['row4']))
    assert_true('now' in r_low['cls6'] and r_low['badge6'] == '🔥 진행 중', ('S5: 잔액 부족 6단계 🔥 진행 중', r_low['badge6'], r_low['cls6']))
    r_ready = road(50000)
    assert_true('ready' in r_ready['cls6'] and r_ready['badge6'] == '✨ 준비 완료', ('S5: 잔액 50,000원 6단계 ✨ 준비 완료', r_ready['badge6'], r_ready['cls6']))
    assert_true('🔥 진행 중' not in r_ready['row6'] and '준비 완료' in r_ready['row6'], ('S5: 준비 완료일 때 🔥 진행 중 0건', r_ready['row6']))
    assert_true('locked' in r_ready['cls5'] and '🔒 예정' in pg.evaluate("() => { const d=document.createElement('div'); d.innerHTML=__HA_M6712__.roadmapHtml(); return d.querySelector('[data-m6712stage=\"5\"]').innerText; }"), ('S5: 5단계 🔒 예정 유지', r_ready['cls5']))
    r_more = road(75000)
    assert_true('ready' in r_more['cls6'] and r_more['badge6'] == '✨ 준비 완료', ('S5: 잔액 75,000원도 ✨ 준비 완료', r_more['badge6'], r_more['cls6']))
    r_short = road(49999)
    assert_true('now' in r_short['cls6'] and r_short['badge6'] == '🔥 진행 중', ('S5: 49,999원은 🔥 진행 중', r_short['badge6'], r_short['cls6']))
    # 모달로도 실제 열어 스크린샷 (준비 완료 상태)
    road(60000)
    pg.evaluate("() => { __HA_M6712__.openRoadmap(); }"); pg.wait_for_timeout(350)
    live = pg.evaluate("""() => { const b = document.getElementById('modalBody');
      const r6 = b.querySelector('[data-m6712stage=\"6\"]'); const r4 = b.querySelector('[data-m6712stage=\"4\"]');
      return { open: document.getElementById('modalBg').classList.contains('show'), title: document.getElementById('modalTitle').textContent,
        badge6: r6.querySelector('.m6712-rm-badge').textContent, row6: r6.innerText.replace(/\\s+/g, ' '), row4: r4.innerText.replace(/\\s+/g, ' '),
        bg6: getComputedStyle(r6).backgroundColor }; }""")
    assert_true(live['open'] is True and live['badge6'] == '✨ 준비 완료', ('S5: 실제 로드맵 모달 6단계 ✨ 준비 완료', live['badge6'], live['title']))
    assert_true('평판 3.7/4.0' in live['row4'], ('S5: 실제 로드맵 모달 4단계 평판 소수점', live['row4']))
    pg.screenshot(path=str(TMP / 'm6713_roadmap_p2.png'))
    assert_true(len(errs) == 0, ('S5: 콘솔 오류 0', errs[:4]))
    report['S5'] = {'low': {'badge6': r_low['badge6'], 'row4': r_low['row4'][:120]}, 'ready': {'badge6': r_ready['badge6'], 'cls6': r_ready['cls6'], 'row6': r_ready['row6'][:160]}, 'more': r_more['badge6'], 'short': r_short['badge6'], 'live': live}
    print('[S5 OK] 로드맵 P2 — 6단계 ✨ 준비 완료(잔액≥50,000) · 4단계 평판 3.7/4.0 소수점 표기')
    ctx.close()


# =============================================================================
# S6 — [GPT #694] 4성급 이적 결제 직후 즉시 reload — 잔액·직원·4성급 동시 보존
# =============================================================================
def scenario_s6_transfer_immediate_reload(b, URL, report):
    ctx, pg, errs = q.boot_game(b, URL, fixture_ls(), w=384, h=640, speed='0')
    pg.wait_for_timeout(500)
    info = pg.evaluate("""() => {
      const before = __HA_M34__.activeSlot();
      const sl = __HA_M34__.createSlot('새 호텔 2');
      __HA_M34__.switchSlot(before.id);
      return { srcId: before.id, targetId: sl ? sl.id : null };
    }""")
    tid = info['targetId']
    assert_true(tid is not None, ('S6: 대상 호텔 슬롯 생성', info))
    pg.wait_for_timeout(500)
    pg.evaluate(q.CLOSE_ALL_JS); pg.wait_for_timeout(200)
    # 출발 호텔 잔액 60,000원 기준 저장
    pg.evaluate("() => { __HA.G.cash = 60000; __HA_M34__.save(); }")
    pg.wait_for_timeout(250)
    pre = pg.evaluate("() => ({ cash: Math.round(__HA.G.cash), staff: __HA.G.staff.length, day: __HA.G.day })")
    # 실제 UI 흐름: 지점 이적 모달 → 직원 선택 → [여기로 이적] → 2단계 확인 클릭 (50,000원 결제)
    pg.evaluate("() => { __HA_M38__.openBranch(); }"); pg.wait_for_timeout(350)
    pg.evaluate("() => { document.querySelector('[data-tsel]').click(); }"); pg.wait_for_timeout(250)
    pg.evaluate("() => { const t=document.querySelector('[data-tgo]'); if (t && t.scrollIntoView) t.scrollIntoView({block:'center'}); }"); pg.wait_for_timeout(200)
    pg.evaluate("() => { document.querySelector('[data-tgo]').click(); }"); pg.wait_for_timeout(200)
    c1 = pg.evaluate("() => document.querySelector('[data-tgo]').textContent")
    assert_true('50,000원 결제' in c1 and '확인' in c1, ('S6: 4성급 결제 2단계 확인', c1))
    # 결제 실행 → 곧바로(추가 저장·대기·모달 닫기 없이) reload
    pg.evaluate("() => { document.querySelector('[data-tgo]').click(); }")
    st = pg.evaluate("() => ({ last: window.__HA_M38_LAST_TRANSFER__, cash: Math.round(__HA.G.cash), staff: __HA.G.staff.length, star4: __HA_M6712__.star4On() })")
    assert_true(st['last'] and st['last']['ok'] is True and st['last']['upgraded'] is True and st['last']['cost'] == 50000, ('S6: 이적 결제 성공(첫 4성급 −50,000원)', st['last']))
    assert_true(st['cash'] == 10000 and st['staff'] == pre['staff'] - 1, ('S6: 결제 직후 잔액 10,000 · 직원 −1', st['cash'], st['staff'], pre))
    # ---- 즉시 reload (모달 닫기·강제 저장·오토세이브 대기 없음) ----
    pg.reload(wait_until='load')
    pg.wait_for_timeout(2000)
    pg.evaluate(q.CLEAN_JS); pg.wait_for_timeout(300)
    rl = pg.evaluate("""(tid) => {
      const sn = __HA_M38__.readSlotSnap(tid);
      const tg = __HA_M38__.targets().filter(t => t.id === tid)[0] || null;
      return { day: __HA.G.day, cash: Math.round(__HA.G.cash), staff: __HA.G.staff.length, srcStar4: __HA_M6712__.star4On(),
        activeId: __HA_M34__.activeSlot().id, tgtSnapStar4: !!(sn && sn.m38 && sn.m38.branch && sn.m38.branch.star4Upgraded), tgtSnapStaff: sn ? sn.staff.length : -1,
        tgtStar4: !!(tg && tg.star4), tgtStaff: tg ? tg.staff : -1 };
    }""", tid)
    assert_true(rl['day'] == 20 and rl['cash'] == 10000, ('S6: reload 직후 잔액(−50,000) 보존', rl))
    assert_true(rl['staff'] == pre['staff'] - 1, ('S6: reload 직후 출발 호텔 직원 −1 보존', rl['staff'], pre['staff']))
    assert_true(rl['activeId'] == info['srcId'] and rl['srcStar4'] is False, ('S6: reload 직후 출발 호텔은 일반 호텔', rl['activeId'], rl['srcStar4']))
    assert_true(rl['tgtSnapStar4'] is True and rl['tgtStar4'] is True and rl['tgtSnapStaff'] == 3 and rl['tgtStaff'] == 3, ('S6: reload 직후 대상 4성급(스냅샷+슬롯 메타)·직원 3명 보존', rl))
    # 대상 호텔로 전환해도 4성급 상태·잔액 유지
    pg.evaluate("(tid) => { __HA_M34__.switchSlot(tid); }", tid)
    pg.wait_for_timeout(700)
    pg.evaluate("() => { try { __HA_M34__.enterGame(); } catch(e){} }"); pg.wait_for_timeout(400)
    pg.evaluate(q.CLOSE_ALL_JS); pg.wait_for_timeout(200)
    tg = pg.evaluate("() => ({ star4: __HA_M6712__.star4On(), staff: __HA.G.staff.length, cash: Math.round(__HA.G.cash), cap: __HA_M6711__.checkinCap() })")
    assert_true(tg['star4'] is True and tg['staff'] == 3, ('S6: 대상 호텔 전환 후 4성급·직원 3명', tg))
    # 재이적 추가 차감 0 (이미 4성급인 호텔로 다시 이적)
    back = pg.evaluate("""(sid) => { __HA_M34__.switchSlot(sid); return true; }""", info['srcId'])
    pg.wait_for_timeout(600)
    pg.evaluate("() => { try { __HA_M34__.enterGame(); } catch(e){} }"); pg.wait_for_timeout(300)
    again = pg.evaluate("""(tid) => { const c0 = Math.round(__HA.G.cash); const s = __HA.G.staff[0].id; const r = __HA_M38__.transfer(s, tid);
      return { r, c0, c1: Math.round(__HA.G.cash) }; }""", tid)
    assert_true(again['r']['ok'] is True and again['r']['cost'] == 0 and again['r']['upgraded'] is False and again['c1'] == again['c0'], ('S6: 재이적 추가 차감 0(무료)', again))
    assert_true(len(errs) == 0, ('S6: 콘솔 오류 0', errs[:4]))
    report['S6'] = {'pre': pre, 'afterPay': {'cash': st['cash'], 'staff': st['staff'], 'cost': st['last']['cost'], 'upgraded': st['last']['upgraded']},
                    'afterReload': rl, 'targetHotel': tg, 'reTransfer': {'ok': again['r']['ok'], 'cost': again['r']['cost'], 'cash': again['c1']}}
    print('[S6 OK] 이적 결제 직후 즉시 reload — 잔액 10,000 · 직원 51→50/대상 3 · 4성급(스냅샷+메타) 동시 보존 · 재이적 무료')
    ctx.close()


def main():
    report = {'build': BUILD, 'at': datetime.datetime.now().isoformat(timespec='seconds')}
    scenario_s0_static(report)
    srv, port = q.server(ROOT)
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        scenario_s1_button(b, URL, report)
        scenario_s2_open_scroll(b, URL, report)
        scenario_s3_close(b, URL, report)
        scenario_s4_no_side_effect(b, URL, report)
        scenario_s5_roadmap_p2(b, URL, report)
        scenario_s6_transfer_immediate_reload(b, URL, report)
        b.close()
    srv.shutdown()
    (DATA / 'm6713_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('[ALL PASS] M6.7.13 QA S0~S6')


if __name__ == '__main__':
    main()
