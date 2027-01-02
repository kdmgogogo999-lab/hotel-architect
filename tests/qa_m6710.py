#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.10 QA — 「나홀로 호텔 키우기」 🖱️ 전수 클릭 감사 · 무반응 수리 · 정보 카드 + 🗺️ 땅 확장 복도 이상 부착 P0 수정 (BUILD=M6.7.10)

  동명님 #19563 "1호점 클릭안되는곳있다고한다 / 클릭안되는곳 다찾아서 확인하고 클릭했을때 정보안나오는거 정보나오게 해줘"
  동명님 #19590 "땅을 확장했더니 지멋대로 복도가 저렇게 붙었어" (4F 실기기 스크린샷) · #19602 "모든층 다같이 하는거지?"

  S0  정적: BUILD=M6.7.10 · m6710 파트 주입 · m64 자동 복도 비파괴 토큰 · m673 v6.7.10(한또니 님 제보 반영 감사 · 땅 확장 시 복도 버그 수정 ·
      경고 안내) · v6.7.9 latest:false · CITY_PUBLIC_ENABLED=false · #m664PreviewBtn 유지 · 홍보 JSON 무변경 · 새 저장 키 0 · 3.8MB 이하 · 클린 스캔 0
  S1  클릭 감사(수정 후): 상단 HUD 칩 📅 날짜 · 💰 코인 · 🏨 투숙객 탭 → 정보 카드(수치+출처) · ✕/바깥 탭/자동 닫힘 ·
      출석판 지난/다음 날 칸 탭 → 보상 안내 카드(오늘 칸은 기존 확인 모달 그대로) · ⚠ 경고 구역 탭 → "왜 경고인지 + 어떻게 고치는지" 카드 +
      [🚪 문 자동 달기] 원클릭 복구 · 빈 잔디 탭 → 안내 카드 · 타이틀 로고/호텔 카드 탭 → 요약 카드 ·
      기존 반응(별점 가이드 · 도크 접기 · 음소거 · 층 목록 · 앨범 · 도크 3버튼) 유지 · 콘솔 오류 0
  S2  1F~5F 전 층 땅 확장(동/서/북) — 의도치 않은 자동 복도 부착 0건:
      · 복도 구역 수 증가 0 · 기존 복도는 밀린 자리 그대로(옮기거나 줄이지 않음 · 같은 줄(y) 안에서만 일직선 연장)
      · 모든 층 같은 크기(G.cols × G.rows) · 모든 층 구역이 같은 만큼 이동 · 경고(무효) 구역 0 · 고아 카펫(구역 밖 카펫) 0
      · 저장 → reload 후에도 5개 층·확장 크기 유지 (구버그: 위층 확장 시 나머지 층 타일 길이 불일치 → 저장 실패·층 유실)
  S3  스크린샷: screenshots/m6710_click_audit_info_card.png · m6710_warn_card.png · m6710_expand_corridor_fixed.png · m6710_title_att_card.png
