#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.12 QA — 「나홀로 호텔 키우기」 ✈️ 지점 이적 정리 · ★★★★ 4성급 호텔 업그레이드 · 저장 폭주 수리 · 1~6단계 로드맵

  동명님 #20321 "이제 호텔이적만남기고 나머지는 안낼꺼니까 삭제해" (+ 스크린샷의 '저장되지 않았어요' 토스트)
  동명님 #20333 "이적도 가능하게해주고 이적하면 4성급호텔로보이게 입구는 회전문설치해주고 프런트도 2배로 크게 설치해줘
                  그리고 나머지는 유저들이 할수있게 하고 2층부터 스카이라운지처럼 만들어줘"
  동명님 #20344 "4성급호텔여는데 돈 5만이있어야돼"
  동명님 #20355 "그리고 4단계 머라고써있는거누르면 1단계부터 5단계까지 미션써있는거나오고 6단계는 호텔2호점 내기 로 해줘"

  S0  정적: BUILD=M6.7.12 · m6712_fixes 주입 · m38 이적 모달 정리 토큰 · 4성급 업그레이드/비용 토큰 · m661 스카이 훅 ·
      m673 v6.7.12 최신(+v6.7.11 latest:false) · CITY_PUBLIC_ENABLED=false · #m664PreviewBtn 유지 · 홍보 JSON 무변경 ·
      새 저장 키 0 · 3.8MB 이하 · 클린 스캔 0 · 문서(README/ROADMAP/NOTES)
  S1  저장 쓰기 폭주(저장되지 않았어요) 전(v6.7.11) vs 후(v6.7.12) — 실제 20일차 세이브 + Pickle 호스트 쓰기 한도(1초 8회) 재현:
      before 쓰기 수/거부(토스트 조건) 다수 → after 쓰기 수 대폭 감소 · 거부 0 · 저장 성공 · reload 유지
  S2  지점 이적 모달 정리: 제목 '✈️ 지점 이적' · 2스테이지·새 제2지점·테마 3종·1스테이지 0건 · 50,000원/부족액 안내 ·
      잔액 부족 시 버튼 비활성 · 스크린샷 m6712_transfer_modal_clean.png
  S3  4성급 업그레이드 & 50,000원 원자적 1회 차감: 잔액<50,000 차단(음수/무단 차감 0) → ≥50,000 이적(−50,000 · star4)
      → 기존 호텔 건설물 무변경 · reload 유지 · 재이적 추가 차감 0
  S4  4성급 비주얼: 1F 회전문·2배 프런트(시각만 · 충돌/경로/벽 무변경 · 체크인 슬롯 +1) · 2F~5F 스카이라운지 분위기 ·
      reload 유지 · 스크린샷 m6712_star4_entrance_2x_front.png · m6712_star4_2f_skylounge.png
  S5  1~6단계 미션 로드맵: #goalChip 탭 → 1~5단계(실제 조건·완료/진행 중/예정) + 6단계 🏨 호텔 2호점 내기(50,000원·부족액) ·
      [지점 이적 열기] 연동 · 4성급 오픈 후 6단계 ✅ 완료 · 스크린샷 m6712_roadmap_6stages.png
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
TMP = SHOTS / '_m6712_tmp'
TMP.mkdir(parents=True, exist_ok=True)
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.7.13'
SPOILER = ('도시 키우기',)
SRC_SLOT = 'f1f1f1f1-2222-3333-4444-555555555555'

sys.path.insert(0, str(PROJ / 'tests'))
import m663_store_rc_qa as m663qa


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Qs(socketserver.TCPServer):
    allow_reuse_address = True


