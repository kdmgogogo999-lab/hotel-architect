#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.14 QA — 「나홀로 호텔 키우기」 🚪 4성급 회전문 정문 안착 · ? 버튼 겹침 수정

  동명님 #20549 "회전문을 누가거기에 넣은거여 호텔입구에 넣어야지"
  뮤즈 #696 P2: ? 버튼이 ✨ 몽글 칩·목표 알약을 덮음

  S0  정적: BUILD=M6.7.14 · m6712 정문 회전문 훅(__HA_M6712_DOOR_DRAW__ · m6714FindEntranceDoor · M.entranceDoor) ·
      m3_view 문 타일 훅 · 예전 arch 가로채기 제거 · 로드맵 6단계 '✅ 준비 완료' 중복 제거 ·
      m6713 도움말 버튼 배치(m62Hud · m62GoalChip · m66Coach 회피) · 날짜 배지(1일) · m673 v6.7.14 최신 ·
      CITY_PUBLIC_ENABLED=false · #m664PreviewBtn 유지 · 홍보 JSON 무변경 · 새 저장 키 0 · 3.8MB 이하 · 클린 스캔 0 · 문서
  S1  4성급 회전문 정문 안착: 1F 로비 정문 타일(7,13) 중앙에 정확히 그려짐(투영 중심 오차 ≤ 0.5px) ·
      입구 도로(G.entry·아치) 자리 아님 · 문 타일 depth 정렬(drawOrder) · reload 유지 · 4성급 아님 0
  S2  정문 안착 스크린샷(손님 입장 장면) m6714_revolving_door_entrance.png · 정문 앞·뒤 손님/직원 깊이 정렬(z-order)
  S3  동/서/북 땅 확장 후에도 회전문이 실제 정문을 따라감(좌표 이동 + 투영 중심 오차 ≤ 0.5px)
  S4  ? 도움말 버튼 겹침 0건(360×640 · 384×640 · 384×824): ✨ 몽글 칩 · 📸 · 👑 · 🎯 목표 알약 · ⚠ 경고 칩 ·
      오른쪽 툴바 · 코칭 카드와 겹침 0 · 경고 2줄일 때 아래로 이동 · 스크린샷 m6714_help_btn_no_overlap.png
  S5  ? 설명서: 날짜 항목 커스텀 '1일' 배지(📅 이모지 0) · 열기/닫기 정상 · 로드맵 6단계 '✨ 준비 완료' 중복 1회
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
TMP = SHOTS / '_m6714_tmp'
TMP.mkdir(parents=True, exist_ok=True)
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.7.16'
SPOILER = ('도시 키우기', '도시')

sys.path.insert(0, str(PROJ / 'tests'))
import m663_store_rc_qa as m663qa
import qa_m6712 as q


def assert_true(cond, msg, extra=None):
    if not cond:
        raise AssertionError(json.dumps([msg, extra], ensure_ascii=False, default=str)[:2600])


def fixture_ls():
    return json.loads((DATA / 'm6711_fixture.json').read_text(encoding='utf-8'))['ls']


CLOSE_MODAL_ONLY_JS = ("() => { for (let i=0;i<6;i++) { const c=document.getElementById('modalClose'); if (c && document.getElementById('modalBg').classList.contains('show')) c.click(); } "
                       "try { __HA_M66__.resetRun(); } catch(e){} try { __HA_M674_ATT__.close('qa'); } catch(e){} "
                       "try { if (window.__HA_M678__) { __HA_M678__.closeVote('qa'); __HA_M678__.hideCard('qa'); } } catch(e){} "
                       "try { __HA_M6713__.close('qa'); } catch(e){} }")