"""
import os, sys, json, threading, http.server, socketserver, functools, time, datetime, hashlib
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
TMP = SHOTS / '_m6710_tmp'
TMP.mkdir(parents=True, exist_ok=True)
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.7.14'
SPOILER = ('도시 키우기', '도시')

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


def md5file(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def mid_ls():
    """중반 3층 세이브(m672_mid_state) + 오늘 출석 도장 완료 상태(자동 출석 팝업으로 캔버스 탭이 가려지지 않게)."""
    ls = json.loads((DATA / 'm672_mid_state.json').read_text(encoding='utf-8'))['ls']
    t = datetime.date.today().isoformat()
    ls['ha_m674_att'] = json.dumps({'v': 1, 'week': 1, 'day': 1, 'dates': [t], 'lastStampDate': t, 'drawReady': False,
                                    'totals': {'stamps': 1, 'weeks': 0, 'draws': 0}, 'lastDraw': None})
    return ls


CLEAN_JS = ("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} "
            "try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} "
            "try { __HA_M49__.suppressPending(); } catch(e){} try { __HA_M46__.guide.ok(); } catch(e){} "
            "try { __HA_M674_ATT__.close('qa'); } catch(e){} "
            "for (let i=0;i<4;i++) { const c=document.getElementById('modalClose'); if (c && document.getElementById('modalBg').classList.contains('show')) c.click(); } }")

CARD_JS = "() => __HA_M6710__.cardState()"


def new_page(b, w=384, h=640, ls=None, seed=True):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    if seed and ls is not None:
        ctx.add_init_script("(() => { try { if (sessionStorage.getItem('__m6710seed')) return; localStorage.clear(); var d = "
                            + json.dumps(ls) + "; for (var k in d) localStorage.setItem(k, d[k]); sessionStorage.setItem('__m6710seed','1'); } catch(e) {} })();")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    return ctx, pg, errs


def boot_game(b, URL, w=384, h=640, ls=None, pause=True):
    ctx, pg, errs = new_page(b, w, h, ls if ls is not None else mid_ls())
    pg.goto(URL + '?qa_m6710=' + str(int(time.time() * 1000) % 100000), wait_until='load')
    pg.wait_for_timeout(1700)
    pg.evaluate(CLEAN_JS)
    pg.wait_for_timeout(400)
    if pause:
        try:
            pg.click('.spd-btn[data-spd="0"]', timeout=3000)
        except Exception:
            pass
        pg.wait_for_timeout(200)
    return ctx, pg, errs


def boot_title(b, URL, w=384, h=640):
    ctx, pg, errs = new_page(b, w, h, None, seed=False)
    pg.goto(URL + '?qa_m6710t=' + str(int(time.time() * 1000) % 100000), wait_until='load')
    pg.wait_for_timeout(1600)
    pg.evaluate("() => { try { __HA_M49__.suppressPending(); } catch(e){} try { __HA_M46__.guide.ok(); } catch(e){} try { __HA_M34__.showIntro(); } catch(e){} }")
    pg.wait_for_timeout(420)
    return ctx, pg, errs


# =============================================================================
# S0 — 정적
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    ui = (PARTS / 'm3_ui_extra.js').read_text(encoding='utf-8')
    view = (PARTS / 'm3_view.js').read_text(encoding='utf-8')
    m6710 = (PARTS / 'm6710_fixes.js').read_text(encoding='utf-8')
    m64 = (PARTS / 'm64_quests_and_topfloors.js').read_text(encoding='utf-8')
    m673 = (PARTS / 'm673_patch_notes.js').read_text(encoding='utf-8')
    m664 = (PARTS / 'm664_preview_gallery.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_7_10_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    idx_bytes = (ROOT / 'index.html').stat().st_size
    v6710 = m673[m673.index("v: 'v6.7.10'"): m673.index("v: 'v6.7.9'")] if "v: 'v6.7.10'" in m673 else ''
    promo = DATA / 'm677_store_promo_screens.json'
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html and f'BUILD={BUILD}' in bld,
        'm3_boot_build': f"h3DiagSet('build', '{BUILD}')" in ui and f"build: '{BUILD}'" in ui and f"build: '{BUILD}'" in view,
        'm6710_part_injected': 'm6710fixes' in bld and ("m2_parts/m6710_fixes.js" in bld or "m6710_fixes.js" in bld) and 'window.__HA_M6710__' in html and 'm6710InfoWrap' in html,
        'm6710_no_storage': all(t not in m6710 for t in ['localStorage', 'sessionStorage']),
        'm6710_expand_override': 'expandLand = function (dir)' in m6710 and 'm6710ShiftAll' in m6710 and 'm6710NormalizeFloors' in m6710,
        'm64_no_shrink': ('corZ.x1 = nl; corZ.x2 = nr;' in m64) and ('corZ.x1 = nl; corZ.y1 = 7; corZ.x2 = nr; corZ.y2 = 8;' not in m64) and ('복도가 없는 빈 층' in m64),
        'notes_v6710': all(t in v6710 for t in ["v: 'v6.7.10', latest: false", '한또니 님 제보 반영 감사', '땅 확장 시 복도', '경고 표시를 누르면', '날짜·코인·투숙객']),
        'notes_old_latest_false': ("v: 'v6.7.9', latest: false" in m673) and ("v: 'v6.7.8', latest: false" in m673) and ('카피바라 온천' in m673),
        'notes_order': m673.index("v: 'v6.7.11'") < m673.index("v: 'v6.7.10'") < m673.index("v: 'v6.7.9'") < m673.index("v: 'v6.7.8'") < m673.index("v: 'v6.7.6'"),
        'notes_no_spoiler': all(s not in v6710 for s in SPOILER),
        'm664_capture_kept': all(t in m664 for t in ['var M664_CAPTURE_BTN_ENABLED = true;', 'm664-capture-btn', "btn.setAttribute('tabindex', '-1')", "btn.setAttribute('aria-hidden', 'true')"]) and 'm664PreviewBtn' in html,
        'promo_untouched': promo.exists() and promo.read_bytes() == (DATA / 'store_promo_screens.json').read_bytes(),
        'flag_false': 'CITY_PUBLIC_ENABLED = false' in html,
        'no_new_save_key': ('ha_m6710' not in html) and ('ha_m6710' not in bld) and ('ha_m6710' not in m6710),
        'index_under_3_8m': idx_bytes < 3_800_000,
        'notes_file': notes_p.exists(),
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/qa_m6710.py' in readme and 'M6.7.10' in readme and 'm6710_click_audit_info_card.png' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/qa_m6710.py' in roadmap and 'M6.7.10' in roadmap and 'm6710_click_audit_info_card.png' in roadmap,
    }
    scan = m663qa.clean_scan()
    (DATA / 'm6710_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 23
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count'], 'index_bytes': idx_bytes}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']}, 'index_bytes': idx_bytes}


# =============================================================================
# S1 — 클릭 감사(수정 후): 무반응이던 곳이 100% 반응 + 정보 표시
# =============================================================================
def scenario_s1_click_audit(b, URL, report):
    out = {}
    ctx, pg, errs = boot_game(b, URL)
    # ---------- HUD 칩 3종 ----------
    for pid, want in (('#dayPill', 'day'), ('#moneyPill', 'money'), ('#guestPill', 'guest')):
        pg.mouse.click(5, 330); pg.wait_for_timeout(120)   # 바깥 탭(이전 카드 닫기)
        pg.evaluate("() => __HA_M6710__.closeInfo('x')")
        pg.click(pid); pg.wait_for_timeout(320)
        c = pg.evaluate(CARD_JS)
        assert_true(c['open'] is True and c['id'] == want and len(c['lines']) >= 2, ('S1: HUD 칩 정보 카드', pid, c))
        assert_true(c['rect'][0] >= 0 and c['rect'][2] <= 384 and c['rect'][3] <= 640 and c['rect'][1] >= 0, ('S1: 카드 화면 안', pid, c['rect']))
        out[want] = {'title': c['title'], 'lines': c['lines'][:3], 'rect': c['rect']}
        if want == 'money':
            pg.screenshot(path=str(SHOTS / 'm6710_click_audit_info_card.png'))
        # ✕ 로 닫기
        pg.click('#m6710InfoX'); pg.wait_for_timeout(200)
        assert_true(pg.evaluate(CARD_JS)['open'] is False, ('S1: ✕ 닫기', pid))
    # 바깥(딤) 탭 닫기
    pg.click('#moneyPill'); pg.wait_for_timeout(300)
    assert_true(pg.evaluate(CARD_JS)['open'] is True, ('S1: 카드 열림(딤 테스트)', None))
    pg.mouse.click(6, 330); pg.wait_for_timeout(250)
    assert_true(pg.evaluate(CARD_JS)['open'] is False and pg.evaluate("() => __HA_M6710__.stats.closedDim") >= 1, ('S1: 바깥 탭 닫기', None))
    # 자동 닫힘(짧은 stay 로 검증)
    pg.evaluate("() => __HA_M6710__.info('auto', {icon:'⏱️', title:'자동 닫힘', lines:['8초 뒤 닫혀요'], stay: 260})")
    pg.wait_for_timeout(450)
    assert_true(pg.evaluate(CARD_JS)['open'] is False and pg.evaluate("() => __HA_M6710__.stats.closedAuto") >= 1, ('S1: 자동 닫힘', None))
    # ---------- 기존 반응 유지 ----------
    pg.click('#starPill'); pg.wait_for_timeout(350)
    st = pg.evaluate("() => ({show: document.getElementById('modalBg').classList.contains('show'), title: (document.getElementById('modalTitle')||{}).textContent||''})")
    assert_true(st['show'] is True and '평점' in st['title'], ('S1: ⭐ 별점 알약 → 평점 가이드 유지', st))
    pg.evaluate("() => { const c=document.getElementById('modalClose'); if (c) c.click(); }"); pg.wait_for_timeout(200)
    pg.click('#m601DockToggle'); pg.wait_for_timeout(300)
    st = pg.evaluate("() => ({cls: document.querySelector('.dock').className, tg: document.getElementById('m601DockToggle').textContent})")
    assert_true('m601-collapsed' in st['cls'] and st['tg'] == '▲ 열기', ('S1: 도크 접기 유지', st))
    pg.click('#m601DockToggle'); pg.wait_for_timeout(250)
    mb = pg.evaluate("() => document.getElementById('muteBtn').textContent"); pg.click('#muteBtn'); pg.wait_for_timeout(200)
    assert_true(pg.evaluate("() => document.getElementById('muteBtn').textContent") != mb, ('S1: 음소거 토글 유지', mb))
    pg.click('#muteBtn'); pg.wait_for_timeout(150)
    pg.click('#m61FloorRail .m61-rail-btn.on'); pg.wait_for_timeout(350)
    assert_true(pg.evaluate("() => !!document.getElementById('m61FloorModal') && !document.getElementById('m61FloorModal').hidden"), ('S1: 층 레일 → 층 선택 모달 유지', None))
    pg.evaluate("() => { try { __HA_M61__.closeModal(); } catch(e) {} }"); pg.wait_for_timeout(250)
    # ---------- ⚠ 경고 구역 탭 → 결론형 카드 + 원클릭 복구 ----------
    brk = pg.evaluate("""() => { const G=__HA.G; const z=G.zones.find(z=>z.type==='room'); if(!z) return {err:'no room'}; let door=null;
      for (const c of z.cells) { for (const d of [[1,0],[-1,0],[0,1],[0,-1]]) { const nx=c[0]+d[0], ny=c[1]+d[1]; const t=G.tiles[ny]&&G.tiles[ny][nx]; if (t && t.door) { door=[nx,ny]; break; } } if (door) break; }
      if (!door) return {err:'no door'}; G.tiles[door[1]][door[0]].door=false; __HA.refreshZones();
      const v=__HA_VIEW3D__; const vr=document.getElementById('viewport').getBoundingClientRect(); const p=v.projectToScreen((z.x1+z.x2+1)/2, 0.2, (z.y1+z.y2+1)/2);
      return { zone: z.id, name: z.name, status: z.status, rc: z.reasonCodes, x: Math.round(vr.left+p.x), y: Math.round(vr.top+p.y) }; }""")
    assert_true(brk.get('status') == 'invalid', ('S1: 경고 구역 만들기', brk))
    pg.wait_for_timeout(250)
    pg.mouse.click(brk['x'], brk['y']); pg.wait_for_timeout(380)
    c = pg.evaluate(CARD_JS)
    assert_true(c['open'] is True and c['id'] == 'warn' and '왜 경고' in c['title'], ('S1: ⚠ 경고 구역 → 카드', c))
    assert_true(any('고치면' in l for l in c['lines']) and any('문 자동' in a for a in c['acts']), ('S1: ⚠ 카드 이유+고치는 법+버튼', c))
    pg.screenshot(path=str(SHOTS / 'm6710_warn_card.png'))
    out['warn'] = {'title': c['title'], 'lines': c['lines'], 'acts': c['acts']}
    pg.click('[data-m6710act="autodoor"]'); pg.wait_for_timeout(500)
    after = pg.evaluate("() => { const z=__HA.G.zones.find(z=>z.type==='room'); return {status: z.status, rc: z.reasonCodes||[]}; }")
    out['warn_repaired'] = after
    assert_true(not ('no_door' in (after.get('rc') or [])), ('S1: [문 자동 달기] 로 no_door 해소', after))
    # ---------- 빈 잔디 탭 → 안내 카드 ----------
    gpt = pg.evaluate("""() => { const v=__HA_VIEW3D__; const vr=document.getElementById('viewport').getBoundingClientRect(); const G=__HA.G;
      for (let y=0;y<G.rows;y++) for (let x=0;x<G.cols;x++) { const t=G.tiles[y][x]; if (t && t.floor==='grass' && !t.wall && !t.door && !__HA.zoneAt(x,y) && !__HA.itemAt(x,y)) { const p=v.projectToScreen(x+0.5,0.2,y+0.5); const sx=Math.round(vr.left+p.x), sy=Math.round(vr.top+p.y); if (sx>20&&sx<300&&sy>180&&sy<500) return {sx,sy,c:[x,y]}; } } return null; }""")
    assert_true(gpt is not None, ('S1: 빈 잔디 칸 찾기', gpt))
    pg.evaluate("() => __HA_M6710__.closeInfo('x')"); pg.wait_for_timeout(120)
    pg.mouse.click(gpt['sx'], gpt['sy']); pg.wait_for_timeout(380)
    c = pg.evaluate(CARD_JS)
    assert_true(c['open'] is True and c['id'] == 'grass' and any('＋ 방' in a for a in c['acts']), ('S1: 빈 잔디 → 안내 카드', c))
    out['grass'] = {'title': c['title'], 'lines': c['lines'], 'acts': c['acts']}
    pg.evaluate("() => __HA_M6710__.closeInfo('x')")
    # ---------- 정상 구역 탭은 기존 점검 패널 그대로 ----------
    zp = pg.evaluate("""() => { const G=__HA.G; const z=G.zones.find(z=>z.type==='room' && z.status==='valid'); const v=__HA_VIEW3D__; const vr=document.getElementById('viewport').getBoundingClientRect(); const p=v.projectToScreen((z.x1+z.x2+1)/2, 0.2, (z.y1+z.y2+1)/2); return {x: Math.round(vr.left+p.x), y: Math.round(vr.top+p.y)}; }""")
    pg.mouse.click(zp['x'], zp['y']); pg.wait_for_timeout(420)
    st = pg.evaluate("() => ({card: __HA_M6710__.cardState().open, ips: (document.getElementById('inspectPanel')||{}).className||''})")
    assert_true(st['card'] is False and ('show' in st['ips']), ('S1: 정상 구역 → 점검 패널 유지', st))
    assert_true(len(errs) == 0, ('S1: 콘솔 오류 0', errs[:3]))
    out['stats'] = pg.evaluate("() => __HA_M6710__.stats")
    ctx.close()

    # ---------- 타이틀: 출석 지난/다음 날 칸 · 로고 · 호텔 카드 ----------
    ctx2, pg2, errs2 = boot_title(b, URL)
    cells = pg2.evaluate("() => [...document.querySelectorAll('#m674AttInline .m674a-cell')].map(c=>c.tagName+':'+(c.getAttribute('data-m674day')||c.id))")
    assert_true(cells[0] == 'BUTTON:m674InCell1' and cells[2] == 'DIV:3', ('S1: 출석 칸 태그(오늘=버튼 · 다른 날=정보 대상)', cells))
    pg2.click('#m674InCell3'); pg2.wait_for_timeout(350)
    c = pg2.evaluate(CARD_JS)
    assert_true(c['open'] is True and c['id'] == 'att3' and '3일차' in c['title'], ('S1: 출석 3일차 칸 → 보상 안내 카드', c))
    out['att3'] = {'title': c['title'], 'lines': c['lines']}
    pg2.screenshot(path=str(SHOTS / 'm6710_title_att_card.png'))
    pg2.click('#m6710InfoX'); pg2.wait_for_timeout(200)
    pg2.click('#m674InCell1'); pg2.wait_for_timeout(380)
    st = pg2.evaluate("() => ({card: __HA_M6710__.cardState().open, confirm: __HA_M674_ATT__.isConfirmOpen()})")
    assert_true(st['card'] is False and st['confirm'] is True, ('S1: 오늘 칸은 기존 확인 모달 그대로', st))
    pg2.click('#m674AttConfirmCancel'); pg2.wait_for_timeout(250)
    pg2.click('.m34-studio'); pg2.wait_for_timeout(320)
    c = pg2.evaluate(CARD_JS)
    assert_true(c['open'] is True and c['id'] == 'logo' and 'v6.7.10' in c['title'], ('S1: 로고 탭 → 버전 카드', c))
    out['logo'] = c['title']
    pg2.click('#m6710InfoX'); pg2.wait_for_timeout(200)
    pg2.click('.m34-slot .m34-slot-main'); pg2.wait_for_timeout(320)
    c = pg2.evaluate(CARD_JS)
    assert_true(c['open'] is True and c['id'] == 'slot', ('S1: 호텔 카드 탭 → 요약 카드', c))
    out['slot'] = {'title': c['title'], 'lines': c['lines']}
    assert_true(len(errs2) == 0, ('S1: 타이틀 콘솔 오류 0', errs2[:3]))
    ctx2.close()
    # ---------- 모바일 뷰포트 3종(384×640 · 360×640 · 384×824): 정보 카드가 화면 안에 들어온다 ----------
    vps = {}
    for (w, h) in ((384, 640), (360, 640), (384, 824)):
        c3, p3, e3 = boot_game(b, URL, w, h)
        p3.click('#moneyPill'); p3.wait_for_timeout(320)
        c = p3.evaluate(CARD_JS)
        assert_true(c['open'] is True and c['rect'][0] >= 0 and c['rect'][2] <= w and c['rect'][1] >= 0 and c['rect'][3] <= h, ('S1: 정보 카드 뷰포트 안 ' + str(w) + 'x' + str(h), c['rect']))
        vps['%dx%d' % (w, h)] = c['rect']
        assert_true(len(e3) == 0, ('S1: 뷰포트 콘솔 오류 0 ' + str(w) + 'x' + str(h), e3[:2]))
        c3.close()
    out['viewports'] = vps
    report['S1'] = out
    print('[S1 click audit]', json.dumps({k: (v if k in ('stats', 'warn_repaired') else (v.get('title') if isinstance(v, dict) else v)) for k, v in out.items()}, ensure_ascii=False)[:900])


# =============================================================================
# S2 — 1F~5F 전 층 땅 확장: 의도치 않은 자동 복도 부착 0건
# =============================================================================
SNAP_JS = """() => { const M=__HA_M61__, MM=M.__M, G=__HA.G; const floors=[];
  for (let f=0; f<5; f++) { const fl = MM.floors[f]; let icol=0;
    for (const z of fl.zones) {
      const extra=[];
      if (z.type==='corridor') {
        for (let y=z.y1; y<=z.y2; y++) for (let x=z.x1; x<=z.x2; x++) { const t=fl.tiles[y] && fl.tiles[y][x]; if (!t) extra.push('oob'); }
      }
      icol++;
    }
    floors.push({ f: f, unlocked: !!fl.unlocked, w: (fl.tiles[0]||[]).length, h: fl.tiles.length,
      zones: fl.zones.map(z=>({id:z.id, type:z.type, st:z.status, xy:[z.x1,z.y1,z.x2,z.y2], rc:(z.reasonCodes||[]).slice()})),
      instN: fl.instances.length });
  }
  // 구역 밖 카펫(고아 카펫) 개수 (전 층)
  let orphan = 0, carpet = 0;
  for (let f=0; f<5; f++) { const fl = MM.floors[f]; if (!fl || !fl.tiles || !fl.tiles.length) continue;
    const cmap = {}; for (const z of fl.zones) for (const c of (z.cells||[])) cmap[c[0]+','+c[1]]=1;
    for (let y=0;y<fl.tiles.length;y++) for (let x=0;x<fl.tiles[y].length;x++) { const t=fl.tiles[y][x]; if (t && t.floor==='carpet') { carpet++; if (!cmap[x+','+y]) orphan++; } }
  }
  return { cols: G.cols, rows: G.rows, active: M.active(), floors: floors, orphanCarpet: orphan, carpet: carpet }; }"""


def expand_one(b, URL, f, direction):
    """floor f 에서 (방 2개를 청사진 자리에 지은 뒤) direction 으로 땅 확장."""
    ctx, pg, errs = boot_game(b, URL)
    pg.evaluate("""() => { __HA.G.cash = 600000; for (let k=1;k<5;k++) __HA_M61__.unlock(k,{force:true}); __HA_M61__.switchFloor(%d,{force:true}); }""" % f)
    pg.wait_for_timeout(450)
    if f >= 1:
        pg.evaluate("""() => { const sl=__HA_M63__.slots(true).filter(s=>s.kind==='room'&&!s.planned); for (const s of sl){ __HA_M63__.buildKindAt('room', s.rect); } }""")
        pg.wait_for_timeout(350)
    pg.evaluate("() => { const c=document.getElementById('modalClose'); if (c && document.getElementById('modalBg').classList.contains('show')) c.click(); try { __HA_M61__.switchFloor(%d,{force:true}); } catch(e) {} }" % f)
    pg.wait_for_timeout(300)
    pre = pg.evaluate(SNAP_JS)
    pg.click('#m53ExpandBtn'); pg.wait_for_timeout(380)
    pg.click('#modalBg [data-expand="' + direction + '"]'); pg.wait_for_timeout(900)
    pg.evaluate("() => { const c=document.getElementById('modalClose'); if (c && document.getElementById('modalBg').classList.contains('show')) c.click(); }")
    pg.wait_for_timeout(700)   # m64 320ms 주기 점검 2회 이상 지나도록
    post = pg.evaluate(SNAP_JS)
    err = errs[:]
    if direction == 'west':
        pg.screenshot(path=str(SHOTS / 'm6710_expand_corridor_fixed.png'))
    ctx.close()
    return pre, post, err


def scenario_s2_expand_all_floors(b, URL, report):
    results = []
    DIRS = ('west', 'north', 'east')
    for f in range(0, 5):
        for d in DIRS:
            pre, post, errs = expand_one(b, URL, f, d)
            name = '%dF·%s' % (f + 1, d)
            # 1) 복도 구역 '수' 증가 0 (자동 복도 생성 0)
            preCor = sum(1 for z in pre['floors'][f]['zones'] if z['type'] == 'corridor')
            postCor = sum(1 for z in post['floors'][f]['zones'] if z['type'] == 'corridor')
            assert_true(postCor == preCor and postCor >= 1, ('S2: 복도 자동 생성 0 · ' + name, preCor, postCor))
            # 2) 모든 층 복도 수 동일 · 복도 수 증가 0 (전 층)
            preCorAll = sum(1 for fl in pre['floors'] for z in fl['zones'] if z['type'] == 'corridor')
            postCorAll = sum(1 for fl in post['floors'] for z in fl['zones'] if z['type'] == 'corridor')
            assert_true(postCorAll == preCorAll, ('S2: 전 층 복도 수 증가 0 · ' + name, preCorAll, postCorAll))
            # 3) 기존 복도는 옮기거나 줄이지 않는다 (같은 줄 y 유지 · 이동량 정확 · 연장은 같은 줄 일직선만)
            dx, dy = (6, 0) if d == 'west' else ((0, 6) if d == 'north' else (0, 0))
            for fl in post['floors']:
                pf = pre['floors'][fl['f']]
                for z in fl['zones']:
                    if z['type'] != 'corridor':
                        continue
                    old = [z0 for z0 in pf['zones'] if z0['id'] == z['id']][0]
                    oy1, oy2 = old['xy'][1] + dy, old['xy'][3] + dy
                    assert_true(z['xy'][1] == oy1 and z['xy'][3] == oy2, ('S2: 복도 y줄 유지(옮김 0) · ' + name + ' · f' + str(fl['f']), old['xy'], z['xy']))
                    assert_true(z['xy'][0] <= old['xy'][0] + dx and z['xy'][2] >= old['xy'][2] + dx, ('S2: 복도 줄이지 않음 · ' + name + ' · f' + str(fl['f']), old['xy'], z['xy']))
                    if d == 'east':
                        assert_true(z['xy'] == old['xy'], ('S2: 동쪽 확장은 복도 무변화 · ' + name, old['xy'], z['xy']))
                    # 같은 줄 일직선 연장만: 늘어난 폭은 왼쪽 4까지 직선뿐
                    assert_true((old['xy'][2] + dx) - (old['xy'][0] + dx) <= (z['xy'][2] - z['xy'][0]) <= (old['xy'][2] + dx) - min(4, old['xy'][0] + dx), ('S2: 복도 일직선 연장 한계 · ' + name + ' · f' + str(fl['f']), old['xy'], z['xy']))
            # 4) 방·시설 등 다른 구역: 정확히 dx,dy 만큼 이동 · 상태 유지
            for fl in post['floors']:
                pf = pre['floors'][fl['f']]
                for z in fl['zones']:
                    if z['type'] == 'corridor':
                        continue
                    old = [z0 for z0 in pf['zones'] if z0['id'] == z['id']][0]
                    exp = [old['xy'][0] + dx, old['xy'][1] + dy, old['xy'][2] + dx, old['xy'][3] + dy]
                    assert_true(z['xy'] == exp, ('S2: 구역 동반 이동 · ' + name + ' · f' + str(fl['f']), z['type'], old['xy'], z['xy'], exp))
                    assert_true(z['st'] == old['st'], ('S2: 구역 상태 유지 · ' + name, z['type'], old['st'], z['st']))
            # 5) 무효(경고) 구역 0 · 고아 카펫 0
            inv = [z for fl in post['floors'] for z in fl['zones'] if z['st'] != 'valid']
            assert_true(len(inv) == 0, ('S2: 확장 뒤 경고 구역 0 · ' + name, inv[:4]))
            assert_true(post['orphanCarpet'] == pre['orphanCarpet'] and post['orphanCarpet'] == 0, ('S2: 구역 밖 고아 카펫 0 · ' + name, pre['orphanCarpet'], post['orphanCarpet']))
            # 6) 모든 층 타일 크기 동일 = G.cols × G.rows
            for fl in post['floors']:
                assert_true(fl['w'] == post['cols'] and fl['h'] == post['rows'], ('S2: 전 층 타일 크기 동일 · ' + name, fl['f'], fl['w'], fl['h'], post['cols'], post['rows']))
            assert_true(post['cols'] == pre['cols'] + (6 if d in ('west', 'east') else 0) and post['rows'] == pre['rows'] + (6 if d == 'north' else 0), ('S2: 부지 크기 증가분', name, pre['cols'], pre['rows'], post['cols'], post['rows']))
            # 7) 모든 층 구역·가구 수 유지
            for fl in post['floors']:
                pf = pre['floors'][fl['f']]
                assert_true(len(fl['zones']) == len(pf['zones']) and fl['instN'] == pf['instN'], ('S2: 구역·가구 수 유지 · ' + name + ' · f' + str(fl['f']), len(pf['zones']), len(fl['zones']), pf['instN'], fl['instN']))
            assert_true(len(errs) == 0, ('S2: 콘솔 오류 0 · ' + name, errs[:3]))
            results.append({'case': name, 'cols': [pre['cols'], post['cols']], 'rows': [pre['rows'], post['rows']], 'corridor': postCor, 'invalid': 0, 'orphan': post['orphanCarpet']})
            print('[S2 %s] OK cols %s rows %s corridor %d invalid 0 orphan 0' % (name, [pre['cols'], post['cols']], [pre['rows'], post['rows']], postCor), flush=True)
    report['S2'] = results


def scenario_s2b_save_reload(b, URL, report):
    """4F 서쪽 확장 → 저장 → reload: 5개 층 전부 유지 · 확장 크기 유지 · 손실 0."""
    ctx, pg, errs = boot_game(b, URL)
    pg.evaluate("() => { __HA.G.cash = 600000; for (let k=1;k<5;k++) __HA_M61__.unlock(k,{force:true}); __HA_M61__.switchFloor(3,{force:true}); }")
    pg.wait_for_timeout(450)
    pg.evaluate("() => { const sl=__HA_M63__.slots(true).filter(s=>s.kind==='room'&&!s.planned); for (const s of sl){ __HA_M63__.buildKindAt('room', s.rect); } }")
    pg.wait_for_timeout(350)
    pg.evaluate("() => { const c=document.getElementById('modalClose'); if (c && document.getElementById('modalBg').classList.contains('show')) c.click(); try { __HA_M61__.switchFloor(3,{force:true}); } catch(e) {} }")
    pg.wait_for_timeout(300)
    pg.click('#m53ExpandBtn'); pg.wait_for_timeout(380)
    pg.click('#modalBg [data-expand="west"]'); pg.wait_for_timeout(900)
    pg.evaluate("() => { const c=document.getElementById('modalClose'); if (c && document.getElementById('modalBg').classList.contains('show')) c.click(); }")
    pg.wait_for_timeout(600)
    pre = pg.evaluate(SNAP_JS)
    sv = pg.evaluate("() => __HA.saveState(true)")
    assert_true(sv is not False, ('S2b: 저장 성공', sv))
    pg.reload(wait_until='load'); pg.wait_for_timeout(2200)
    pg.evaluate(CLEAN_JS); pg.wait_for_timeout(500)
    post = pg.evaluate(SNAP_JS)
    assert_true(post['cols'] == pre['cols'] and post['rows'] == pre['rows'], ('S2b: reload 후 부지 크기 유지', pre['cols'], pre['rows'], post['cols'], post['rows']))
    for f in range(5):
        assert_true(post['floors'][f]['unlocked'] == pre['floors'][f]['unlocked'] is True, ('S2b: reload 후 5층 전부 해금 유지', f, post['floors'][f]['unlocked']))
        assert_true(len(post['floors'][f]['zones']) == len(pre['floors'][f]['zones']) and post['floors'][f]['instN'] == pre['floors'][f]['instN'], ('S2b: reload 후 구역·가구 유실 0', f, len(pre['floors'][f]['zones']), len(post['floors'][f]['zones'])))
    aud = pg.evaluate("() => { const a=__HA_M61__.audit()||{}; return {corrupt: !!a.corrupt, ok: !!(a.ok)}; }")
    assert_true(aud['corrupt'] is False, ('S2b: reload 후 무결성 감사 corrupt=false', aud))
    assert_true(len(errs) == 0, ('S2b: 콘솔 오류 0', errs[:3]))
    report['S2b'] = {'pre': {'cols': pre['cols'], 'rows': pre['rows'], 'zones': [len(f['zones']) for f in pre['floors']]},
                     'post': {'cols': post['cols'], 'rows': post['rows'], 'zones': [len(f['zones']) for f in post['floors']]}, 'audit': aud}
    print('[S2b save/reload]', json.dumps(report['S2b'], ensure_ascii=False))
    ctx.close()


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    report = {'build': BUILD}
    ok = True
    try:
        scenario_s0_static(report)
        srv, port = server()
        URL = f'http://127.0.0.1:{port}/index.html'
        with sync_playwright() as p:
            b = p.chromium.launch(args=WEBGL_OFF)
            ONLY = [x for x in os.environ.get('QA_ONLY', '').split(',') if x]
            for name, fn in (('S1', scenario_s1_click_audit), ('S2', None), ('S2b', scenario_s2b_save_reload)):
                if ONLY and name not in ONLY:
                    continue
                t0 = time.time()
                try:
                    if name == 'S2':
                        scenario_s2_expand_all_floors(b, URL, report)
                    else:
                        fn(b, URL, report)
                    print(f'[{name}] PASS ({time.time() - t0:.1f}s)', flush=True)
                except Exception as e:
                    ok = False
                    report[name + '_ERROR'] = str(e)[:1800]
                    print(f'[{name}] FAIL:', str(e)[:1400], flush=True)
                finally:
                    (DATA / 'm6710_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
            b.close()
        srv.shutdown()
        # S3 스크린샷 확인
        shots = ['m6710_click_audit_info_card.png', 'm6710_warn_card.png', 'm6710_expand_corridor_fixed.png', 'm6710_title_att_card.png']
        meta = {}
        for s in shots:
            pth = SHOTS / s
            assert_true(pth.exists() and pth.stat().st_size > 20000, ('S3: 스크린샷', s))
            meta[s] = {'md5': md5file(pth), 'bytes': pth.stat().st_size}
        assert_true(len({v['md5'] for v in meta.values()}) == len(shots), ('S3: 스크린샷 서로 다름', meta))
        report['S3'] = {'shots': meta}
    except Exception as e:
        ok = False
        print('[FATAL]', str(e)[:1500])
        report['FATAL'] = str(e)[:1500]
    (DATA / 'm6710_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('=== M6.7.10 QA', 'ALL PASS' if ok else 'FAILED', '===')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