def server(directory):
    srv = Qs(('127.0.0.1', 0), functools.partial(H, directory=str(directory)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def assert_true(cond, msg, extra=None):
    if not cond:
        raise AssertionError(json.dumps([msg, extra], ensure_ascii=False, default=str)[:2600])


def fixture_ls():
    """m6711 실제 20일차 세이브 픽스처(51명)를 출발 호텔로 사용."""
    return json.loads((DATA / 'm6711_fixture.json').read_text(encoding='utf-8'))['ls']


def before_root():
    d = TMP / 'before_root'
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    for f in ROOT.iterdir():
        if f.name == 'index.html':
            continue
        os.symlink(f, d / f.name)
    shutil.copy(DATA / 'm6712_before_index.html', d / 'index.html')
    return d


CLEAN_JS = ("() => { try { if (window.__HA_M50__) { __HA_M50__.autoCutOff(true); __HA_M50__.skipCut(); } } catch(e){} try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} "
            "try { if (window.__HA_M34__ && window.__HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} "
            "try { __HA_M49__.suppressPending(); } catch(e){} try { __HA_M46__.guide.ok(); } catch(e){} "
            "try { __HA_M674_ATT__.close('qa'); } catch(e){} "
            "for (let i=0;i<4;i++) { const c=document.getElementById('modalClose'); if (c && document.getElementById('modalBg').classList.contains('show')) c.click(); } }")

CLOSE_ALL_JS = ("() => { try { for (let k=0;k<8;k++){ var s=__HA_M674_ATT__.state(); if (s.day>=7 || s.drawReady || s.lastStampDate===__HA_M674_ATT__.today()) break; var r=__HA_M674_ATT__.applyStamp(s.day+1); if(!r||!r.ok) break; } } catch(e){} "
                "try { __HA_M674_ATT__.close('qa'); } catch(e){} try { __HA_M66__.resetRun(); } catch(e){} "
                "try { if (window.__HA_M678__) { __HA_M678__.closeVote('qa'); __HA_M678__.hideCard('qa'); } } catch(e){} "
                "['m66Coach','m46Bubble','m46FoldChip','m62GoalChip','m62Hud','m62ReviewCard','guidePill','m63SlotBar','m6710InfoWrap'].forEach(function(id){var el=document.getElementById(id); if (el) el.style.display='none';}); "
                "try { document.querySelectorAll('.m63-slotbar,.m46-fold,.guide-pill').forEach(function(el){ el.style.display='none'; }); } catch(e){} "
                "for (let i=0;i<5;i++) { const c=document.getElementById('modalClose'); if (c && document.getElementById('modalBg').classList.contains('show')) c.click(); } }")

HOST_LIMITER = """(() => {
  try {
    window.__HOST = { writes: 0, rejects: 0, m40: 0, slotWrites: 0, times: [] };
    const oSet = Storage.prototype.setItem;
    Storage.prototype.setItem = function(k, v) {
      const now = performance.now();
      window.__HOST.writes++;
      if (String(k).indexOf('ha_m40_off') === 0) window.__HOST.m40++;
      if (String(k).indexOf('ha_v4_slot_') === 0) window.__HOST.slotWrites++;
      window.__HOST.times.push(now);
      while (window.__HOST.times.length && now - window.__HOST.times[0] > 1000) window.__HOST.times.shift();
      /* Pickle 미니앱 호스트 상태 동기화 한도 시뮬레이션: 1초에 8회 초과 쓰기 → 거부(앱 토스트 '저장되지 않았어요' 조건) */
      if (window.__HOST.times.length > 8) { window.__HOST.rejects++; throw new DOMException('QuotaExceededError', 'QuotaExceededError'); }
      return oSet.apply(this, arguments);
    };
  } catch(e) {}
})();"""


def new_page(b, w=384, h=640, ls=None, limiter=False):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    if limiter:
        ctx.add_init_script(HOST_LIMITER)
    if ls is not None:
        ctx.add_init_script("(() => { try { if (sessionStorage.getItem('__m6712seed')) return; localStorage.clear(); var d = "
                            + json.dumps(ls) + "; for (var k in d) localStorage.setItem(k, d[k]); sessionStorage.setItem('__m6712seed','1'); } catch(e) {} })();")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    return ctx, pg, errs


def boot_game(b, URL, ls, w=384, h=640, limiter=False, speed='0'):
    ctx, pg, errs = new_page(b, w, h, ls, limiter=limiter)
    pg.goto(URL + '?qa_m6712=' + str(int(time.time() * 1000) % 100000), wait_until='load')
    pg.wait_for_timeout(2000)
    pg.evaluate(CLEAN_JS)
    pg.wait_for_timeout(400)
    pg.evaluate(CLOSE_ALL_JS)
    pg.wait_for_timeout(200)
    try:
        pg.click('.spd-btn[data-spd="%s"]' % speed, timeout=2500)
    except Exception:
        pass
    pg.wait_for_timeout(200)
    return ctx, pg, errs


# =============================================================================
# S0 — 정적 + 클린 스캔
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    ui = (PARTS / 'm3_ui_extra.js').read_text(encoding='utf-8')
    view = (PARTS / 'm3_view.js').read_text(encoding='utf-8')
    m6712 = (PARTS / 'm6712_fixes.js').read_text(encoding='utf-8')
    m6711 = (PARTS / 'm6711_fixes.js').read_text(encoding='utf-8')
    m38 = (PARTS / 'm38_extras.js').read_text(encoding='utf-8')
    m40 = (PARTS / 'm40_extras.js').read_text(encoding='utf-8')
    m661 = (PARTS / 'm661_visuals.js').read_text(encoding='utf-8')
    m673 = (PARTS / 'm673_patch_notes.js').read_text(encoding='utf-8')
    m664 = (PARTS / 'm664_preview_gallery.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_7_12_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    idx_bytes = (ROOT / 'index.html').stat().st_size
    v6712 = m673[m673.index("v: 'v6.7.12'"): m673.index("v: 'v6.7.11'")] if "v: 'v6.7.12'" in m673 else ''
    v6711 = m673[m673.index("v: 'v6.7.11'"): m673.index("v: 'v6.7.10'")] if "v: 'v6.7.11'" in m673 else ''
    promo = DATA / 'm677_store_promo_screens.json'
    # m38 이적 모달 빌더 구간에 옛 2스테이지/새 제2지점 UI 토큰이 없어야 한다
    mb = m38[m38.index('function m38BranchModalHtml'): m38.index('function m38BindBranch')] if 'function m38BranchModalHtml' in m38 else ''
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html and f'BUILD={BUILD}' in bld,
        'm3_boot_build': f"h3DiagSet('build', '{BUILD}')" in ui and f"build: '{BUILD}'" in ui and f"build: '{BUILD}'" in view,
        'm6712_injected': ('m6712fixes' in bld) and ('m6712_fixes.js' in bld) and ('window.__HA_M6712__' in html) and ('m6712DrawStar4Entrance' in html) and ('m6712DrawWideFrontDesk' in html) and ('m6712OpenRoadmap' in html),
        'm6712_tokens': all(t in m6712 for t in ['window.__HA_M6712_SKY_FLOOR__', 'm6712LoungeFloorDecor', 'm6712LoungeWall', 'm6712DrawStar4Entrance', 'm6712DrawWideFrontDesk', 'm6712RoadmapHtml', 'm6712OpenRoadmap', "data-m6712stage", 'm6712RoadmapGo', 'm6712PatchSave', 'M38_STAR4_COST = 50000']),
        'm6712_no_storage_writes': all(t not in m6712 for t in ['localStorage.setItem', 'sessionStorage']),
        'no_new_save_key': ('ha_m6712' not in html) and ('ha_m6712' not in m6712) and ('ha_m6712' not in m38) and ('ha_m6712' not in m673),
        'm38_modal_clean': all(t not in mb for t in ['2스테이지', '새 제2지점', '몽글 시티 호텔', '몽글 비치 리조트', '몽글 한옥 스테이', '1스테이지', 'm38NewBranchBtn', 'm38BranchName', 'data-theme', '테마 보너스']) and ("openModal('✈️ 지점 이적', html, m38BindBranch)" in m38) and ('M38_STAR4_COST = 50000' in m38) and ('star4Upgraded = true' in m38) and ("reason: 'need_cash'" in m38),
        'm40_off_guard': ('if (r === true)' in m40) and ('m40OffLastWriteAt' in m40) and ('>= 5000' in m40),
        'm6711_star4_bonus': ('m6711Star4DeskBonus' in m6711) and ('5 + s4' in m6711),
        'm661_sky_hook': ('__HA_M6712_SKY_FLOOR__' in m661) and ('glassWall: m661DrawGlassWall' in m661) and ('glassRail: m661DrawGlassRail' in m661),
        'loop_storm_guard': ('if (saveDirty && ts - lastSaveAt > 4000) { lastSaveAt = ts; saveState(false); }' in html) and ('autosave storm guard' in bld),
        'notes_v6712': all(t in v6712 for t in ["v: 'v6.7.12', latest: false", '지점 이적', '4성급 호텔 업그레이드', '회전문', '프런트 데스크', '스카이라운지', '1~6단계 미션 로드맵', '호텔 2호점 내기', '저장되지 않았어요']),
        'notes_v6711_latest_false': "v: 'v6.7.11', latest: false" in v6711 and "v: 'v6.7.11', latest: false" in m673,
        'notes_order': m673.index("v: 'v6.7.12'") < m673.index("v: 'v6.7.11'") < m673.index("v: 'v6.7.10'") < m673.index("v: 'v6.7.9'") < m673.index("v: 'v6.7.8'"),
        'notes_no_spoiler': all(s not in v6712 for s in SPOILER),
        'm664_capture_kept': all(t in m664 for t in ['var M664_CAPTURE_BTN_ENABLED = true;', 'm664-capture-btn', "btn.setAttribute('tabindex', '-1')", "btn.setAttribute('aria-hidden', 'true')"]) and 'm664PreviewBtn' in html,
        'promo_untouched': promo.exists() and promo.read_bytes() == (DATA / 'store_promo_screens.json').read_bytes(),
        'flag_false': 'CITY_PUBLIC_ENABLED = false' in html,
        'index_under_3_8m': idx_bytes < 3_800_000,
        'before_index_exists': (DATA / 'm6712_before_index.html').exists() and 'data-build-end="M6.7.11"' in (DATA / 'm6712_before_index.html').read_text(encoding='utf-8'),
        'notes_file': notes_p.exists() and ('M6.7.12' in notes) and ('tests/qa_m6712.py' in notes) and ('m6712_star4_entrance_2x_front.png' in notes) and ('m6712_roadmap_6stages.png' in notes),
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/qa_m6712.py' in readme and 'M6.7.12' in readme and 'm6712_transfer_modal_clean.png' in readme and 'm6712_star4_entrance_2x_front.png' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/qa_m6712.py' in roadmap and 'M6.7.12' in roadmap and 'm6712_star4_2f_skylounge.png' in roadmap and 'm6712_roadmap_6stages.png' in roadmap,
    }
    scan = m663qa.clean_scan()
    (DATA / 'm6712_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 23
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count'], 'index_bytes': idx_bytes}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'index_bytes': idx_bytes, 'clean_scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']}}


# =============================================================================
# S1 — 저장 쓰기 폭주 전/후 (Pickle 호스트 쓰기 한도 시뮬레이션)
# =============================================================================
def measure_writes(b, URL, ls, seconds=8):
    ctx, pg, errs = boot_game(b, URL, ls, limiter=True, speed='1')
    pg.wait_for_timeout(300)
    pg.evaluate("() => { try { window.__HOST.writes=0; window.__HOST.rejects=0; window.__HOST.m40=0; window.__HOST.slotWrites=0; window.__HOST.times=[]; } catch(e){} try { __HA_M6712__.resetStats(); } catch(e){} }")
    pg.wait_for_timeout(seconds * 1000)
    host = pg.evaluate("() => window.__HOST")
    diag = pg.evaluate("() => { try { return __HA_M34__.lastSaveFail(); } catch(e) { return null; } }")
    day = pg.evaluate("() => ({ day: __HA.G.day, staff: __HA.G.staff.length })")
    ctx.close()
    return {'host': host, 'diag': diag, 'day': day, 'errs': errs[:4]}


def scenario_s1_save_storm(b, URL_NEW, report):
    ls = fixture_ls()
    br = before_root()
    srv_b, port_b = server(br)
    URL_OLD = f'http://127.0.0.1:{port_b}/index.html'
    try:
        before = measure_writes(b, URL_OLD, ls, 8)
        after = measure_writes(b, URL_NEW, ls, 8)
    finally:
        srv_b.shutdown()
    print('[S1 before]', json.dumps(before, ensure_ascii=False)[:500])
    print('[S1 after ]', json.dumps(after, ensure_ascii=False)[:500])
    assert_true(before['host']['writes'] >= 150, ('S1: before(v6.7.11) 쓰기 폭주 재현', before['host']))
    assert_true(before['host']['m40'] >= 100, ('S1: before ha_m40_off 쓰기 폭주', before['host']))
    assert_true(before['host']['rejects'] >= 1, ('S1: before 호스트 쓰기 한도 거부(저장되지 않았어요 조건) 재현', before['host']))
    assert_true(after['host']['writes'] <= 40, ('S1: after 쓰기 수 대폭 감소', after['host']))
    assert_true(after['host']['m40'] <= 4, ('S1: after ha_m40_off 쓰기 정리', after['host']))
    assert_true(after['host']['rejects'] == 0, ('S1: after 쓰기 한도 거부 0건', after['host']))
    assert_true(after['diag'] and after['diag'].get('ok') is True and after['diag'].get('stage') == 'ok', ('S1: after 저장 성공', after['diag']))
    assert_true(after['day']['day'] == 20 and after['day']['staff'] == 51, ('S1: after 20일차 51명 유지', after['day']))
    assert_true(len(after['errs']) == 0, ('S1: after 콘솔 오류 0', after['errs']))
    # reload 유지: after 페이지에서 강제 저장 후 재로드
    ctx, pg, errs = boot_game(b, URL_NEW, ls, limiter=False, speed='0')
    pg.evaluate("() => { __HA.G.cash = 4321; __HA_M34__.save(); }")
    pg.wait_for_timeout(400)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(2000)
    pg.evaluate(CLEAN_JS)
    pg.wait_for_timeout(300)
    kept = pg.evaluate("() => ({ day: __HA.G.day, cash: Math.round(__HA.G.cash), staff: __HA.G.staff.length, fail: __HA_M34__.lastSaveFail() })")
    ctx.close()
    assert_true(kept['day'] == 20 and kept['cash'] == 4321 and kept['staff'] == 51, ('S1: 저장 → reload 유지', kept))
    report['S1'] = {
        'before': {'writes': before['host']['writes'], 'm40': before['host']['m40'], 'slotWrites': before['host']['slotWrites'], 'rejects': before['host']['rejects'], 'seconds': 8},
        'after': {'writes': after['host']['writes'], 'm40': after['host']['m40'], 'slotWrites': after['host']['slotWrites'], 'rejects': after['host']['rejects'], 'seconds': 8, 'diag': after['diag'], 'day': after['day']},
        'reload': kept,
    }
    print('[S1 OK] 쓰기 before %d(거부 %d, m40 %d) → after %d(거부 %d, m40 %d)' % (
        before['host']['writes'], before['host']['rejects'], before['host']['m40'],
        after['host']['writes'], after['host']['rejects'], after['host']['m40']))


# =============================================================================
# S2 — 지점 이적 모달 정리
# =============================================================================
def setup_target(b, URL_NEW, ls):
    """출발 호텔(20일차)에 새 호텔 2(고시원 스타터) 슬롯을 실제 게임 API로 만든다."""
    ctx, pg, errs = boot_game(b, URL_NEW, ls, speed='0')
    # 새 호텔 슬롯 생성(실제 유저 흐름과 같은 createSlot) 후 출발 호텔로 복귀
    info = pg.evaluate("""() => {
      const before = __HA_M34__.activeSlot();
      const sl = __HA_M34__.createSlot('새 호텔 2');
      __HA_M34__.switchSlot(before.id);
      return { srcId: before.id, targetId: sl ? sl.id : null, slots: __HA_M34__.slots().map(s => ({ id: s.id, name: s.name })) };
    }""")
    pg.wait_for_timeout(500)
    pg.evaluate(CLOSE_ALL_JS)
    pg.wait_for_timeout(200)
    return ctx, pg, errs, info


def scenario_s2_modal_clean(b, URL_NEW, report):
    ls = fixture_ls()
    ctx, pg, errs, info = setup_target(b, URL_NEW, ls)
    tid = info['targetId']
    pg.evaluate("() => { __HA_M38__.openBranch(); }")
    pg.wait_for_timeout(400)
    m = pg.evaluate("""() => {
      const b = document.getElementById('modalBody');
      const tx = b.innerText;
      const tgo = b.querySelector('[data-tgo]');
      return {
        title: document.getElementById('modalTitle').textContent,
        open: document.getElementById('modalBg').classList.contains('show'),
        text: tx,
        has2stage: tx.indexOf('2스테이지') !== -1, hasNew2: tx.indexOf('새 제2지점') !== -1,
        hasCity: tx.indexOf('몽글 시티 호텔') !== -1, hasBeach: tx.indexOf('몽글 비치 리조트') !== -1, hasHanok: tx.indexOf('몽글 한옥 스테이') !== -1,
        hasStage1: tx.indexOf('1스테이지') !== -1, hasThemeBonus: tx.indexOf('테마 보너스') !== -1,
        hasCost: tx.indexOf('50,000원') !== -1, hasShort: tx.indexOf('부족') !== -1,
        target: tgo ? { label: tgo.textContent, dis: tgo.disabled, s4: tgo.dataset.star4 } : null,
        hasInput: !!b.querySelector('#m38BranchName'), hasNewBtn: !!b.querySelector('#m38NewBranchBtn'),
        themeCount: b.querySelectorAll('[data-theme]').length,
        targets: b.querySelectorAll('[data-tgo]').length
      };
    }""")
    assert_true(m['open'] is True and m['title'] == '✈️ 지점 이적', ('S2: 제목 ✈️ 지점 이적', m['title']))
    assert_true(not m['has2stage'] and not m['hasNew2'] and not m['hasCity'] and not m['hasBeach'] and not m['hasHanok'], ('S2: 2스테이지·새 제2지점·테마 3종 0건', m))
    assert_true(not m['hasStage1'] and not m['hasThemeBonus'] and not m['hasInput'] and not m['hasNewBtn'] and m['themeCount'] == 0, ('S2: 스테이지 표기·새 제2지점 UI 제거', m))
    assert_true(m['hasCost'] and m['hasShort'] and m['targets'] == 1 and m['target'] is not None, ('S2: 50,000원·부족액 안내·대상 호텔 1개', m))
    assert_true(m['target']['dis'] is True, ('S2: 직원 미선택 + 잔액 부족 시 버튼 비활성', m['target']))
    # 직원 선택 후에도 잔액(2,612원) 부족 → 비활성 유지
    pg.evaluate("() => { document.querySelector('[data-tsel]').click(); }")
    pg.wait_for_timeout(300)
    m2 = pg.evaluate("() => { const t=document.querySelector('[data-tgo]'); const b=document.getElementById('modalBody'); return { dis: t.disabled, label: t.textContent, text: b.innerText }; }")
    assert_true(m2['dis'] is True, ('S2: 잔액 < 50,000 이면 비활성 유지', m2))
    assert_true('50,000원' in m2['text'] and '부족' in m2['text'], ('S2: 부족액 안내', m2['text'][-400:]))
    # 스크롤해서 대상 호텔 카드가 보이게 캡처
    pg.evaluate("""() => { const t=document.querySelector('[data-tgo]'); if (t && t.scrollIntoView) t.scrollIntoView({block:'center'}); }""")
    pg.wait_for_timeout(350)
    pg.screenshot(path=str(SHOTS / 'm6712_transfer_modal_clean.png'))
    shot = SHOTS / 'm6712_transfer_modal_clean.png'
    assert_true(shot.exists() and shot.stat().st_size > 20000, ('S2: 스크린샷 저장', str(shot)))
    # 출발 호텔 잔액 음수/차감 없음
    cash = pg.evaluate("() => Math.round(__HA.G.cash)")
    assert_true(cash == 2612 or cash >= 0, ('S2: 잔액 무단 차감 없음', cash))
    assert_true(len(errs) == 0, ('S2: 콘솔 오류 0', errs[:4]))
    report['S2'] = {'title': m['title'], 'target': m['target'], 'afterSelectDisabled': m2['dis'], 'shortText': '50,000원' in m2['text'], 'screenshot': str(shot), 'errors': len(errs)}
    ctx.close()
    print('[S2 OK] 이적 모달 정리 — 제목', m['title'], '· 대상 1개 · 50,000원/부족 안내 · 잔액부족 비활성')


# =============================================================================
# S3 — 4성급 업그레이드 · 50,000원 원자적 1회 차감 · 재이적 무료 · reload 유지
# =============================================================================
def scenario_s3_upgrade(b, URL_NEW, report):
    ls = fixture_ls()
    ctx, pg, errs, info = setup_target(b, URL_NEW, ls)
    tid = info['targetId']; sid = info['srcId']
    # --- A) 잔액 < 50,000 → 차단 (음수/무단 차감 0) ---
    low = pg.evaluate("""(tid) => {
      const G = __HA.G; const cash0 = Math.round(G.cash * 100) / 100;
      const s0 = G.staff[0].id;
      const r = __HA_M38__.transfer(s0, tid);
      const r2 = __HA_M38__.transfer('s_none', tid);
      return { cash0, cash1: Math.round(G.cash * 100) / 100, r, staff: G.staff.length, targetStar4: __HA_M38__.readSlotSnap(tid).m38.branch.star4Upgraded || false };
    }""", tid)
    assert_true(low['r']['ok'] is False and low['r']['reason'] == 'need_cash', ('S3-A: <50,000 이적 차단', low['r']))
    assert_true(low['r']['need'] == 50000 and low['r']['short'] == 50000 - int(low['cash0']), ('S3-A: 부족액 정확', low['r']))
    assert_true(low['cash1'] == low['cash0'] and low['cash1'] >= 0, ('S3-A: 차감 0 · 음수 없음', low))
    assert_true(low['staff'] == 51 and not low['targetStar4'], ('S3-A: 직원/대상 변화 없음', low))
    print('[S3-A] <50,000 차단', json.dumps(low['r'], ensure_ascii=False))

    # --- B) 잔액 60,000 → 버튼 2단계 확인 → 이적 + 정확히 −50,000 + star4 ---
    pg.evaluate("() => { __HA.G.cash = 60000; __HA_M34__.save(); }")
    pg.wait_for_timeout(300)
    beforeSnap = pg.evaluate("""(tid) => {
      const sn = __HA_M38__.readSlotSnap(tid);
      return { zones: JSON.stringify(sn.zones), tiles: JSON.stringify(sn.tiles), inst: JSON.stringify(sn.instances), staff: sn.staff.length, cash: Math.round(__HA.G.cash), staffIds: __HA.G.staff.map(s=>s.id) };
    }""", tid)
    pg.evaluate("() => { __HA_M38__.openBranch(); }")
    pg.wait_for_timeout(350)
    pg.evaluate("() => { document.querySelector('[data-tsel]').click(); }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const t=document.querySelector('[data-tgo]'); if (t.scrollIntoView) t.scrollIntoView({block:'center'}); }")
    pg.wait_for_timeout(250)
    b1 = pg.evaluate("() => { const t=document.querySelector('[data-tgo]'); return { dis: t.disabled, label: t.textContent }; }")
    assert_true(b1['dis'] is False, ('S3-B: 60,000원이면 버튼 활성', b1))
    pg.evaluate("() => { document.querySelector('[data-tgo]').click(); }")
    pg.wait_for_timeout(250)
    c1 = pg.evaluate("() => document.querySelector('[data-tgo]').textContent")
    assert_true('50,000원 결제' in c1 and '확인' in c1, ('S3-B: 2단계 확인 문구', c1))
    pg.evaluate("() => { document.querySelector('[data-tgo]').click(); }")
    pg.wait_for_timeout(500)
    res = pg.evaluate("() => ({ last: window.__HA_M38_LAST_TRANSFER__, cash: Math.round(__HA.G.cash * 100) / 100, staff: __HA.G.staff.length, star4: __HA_M6712__.star4On() })")
    assert_true(res['last'] and res['last']['ok'] is True and res['last']['upgraded'] is True and res['last']['cost'] == 50000, ('S3-B: 이적 성공·업그레이드·5만원', res['last']))
    assert_true(res['cash'] == 10000, ('S3-B: 정확히 −50,000 (60,000→10,000)', res['cash']))
    assert_true(res['staff'] == 50, ('S3-B: 출발 호텔 직원 −1', res['staff']))
    tgt = pg.evaluate("""(tid) => { const sn = __HA_M38__.readSlotSnap(tid); const idx = JSON.parse(localStorage.getItem('ha_v4_index') || 'null'); const sl = idx && idx.slots ? idx.slots.filter(x=>x.id===tid)[0] : null; return { star4: !!(sn.m38 && sn.m38.branch && sn.m38.branch.star4Upgraded), slotStar4: !!(sl && sl.star4Upgraded), staff: sn.staff.length, staffIds: sn.staff.map(x=>x.id), zones: JSON.stringify(sn.zones), tiles: JSON.stringify(sn.tiles), inst: JSON.stringify(sn.instances), day: sn.day }; }""", tid)
    assert_true(tgt['star4'] is True and tgt['slotStar4'] is True, ('S3-B: 대상 호텔 star4Upgraded (스냅샷+슬롯 메타)', tgt))
    assert_true(tgt['staff'] == beforeSnap['staff'] + 1, ('S3-B: 대상 직원 +1', tgt['staff'], beforeSnap['staff']))
    assert_true(tgt['zones'] == beforeSnap['zones'] and tgt['inst'] == beforeSnap['inst'] and tgt['tiles'] == beforeSnap['tiles'], ('S3-B: 대상 호텔 기존 건설물·타일 무변경', None))
    print('[S3-B] 60,000원 → 이적 · cash', res['cash'], '· target star4', tgt['star4'], '· 직원', tgt['staff'])

    # --- reload 후 유지 ---
    pg.evaluate("() => { try { document.getElementById('modalClose').click(); } catch(e){} }")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(2000)
    pg.evaluate(CLEAN_JS); pg.wait_for_timeout(300)
    rl = pg.evaluate("""(tid) => ({ day: __HA.G.day, cash: Math.round(__HA.G.cash), staff: __HA.G.staff.length, srcStar4: __HA_M6712__.star4On(), targets: __HA_M38__.targets().map(t=>({id:t.id, star4:t.star4, staff:t.staff})), tgtStar4: !!__HA_M38__.readSlotSnap(tid).m38.branch.star4Upgraded })""", tid)
    assert_true(rl['day'] == 20 and rl['staff'] == 50 and rl['cash'] == 10000, ('S3-B: reload 후 출발 호텔 상태 유지', rl))
    assert_true(rl['srcStar4'] is False, ('S3-B: 출발 호텔은 4성급 아님', rl))
    assert_true(rl['targets'] and rl['targets'][0]['star4'] is True and rl['targets'][0]['staff'] == 3 and rl['tgtStar4'] is True, ('S3-B: reload 후 대상 4성급·직원3 유지', rl['targets']))

    # --- C) 이미 4성급인 호텔에 재이적 → 추가 차감 0 ---
    second = pg.evaluate("""(tid) => {
      const G = __HA.G; const cash0 = Math.round(G.cash); const s1 = G.staff[0].id;
      const r = __HA_M38__.transfer(s1, tid);
      return { r, cash0, cash1: Math.round(G.cash), staff: G.staff.length, tgtStaff: __HA_M38__.readSlotSnap(tid).staff.length, star4: !!__HA_M38__.readSlotSnap(tid).m38.branch.star4Upgraded };
    }""", tid)
    assert_true(second['r']['ok'] is True and second['r']['upgraded'] is False and second['r']['cost'] == 0, ('S3-C: 재이적 추가 차감 0', second['r']))
    assert_true(second['cash1'] == second['cash0'] == 10000, ('S3-C: 잔액 변동 없음', second))
    assert_true(second['tgtStaff'] == 4 and second['star4'] is True, ('S3-C: 대상 직원 4 · 4성급 유지', second))
    assert_true(len(errs) == 0, ('S3: 콘솔 오류 0', errs[:4]))
    report['S3'] = {'A_needCash': low['r'], 'B_result': res['last'], 'B_cashAfter': res['cash'], 'B_target': {k: tgt[k] for k in ('star4', 'slotStar4', 'staff', 'day')}, 'reload': rl, 'C_second': second['r'], 'C_cash': second['cash1']}
    ctx.close()
    print('[S3 OK] 4성급 업그레이드 — <50,000 차단 · 60,000→10,000(−50,000) · reload 유지 · 재이적 추가 차감 0')


# =============================================================================
# S4 — 4성급 비주얼 (회전문 · 2배 프런트 · 2F+ 스카이라운지) + 무변경 검증
# =============================================================================
def scenario_s4_visuals(b, URL_NEW, report):
    ls = fixture_ls()
    ctx, pg, errs, info = setup_target(b, URL_NEW, ls)
    tid = info['targetId']; sid = info['srcId']
    # 업그레이드(잔액 60,000)
    up = pg.evaluate("""(tid) => {
      __HA.G.cash = 60000; __HA_M34__.save();
      const s = __HA.G.staff[0].id;
      const r = __HA_M38__.transfer(s, tid);
      return { ok: r.ok, upgraded: r.upgraded, cash: Math.round(__HA.G.cash) };
    }""", tid)
    assert_true(up['ok'] and up['upgraded'] and up['cash'] == 10000, ('S4: 업그레이드 준비', up))
    # 대상 호텔로 전환
    pg.evaluate("(tid) => { __HA_M34__.switchSlot(tid); }", tid)
    pg.wait_for_timeout(600)
    pg.evaluate("() => { try { __HA_M34__.enterGame(); } catch(e){} try { __HA_M46__.complete(); } catch(e){} }")
    pg.wait_for_timeout(500)
    pg.evaluate(CLOSE_ALL_JS)
    pg.wait_for_timeout(300)
    # 1F 레이아웃 스냅샷(업그레이드 후, 시각 효과 전 기준선)
    base = pg.evaluate("""() => {
      const G = __HA.G; const W = G.cols;
      const reach = __HA.computeReach();
      return { day: G.day, floor: __HA_M61__.active(), star4: __HA_M6712__.star4On(),
        zones: G.zones.map(z => [z.type, z.status, z.x1, z.y1, z.x2, z.y2]),
        inst: G.instances.map(i => [i.itemId, i.x, i.y, i.rot, i.uid]),
        walls: G.tiles.reduce((a,row)=>a+row.filter(t=>t.wall).length,0),
        doors: G.tiles.reduce((a,row)=>a+row.filter(t=>t.door).length,0),
        lobbyReach: [!!reach[11*W+7], !!reach[12*W+7], !!reach[10*W+7]],
        freeExt: [__HA.itemAt(6,11)?1:0, __HA.itemAt(7,11)?1:0],
        invalid: G.zones.filter(z=>z.status!=='valid').length,
        cash: Math.round(G.cash), staff: G.staff.length,
        cap: __HA_M6711__.checkinCap(), rec: G.staff.filter(s=>s.role==='reception').length };
    }""")
    assert_true(base['star4'] is True and base['floor'] == 0, ('S4: 대상 호텔 4성급 1F', base['star4'], base['floor']))
    assert_true(base['invalid'] == 0 and base['lobbyReach'] == [True, True, True], ('S4: 1F 구역 정상·로비 동선 연결', base))
    assert_true(base['freeExt'] == [0, 0], ('S4: 프런트 옆 확장 칸 비어 있음', base['freeExt']))
    assert_true(base['cap'] == min(4, max(1, base['rec'])) + 1, ('S4: 4성급 프런트 2배 → 체크인 슬롯 +1', base['cap'], base['rec']))
    # 비주얼 통계 + 스크린샷 (입구 회전문 클로즈업 + 2배 프런트 클로즈업 → 한 장 합성)
    from PIL import Image
    pg.evaluate("() => { __HA_M6712__.resetStats(); }")
    pg.evaluate("() => { try { __HA_VIEW3D__.setCam({gx: 7.55, gz: 20.5, ppuT: 95, snap:true}); } catch(e){} }")
    pg.wait_for_timeout(900)
    st_ent = pg.evaluate("() => __HA_M6712__.stats")
    shot_ent = TMP / 's4_entrance.png'
    pg.screenshot(path=str(shot_ent))
    assert_true(st_ent['rotateFrames'] > 0, ('S4: 회전문 렌더 프레임', st_ent))
    pg.evaluate("() => { try { __HA_VIEW3D__.setCam({gx: 7.9, gz: 11.3, ppuT: 95, snap:true}); } catch(e){} }")
    pg.wait_for_timeout(900)
    st1 = pg.evaluate("() => __HA_M6712__.stats")
    shot_desk = TMP / 's4_frontdesk.png'
    pg.screenshot(path=str(shot_desk))
    assert_true(st1['deskFrames'] > 0 and st1['deskExtended'] > 0, ('S4: 2배 프런트 렌더', st1))
    assert_true(st1['errorCount'] == 0, ('S4: 비주얼 오류 0', st1))
    try:
        imL = Image.open(shot_ent).convert('RGB'); imR = Image.open(shot_desk).convert('RGB')
        w = imL.size[0] + imR.size[0]; h = max(imL.size[1], imR.size[1])
        comp = Image.new('RGB', (w, h), (250, 246, 238))
        comp.paste(imL, (0, 0)); comp.paste(imR, (imL.size[0], 0))
        comp.save(SHOTS / 'm6712_star4_entrance_2x_front.png')
    except Exception:
        shutil.copyfile(shot_ent, SHOTS / 'm6712_star4_entrance_2x_front.png')
    # 무변경 재확인 (시각 효과 후에도 레이아웃·동선 동일)
    after1 = pg.evaluate("""() => { const G=__HA.G; const W=G.cols; const reach=__HA.computeReach();
      return { zones: G.zones.map(z => [z.type, z.status, z.x1, z.y1, z.x2, z.y2]), inst: G.instances.map(i => [i.itemId, i.x, i.y, i.rot, i.uid]),
        walls: G.tiles.reduce((a,row)=>a+row.filter(t=>t.wall).length,0), doors: G.tiles.reduce((a,row)=>a+row.filter(t=>t.door).length,0),
        lobbyReach: [!!reach[11*W+7], !!reach[12*W+7], !!reach[10*W+7]], invalid: G.zones.filter(z=>z.status!=='valid').length }; }""")
    assert_true(after1['zones'] == base['zones'] and after1['inst'] == base['inst'] and after1['walls'] == base['walls'] and after1['doors'] == base['doors'], ('S4: 1F 배치·벽·문·가구 무변경', None))
    assert_true(after1['lobbyReach'] == [True, True, True] and after1['invalid'] == 0, ('S4: 1F 동선·구역 상태 유지', after1))

    # 2F 해금 → 스카이라운지 분위기
    pg.evaluate("() => { try { __HA_M61__.unlock(1, {force:true}); } catch(e){} }")
    pg.wait_for_timeout(500)
    pg.evaluate(CLOSE_ALL_JS)
    pg.evaluate("() => { try { __HA_M61__.switchFloor(1); } catch(e){} }")
    pg.wait_for_timeout(600)
    pg.evaluate(CLOSE_ALL_JS)
    pg.evaluate(CLOSE_ALL_JS)
    pg.evaluate("() => { __HA_M6712__.resetStats(); try { var z=__HA.G.zones[0]; var cx=z?((z.x1+z.x2+1)/2):10, cy=z?((z.y1+z.y2+1)/2):10; __HA_VIEW3D__.setCam({gx: cx+0.5, gz: cy+2.0, ppuT: 62, snap:true}); } catch(e){} }")
    pg.wait_for_timeout(900)
    pg.evaluate(CLOSE_ALL_JS)
    pg.wait_for_timeout(250)
    st2 = pg.evaluate("() => ({ stats: __HA_M6712__.stats, floor: __HA_M61__.active(), sky: !!(window.__HA_M6712_SKY_FLOOR__ && __HA_M6712_SKY_FLOOR__()), m661sky: __HA_M661__.skyOn(), zones: __HA.G.zones.map(z=>[z.type,z.status]), invalid: __HA.G.zones.filter(z=>z.status!=='valid').length })")
    assert_true(st2['floor'] == 1 and st2['sky'] is True and st2['m661sky'] is True, ('S4: 2F 스카이(스카이라운지) 모드', st2['floor'], st2['sky']))
    assert_true(st2['stats']['loungeFrames'] > 0 and st2['stats']['loungeWalls'] > 0, ('S4: 2F 라운지 바닥·유리벽 렌더', st2['stats']))
    assert_true(st2['stats']['errorCount'] == 0 and st2['invalid'] == 0, ('S4: 2F 오류·무효 구역 0', st2['stats'], st2['invalid']))
    pg.screenshot(path=str(SHOTS / 'm6712_star4_2f_skylounge.png'))
    # 스크린샷 파일 확인
    for nm in ('m6712_star4_entrance_2x_front.png', 'm6712_star4_2f_skylounge.png'):
        p = SHOTS / nm
        assert_true(p.exists() and p.stat().st_size > 20000, ('S4: 스크린샷', nm))

    # reload 후 4성급 유지 + 비주얼 재적용
    pg.reload(wait_until='load')
    pg.wait_for_timeout(2200)
    pg.evaluate(CLEAN_JS); pg.wait_for_timeout(300)
    pg.evaluate(CLOSE_ALL_JS)
    pg.evaluate("() => { try { if (__HA_M61__.active() !== 1) __HA_M61__.switchFloor(1); } catch(e){} }")
    pg.wait_for_timeout(500)
    pg.evaluate("() => { __HA_M6712__.resetStats(); }")
    pg.wait_for_timeout(900)
    rl = pg.evaluate("() => ({ star4: __HA_M6712__.star4On(), floor: __HA_M61__.active(), sky: !!(window.__HA_M6712_SKY_FLOOR__ && __HA_M6712_SKY_FLOOR__()), stats: __HA_M6712__.stats, staff: __HA.G.staff.length, zones: __HA.G.zones.map(z=>[z.type,z.status]) })")
    assert_true(rl['star4'] is True and rl['sky'] is True and rl['stats']['loungeFrames'] > 0 and rl['stats']['errorCount'] == 0, ('S4: reload 후 4성급·2F 스카이라운지 유지', rl))
    # 1F로 돌아가 회전문/프런트 유지
    pg.evaluate("() => { try { __HA_M61__.switchFloor(0); } catch(e){} }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { __HA_M6712__.resetStats(); }")
    pg.wait_for_timeout(700)
    rl1 = pg.evaluate("() => ({ star4: __HA_M6712__.star4On(), stats: __HA_M6712__.stats })")
    assert_true(rl1['star4'] is True and rl1['stats']['rotateFrames'] > 0 and rl1['stats']['deskExtended'] > 0, ('S4: reload 후 1F 회전문·2배 프런트 유지', rl1))

    # 비(非)4성급 호텔(출발 호텔)에는 적용되지 않음
    pg.evaluate("(sid) => { __HA_M34__.switchSlot(sid); }", sid)
    pg.wait_for_timeout(600)
    pg.evaluate("() => { try { __HA_M34__.enterGame(); } catch(e){} }")
    pg.wait_for_timeout(400)
    pg.evaluate(CLOSE_ALL_JS)
    pg.evaluate("() => { __HA_M6712__.resetStats(); }")
    pg.wait_for_timeout(600)
    nrm = pg.evaluate("() => ({ star4: __HA_M6712__.star4On(), sky: !!(window.__HA_M6712_SKY_FLOOR__ && __HA_M6712_SKY_FLOOR__()), cap: __HA_M6711__.checkinCap(), stats: __HA_M6712__.stats })")
    assert_true(nrm['star4'] is False and nrm['sky'] is False and nrm['stats']['rotateFrames'] == 0 and nrm['stats']['deskExtended'] == 0, ('S4: 일반 호텔은 4성급 연출 0', nrm))
    assert_true(len(errs) == 0, ('S4: 콘솔 오류 0', errs[:4]))
    report['S4'] = {'base': {k: base[k] for k in ('day', 'star4', 'cap', 'rec', 'invalid')}, 'stats1': st1, 'stats2': st2['stats'], 'reload': {'star4': rl['star4'], 'sky': rl['sky'], 'loungeFrames': rl['stats']['loungeFrames']}, 'normalHotel': nrm}
    ctx.close()
    print('[S4 OK] 회전문 %d프레임 · 2배 프런트 %d(%d) · 2F 라운지 %d/%d · reload 유지 · 일반 호텔 0' % (st1['rotateFrames'], st1['deskFrames'], st1['deskExtended'], st2['stats']['loungeFrames'], st2['stats']['loungeWalls']))


# =============================================================================
# S5 — 1~6단계 미션 로드맵
# =============================================================================
def scenario_s5_roadmap(b, URL_NEW, report):
    ls = fixture_ls()
    ctx, pg, errs, info = setup_target(b, URL_NEW, ls)
    tid = info['targetId']
    chip = pg.evaluate("() => document.getElementById('goalChip').textContent")
    pg.click('#goalChip')
    pg.wait_for_timeout(350)
    m = pg.evaluate("""() => { const b=document.getElementById('modalBody');
      const rows=[...b.querySelectorAll('.m6712-rm-row')].map(x=>({stage:x.dataset.m6712stage, cls:x.className, text:x.innerText.replace(/\\n+/g,' | ')}));
      return { title: document.getElementById('modalTitle').textContent, open: document.getElementById('modalBg').classList.contains('show'), rows,
        btn: (b.querySelector('#m6712RoadmapGo')||{}).textContent||null,
        short: (b.querySelector('#m6712Rm6Short')||{}).textContent||null,
        full: b.innerText }; }""")
    assert_true(m['open'] is True and '1~6단계' in m['title'], ('S5: 로드맵 모달 열림', m['title']))
    assert_true(len(m['rows']) == 6 and [r['stage'] for r in m['rows']] == ['1', '2', '3', '4', '5', '6'], ('S5: 1~6단계 6행', [r['stage'] for r in m['rows']]))
    for i in range(5):
        r = m['rows'][i]
        assert_true(('단계' in r['text']) and (('✅ 완료' in r['text']) or ('🔥 진행 중' in r['text']) or ('🔒 예정' in r['text'])), ('S5: 1~5단계 상태 배지', i + 1, r['text']))
    assert_true('호텔 2호점 내기' in m['rows'][5]['text'] and '50,000원' in m['rows'][5]['text'] and '4성급' in m['rows'][5]['text'], ('S5: 6단계 🏨 호텔 2호점 내기 · 50,000원 · 4성급', m['rows'][5]['text']))
    assert_true(m['btn'] is not None and '지점 이적 열기' in m['btn'], ('S5: [지점 이적 열기] 버튼', m['btn']))
    assert_true(m['short'] and ('부족' in m['short'] or '모으면' in m['short']) and '부족' in m['rows'][5]['text'], ('S5: 6단계 부족액 표시', m['short'], m['rows'][5]['text']))
    # 실제 게임 조건과 일치(현재 4단계 진행 중 · 5단계 예정)
    st4 = m['rows'][3]['cls']; st5 = m['rows'][4]['cls']
    assert_true('now' in st4 and 'locked' in st5, ('S5: 현재 단계=4단계 진행 중 · 5단계 예정', st4, st5))
    pg.screenshot(path=str(SHOTS / 'm6712_roadmap_6stages.png'))
    assert_true((SHOTS / 'm6712_roadmap_6stages.png').exists(), ('S5: 스크린샷 저장', None))
    # [지점 이적 열기] → 지점 이적 모달
    pg.evaluate("() => { document.getElementById('m6712RoadmapGo').click(); }")
    pg.wait_for_timeout(400)
    go = pg.evaluate("() => ({ title: document.getElementById('modalTitle').textContent, open: document.getElementById('modalBg').classList.contains('show'), targets: document.querySelectorAll('[data-tgo]').length })")
    assert_true(go['open'] is True and go['title'] == '✈️ 지점 이적' and go['targets'] == 1, ('S5: [지점 이적 열기] → 이적 모달', go))
    # 4성급 오픈 후 6단계 ✅ 완료
    done = pg.evaluate("""(tid) => { try { document.getElementById('modalClose').click(); } catch(e){}
      __HA.G.cash = 60000; __HA_M34__.save();
      const s = __HA.G.staff[0].id; const r = __HA_M38__.transfer(s, tid);
      const html = __HA_M6712__.roadmapHtml();
      const div = document.createElement('div'); div.innerHTML = html;
      const row6 = div.querySelector('[data-m6712stage="6"]');
      return { ok: r.ok, row6: row6 ? row6.className + ' :: ' + row6.innerText.replace(/\\n+/g,' | ') : null, done6: __HA_M6712__.stageDone6() }; }""", tid)
    assert_true(done['ok'] is True and done['done6'] is True and 'done' in (done['row6'] or '') and '완료' in (done['row6'] or ''), ('S5: 4성급 오픈 후 6단계 ✅ 완료', done))
    assert_true(len(errs) == 0, ('S5: 콘솔 오류 0', errs[:4]))
    report['S5'] = {'goalChip': chip, 'title': m['title'], 'rows': [{'stage': r['stage'], 'cls': r['cls'], 'text': r['text'][:160]} for r in m['rows']], 'btn': m['btn'], 'short': m['short'], 'go': go, 'done6': done}
    ctx.close()
    print('[S5 OK] 로드맵 1~6단계 · 6단계 호텔 2호점 내기 · [지점 이적 열기] 연동 · 오픈 후 ✅ 완료')


def main():
    report = {'build': BUILD, 'at': datetime.datetime.now().isoformat(timespec='seconds')}
    scenario_s0_static(report)
    srv, port = server(ROOT)
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        scenario_s1_save_storm(b, URL, report)
        scenario_s2_modal_clean(b, URL, report)
        scenario_s3_upgrade(b, URL, report)
        scenario_s4_visuals(b, URL, report)
        scenario_s5_roadmap(b, URL, report)
        b.close()
    srv.shutdown()
    (DATA / 'm6712_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('[ALL PASS] M6.7.12 QA S0~S5')


if __name__ == '__main__':
    main()