def boot_hud(b, URL, ls, w=384, h=640, speed='0'):
    """HUD(✨ 몽글 칩·🎯 목표 알약)를 숨기지 않고 부팅 — 실제 플레이 화면 그대로 겹침을 잰다."""
    ctx, pg, errs = q.new_page(b, w=w, h=h, ls=ls)
    pg.goto(URL + '?qa_m6714=' + str(int(time.time() * 1000) % 100000), wait_until='load')
    pg.wait_for_timeout(2200)
    pg.evaluate(q.CLEAN_JS)
    pg.wait_for_timeout(400)
    pg.evaluate(CLOSE_MODAL_ONLY_JS)
    pg.wait_for_timeout(300)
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
    m6713 = (PARTS / 'm6713_help_guide.js').read_text(encoding='utf-8')
    m673 = (PARTS / 'm673_patch_notes.js').read_text(encoding='utf-8')
    cssx = (PARTS / 'm3_style_extra.css').read_text(encoding='utf-8')
    m664 = (PARTS / 'm664_preview_gallery.js').read_text(encoding='utf-8')
    m38 = (PARTS / 'm38_extras.js').read_text(encoding='utf-8')
    m61 = (PARTS / 'm61_floors.js').read_text(encoding='utf-8')
    m6710 = (PARTS / 'm6710_fixes.js').read_text(encoding='utf-8')
    m65 = (PARTS / 'm65_fixes.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_7_14_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    idx_bytes = (ROOT / 'index.html').stat().st_size
    v6714 = m673[m673.index("v: 'v6.7.14'"): m673.index("v: 'v6.7.13'")] if "v: 'v6.7.14'" in m673 else ''
    v6713 = m673[m673.index("v: 'v6.7.13'"): m673.index("v: 'v6.7.12'")] if "v: 'v6.7.13'" in m673 else ''
    promo = DATA / 'm677_store_promo_screens.json'
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html and f'BUILD={BUILD}' in bld,
        'm3_boot_build': f"h3DiagSet('build', '{BUILD}')" in ui and f"build: '{BUILD}'" in ui and f"build: '{BUILD}'" in view,
        'm6712_door_tokens': all(t in m6712 for t in ['window.__HA_M6712_DOOR_DRAW__', 'm6714FindEntranceDoor', 'outCell', 'M.entranceDoor = m6714FindEntranceDoor',
                                                      'M.revolvingState', 'm6712DrawStar4Entrance', 'm6712DrawWideFrontDesk', 'm6712RoadmapHtml',
                                                      'M.lastRevolving', 'anchorY']),
        'm6712_door_arch_removed': ('m6712WrapArch' not in m6712) and ("a.o.key === 'arch'" not in m6712) and ("decor('arch')" not in m6712),
        'm3_view_door_hook': ('__HA_M6712_DOOR_DRAW__' in view) and ('o.wdoor === 1' in view) and ("window.__HA_M6712_DOOR_DRAW__({ ctx: ctx, project: project" in view) and ("window.__HA_M6712_DOOR_DRAW__({ ctx: ctx, project: project" in html),
        'no_debug_guide_ring': all(t not in m6712 for t in ['rgba(232,107,88', 'focusTile', 'strokeStyle = \'red\'']),
        'roadmap_dup_removed': ("· ✅ 준비 완료" not in m6712) and ('✅ 준비 완료' not in m6712) and ('✨ 준비 완료' in m6712) and ('m6712-rm-badge ready' in m6712),
        'm6713_layout_avoid': all(t in m6713 for t in ["document.getElementById('m62Hud')", "document.getElementById('m62GoalChip')",
                                                      "document.getElementById('m66Coach')", "document.getElementById('alertStrip')",
                                                      'COL_L', 'layoutHelpBtn', 'consider(document.getElementById(']),
        'm6713_date_badge': ("icoTxt: '1일'" in m6713) and ("badge: 'date'" in m6713) and ('📅' not in m6713) and ('.m6713-ico.date' in m6713) and ('m6713-ico.date' in m6713),
        'm6713_no_storage': all(t not in m6713 for t in ['localStorage', 'sessionStorage', 'saveState', 'newGame', 'restoreSnap']),
        'm6712_no_storage_writes': all(t not in m6712 for t in ['localStorage.setItem', 'sessionStorage']),
        'no_new_save_key': ('ha_m6714' not in html) and ('ha_m6714' not in m6712) and ('ha_m6714' not in m6713) and ('ha_m6714' not in m673),
        'notes_v6714': all(t in v6714 for t in ["v: 'v6.7.14', latest: false", '회전문', '정문', '? 도움말', '몽글', '환영']),
        'no_star4_signs': ('ctx.font' not in m6712) and all(t not in m6712 for t in ["fillText('★★★★", "strokeText('★★★★", '4성급 골드 사인']),
        'no_star4_slot_badge': ('m38-slot-star4' not in m38) and ('m38WrapIntro' not in m38) and ('badge.textContent' not in m38),
        'welcome_tokens': all(t in m6712 for t in ['M6714_WELCOME_MS = 3500', 'm6714ShowStar4Welcome', 'm6714WelcomeTick', 'M.showWelcome', 'M.welcomeState', "tx.indexOf('4성급')", '어서 오세요']),
        'hud1d_fit': all(t in cssx for t in ['.toprow.m61-hud1d .pill', '.toprow.m61-hud1d .stats', '.toprow.m61-hud1e .pill']) and ('m61-hud1d' in m61) and ('m61-hud1e' in m61) and ("tiers = ['m61-hud1c', 'm61-hud1d', 'm61-hud1e']" in m61),
        'guest_card_wording': ('현재 투숙' in m6710) and ('/ 누적 ' in m6710) and ('오늘까지 총 체크인' not in m6710) and ('__HA_M65__.hud' in m6710),
        'guest_pill_current_total': ("'·👥' + total + '/' + chk + '명'" in m65) and ('G.stats.checkins' in m65),
        'help_pill_example': ('26/312' in m6713) and ('현재/누적' in m6713),
        'notes_v6713_latest_false': "v: 'v6.7.13', latest: false" in v6713 and "v: 'v6.7.13', latest: false" in m673,
        'notes_order': m673.index("v: 'v6.7.14'") < m673.index("v: 'v6.7.13'") < m673.index("v: 'v6.7.12'") < m673.index("v: 'v6.7.11'") < m673.index("v: 'v6.7.10'"),
        'notes_no_spoiler': all(s not in v6714 for s in SPOILER),
        'm664_capture_kept': all(t in m664 for t in ['var M664_CAPTURE_BTN_ENABLED = true;', 'm664-capture-btn', "btn.setAttribute('tabindex', '-1')", "btn.setAttribute('aria-hidden', 'true')"]) and 'm664PreviewBtn' in html,
        'promo_untouched': promo.exists() and promo.read_bytes() == (DATA / 'store_promo_screens.json').read_bytes(),
        'flag_false': 'CITY_PUBLIC_ENABLED = false' in html,
        'index_under_3_8m': idx_bytes < 3_800_000,
        'before_index_exists': (DATA / 'm6714_before_index.html').exists() and 'data-build-end="M6.7.13"' in (DATA / 'm6714_before_index.html').read_text(encoding='utf-8'),
        'notes_file': notes_p.exists() and ('M6.7.14' in notes) and ('tests/qa_m6714.py' in notes) and ('m6714_revolving_door_entrance.png' in notes) and ('m6714_help_btn_no_overlap.png' in notes),
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/qa_m6714.py' in readme and 'M6.7.14' in readme and 'm6714_revolving_door_entrance.png' in readme and 'm6714_help_btn_no_overlap.png' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/qa_m6714.py' in roadmap and 'M6.7.14' in roadmap and 'm6714_revolving_door_entrance.png' in roadmap and 'm6714_help_btn_no_overlap.png' in roadmap,
    }
    scan = m663qa.clean_scan()
    (DATA / 'm6714_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 23
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count'], 'index_bytes': idx_bytes}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'index_bytes': idx_bytes, 'clean_scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']}}


# =============================================================================
# 공통: 4성급 대상 호텔 준비 (신규 고시원 스타터 → 50,000원 이적 → 전환)
# =============================================================================
def setup_star4_target(b, URL, ls):
    ctx, pg, errs, info = q.setup_target(b, URL, ls)
    tid = info['targetId']
    up = pg.evaluate("""(tid) => { __HA.G.cash = 60000; __HA_M34__.save(); const s = __HA.G.staff[0].id; const r = __HA_M38__.transfer(s, tid); return { ok: r.ok, upgraded: r.upgraded, cost: r.cost, cash: Math.round(__HA.G.cash) }; }""", tid)
    assert_true(up['ok'] and up['upgraded'] and up['cost'] == 50000, ('S: 4성급 업그레이드 준비', up))
    pg.evaluate("(tid) => { __HA_M34__.switchSlot(tid); }", tid)
    pg.wait_for_timeout(700)
    pg.evaluate("() => { try { __HA_M34__.enterGame(); } catch(e){} }")
    pg.wait_for_timeout(500)
    pg.evaluate(q.CLOSE_ALL_JS)
    pg.wait_for_timeout(300)
    return ctx, pg, errs, info


MEASURE_JS = """() => {
  const G = __HA.G;
  const d = __HA_M6712__.entranceDoor();
  const st = __HA_M6712__.revolvingState();
  const cam = __HA_VIEW3D__.camState();
  const pr = d ? __HA_VIEW3D__.projectToScreen(d.x + 0.5, 0, d.y + 0.5) : null;
  const en = G.entry;
  const er = __HA_VIEW3D__.projectToScreen(en.x + 0.5, 0, en.y + 0.5);
  const last = st.last;
  const doors = [];
  for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) if (G.tiles[y][x].door) doors.push([x, y]);
  const order = __HA_VIEW3D__.drawOrder();
  const du = d ? ('d:' + d.x + ',' + d.y) : '';
  return { door: d, proj: pr, entryProj: er, entry: en, frames: st.frames, last: last, ppu: cam.ppu,
    dx: (last && pr) ? Math.round((last.cx - pr.x) * 100) / 100 : null,
    dy: (last && pr) ? Math.round((last.anchorY - pr.y) * 100) / 100 : null,
    cyOff: (last && pr) ? Math.round((last.cy - pr.y) * 100) / 100 : null,
    distEntry: (last && er) ? Math.round(Math.hypot(last.cx - er.x, last.anchorY - er.y) * 10) / 10 : null,
    star4: __HA_M6712__.star4On(), floor: __HA_M6712__.floorIdx(), doors,
    lobby: G.zones.filter(z => z.type === 'lobby').map(z => [z.x1, z.y1, z.x2, z.y2]),
    stats: { rotateFrames: __HA_M6712__.stats.rotateFrames, errorCount: __HA_M6712__.stats.errorCount },
    drawOrderHasDoor: order.some(o => o.u === du), drawOrderLen: order.length };
}"""


def assert_door_centered(m, dx_exp, dy_exp, label=''):
    d = m['door']
    assert_true(d is not None, ('S1: 정문 타일 탐지', label, m))
    assert_true(d['x'] == dx_exp and d['y'] == dy_exp, ('S1: 정문 타일 좌표', label, d, dx_exp, dy_exp))
    assert_true(d['horiz'] is True and d['source'] == 'lobby', ('S1: 정문 방향·출처', label, d))
    assert_true(m['frames'] > 0 and m['last'] is not None, ('S1: 회전문 렌더 프레임', label, m['frames']))
    assert_true(m['last']['doorX'] == dx_exp and m['last']['doorY'] == dy_exp and m['last']['horiz'] is True, ('S1: 회전문 그려진 타일 = 정문 타일', label, m['last'], d))
    assert_true(abs(m['dx']) <= 0.5, ('S1: 회전문 중심 x 오차 ≤ 0.5px', label, m['dx']))
    assert_true(abs(m['dy']) <= 0.5, ('S1: 회전문 중심 y 오차 ≤ 0.5px', label, m['dy']))
    assert_true(0 <= m['cyOff'] <= 0.08 * m['ppu'] + 0.6, ('S1: 회전문 받침 오프셋(문턱 안쪽)', label, m['cyOff'], m['ppu']))
    assert_true(m['stats']['errorCount'] == 0, ('S1: 회전문 오류 0', label, m['stats']))


# =============================================================================
# S1 — 4성급 회전문 정문 안착 + reload + 일반 호텔 0
# =============================================================================
def scenario_s1_door_entrance(b, URL, report):
    ls = fixture_ls()
    ctx, pg, errs, info = setup_star4_target(b, URL, ls)
    pg.evaluate("() => { __HA_M6712__.resetStats(); __HA_VIEW3D__.setCam({gx: 7.5, gz: 13.6, ppuT: 95, snap: true}); }")
    pg.wait_for_timeout(900)
    pg.evaluate("() => { try { __HA_VIEW3D__.clearFocusFx(); } catch(e){} __HA_M6712__.resetStats(); }")
    pg.wait_for_timeout(400)
    m = pg.evaluate(MEASURE_JS)
    assert_true(m['star4'] is True and m['floor'] == 0, ('S1: 4성급 1F', m['star4'], m['floor']))
    assert_true(m['doors'] == [[7, 13]], ('S1: 대상 호텔 1F 문 타일 = (7,13) 하나', m['doors']))
    assert_door_centered(m, 7, 13, 'base')
    # 입구 도로(G.entry·아치) 자리에 있던 M6.7.12 식 배치가 아니다 — 문과 입구 아치는 8타일 이상 떨어져 있다
    assert_true(m['entry'] == {'x': 7, 'y': 21}, ('S1: 입구 좌표', m['entry']))
    assert_true(m['distEntry'] > m['ppu'] * 2, ('S1: 회전문이 입구 도로(아치) 자리가 아님', m['distEntry'], m['ppu']))
    assert_true(m['drawOrderHasDoor'] is True, ('S1: 문 타일이 depth 목록에 있음', m['drawOrderLen']))
    assert_true(len(errs) == 0, ('S1: 콘솔 오류 0', errs[:4]))

    # reload 후에도 4성급·정문 회전문 유지
    pg.reload(wait_until='load')
    pg.wait_for_timeout(2000)
    pg.evaluate(q.CLEAN_JS); pg.wait_for_timeout(300)
    pg.evaluate(q.CLOSE_ALL_JS); pg.wait_for_timeout(200)
    pg.evaluate("() => { __HA_VIEW3D__.setCam({gx: 7.5, gz: 13.6, ppuT: 95, snap: true}); }")
    pg.wait_for_timeout(700)
    pg.evaluate("() => { try { __HA_VIEW3D__.clearFocusFx(); } catch(e){} __HA_M6712__.resetStats(); }")
    pg.wait_for_timeout(400)
    rl = pg.evaluate(MEASURE_JS)
    assert_true(rl['star4'] is True, ('S1: reload 후 4성급 유지', rl['star4']))
    assert_door_centered(rl, 7, 13, 'reload')
    assert_true(len(errs) == 0, ('S1: reload 후 콘솔 오류 0', errs[:4]))
    report['S1'] = {'base': {k: m[k] for k in ('door', 'dx', 'dy', 'cyOff', 'ppu', 'distEntry', 'frames', 'doors')},
                    'reload': {k: rl[k] for k in ('star4', 'dx', 'dy', 'frames')}}
    print('[S1 OK] 4성급 회전문 정문 안착 — 문(7,13) 중심 오차 dx %.2fpx · dy %.2fpx · 입구 아치와 %.0fpx 떨어짐 · reload 유지' % (m['dx'], m['dy'], m['distEntry']))
    ctx.close()


# =============================================================================
# S2 — 정문 안착 스크린샷(손님 입장 장면) + 깊이 정렬(z-order)
# =============================================================================
def scenario_s2_screenshot_zorder(b, URL, report):
    ls = fixture_ls()
    ctx, pg, errs, info = setup_star4_target(b, URL, ls)
    pg.evaluate("() => { __HA_VIEW3D__.setCam({gx: 7.5, gz: 13.9, ppuT: 95, snap: true}); }")
    pg.wait_for_timeout(700)
    pg.evaluate("() => { try { __HA_VIEW3D__.clearFocusFx(); } catch(e){} }")
    # 이 4성급 호텔(이적 직후 1F 로비만 있는 상태)에는 아직 객실이 없어 자동 스폰되지 않으므로,
    # 입장 손님 1명을 정문 바로 밖에 세워 체크인하러 들어오는 장면을 만든다.
    try:
        pg.click('.spd-btn[data-spd="1"]', timeout=2000)
    except Exception:
        pass
    pg.evaluate("() => { try { __HA.setSpeed(1); } catch(e) {} }")
    gspawn = pg.evaluate("""() => {
      const G = __HA.G;
      const kinds = __HA.GUEST_ROSTER || [];
      const kind = kinds.filter(k => !k.isCritic)[0] || kinds[0];
      if (!kind) return null;
      const g = { id: 'g_' + (++G.seq), kindId: kind.id, kind: kind, x: 7, y: 15.4, path: [], state: 'enter', timer: 0,
        waitSec: 0, patience: 25, satisfaction: 60, paid: 0, roomUid: null, zoneId: null, stayZoneId: null, roomTier: 1, comfort: 0, cleanAtCheckout: 100,
        serviceUid: null, serviceZoneId: null, serviceType: null, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0, hadRoom: false, svcPaid: false,
        bubble: '체크인할게요', bubbleT: 2.2, isGuest: true };
      G.guests.push(g);
      window.__M6714_G__ = g.id;
      return g.id;
    }""")
    assert_true(isinstance(gspawn, str) and gspawn.startswith('g_'), ('S2: 손님 스폰', gspawn))
    # 손님이 정문 바로 앞(남쪽, 회전문 앞)까지 걸어오는 순간을 잡아 멈춘 뒤 촬영
    shot_ok = False
    trace = None
    t0 = time.time()
    while time.time() - t0 < 16:
        tr = pg.evaluate("""(gid) => {
          const g = __HA.G.guests.filter(x => x.id === gid)[0]; if (!g) return null;
          return { x: g.x, y: g.y, state: g.state };
        }""", gspawn)
        if tr:
            trace = tr
            if 13.8 <= tr['y'] <= 14.55:
                break
        pg.wait_for_timeout(45)
    assert_true(trace is not None and 13.5 <= trace['y'] <= 15.0, ('S2: 손님이 정문 앞까지 도착', trace))
    pg.evaluate("() => { try { __HA.setSpeed(0); } catch(e) {} }")
    pg.wait_for_timeout(160)
    pg.evaluate("() => { const t=document.getElementById('toast'); if (t) t.classList.remove('show'); try { __HA_VIEW3D__.clearFocusFx(); } catch(e){} }")
    pg.wait_for_timeout(40)
    pg.screenshot(path=str(SHOTS / 'm6714_revolving_door_entrance.png'))
    shot = SHOTS / 'm6714_revolving_door_entrance.png'
    assert_true(shot.exists() and shot.stat().st_size > 20000, ('S2: 스크린샷 저장', str(shot)))
    tr_now = pg.evaluate("""(gid) => {
      const g = __HA.G.guests.filter(x => x.id === gid)[0];
      const d = __HA_M6712__.entranceDoor();
      const order = __HA_VIEW3D__.drawOrder();
      const di = order.findIndex(o => o.u === ('d:' + d.x + ',' + d.y));
      const ci = order.findIndex(o => o.u === ('c:' + gid));
      return { y: g ? g.y : null, di: di, ci: ci, len: order.length };
    }""", gspawn)
    # 문 앞(남쪽, 문 바로 앞)의 손님은 회전문보다 나중에(화면상 앞) 그려진다
    assert_true(tr_now['di'] >= 0, ('S2: drawOrder 에 문 타일 존재', tr_now))
    assert_true(tr_now['y'] is not None and tr_now['y'] >= 13.5, ('S2: 손님이 문 앞(남쪽)에 있음', tr_now))
    assert_true(tr_now['ci'] > tr_now['di'], ('S2: 문 앞 손님이 회전문보다 앞(나중에 그림)', tr_now))
    # 로비 안쪽(북쪽, y < 문) 직원은 회전문보다 먼저(뒤) 그려진다
    zo = pg.evaluate("""() => {
      const d = __HA_M6712__.entranceDoor();
      const order = __HA_VIEW3D__.drawOrder();
      const di = order.findIndex(o => o.u === ('d:' + d.x + ',' + d.y));
      const res = [];
      for (const s of __HA.G.staff) {
        if ((s.floorId || 0) !== 0) continue;
        const ci = order.findIndex(o => o.u === ('c:' + s.id));
        if (ci >= 0) res.push({ id: s.id, x: s.x, y: s.y, ci: ci, behind: (s.y < d.y) });
      }
      return { di: di, staff: res };
    }""")
    behind = [s for s in zo['staff'] if s['behind']]
    assert_true(len(behind) > 0, ('S2: 로비 안쪽 직원 존재', zo))
    for s in behind:
        assert_true(s['ci'] < zo['di'], ('S2: 로비 안쪽(문 북쪽) 직원은 회전문보다 뒤(먼저 그림)', s, zo['di']))
    assert_true(len(errs) == 0, ('S2: 콘솔 오류 0', errs[:4]))
    report['S2'] = {'guest': gspawn, 'trace': trace, 'now': tr_now, 'staffBehind': behind, 'screenshot': str(shot)}
    print('[S2 OK] 정문 안착 스크린샷 · 문턱 손님 index %d > 문 %d · 안쪽 직원 %d index < 문 %d' % (tr_now['ci'], tr_now['di'], len(behind), zo['di']))
    ctx.close()


# =============================================================================
# S3 — 동/서/북 땅 확장 후에도 회전문이 정문을 따라간다
# =============================================================================
def scenario_s3_expand_follow(b, URL, report):
    ls = fixture_ls()
    ctx, pg, errs, info = setup_star4_target(b, URL, ls)
    pg.evaluate("() => { __HA_VIEW3D__.setCam({gx: 7.5, gz: 13.5, ppuT: 60, snap: true}); }")
    pg.wait_for_timeout(800)
    pg.evaluate("() => { try { __HA_VIEW3D__.clearFocusFx(); } catch(e){} __HA_M6712__.resetStats(); }")
    pg.wait_for_timeout(300)
    base = pg.evaluate(MEASURE_JS)
    assert_door_centered(base, 7, 13, 'before-expand')
    out = {}
    cur = (7, 13)
    for direction, expect_delta in [('east', (0, 0)), ('west', (6, 0)), ('north', (0, 6))]:
        r = pg.evaluate("""(dir) => { __HA.G.cash = 999999; const ok = __HA_M6710__.expand(dir); return { ok, cols: __HA.G.cols, rows: __HA.G.rows, entry: __HA.G.entry }; }""", direction)
        assert_true(r['ok'] is True, ('S3: %s 확장 성공' % direction, r))
        pg.wait_for_timeout(900)
        pg.evaluate("() => { try { __HA_VIEW3D__.clearFocusFx(); } catch(e){} }")
        pg.wait_for_timeout(200)
        m = pg.evaluate(MEASURE_JS)
        exp = (cur[0] + expect_delta[0], cur[1] + expect_delta[1])
        assert_door_centered(m, exp[0], exp[1], direction)
        assert_true(m['entry'] == r['entry'], ('S3: 입구 좌표 동기', direction, m['entry'], r['entry']))
        assert_true(m['drawOrderHasDoor'] is True, ('S3: 확장 후 문 타일 렌더 목록', direction))
        assert_true(len(errs) == 0, ('S3: %s 확장 콘솔 오류 0' % direction, errs[:4]))
        out[direction] = {'door': m['door'], 'dx': m['dx'], 'dy': m['dy'], 'entry': m['entry'], 'frames': m['frames'], 'cols': r['cols'], 'rows': r['rows']}
        cur = exp
        pg.screenshot(path=str(TMP / ('m6714_expand_%s.png' % direction)))
    report['S3'] = {'base': {'door': base['door'], 'dx': base['dx'], 'dy': base['dy']}, 'expands': out}
    print('[S3 OK] 땅 확장 추종 —', json.dumps(out, ensure_ascii=False)[:400])
    ctx.close()


# =============================================================================
# S4 — ? 도움말 버튼 겹침 0건 (실제 HUD: ✨ 몽글 칩 · 🎯 목표 알약 · ⚠ 경고 · 오른쪽 툴바)
# =============================================================================
OVERLAP_JS = """() => {
  const btn = document.getElementById('m6713HelpBtn');
  const r = btn.getBoundingClientRect();
  const br = { l: r.left, t: r.top, r: r.right, b: r.bottom, w: r.width, h: r.height };
  const sels = ['#alertStrip', '#m50AlertPill', '#m62Hud', '#m62FeverChip', '#m62AlbumBtn', '#m62RegChip', '#m62GoalChip',
    '#m66MissionChip', '#m66Coach.show', '#goalChip', '#seasonPill', '#m674RankBtn', '#dayPill', '#moneyPill', '#starPill', '#guestPill',
    '#expandBtn', '#muteBtn', '.speed-group', '.side-tools', '.side-tools .icon-btn', '#m61FloorRail', '#m61FloorRail .m61-rail-btn',
    '#m601DockHead', '#m601RoadmapPill', '#m601DockToggle', '.m63-btn', '#toast.show', '#guidePill.show', '#hireHint.show',
    '#m50AlertPop:not([hidden])', '#m34CtxBar:not([hidden])', '#m43Cancel:not([hidden])', '#m44SelX:not([hidden])', '#m46Bubble', '#m46FoldChip'];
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
  const rectOf = (el) => { if (!el) return null; const q = el.getBoundingClientRect(); return [Math.round(q.left), Math.round(q.top), Math.round(q.width), Math.round(q.height), Math.round(q.bottom)]; };
  const vis = (el) => { if (!el) return false; const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden') return false; const q = el.getBoundingClientRect(); return q.width > 2 && q.height > 2; };
  const vp = document.getElementById('viewport').getBoundingClientRect();
  const hud = document.getElementById('m62Hud'), goal = document.getElementById('m62GoalChip'), coach = document.getElementById('m66Coach');
  const fever = document.getElementById('m62FeverChip');
  return { rect: [Math.round(br.l), Math.round(br.t), Math.round(br.w), Math.round(br.h)], hits,
    inViewport: br.l >= vp.left - 0.5 && br.t >= vp.top - 0.5 && br.r <= vp.right + 0.5 && br.b <= vp.bottom + 0.5,
    inScreen: br.l >= 0 && br.t >= 0 && br.r <= innerWidth + 0.5 && br.b <= innerHeight + 0.5,
    vw: innerWidth, vh: innerHeight, vp: [Math.round(vp.left), Math.round(vp.top), Math.round(vp.right), Math.round(vp.bottom)],
    fontSize: getComputedStyle(btn).fontSize, label: btn.getAttribute('aria-label'),
    hudRect: rectOf(hud), goalRect: rectOf(goal), coachRect: vis(coach) ? rectOf(coach) : null, alertRect: rectOf(document.getElementById('alertStrip')),
    hudVis: vis(hud), goalVis: vis(goal), feverVis: vis(fever), coachVis: vis(coach),
    feverText: fever ? (fever.innerText || '').replace(/\\s+/g, ' ') : '',
    goalText: goal ? (goal.innerText || '').replace(/\\s+/g, ' ') : '' };
}"""


def scenario_s4_help_button(b, URL, report):
    res = {}
    for (w, h) in [(360, 640), (384, 640), (384, 824)]:
        ctx, pg, errs = boot_hud(b, URL, fixture_ls(), w=w, h=h, speed='0')
        pg.wait_for_timeout(500)
        m = pg.evaluate(OVERLAP_JS)
        assert_true(m['hudVis'] is True and m['feverVis'] is True and m['goalVis'] is True, ('S4: 몽글 칩·목표 알약이 실제로 보이는 상태', w, h, m))
        assert_true('몽글' in m['feverText'], ('S4: ✨ 몽글 칩 노출', m['feverText']))
        assert_true(m['rect'][2] >= 44 and m['rect'][2] == m['rect'][3], ('S4: ? 버튼 44px', w, h, m['rect']))
        assert_true(m['inViewport'] and m['inScreen'], ('S4: ? 버튼이 뷰포트/화면 안', w, h, m))
        assert_true(len(m['hits']) == 0, ('S4: 상단 칩·목표 알약·경고 칩·오른쪽 툴바 등 겹침 0건', w, h, m['hits']))
        assert_true(m['rect'][1] >= m['hudRect'][4] - 0.5, ('S4: ? 버튼이 몽글 칩 줄 + 목표 알약 아래', w, h, m['rect'], m['hudRect']))
        assert_true(m['rect'][1] >= m['goalRect'][4] - 0.5, ('S4: ? 버튼이 목표 알약 아래', w, h, m['rect'], m['goalRect']))
        assert_true(m['rect'][1] >= m['alertRect'][4] - 0.5, ('S4: ? 버튼이 ⚠ 경고 칩 아래', w, h, m['rect'], m['alertRect']))
        assert_true('설명서' in (m['label'] or ''), ('S4: 접근성 라벨', m['label']))
        # 코칭 카드가 떠 있으면 그 아래로 내려가 겹침 0
        pg.evaluate("() => { try { __HA_M66__.tick(true); } catch(e){} __HA_M6713__.layoutBtn(); }")
        pg.wait_for_timeout(60)
        mc = pg.evaluate(OVERLAP_JS)
        if mc['coachVis']:
            assert_true(len(mc['hits']) == 0, ('S4: 코칭 카드 표시 중에도 겹침 0건', w, h, mc['hits']))
            assert_true(mc['rect'][1] >= mc['coachRect'][4] - 0.5, ('S4: 코칭 카드 아래로 이동', w, h, mc['rect'], mc['coachRect']))
            assert_true(mc['rect'][1] >= m['rect'][1], ('S4: 코칭 카드 있을 때 아래로 내려감', w, h, mc['rect'], m['rect']))
        # 코칭 카드를 ✕로 모두 닫으면 ? 버튼은 몽글 칩 줄 + 목표 알약 바로 아래로 올라온다
        # (일시정지 상태라 다음 진단 카드가 이어서 뜰 수 있으므로 모두 닫힐 때까지 반복)
        for _ in range(12):
            cv = pg.evaluate("() => { const c = document.getElementById('m66Coach'); if (!c) return false; const cs = getComputedStyle(c); return !!(c.hidden === false && cs.display !== 'none' && c.getBoundingClientRect().height > 2); }")
            if not cv:
                break
            pg.evaluate("() => { const x = document.querySelector('#m66Coach .m66-coach-x'); if (x) x.click(); }")
            pg.wait_for_timeout(380)
        pg.wait_for_timeout(420)
        clean = pg.evaluate(OVERLAP_JS)
        assert_true(clean['coachVis'] is False, ('S4: 코칭 카드 닫힘', w, h, clean['coachRect']))
        assert_true(len(clean['hits']) == 0, ('S4: 칩 줄·목표 알약·경고 칩·툴바와 겹침 0건(클린)', w, h, clean['hits']))
        assert_true(clean['rect'][1] >= clean['hudRect'][4] - 0.5 and clean['rect'][1] <= clean['hudRect'][4] + 14, ('S4: ? 버튼이 목표 알약 바로 아래 여백에 배치', w, h, clean['rect'], clean['hudRect']))
        if (w, h) == (384, 640):
            pg.screenshot(path=str(SHOTS / 'm6714_help_btn_no_overlap.png'))
        # 몽글타임(피버) 활성 + 앨범·단골 칩 3줄 상태(#20616 실기기 화면)에서도 겹침 0
        pg.evaluate("() => { try { __HA.G.m62.feverUntil = __HA.G.gameTime + 60; __HA.G.m62.feverCount = 5; } catch(e) {} }")
        pg.wait_for_timeout(500)
        pg.evaluate("() => { __HA_M6713__.layoutBtn(); }")
        pg.wait_for_timeout(120)
        mf = pg.evaluate(OVERLAP_JS)
        assert_true(mf['feverVis'] is True, ('S4: 몽글타임 활성 칩 표시', w, h, mf['feverText']))
        assert_true(len(mf['hits']) == 0, ('S4: 몽글타임·칩 3개 상태에서도 겹침 0건', w, h, mf['hits']))
        assert_true(mf['rect'][1] >= mf['hudRect'][4] - 0.5, ('S4: 몽글타임 상태에서도 ? 버튼이 몽글 HUD 아래', w, h, mf['rect'], mf['hudRect']))
        assert_true(mf['inViewport'] and mf['inScreen'], ('S4: 몽글타임 상태에서도 화면 안', w, h, mf))
        if (w, h) == (384, 640):
            pg.screenshot(path=str(TMP / 'm6714_help_btn_fever.png'))
        # 몽글 HUD·코칭 카드가 없는 상태에서 ⚠ 경고 칩이 2줄로 늘면 ? 버튼이 경고 칩 아래로 내려간다
        m2 = pg.evaluate("""(prevTop) => {
          const hud = document.getElementById('m62Hud'); const prevDisp = hud.style.display; hud.style.display = 'none';
          try { __HA_M66__.resetRun(); } catch(e) {}
          __HA_M6713__.layoutBtn();
          const b0 = document.getElementById('m6713HelpBtn').getBoundingClientRect();
          const baseTop = Math.round(b0.top);
          const s = document.getElementById('alertStrip');
          for (let i = 0; i < 4; i++) { const d = document.createElement('div'); d.className = 'alert-badge m601-chip m601-quest-chip'; d.textContent = '🍂 가을 손님 5팀 +300원 ' + (i + 1); s.appendChild(d); }
          const sr = s.getBoundingClientRect(); __HA_M6713__.layoutBtn();
          const b = document.getElementById('m6713HelpBtn').getBoundingClientRect();
          const ox = Math.min(b.right, sr.right) - Math.max(b.left, sr.left), oy = Math.min(b.bottom, sr.bottom) - Math.max(b.top, sr.top);
          const out = { rect: [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)], baseTop: baseTop, stripH: Math.round(sr.height), overlapStrip: (ox > 0.5 && oy > 0.5) };
          s.querySelectorAll('.m601-chip').forEach(e => e.remove()); hud.style.display = prevDisp; __HA_M6713__.layoutBtn();
          return out;
        }""", m['rect'][1])
        assert_true(m2['stripH'] > 30, ('S4: 경고 칩 2줄 확장 재현', w, h, m2['stripH']))
        assert_true(m2['overlapStrip'] is False, ('S4: 경고 칩 2줄일 때 겹침 0', w, h, m2))
        assert_true(m2['rect'][1] > m2['baseTop'], ('S4: 경고 칩 2줄이면 ? 버튼이 경고 칩 아래로 이동', w, h, m2))
        assert_true(m2['rect'][1] + m2['rect'][3] <= m['vp'][3], ('S4: 이동 후에도 뷰포트 안', w, h, m2, m['vp']))
        assert_true(len(errs) == 0, ('S4: 콘솔 오류 0', w, h, errs[:4]))
        res[f'{w}x{h}'] = {'rect': m['rect'], 'hits': 0, 'hudRect': m['hudRect'], 'goalRect': m['goalRect'], 'alertRect': m['alertRect'],
                            'coachRect': mc['coachRect'], 'coachRectAfter': mc['rect'], 'cleanRect': clean['rect'], 'cleanHudRect': clean['hudRect'],
                            'feverRect': mf['rect'], 'feverHudRect': mf['hudRect'], 'wrappedRect': m2['rect'], 'stripH': m2['stripH']}
        ctx.close()
    shot = SHOTS / 'm6714_help_btn_no_overlap.png'
    assert_true(shot.exists() and shot.stat().st_size > 20000, ('S4: 스크린샷', str(shot)))
    report['S4'] = res
    print('[S4 OK] ? 버튼 겹침 0건 —', json.dumps({k: v['rect'] for k, v in res.items()}, ensure_ascii=False))


# =============================================================================
# S5 — 설명서 날짜 배지(1일) · 열기/닫기 · 로드맵 6단계 중복 문구 정리
# =============================================================================
def scenario_s5_modal_and_roadmap(b, URL, report):
    ctx, pg, errs = boot_hud(b, URL, fixture_ls(), w=384, h=640, speed='0')
    pg.wait_for_timeout(300)
    pg.click('#m6713HelpBtn')
    pg.wait_for_timeout(400)
    st = pg.evaluate("""() => {
      const m = document.getElementById('m6713HelpModal');
      const badge = m.querySelector('[data-m6713item="top-1"] .m6713-ico');
      const it = m.querySelector('[data-m6713item="top-1"]');
      return Object.assign({}, __HA_M6713__.state(), {
        badgeText: badge ? badge.innerText.trim() : null, badgeCls: badge ? badge.className : null,
        badgeFont: badge ? getComputedStyle(badge).fontSize : null, firstItem: it ? it.innerText.replace(/\\s+/g, ' ') : '',
        hasCalEmoji: (m.innerText || '').indexOf('📅') !== -1, hasJuly: /July/i.test(m.innerText || ''),
        text: m.innerText });
    }""")
    assert_true(st['open'] is True and st['hidden'] is False, ('S5: ? 버튼 클릭 → 설명서 열림', st['open'], st['hidden']))
    assert_true(st['items'] == 30 and st['sections'] == ['top', 'side', 'bottom', 'special'], ('S5: 섹션 4 / 항목 30 유지', st['items'], st['sections']))
    assert_true(st['badgeText'] == '1일' and 'date' in (st['badgeCls'] or ''), ('S5: 날짜 항목 커스텀 1일 배지', st['badgeText'], st['badgeCls']))
    assert_true(st['hasCalEmoji'] is False and st['hasJuly'] is False, ('S5: 📅 이모지/July 17 없음', st['hasCalEmoji'], st['hasJuly']))
    assert_true('날짜 · 시간' in st['firstItem'], ('S5: 날짜 · 시간 항목 유지', st['firstItem'][:80]))
    pg.screenshot(path=str(TMP / 'm6714_help_modal_date_badge.png'))
    pg.click('#m6713HelpClose'); pg.wait_for_timeout(250)
    c1 = pg.evaluate("() => ({ open: __HA_M6713__.isOpen, by: __HA_M6713__.state().lastCloseBy })")
    assert_true(c1['open'] is False and c1['by'] == 'button', ('S5: [닫기] 정상', c1))
    pg.click('#m6713HelpBtn'); pg.wait_for_timeout(250)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(250)
    c2 = pg.evaluate("() => ({ open: __HA_M6713__.isOpen, by: __HA_M6713__.state().lastCloseBy })")
    assert_true(c2['open'] is False and c2['by'] == 'escape', ('S5: Escape 정상', c2))
    # 로드맵 6단계 '✨ 준비 완료' 중복 문구 정리
    def row6(cash):
        return pg.evaluate("""(cash) => {
          if (cash !== null) __HA.G.cash = cash;
          const html = __HA_M6712__.roadmapHtml();
          const div = document.createElement('div'); div.innerHTML = html;
          const r6 = div.querySelector('[data-m6712stage="6"]');
          const badge = r6 ? r6.querySelector('.m6712-rm-badge') : null;
          const prog = r6 ? r6.querySelector('#m6712Rm6Prog') : null;
          const txt = r6 ? r6.innerText.replace(/\\s+/g, ' ') : '';
          return { cls: r6 ? r6.className : '', badge: badge ? badge.textContent : '', prog: prog ? prog.textContent : '', text: txt,
            readyCount: (txt.match(/준비 완료/g) || []).length };
        }""", cash)
    r50 = row6(50000)
    assert_true('ready' in r50['cls'] and r50['badge'] == '✨ 준비 완료', ('S5: 50,000원 → ✨ 준비 완료 배지', r50))
    assert_true(r50['readyCount'] == 1, ('S5: 6단계 본문·배지 준비 완료 중복 0 (1회만)', r50))
    assert_true('✅ 준비 완료' not in r50['text'], ('S5: 본문 ✅ 준비 완료 제거', r50['text']))
    assert_true('보유 50,000원 / 50,000원' in r50['prog'] and '부족' not in r50['prog'], ('S5: 6단계 진행 문구', r50['prog']))
    r49 = row6(49999)
    assert_true('now' in r49['cls'] and r49['badge'] == '🔥 진행 중' and '원 부족' in r49['text'], ('S5: 49,999원 → 🔥 진행 중 · 부족액', r49))
    assert_true('준비 완료' not in r49['text'], ('S5: 부족 시 준비 완료 없음', r49['text']))
    # 실제 모달에서도 확인
    pg.evaluate("() => { __HA.G.cash = 50000; __HA_M6712__.openRoadmap(); }")
    pg.wait_for_timeout(350)
    live = pg.evaluate("""() => { const b = document.getElementById('modalBody'); const r6 = b.querySelector('[data-m6712stage="6"]');
      return { open: document.getElementById('modalBg').classList.contains('show'), title: document.getElementById('modalTitle').textContent,
        text: r6 ? r6.innerText.replace(/\\s+/g, ' ') : '', badge: r6 && r6.querySelector('.m6712-rm-badge') ? r6.querySelector('.m6712-rm-badge').textContent : '' }; }""")
    assert_true(live['open'] is True and live['badge'] == '✨ 준비 완료' and (live['text'].count('준비 완료')) == 1, ('S5: 실제 로드맵 모달 6단계', live))
    pg.screenshot(path=str(TMP / 'm6714_roadmap_ready.png'))
    assert_true(len(errs) == 0, ('S5: 콘솔 오류 0', errs[:4]))
    report['S5'] = {'badge': st['badgeText'], 'badgeCls': st['badgeCls'], 'road50': r50, 'road49': r49, 'live': live}
    print('[S5 OK] 날짜 배지 1일 · 모달 열기/닫기 정상 · 로드맵 6단계 준비 완료 1회만')
    ctx.close()


# =============================================================================
# S6 — 일반(4성급 아님) 호텔은 회전문 0 · 입구 아치 기본 유지
# =============================================================================
def scenario_s6_normal_hotel(b, URL, report):
    ctx, pg, errs = q.boot_game(b, URL, fixture_ls(), w=384, h=640, speed='0')
    pg.wait_for_timeout(500)
    n = pg.evaluate("""() => { const st = __HA_M6712__.revolvingState(); return { star4: __HA_M6712__.star4On(), frames: st.frames, last: st.last,
      door: __HA_M6712__.entranceDoor(), rotate: __HA_M6712__.stats.rotateFrames, errors: __HA_M6712__.stats.errorCount }; }""")
    assert_true(n['star4'] is False and n['frames'] == 0 and n['last'] is None, ('S6: 일반 호텔 회전문 0', n))
    assert_true(n['errors'] == 0 and len(errs) == 0, ('S6: 일반 호텔 오류 0', n, errs[:3]))
    ws = pg.evaluate("() => __HA_M6712__.welcomeState()")
    assert_true(ws['welcomes'] == 0 and ws['visible'] is False, ('S6: 일반 호텔 4성급 환영 안내 0', ws))
    report['S6'] = n
    print('[S6 OK] 일반 호텔은 회전문 0 · 정문 탐지 결과만 계산', json.dumps(n['door'], ensure_ascii=False))
    ctx.close()


# =============================================================================
# S7 — 4성급 상시 라벨 0 · 입장할 때 한 번만 환영 안내(3.5초 뒤 자동 닫힘) (#20584)
# =============================================================================
VISIBLE_STAR4_JS = """() => {
  const out = [];
  for (const el of document.querySelectorAll('body *')) {
    if (el.children.length) continue;
    const t = (el.textContent || '').trim();
    if (!t || t.indexOf('4성급') === -1) continue;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    let op = 1, anc = el;
    while (anc && anc.nodeType === 1) { const acs = getComputedStyle(anc); if (acs.display === 'none' || acs.visibility === 'hidden') { op = 0; break; } op *= parseFloat(acs.opacity || '1'); anc = anc.parentElement; }
    if (op < 0.05) continue;
    if (el.closest('[hidden]')) continue;
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) continue;
    if (r.bottom < 1 || r.top > innerHeight - 1 || r.right < 1 || r.left > innerWidth - 1) continue;
    out.push({ id: el.id || '', cls: String(el.className || '').slice(0, 40), text: t.slice(0, 70), rect: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)] });
  }
  return out;
}"""


def scenario_s7_star4_welcome(b, URL, report):
    ls = fixture_ls()
    ctx, pg, errs, info = setup_star4_target(b, URL, ls)
    # 1) 이적 후 4성급 호텔 첫 입장 → 환영 안내 1회
    w = pg.evaluate("() => __HA_M6712__.welcomeState()")
    name = pg.evaluate("() => (__HA_M34__.activeSlot() || {}).name || ''")
    assert_true(w['visible'] is True and w['welcomes'] == 1, ('S7: 4성급 호텔 입장 → 환영 안내 1회', w))
    assert_true('4성급' in w['toastText'] and '어서 오세요' in w['toastText'] and (not name or name in w['toastText']), ('S7: 환영 안내 문구', w['toastText'], name))
    assert_true(2500 <= w['ms'] <= 4500, ('S7: 자동 닫힘 3~4초', w['ms']))
    t0 = w['last']['at']
    hidden = None
    for _ in range(60):
        pg.wait_for_timeout(120)
        w2 = pg.evaluate("() => __HA_M6712__.welcomeState()")
        if not w2['visible']:
            hidden = w2
            break
    assert_true(hidden is not None, ('S7: 환영 안내가 자동으로 닫힘', w))
    dur = pg.evaluate("() => Date.now()") - t0
    assert_true(2600 <= dur <= 5200, ('S7: 환영 안내 표시 시간 3~4초대', dur))
    pg.wait_for_timeout(1300)
    w3 = pg.evaluate("() => __HA_M6712__.welcomeState()")
    assert_true(w3['welcomes'] == 1 and w3['visible'] is False, ('S7: 머무는 동안 재표시 없음(1회만)', w3))
    # 2) 평소 플레이 화면에 4성급 라벨 0건
    vis = pg.evaluate(VISIBLE_STAR4_JS)
    assert_true(len(vis) == 0, ('S7: 플레이 화면에 보이는 4성급 라벨 0건', vis))
    # 3) 타이틀 → 다시 입장하면 한 번 더
    pg.evaluate("() => { __HA_M34__.showIntro(); }")
    pg.wait_for_timeout(600)
    pg.evaluate("() => { __HA_M34__.enterGame(); }")
    shown = None
    for _ in range(15):
        pg.wait_for_timeout(120)
        ws = pg.evaluate("() => __HA_M6712__.welcomeState()")
        if ws['visible']:
            shown = ws
            break
    assert_true(shown is not None and shown['welcomes'] == 2, ('S7: 타이틀에서 재입장 → 환영 안내 다시 1회', shown))
    # 4) reload(재접속) → 다시 입장하면 한 번 더
    pg.reload(wait_until='load')
    pg.wait_for_timeout(2200)
    pg.evaluate(q.CLEAN_JS)
    pg.wait_for_timeout(200)
    shown2 = None
    for _ in range(18):
        pg.wait_for_timeout(120)
        ws = pg.evaluate("() => __HA_M6712__.welcomeState()")
        if ws['visible']:
            shown2 = ws
            break
    assert_true(shown2 is not None and shown2['welcomes'] == 1 and '4성급' in shown2['toastText'], ('S7: 재접속/호텔 진입 → 환영 안내 1회', shown2))
    # 닫힌 뒤에도 화면에 4성급 라벨 0건
    for _ in range(50):
        pg.wait_for_timeout(120)
        if not pg.evaluate("() => __HA_M6712__.welcomeState().visible"):
            break
    pg.wait_for_timeout(500)
    vis2 = pg.evaluate(VISIBLE_STAR4_JS)
    assert_true(len(vis2) == 0, ('S7: 재접속 후에도 상시 4성급 라벨 0건', vis2))
    assert_true(len(errs) == 0, ('S7: 콘솔 오류 0', errs[:4]))
    report['S7'] = {'welcomeText': w['toastText'], 'welcomes': w['welcomes'], 'durationMs': dur, 'reEnter': shown['welcomes'], 'afterReload': shown2['welcomes'], 'visibleLabels': len(vis) + len(vis2)}
    print('[S7 OK] 4성급 상시 라벨 0 · 입장 시 1회 환영 토스트(%dms) 자동 닫힘 · 재입장/재접속 1회씩' % dur)
    ctx.close()


# =============================================================================
# S8 — 맨 윗줄 알약 잘림 0건(5자리 금액 · ⏳대기 팀) · 누적 투숙객(체크인) 카드 (#20616)
# =============================================================================
TOP_JS = """() => {
  const toprow = document.querySelector('.toprow'), stats = document.querySelector('.toprow .stats');
  const sr = stats.getBoundingClientRect();
  const pills = [...stats.querySelectorAll('.pill')].map(p => { const r = p.getBoundingClientRect(); return { id: p.id, t: (p.innerText || '').replace(/\\s+/g, ' ').trim(), l: Math.round(r.left * 10) / 10, r: Math.round(r.right * 10) / 10, sw: p.scrollWidth, cw: p.clientWidth }; });
  const eb = document.getElementById('expandBtn').getBoundingClientRect();
  return { cls: toprow.className, vw: innerWidth, statsL: Math.round(sr.left * 10) / 10, statsR: Math.round(sr.right * 10) / 10, statsCw: stats.clientWidth, statsSw: stats.scrollWidth, expandL: Math.round(eb.left * 10) / 10, pills };
}"""


def scenario_s8_topbar_fit(b, URL, report):
    res = {}
    for (w, h) in [(360, 640), (384, 640), (384, 824)]:
        ctx, pg, errs = boot_hud(b, URL, fixture_ls(), w=w, h=h, speed='0')
        pg.wait_for_timeout(300)
        for _ in range(12):
            cv = pg.evaluate("() => { const c = document.getElementById('m66Coach'); if (!c) return false; const cs = getComputedStyle(c); return !!(c.hidden === false && cs.display !== 'none' && c.getBoundingClientRect().height > 2); }")
            if not cv:
                break
            pg.evaluate("() => { const x = document.querySelector('#m66Coach .m66-coach-x'); if (x) x.click(); }")
            pg.wait_for_timeout(360)
        # 실기기 #20616 상태 재현: 5자리 금액(14,867) · 21일차 · ⏳대기 팀 포함
        pg.evaluate("() => { __HA.G.cash = 14867; __HA.G.day = 21; }")
        pg.wait_for_timeout(500)
        t1 = pg.evaluate(TOP_JS)
        for p in t1['pills']:
            assert_true(p['sw'] <= p['cw'] + 1, ('S8: 알약 내용 잘림 0', w, p))
        assert_true(t1['statsSw'] <= t1['statsCw'] + 1, ('S8: 맨 윗줄 넘침 0 (stats)', w, t1))
        gp = [p for p in t1['pills'] if p['id'] == 'guestPill'][0]
        assert_true(gp['r'] <= t1['expandL'] - 1, ('S8: 손님 알약이 지도 버튼에 안 가림', w, gp, t1['expandL']))
        assert_true(gp['r'] <= t1['statsR'] + 0.5, ('S8: 손님 알약 오른쪽 잘림 0', w, gp, t1['statsR']))
        assert_true('14,867' in [p for p in t1['pills'] if p['id'] == 'moneyPill'][0]['t'], ('S8: 5자리 금액 표기', w, t1['pills']))
        assert_true('팀' in gp['t'] and gp['t'].endswith('팀'), ('S8: ⏳대기 팀까지 끝까지 표기', w, gp['t']))
        assert_true(re.search(r'👥\d+/[0-9,]+명', gp['t']) is not None, ('S8: 상단 알약 👥현재/누적 표기 (#20649)', w, gp['t']))
        # 더 큰 금액(7자리)도 잘림 0
        pg.evaluate("() => { __HA.G.cash = 1234567; }")
        pg.wait_for_timeout(500)
        t2 = pg.evaluate(TOP_JS)
        assert_true(t2['statsSw'] <= t2['statsCw'] + 1, ('S8: 7자리 금액도 윗줄 넘침 0', w, t2))
        gp2 = [p for p in t2['pills'] if p['id'] == 'guestPill'][0]
        assert_true(gp2['r'] <= t2['expandL'] - 1 and gp2['r'] <= t2['statsR'] + 0.5, ('S8: 7자리 금액에서도 손님 알약 안 가림', w, gp2, t2))
        for p in t2['pills']:
            assert_true(p['sw'] <= p['cw'] + 1, ('S8: 7자리에서도 알약 내용 잘림 0', w, p))
        # 손님 알약 탭 → 정보 카드에 '누적 투숙객(체크인) N명' 선명하게
        pg.evaluate("() => { const g = document.getElementById('guestPill'); const r = g.getBoundingClientRect(); g.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, clientX: r.left + 8, clientY: r.top + 8 })); }")
        pg.wait_for_timeout(300)
        card = pg.evaluate("""() => {
          const w = document.getElementById('m6710InfoWrap'), c = document.getElementById('m6710InfoCard');
          if (!w || !c) return null;
          const lines = [...c.querySelectorAll('.m6710i-line')].map(e => ({ t: e.innerText.replace(/\\s+/g, ' ').trim(), sw: e.scrollWidth, cw: e.clientWidth, fs: getComputedStyle(e).fontSize }));
          const r = c.getBoundingClientRect();
          return { open: !w.hidden, rect: [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)], lines, vw: innerWidth, vh: innerHeight };
        }""")
        assert_true(card is not None and card['open'] is True, ('S8: 손님 알약 탭 → 정보 카드', w, card))
        ll = [l for l in card['lines'] if '현재 투숙' in l['t'] and '누적' in l['t'] and '대기' in l['t']]
        assert_true(len(ll) == 1, ('S8: 카드 한글 설명 줄', w, card['lines']))
        assert_true(re.search(r'객실 \d+/\d+ · 현재 투숙 \d+명 / 누적 [0-9,]+명 · 대기 \d+팀', ll[0]['t']) is not None, ('S8: 카드 문구 (객실 X/Y · 현재 투숙 N명 / 누적 M명 · 대기 K팀)', ll[0]['t']))
        assert_true(ll[0]['sw'] <= ll[0]['cw'] + 1, ('S8: 카드 줄 가로 잘림 0', ll[0]))
        assert_true(card['rect'][0] >= 0 and card['rect'][2] <= w and card['rect'][3] <= h, ('S8: 카드 화면 안', w, card['rect']))
        if (w, h) == (360, 640):
            pg.screenshot(path=str(TMP / 'm6714_topbar_360.png'), clip={'x': 0, 'y': 0, 'width': w, 'height': 110})
            pg.screenshot(path=str(TMP / 'm6714_guest_card_360.png'))
        assert_true(len(errs) == 0, ('S8: 콘솔 오류 0', w, h, errs[:4]))
        res[f'{w}x{h}'] = {'cls': t1['cls'], 'statsSwCw': [t1['statsSw'], t1['statsCw']], 'guestRight': gp['r'], 'expandL': t1['expandL'], 'statsR': t1['statsR'],
                            'money7': {'statsSwCw': [t2['statsSw'], t2['statsCw']], 'guestRight': gp2['r']}, 'cardLine': ll[0]['t']}
        ctx.close()
    report['S8'] = res
    print('[S8 OK] 맨 윗줄 알약 잘림 0건 —', json.dumps({k: {'cls': v['cls'], 'guest': v['guestRight'], 'expandL': v['expandL']} for k, v in res.items()}, ensure_ascii=False))


# =============================================================================
# S9 — ? 설명서 상단 알약 예시가 새 표기(현재/누적)로 정리 (#20649)
# =============================================================================
def scenario_s9_help_pill_example(b, URL, report):
    ctx, pg, errs = boot_hud(b, URL, fixture_ls(), w=384, h=640, speed='0')
    pg.wait_for_timeout(250)
    pg.click('#m6713HelpBtn')
    pg.wait_for_timeout(350)
    it = pg.evaluate("""() => {
      const m = document.getElementById('m6713HelpModal');
      const els = [...m.querySelectorAll('[data-m6713item]')];
      const rows = els.map(e => e.innerText.replace(/\\s+/g, ' ').trim());
      const hit = rows.filter(t => t.indexOf('객실 · 투숙객') !== -1);
      return { hit: hit, total: rows.length, open: __HA_M6713__.isOpen };
    }""")
    assert_true(it['open'] is True and it['total'] == 30, ('S9: 설명서 30항목', it['total']))
    assert_true(len(it['hit']) == 1 and '현재/누적' in it['hit'][0] and '26/312' in it['hit'][0], ('S9: 설명서 상단 알약 예시 현재/누적', it['hit']))
    assert_true('호텔에 있는 손님 수' not in it['hit'][0], ('S9: 옛 설명 문구 제거', it['hit']))
    assert_true(len(errs) == 0, ('S9: 콘솔 오류 0', errs[:4]))
    report['S9'] = {'row': it['hit'][0], 'total': it['total']}
    print('[S9 OK] 설명서 상단 알약 예시 현재/누적 — ' + it['hit'][0][:60])
    ctx.close()


def main():
    report = {'build': BUILD, 'at': datetime.datetime.now().isoformat(timespec='seconds')}
    scenario_s0_static(report)
    srv, port = q.server(ROOT)
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        scenario_s1_door_entrance(b, URL, report)
        scenario_s2_screenshot_zorder(b, URL, report)
        scenario_s3_expand_follow(b, URL, report)
        scenario_s4_help_button(b, URL, report)
        scenario_s5_modal_and_roadmap(b, URL, report)
        scenario_s6_normal_hotel(b, URL, report)
        scenario_s7_star4_welcome(b, URL, report)
        scenario_s8_topbar_fit(b, URL, report)
        scenario_s9_help_pill_example(b, URL, report)
        b.close()
    srv.shutdown()
    (DATA / 'm6714_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('[ALL PASS] M6.7.14 QA S0~S9')


if __name__ == '__main__':
    main()
