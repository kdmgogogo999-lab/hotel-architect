#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.15 QA — 「나홀로 호텔 키우기」 ♨️ 귀여운 3D 스파 테라피스트 + 스파 문 자동 복구 + ? 버튼 겹침 수정

  기획 #20808 "근데 스파는 직원없어?" · #20824 "응 넣어줘 귀여운애로3d로 모션자연스러운애로 해줘"
  기획 #20836 "스파 입구 문 누락 확인 + 새로 짓는 스파는 항상 복도 쪽에 문이 자동으로 열리게 검증"
  기획 #20836 "? 버튼과 알림 카드 겹침 수정 + qa_m6715 에 겹침 0건 단언 추가"

  S0  정적: BUILD=M6.7.15 · m6715 스파 테라피스트(역할/아틀라스 webp/72프레임) · m6713 코칭카드 겹침 방지 토큰 ·
      m673 v6.7.15 최신 · CITY_PUBLIC_ENABLED=false · #m664PreviewBtn 유지 · 홍보 JSON 무변경 · 새 저장 키 0 ·
      index < 3,800,000B · 클린 스캔 0 · 아틀라스 프레임 픽셀 변화(걷기 2 · 케어 6) · 문서
  S1  새 스파 건설: 프리셋(4F 스파 + 2F 바) 항상 복도 쪽 출입문 자동 생성 · valid · 문 타일 = 구역 경계·복도 인접
  S2  [직원] 목록: 스파 없음 → 잠김 카드(스파 완료 시 열림) · 스파 완공 → 스파 테라피스트 노출·고용 성공 ·
      4F 스파 안 정상 위치(canWalk) · 3D 프레임 로드·블릿 성공(깨진 이미지 0) · 스크린샷 m6715_staff_hire_spa.png
  S3  스파 이용 완료 훅: 수익 +20%(100→20, 최소 1원) · 만족도 +4 · 케어 모션 시작 · 걷기 w0/w1 + 케어 c0..c5
      실제 프레임 변화 · 스팀/하트 이펙트 · 제자리 복귀 · 스크린샷 m6715_spa_therapist_in_spa.png
  S4  테라피스트 없음/다른 층 → 스파 수익 보너스 0 · 만족도 보너스 0 · 케어 0 (스파 미보유·고용 0 호텔 영향 0)
  S5  저장/reload: 테라피스트·스파 문·구역 valid 유지 · hireCounts 보존 · 케어 잔여 상태 0 · 오류 0
  S6  문 없는 기존 세이브: ⚠ 경고 + 원클릭 [🚪 문 자동 달기] 동작 · 재부팅 시 문 없는 구역 자동 복구(added≥1) ·
      reload 후 스파 valid
  S7  ? 도움말 버튼: 코칭 알림 카드가 떠 있을 때(360×640 · 384×640 · 384×824) 겹침 0건 · 카드 깜빡임(숨김→표시
      60ms)에도 즉시 아래로 이동 · HUD/알림/미션칩/툴바 겹침 0 · 화면 밖 0
  S8  스크린샷 2장 존재·크기 · 아틀라스 파일 webp · 최종 요약
"""
import os, sys, json, time, datetime, re, hashlib
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.insert(0, '/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright
from PIL import Image  # noqa: E402

PROJ = Path('/workspace/hotel-architect-project')
ROOT = Path('/workspace/mini-apps/hotel-tycoon')
DATA = PROJ / 'data'
SHOTS = PROJ / 'screenshots'
PARTS = PROJ / 'm2_parts'
TMP = SHOTS / '_m6715_tmp'
TMP.mkdir(parents=True, exist_ok=True)
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.7.16'

sys.path.insert(0, str(PROJ / 'tests'))
import m663_store_rc_qa as m663qa
import qa_m6712 as q

SHOT_IN_SPA = SHOTS / 'm6715_spa_therapist_in_spa.png'
SHOT_HIRE = SHOTS / 'm6715_staff_hire_spa.png'
ATLAS = ROOT / 'm6715_spa_therapist.webp'
ATLAS_META = PROJ / 'm6715_spa_therapist_meta.json'


def assert_true(cond, msg, extra=None):
    if not cond:
        raise AssertionError(json.dumps([msg, extra], ensure_ascii=False, default=str)[:2600])


def fixture_ls():
    return json.loads((DATA / 'm6711_fixture.json').read_text(encoding='utf-8'))['ls']


STAMP_ATT_JS = ("() => { try { for (let k=0;k<8;k++){ const s=__HA_M674_ATT__.state(); if (s.day>=7 || s.drawReady) break; "
                "const r=__HA_M674_ATT__.applyStamp(s.day+1); if (!r || !r.ok) break; } } catch(e){} "
                "try { __HA_M674_ATT__.close('qa'); } catch(e){} "
                "try { if (window.__HA_M678__) { __HA_M678__.closeVote('qa'); __HA_M678__.hideCard('qa'); } } catch(e){} }")

CLOSE_MODALS_JS = ("() => { for (let i=0;i<6;i++) { const c=document.getElementById('modalClose'); "
                   "if (c && document.getElementById('modalBg').classList.contains('show')) c.click(); } "
                   "try { __HA_M674_ATT__.close('qa'); } catch(e){} "
                   "try { if (window.__HA_M678__) { __HA_M678__.closeVote('qa'); __HA_M678__.hideCard('qa'); } } catch(e){} "
                   "try { __HA_M6713__.close('qa'); } catch(e){} }")


def boot_fresh(b, URL, w=384, h=824, speed='0'):
    ctx, pg, errs = q.new_page(b, w=w, h=h, ls=None)
    pg.goto(URL + '?qa_m6715=' + str(int(time.time() * 1000) % 100000), wait_until='load')
    pg.wait_for_timeout(2400)
    pg.evaluate(q.CLEAN_JS)
    pg.wait_for_timeout(400)
    pg.evaluate(STAMP_ATT_JS)
    pg.wait_for_timeout(250)
    pg.evaluate(CLOSE_MODALS_JS)
    pg.wait_for_timeout(250)
    try:
        pg.click('.spd-btn[data-spd="%s"]' % speed, timeout=1500)
    except Exception:
        pass
    pg.wait_for_timeout(200)
    return ctx, pg, errs


# ---------------------------------------------------------------------------
# S0 — 정적 검사
# ---------------------------------------------------------------------------
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    ui = (PARTS / 'm3_ui_extra.js').read_text(encoding='utf-8')
    view = (PARTS / 'm3_view.js').read_text(encoding='utf-8')
    m64 = (PARTS / 'm64_quests_and_topfloors.js').read_text(encoding='utf-8')
    m40 = (PARTS / 'm40_extras.js').read_text(encoding='utf-8')
    m41 = (PARTS / 'm41_extras.js').read_text(encoding='utf-8')
    m63 = (PARTS / 'm63_simple_ux.js').read_text(encoding='utf-8')
    m61 = (PARTS / 'm61_floors.js').read_text(encoding='utf-8')
    m6713 = (PARTS / 'm6713_help_guide.js').read_text(encoding='utf-8')
    m6715 = (PARTS / 'm6715_spa_therapist.js').read_text(encoding='utf-8')
    m673 = (PARTS / 'm673_patch_notes.js').read_text(encoding='utf-8')
    m661 = (PARTS / 'm661_visuals.js').read_text(encoding='utf-8')
    m664 = (PARTS / 'm664_preview_gallery.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_7_15_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    idx_bytes = (ROOT / 'index.html').stat().st_size
    v6715 = m673[m673.index("v: 'v6.7.15'"): m673.index("v: 'v6.7.14'")] if "v: 'v6.7.15'" in m673 else ''
    v6714 = m673[m673.index("v: 'v6.7.14'"): m673.index("v: 'v6.7.13'")] if "v: 'v6.7.14'" in m673 else ''
    promo = DATA / 'm677_store_promo_screens.json'
    meta = json.loads(ATLAS_META.read_text(encoding='utf-8')) if ATLAS_META.exists() else {'frames': {}}
    names = list(meta.get('frames', {}).keys())
    want = ['spt:%d' % d for d in range(8)] + ['spt:%d:w0' % d for d in range(8)] + ['spt:%d:w1' % d for d in range(8)] + \
           ['spt:%d:c%d' % (d, i) for d in range(8) for i in range(6)]
    frames_ok = all(n in meta.get('frames', {}) for n in want) and len(names) == 72
    # 아틀라스 프레임 픽셀 변화 (걷기 2 · 케어 6) + 파일 webp
    pixel_ok = False
    pixel_info = {}
    atlas_bytes = 0
    if ATLAS.exists():
        atlas_bytes = ATLAS.stat().st_size
        im = Image.open(ATLAS).convert('RGBA')

        def crop_hash(name):
            a, fx, fy, w, h, ax, ay = meta['frames'][name]
            c = im.crop((fx, fy, fx + w, fy + h)).tobytes()
            return hashlib.md5(c).hexdigest()[:10]
        hs = {n: crop_hash('spt:2:' + n) if n != 'idle' else crop_hash('spt:2') for n in ['idle', 'w0', 'w1', 'c0', 'c1', 'c2', 'c3', 'c4', 'c5']}
        pixel_info = hs
        distinct_care = len(set(hs['c%d' % i] for i in range(6)))
        pixel_ok = (hs['idle'] != hs['w0']) and (hs['w0'] != hs['w1']) and distinct_care == 6
    in_bounds = True
    try:
        imw, imh = Image.open(ATLAS).size
        for n, f in meta['frames'].items():
            if f[1] < 0 or f[2] < 0 or f[1] + f[3] > imw or f[2] + f[4] > imh or f[3] < 8 or f[4] < 8:
                in_bounds = False
    except Exception:
        in_bounds = False
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html and f'BUILD={BUILD}' in bld,
        'm3_boot_build': f"h3DiagSet('build', '{BUILD}')" in ui and f"build: '{BUILD}'" in ui and f"build: '{BUILD}'" in view,
        'm6715_role_tokens': all(t in m64 for t in ["spatherapist: 'spa'", "'spatherapist'", '스파 테라피스트', '스파 손님 곁에서 따뜻한 수건']),
        'm6715_order': "'bartender', 'gymkeeper', 'spatherapist', 'dj', 'loungemgr'" in m64,
        'm6715_lock_card': "role: 'spatherapist', name: '스파 테라피스트', fac: '스파'" in m40,
        'm6715_view_hooks': all(t in view for t in ['__HA_M6715_FRAME__', 'staffBaseKey', "role === 'spatherapist' ? 'spt'"]),
        'm6715_tokens': all(t in m6715 for t in ['window.__HA_M6715__', 'onSpaTherapistUse', 'frameFor', 'drawSpaFx', 'repairDoorlessAll',
                                                 'M.care', '* 0.20', 'dur: 2.4', 'spt:', 'window.__HA_M6715_FRAME__', 'hookServiceUse']),
        'm6715_no_storage': all(t not in m6715 for t in ['localStorage', 'sessionStorage', 'indexedDB']),
        'm6715_no_debug': ('console.log' not in m6715) and ('debugger' not in m6715),
        'm41_boot_doorless_not_locked': "z._m41c = (info.closed && info.doors > 0) ? 1 : 0;" in m41,
        'm63_autodoor_fallback': ('__HA_M6715__.repairDoorlessAll' in m63) and ("act === 'autodoor'" in m63),
        'm61_landing_keeps_door': ('if (rt.door && !(rx === bx && ry === by + 2)) continue;' in m61),
        'm6713_dynamic_cards': all(t in m6713 for t in ["document.getElementById('m66Coach'), 8", "document.querySelector('.m66-coach')",
                                                        "document.getElementById('m62ReviewCard')", "document.getElementById('m6710InfoCard')",
                                                        'MutationObserver', '_m6713Observe', 'lastLayout', 'setInterval(tick713, 250)']),
        'm6713_no_opacity_skip': "parseFloat(cs.opacity || '1') < 0.05" not in m6713,
        'm6713_no_storage': all(t not in m6713 for t in ['localStorage', 'sessionStorage', 'saveState', 'newGame', 'restoreSnap']),
        'no_new_save_key': all('ha_m6715' not in t for t in [html, m6715, m6713, m673]),
        'atlas_frame_meta': ('"file":"m6715_spa_therapist.webp"' in html) and ('"spt:2:c5":[' in html) and ('"spt:7:w1":[' in html),
        'atlas_file_webp': ATLAS.exists() and ATLAS.read_bytes()[:4] == b'RIFF' and ATLAS.read_bytes()[8:12] == b'WEBP' and 20000 < atlas_bytes < 250000,
        'atlas_72_frames': frames_ok,
        'atlas_frames_in_bounds': in_bounds,
        'atlas_pixel_motion': pixel_ok,
        'portrait_embedded': ('spatherapist:' in m661) and ("spatherapist: 'spatherapist'" in m661) and ('카피바라' in m661),
        'notes_v6715': all(t in v6715 for t in ["v: 'v6.7.15', latest: false", '스파 테라피스트', '카피바라', '케어', '+20%', '문', '❓']),
        'notes_v6714_latest_false': "v: 'v6.7.14', latest: false" in v6714,
        'notes_order': m673.index("v: 'v6.7.15'") < m673.index("v: 'v6.7.14'") < m673.index("v: 'v6.7.13'"),
        'm664_capture_kept': all(t in m664 for t in ['var M664_CAPTURE_BTN_ENABLED = true;', 'm664-capture-btn', 'm664PreviewBtn', "btn.setAttribute('aria-hidden', 'true')"]) and ('m664TabSky' in m664),
        'promo_untouched': promo.exists() and promo.read_bytes() == (DATA / 'store_promo_screens.json').read_bytes(),
        'flag_false': 'CITY_PUBLIC_ENABLED = false' in html,
        'index_under_3_8m': idx_bytes < 3_800_000,
        'build_meta_merge': ('m6715_spa_therapist_meta.json' in bld) and ('m6715_spa_therapist.js' in bld) and ('__m6715_slim' in bld),
        'notes_file': notes_p.exists() and ('M6.7.15' in notes) and ('tests/qa_m6715.py' in notes) and
                      ('m6715_spa_therapist_in_spa.png' in notes) and ('m6715_staff_hire_spa.png' in notes),
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/qa_m6715.py' in readme and 'M6.7.15' in readme and
                       'm6715_spa_therapist_in_spa.png' in readme and 'm6715_staff_hire_spa.png' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/qa_m6715.py' in roadmap and 'M6.7.15' in roadmap and
                        'm6715_spa_therapist_in_spa.png' in roadmap and 'm6715_staff_hire_spa.png' in roadmap,
    }
    scan = m663qa.clean_scan()
    (DATA / 'm6715_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 23
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count'],
                                     'index_bytes': idx_bytes, 'atlas_bytes': atlas_bytes}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'index_bytes': idx_bytes, 'atlas_bytes': atlas_bytes, 'pixel_hashes': pixel_info,
                    'clean_scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']}}


# ---------------------------------------------------------------------------
# 공통: 4F 스파(+2F 바) 세트 건설 (프리셋 = 실제 간단 건설 흐름)
# ---------------------------------------------------------------------------
SETUP_SPA_JS = """() => {
  const M = __HA_M61__, G = __HA.G;
  G.cash = 999999; try { G.goals.completed = 5; } catch(e){}
  for (let f=1; f<5; f++) { try { M.unlock(f, {force:true}); } catch(e){} }
  try { __HA_M64__.ensureTopCorridors(); } catch(e) {}
  try { M.switchFloor(3, {force:true}); } catch(e) {}
  try { M.switchFloor(3); } catch(e) {}
  const out = {};
  try { __HA_M43__.startPreset('spa'); } catch(e) {}
  const r = __HA_M43__.buildPreset();
  const z = G.zones.find(z => z.type === 'spa');
  out.spa = z ? { id: z.id, status: z.status, rc: (z.reasonCodes||[]).slice(), rect: [z.x1,z.y1,z.x2,z.y2] } : null;
  let doors = [];
  for (let y=0; y<G.tiles.length; y++) for (let x=0; x<G.tiles[y].length; x++) if (G.tiles[y][x].door) doors.push([x,y]);
  out.doors4 = doors;
  try { M.switchFloor(1); } catch(e) {}
  try { __HA_M43__.startPreset('bar'); } catch(e) {}
  const r2 = __HA_M43__.buildPreset();
  const zb = G.zones.find(z => z.type === 'bar');
  out.bar = zb ? { id: zb.id, status: zb.status, rc: (zb.reasonCodes||[]).slice(), rect: [zb.x1,zb.y1,zb.x2,zb.y2] } : null;
  let doors2 = [];
  for (let y=0; y<G.tiles.length; y++) for (let x=0; x<G.tiles[y].length; x++) if (G.tiles[y][x].door) doors2.push([x,y]);
  out.doors2f = doors2;
  try { M.switchFloor(3, {force:true}); } catch(e) {}
  try { M.switchFloor(3); } catch(e) {}
  out.floor = M.active();
  return out;
}"""

DOOR_ADJ_JS = """(zid) => {
  const G = __HA.G;
  const z = G.zones.find(z => z.id === zid);
  if (!z) return null;
  const inside = new Set(z.cells ? z.cells.map(c => c[0] + ',' + c[1]) : []);
  const res = [];
  for (let y=0; y<G.tiles.length; y++) for (let x=0; x<G.tiles[y].length; x++) {
    const t = G.tiles[y][x]; if (!t.door) continue;
    const dirs = [[1,0],[-1,0],[0,1],[0,-1]];
    let touchesZone = false, touchesCorridor = false, dCorridor = null;
    for (const [dx,dy] of dirs) {
      const nx=x+dx, ny=y+dy;
      if (nx<0||ny<0||nx>=G.cols||ny>=G.rows) continue;
      if (inside.size && inside.has(nx+','+ny)) touchesZone = true;
      const nz = G.zones.find(q => q.type === 'corridor' && nx>=q.x1 && nx<=q.x2 && ny>=q.y1 && ny<=q.y2);
      if (nz) { touchesCorridor = true; dCorridor = nz.id; }
    }
    if (touchesZone) res.push({ x, y, touchesCorridor, dCorridor });
  }
  return { zone: { id: z.id, status: z.status, rect: [z.x1,z.y1,z.x2,z.y2] }, doors: res };
}"""


# ---------------------------------------------------------------------------
# S1 — 새 스파 건설: 항상 복도 쪽 문 자동 생성
# ---------------------------------------------------------------------------
def scenario_s1_new_spa_always_door(b, URL, report):
    ctx, pg, errs = boot_fresh(b, URL)
    st = pg.evaluate(SETUP_SPA_JS)
    assert_true(st['spa'] is not None and st['spa']['status'] == 'valid' and st['spa']['rc'] == [], ('S1: 4F 스파 프리셋 완공 valid', st))
    assert_true(len(st['doors4']) >= 1, ('S1: 4F 스파 문 생성', st))
    info = pg.evaluate(DOOR_ADJ_JS, st['spa']['id'])
    assert_true(info and any(d['touchesCorridor'] for d in info['doors']), ('S1: 스파 문은 복도와 맞닿은 자리', info))
    assert_true(st['bar'] is not None and st['bar']['status'] == 'valid', ('S1: 2F 바 프리셋 완공 valid', st))
    assert_true(len(st['doors2f']) >= 1, ('S1: 2F 바 문 생성', st))
    assert_true(len(errs) == 0, ('S1: 콘솔 오류 0', errs[:4]))
    report['S1'] = st
    print('[S1 OK] 새 스파/바 건설 시 복도 쪽 출입문 자동 생성 · valid ·', json.dumps(st['spa'], ensure_ascii=False))
    ctx.close()
    return st


# ---------------------------------------------------------------------------
# S2 — [직원] 목록 노출/고용 + 스파 내부 정상 위치 + 3D 로드 + 고용 스크린샷
# ---------------------------------------------------------------------------
LOCK_CARD_JS = """() => {
  const row = document.querySelector('[data-m66locked="spatherapist"]');
  const hire = document.querySelector('[data-m40hire="spatherapist"]');
  const norm = (el) => el ? (el.innerText || '').replace(/\\s+/g, ' ').trim() : '';
  const hireRow = hire ? (hire.closest('.m40-sq-row') || hire.parentElement) : null;
  return { locked: !!row, lockedText: norm(row), hireBtn: !!hire, hireText: norm(hireRow || hire),
    rows: [...document.querySelectorAll('[data-m40hire]')].map(e => e.getAttribute('data-m40hire')) };
}"""


def scenario_s2_hire_and_sprite(b, URL, report):
    # 2a) 스파 없는 새 호텔 → 잠김 카드
    ctx, pg, errs = boot_fresh(b, URL, w=384, h=824)
    pg.evaluate(q.CLOSE_ALL_JS)
    pg.wait_for_timeout(200)
    pg.evaluate("() => { const b = document.querySelector('[data-m40=\"staff\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(450)
    lc = pg.evaluate(LOCK_CARD_JS)
    assert_true(lc['locked'] and not lc['hireBtn'], ('S2: 스파 미보유 → 스파 테라피스트 잠김 카드', lc))
    assert_true('스파 테라피스트' in lc['lockedText'] and '스파' in lc['lockedText'], ('S2: 잠김 카드 문구', lc['lockedText']))
    assert_true(pg.evaluate("() => __HA_M64__.facilityRoleVisible('spatherapist')") is False, ('S2: 스파 없음 → 노출 false', lc))
    pg.evaluate(CLOSE_MODALS_JS)
    pg.wait_for_timeout(150)
    # 2b) 스파 완공 후 노출·고용
    st = pg.evaluate(SETUP_SPA_JS)
    assert_true(st['spa'] and st['spa']['status'] == 'valid', ('S2: 스파 준공', st))
    assert_true(pg.evaluate("() => __HA_M64__.facilityRoleVisible('spatherapist')") is True, ('S2: 스파 완공 → 노출 true', st))
    pg.evaluate(CLOSE_MODALS_JS)
    pg.evaluate(STAMP_ATT_JS)
    pg.wait_for_timeout(200)
    pg.evaluate("() => { const b = document.querySelector('[data-m40=\"staff\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(500)
    hi = pg.evaluate(LOCK_CARD_JS)
    assert_true(hi['hireBtn'] and not hi['locked'], ('S2: [직원] 목록에 스파 테라피스트 노출', hi))
    assert_true('스파 테라피스트' in hi['hireText'] and '+20%' in hi['hireText'] and '140원' in hi['hireText'], ('S2: 고용 행 문구', hi['hireText']))
    # 스크린샷 (스파 테라피스트 행이 보이게 스크롤)
    pg.evaluate("""() => { try { __HA_M674_ATT__.close('qa'); } catch(e){}
      try { if (window.__HA_M678__) { __HA_M678__.closeVote('qa'); __HA_M678__.hideCard('qa'); } } catch(e){}
      try { __HA_M66__.resetRun(); } catch(e){}
      const btn = document.querySelector('[data-m40hire="spatherapist"]');
      if (btn) { const row = btn.closest('.m40-sq-row') || btn.parentElement; if (row && row.scrollIntoView) row.scrollIntoView({ block: 'center' }); }
    }""")
    pg.wait_for_timeout(350)
    vis = pg.evaluate("""() => { const btn = document.querySelector('[data-m40hire="spatherapist"]'); const r = btn ? btn.getBoundingClientRect() : null;
      return r ? { top: Math.round(r.top), bottom: Math.round(r.bottom), inView: r.top >= 0 && r.bottom <= innerHeight } : null; }""")
    assert_true(vis and vis['inView'], ('S2: 스파 테라피스트 행이 화면 안', vis))
    pg.screenshot(path=str(SHOT_HIRE))
    # 고용 클릭 (실 UI)
    before = pg.evaluate("() => ({ cash: __HA.G.cash, n: __HA.G.staff.length, cost: Math.round((__HA.ROLE_INFO.spatherapist||{}).hire * Math.pow(1.6, (__HA.G.hireCounts && __HA.G.hireCounts.spatherapist) || 0)) })")
    pg.evaluate("() => { const btn = document.querySelector('[data-m40hire=\"spatherapist\"]'); btn.click(); }")
    pg.wait_for_timeout(500)
    after = pg.evaluate("""() => {
      const th = __HA.G.staff.filter(s => s.role === 'spatherapist').map(s => ({ id: s.id, x: s.x, y: s.y, floor: s.floor, name: s.name, wage: s.wagePerDay }));
      const z = __HA.G.zones.find(z => z.type === 'spa');
      let inZone = false, walk = false;
      if (th.length && z) {
        const t = th[0]; const tx = Math.floor(t.x), ty = Math.floor(t.y);
        inZone = tx >= z.x1 && tx <= z.x2 && ty >= z.y1 && ty <= z.y2;
        walk = !!__HA_M61__.canWalkAt(t.floor, tx, ty, null);
      }
      return { th, inZone, walk, cash: __HA.G.cash, hireCount: (__HA.G.hireCounts && __HA.G.hireCounts.spatherapist) || 0,
        modalOpen: document.getElementById('modalBg').classList.contains('show') };
    }""")
    assert_true(len(after['th']) == 1 and after['hireCount'] == 1, ('S2: 스파 테라피스트 고용 성공', after))
    assert_true(abs((before['cash'] - after['cash']) - before['cost']) < 0.01 and before['cost'] == 140, ('S2: 고용 비용 140원 차감', before, after))
    assert_true(after['th'][0]['floor'] == 3 and after['inZone'] and after['walk'], ('S2: 4F 스파 안 walkable 타일 배치', after))
    pg.evaluate(CLOSE_MODALS_JS)
    pg.wait_for_timeout(200)
    # 3D 프레임 로드 + 블릿 성공 (깨진 이미지 0)
    pg.evaluate("() => { __HA_VIEW3D__.resetCharDraw(); __HA_M6715__.resetFrames(); }")
    pg.wait_for_timeout(900)
    fr = pg.evaluate("""() => {
      const V = __HA_VIEW3D__;
      const keys = ['spt:0','spt:3','spt:7','spt:0:w0','spt:0:w1','spt:5:c0','spt:5:c5'];
      const loaded = keys.map(k => { const f = V.frame(k); return !!(f && f.im && f.im.complete && f.im.naturalWidth > 0); });
      const im = (V.frame('spt:0') || {}).im || null;
      const cs = V.charDrawStats ? V.charDrawStats() : null;
      return { loaded, img: im ? { w: im.naturalWidth, h: im.naturalHeight } : null, cs, atlases: (V.diag ? null : null),
        frames: __HA_M6715__.framesSeen() };
    }""")
    assert_true(all(fr['loaded']), ('S2: 스파 테라피스트 3D 프레임 로드(깨진 이미지 0)', fr))
    assert_true(fr['img'] and fr['img']['w'] == 1024 and fr['img']['h'] == 682, ('S2: 아틀라스 이미지 1024×682', fr))
    cs = fr['cs'] or {}
    draw = (cs.get('draw') or {}).get('spatherapist', 0)
    miss = (cs.get('miss') or {}).get('spatherapist', 0)
    assert_true(draw > 0 and miss == 0, ('S2: 스파 테라피스트 블릿 성공 · miss 0', cs))
    assert_true(any(k.startswith('spt:') for k in fr['frames']), ('S2: spt 프레임 실제 사용', fr['frames']))
    assert_true(len(errs) == 0, ('S2: 콘솔 오류 0', errs[:4]))
    report['S2'] = {'locked': lc, 'hire': hi, 'staff': after, 'draw': cs, 'shot': str(SHOT_HIRE)}
    print('[S2 OK] 잠김 카드/노출/고용(140원)/스파 내부 배치/3D 로드·블릿 PASS · draw-sp:', draw, 'miss:', miss)
    return ctx, pg, errs, st


# ---------------------------------------------------------------------------
# S3 — 스파 이용 +20% 수익 · 만족도 +4 · 케어 모션 6프레임 + 걷기 2프레임 + 이펙트 + 스크린샷
# ---------------------------------------------------------------------------
def scenario_s3_care_and_bonus(b, ctx, pg, st, errs, report):
    za = st['spa']['rect']  # [x1,y1,x2,y2]
    cx = (za[0] + za[2] + 1) / 2.0
    cz = (za[1] + za[3] + 1) / 2.0
    # 깔끔한 구도: 뷰포트 DOM 오버레이/툴바/빌드바 숨김 (스크린샷 전용)
    pg.evaluate("""() => {
      const hideEl = (e) => { try { e.style.setProperty('display', 'none', 'important'); } catch (er) {} };
      /* body 직계 자식 중 .app 말고 다른 오버레이 숨김 */
      [...document.body.children].forEach(e => { if (e.id !== 'app' && !e.classList.contains('app') && e.tagName !== 'SCRIPT') hideEl(e); });
      const app = document.querySelector('.app');
      if (app) [...app.children].forEach(e => { if (!e.classList.contains('topbar') && e.id !== 'viewport') hideEl(e); });
      const vp = document.getElementById('viewport');
      if (vp) [...vp.children].forEach(e => { if (e.tagName !== 'CANVAS') hideEl(e); });
    }""")
    pg.evaluate("(c) => { __HA_VIEW3D__.setCam({ gx: c.gx, gz: c.gz, ppuT: 106, snap: true }); }", {'gx': cx - 0.55, 'gz': cz + 0.35})
    pg.wait_for_timeout(250)
    # 1) 실제 스파 이용 완료 훅 호출 (build_m3 가 스파 이용 완료 시 부르는 바로 그 함수)
    res = pg.evaluate("""() => {
      const G = __HA.G;
      const z = G.zones.find(z => z.type === 'spa');
      const th = G.staff.find(s => s.role === 'spatherapist');
      const guest = { id: 'g_qa_m6715', name: 'QA손님', x: th.x + 1.1, y: th.y + 0.3, satisfaction: 50, paid: 0 };
      const before = { cash: G.cash, rev: (G.daily.rev.spa || 0), sat: guest.satisfaction, paid: guest.paid };
      __HA_M6715__.resetStats(); __HA_M6715__.resetFrames(); __HA_M6715__.resetFrames();
      const ok = __HA_M6715__.onServiceUse(guest, z, null, 100);
      const after = { cash: G.cash, rev: (G.daily.rev.spa || 0), sat: guest.satisfaction, paid: guest.paid };
      return { ok, before, after, bonus: __HA_M6715__.lastBonus, care: __HA_M6715__.careAll(), zClean: z.clean, thId: th.id };
    }""")
    assert_true(res['ok'] is True and res['bonus'] and res['bonus']['bonus'] == 20, ('S3: 스파 이용 +20% 수익 보너스(100→20)', res))
    assert_true(abs((res['after']['cash'] - res['before']['cash']) - 20) < 0.01, ('S3: 현금 +20 반영', res))
    assert_true(abs((res['after']['rev'] - res['before']['rev']) - 20) < 0.01, ('S3: daily.rev.spa +20', res))
    assert_true(res['after']['sat'] == 54 and res['bonus']['sat'] == 4, ('S3: 만족도 +4', res))
    assert_true(res['after']['paid'] == 20, ('S3: 손님 paid +20', res))
    # 2) 게임시간 진행: 걷기 2프레임 + 케어 6프레임 + 이펙트 + 복귀
    try:
        pg.click('.spd-btn[data-spd="1"]', timeout=800)
    except Exception:
        pass
    seen = set()
    care_seen = False
    shot_done = False
    phases = set()
    fx0 = pg.evaluate("() => __HA_M6715__.fxFrames")
    for i in range(60):
        pg.wait_for_timeout(120)
        r = pg.evaluate("() => ({ frames: __HA_M6715__.framesSeen(), care: __HA_M6715__.careAll(), fx: __HA_M6715__.fxFrames, st: __HA_M6715__.getStats(), th: __HA_M6715__.therapists() })")
        for k in r['frames']:
            seen.add(k)
        cs = r['care'] or {}
        if cs:
            one = list(cs.values())[0]
            phases.add(one['phase'])
            if one['phase'] == 'care' and one['t'] >= 0.75:
                care_seen = True
                if not shot_done:
                    pg.screenshot(path=str(SHOT_IN_SPA))
                    shot_done = True
        elif care_seen and r['st']['careDone'] >= 1:
            break
    # 2b) 먼 손님: 걷기(w0/w1) 프레임 확인 — 스파 안 먼 쪽 빈 칸으로 걸어가 케어
    r2 = pg.evaluate("""() => {
      const G = __HA.G; const z = G.zones.find(z => z.type === 'spa'); const th = G.staff.find(s => s.role === 'spatherapist');
      const guest = { id: 'g_qa_walk', name: '먼손님', x: th.x + 2.4, y: th.y - 1.4, satisfaction: 50, paid: 0 };
      const ok = __HA_M6715__.onServiceUse(guest, z, null, 100);
      return { ok, care: __HA_M6715__.careAll() };
    }""")
    assert_true(r2['ok'] is True, ('S3: 먼 손님 스파 이용 훅', r2))
    for i in range(55):
        pg.wait_for_timeout(120)
        rr = pg.evaluate("() => ({ frames: __HA_M6715__.framesSeen(), care: __HA_M6715__.careAll(), st: __HA_M6715__.getStats(), th: __HA_M6715__.therapists() })")
        for k in rr['frames']:
            seen.add(k)
        cs = rr['care'] or {}
        if cs:
            phases.add(list(cs.values())[0]['phase'])
        elif rr['st']['careDone'] >= 2:
            break
    fin2 = pg.evaluate("() => ({ care: __HA_M6715__.careAll(), th: __HA_M6715__.therapists(), st: __HA_M6715__.getStats() })")
    assert_true(fin2['st']['careDone'] >= 2 and len(fin2['care']) == 0, ('S3: 두 번째 케어도 복귀', fin2))
    assert_true(abs(fin2['th'][0]['x'] - 10.5) < 0.02 and abs(fin2['th'][0]['y'] - 4.5) < 0.02, ('S3: 제자리 복귀 좌표', fin2['th']))
    # 3) 결과 단언
    walk_frames = [k for k in seen if k.endswith(':w0') or k.endswith(':w1')]
    care_frames = sorted(set(k for k in seen if re.search(r':c[0-5]$', k)))
    care_idx = sorted(set(int(k[-1]) for k in care_frames))
    assert_true(care_seen and shot_done, ('S3: 케어 모션 재생·스크린샷', sorted(seen), phases))
    assert_true(len(care_idx) == 6, ('S3: 케어 6프레임(c0..c5) 실제 변화', care_idx, care_frames))
    assert_true(any(k.endswith(':w0') for k in seen) and any(k.endswith(':w1') for k in seen), ('S3: 걷기 2프레임(w0/w1) 실제 변화', walk_frames))
    assert_true(len(set(k.split(':')[1] for k in walk_frames)) >= 1, ('S3: 걷기 방향 프레임', walk_frames))
    fx1 = pg.evaluate("() => __HA_M6715__.fxFrames")
    assert_true(fx1 > fx0, ('S3: 스팀/하트 이펙트 프레임 증가', fx0, fx1))
    fin = pg.evaluate("() => ({ care: __HA_M6715__.careAll(), th: __HA_M6715__.therapists(), st: __HA_M6715__.getStats() })")
    assert_true(fin['st']['careDone'] >= 1 and len(fin['care']) == 0, ('S3: 케어 종료 후 복귀', fin))
    thx = fin['th'][0]
    assert_true(abs(thx['x'] - 10.5) < 0.01 and abs(thx['y'] - 4.5) < 0.01 and not thx['caring'], ('S3: 테라피스트 제자리 복귀', fin['th']))
    assert_true(SHOT_IN_SPA.exists() and SHOT_IN_SPA.stat().st_size > 150000, ('S3: 스파 스크린샷 저장', str(SHOT_IN_SPA)))
    # 4) 최소 보너스 1원 (아주 작은 fee)
    mini = pg.evaluate("""() => {
      const G = __HA.G; const z = G.zones.find(z => z.type === 'spa'); const th = G.staff.find(s => s.role === 'spatherapist');
      const guest = { id: 'g_qa_min', name: '작은손님', x: th.x + 1.1, y: th.y, satisfaction: 50, paid: 0 };
      const c0 = G.cash; __HA_M6715__.onServiceUse(guest, z, null, 2); return { d: G.cash - c0, b: __HA_M6715__.lastBonus };
    }""")
    assert_true(mini['b']['bonus'] == 1 and abs(mini['d'] - 1) < 0.01, ('S3: 최소 보너스 1원', mini))
    assert_true(len(errs) == 0, ('S3: 콘솔 오류 0', errs[:4]))
    report['S3'] = {'bonus': res['bonus'], 'careIdx': care_idx, 'walk': walk_frames[:8], 'fx': [fx0, fx1], 'final': fin['st'],
                    'shot': str(SHOT_IN_SPA), 'shotBytes': SHOT_IN_SPA.stat().st_size}
    print('[S3 OK] +20% 보너스 · 만족도 +4 · 케어 6프레임', care_idx, '· 걷기', sorted(set(walk_frames))[:4], '· 이펙트', fx0, '→', fx1)
    ctx.close()


# ---------------------------------------------------------------------------
# S4 — 테라피스트 없음/다른 층 → 보너스 0 (스파 미보유·고용 0 호텔 영향 0)
# ---------------------------------------------------------------------------
def scenario_s4_no_therapist(b, URL, report):
    ctx, pg, errs = boot_fresh(b, URL)
    st = pg.evaluate(SETUP_SPA_JS)
    assert_true(st['spa'] and st['spa']['status'] == 'valid', ('S4: 스파 준공', st))
    # 고용 0명 → 보너스 0
    r0 = pg.evaluate("""() => {
      const G = __HA.G; const z = G.zones.find(z => z.type === 'spa');
      const guest = { id: 'g_qa_none', x: z.x1 + 1, y: z.y2, satisfaction: 50, paid: 0 };
      const b = { cash: G.cash, rev: G.daily.rev.spa || 0, sat: guest.satisfaction };
      __HA_M6715__.resetStats();
      const ok = __HA_M6715__.onServiceUse(guest, z, null, 100);
      return { ok, dCash: G.cash - b.cash, dRev: (G.daily.rev.spa || 0) - b.rev, sat: guest.satisfaction - b.sat,
        stats: __HA_M6715__.getStats(), care: __HA_M6715__.careAll() };
    }""")
    assert_true(r0['ok'] is False and r0['dCash'] == 0 and r0['dRev'] == 0 and r0['sat'] == 0 and r0['stats']['bonusPays'] == 0 and len(r0['care']) == 0, ('S4: 테라피스트 0명 → 보너스/케어 0', r0))
    # 1F 테라피스트만 있음 → 4F 스파 보너스 0
    pg.evaluate("""() => { const G = __HA.G; const s = __HA.hireStaff('spatherapist'); s.floor = 0; s.x = G.entry.x; s.y = G.entry.y - 1; }""")
    r1 = pg.evaluate("""() => {
      const G = __HA.G; const z = G.zones.find(z => z.type === 'spa');
      const guest = { id: 'g_qa_of', x: z.x1 + 1, y: z.y2, satisfaction: 50, paid: 0 };
      const b = { cash: G.cash, sat: guest.satisfaction };
      __HA_M6715__.resetStats();
      const ok = __HA_M6715__.onServiceUse(guest, z, null, 100);
      return { ok, dCash: G.cash - b.cash, sat: guest.satisfaction - b.sat, stats: __HA_M6715__.getStats() };
    }""")
    assert_true(r1['ok'] is False and r1['dCash'] == 0 and r1['sat'] == 0 and r1['stats']['bonusPays'] == 0, ('S4: 다른 층 테라피스트 → 보너스 0', r1))
    # 같은 층으로 옮기면 → 보너스 적용
    r2 = pg.evaluate("""() => {
      const G = __HA.G; const z = G.zones.find(z => z.type === 'spa'); const s = G.staff.find(s => s.role === 'spatherapist');
      s.floor = 3; s.x = 10.5; s.y = 4.5;
      const guest = { id: 'g_qa_same', x: z.x1 + 1, y: z.y2, satisfaction: 50, paid: 0 };
      const c0 = G.cash; __HA_M6715__.onServiceUse(guest, z, null, 100);
      return { d: G.cash - c0, stats: __HA_M6715__.getStats() };
    }""")
    assert_true(abs(r2['d'] - 20) < 0.01 and r2['stats']['bonusPays'] == 1, ('S4: 같은 층 → +20% 적용', r2))
    assert_true(len(errs) == 0, ('S4: 콘솔 오류 0', errs[:4]))
    report['S4'] = {'none': r0, 'otherFloor': r1, 'sameFloor': r2}
    print('[S4 OK] 테라피스트 없음/다른 층 보너스 0 · 같은 층 +20% PASS')
    ctx.close()


# ---------------------------------------------------------------------------
# S5 — 저장/reload 유지 (테라피스트·스파 문·구역 valid·hireCounts)
# ---------------------------------------------------------------------------
def scenario_s5_reload(b, URL, report):
    ctx, pg, errs = boot_fresh(b, URL, w=384, h=824)
    st = pg.evaluate(SETUP_SPA_JS)
    pg.evaluate(CLOSE_MODALS_JS)
    pg.evaluate("() => { const b = document.querySelector('[data-m40=\"staff\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(450)
    pg.evaluate("() => { const btn = document.querySelector('[data-m40hire=\"spatherapist\"]'); if (btn) btn.click(); }")
    pg.wait_for_timeout(400)
    pg.evaluate(CLOSE_MODALS_JS)
    before = pg.evaluate("""() => {
      const G = __HA.G; const z = G.zones.find(z => z.type === 'spa');
      let doors = [];
      for (let y=0; y<G.tiles.length; y++) for (let x=0; x<G.tiles[y].length; x++) if (G.tiles[y][x].door) doors.push([x,y]);
      const th = G.staff.filter(s => s.role === 'spatherapist').map(s => ({ id: s.id, x: s.x, y: s.y, floor: s.floor, name: s.name }));
      try { __HA_M34__.save(); } catch(e) {}
      return { zid: z.id, doors4: doors, th, hireCount: (G.hireCounts && G.hireCounts.spatherapist) || 0, repairs0: __HA_M6715__.getStats().repairs };
    }""")
    assert_true(len(before['th']) == 1 and before['hireCount'] == 1 and len(before['doors4']) >= 1, ('S5: reload 전 상태', before))
    pg.reload(wait_until='load')
    pg.wait_for_timeout(3000)
    pg.evaluate(q.CLEAN_JS)
    pg.wait_for_timeout(400)
    pg.evaluate(STAMP_ATT_JS)
    pg.wait_for_timeout(600)
    after = pg.evaluate("""() => {
      const G = __HA.G; const M = __HA_M61__;
      const fl = M.__M.floors[3];
      const z = fl.zones.find(z => z.type === 'spa');
      let doors = [];
      for (let y=0; y<fl.tiles.length; y++) for (let x=0; x<fl.tiles[y].length; x++) if (fl.tiles[y][x].door) doors.push([x,y]);
      const th = G.staff.filter(s => s.role === 'spatherapist').map(s => ({ id: s.id, x: s.x, y: s.y, floor: s.floor, name: s.name }));
      const V = __HA_VIEW3D__;
      const f0 = V.frame('spt:0');
      return { floor: M.active(), zid: z.id, status: z.status, rc: (z.reasonCodes || []).slice(), doors,
        th, hireCount: (G.hireCounts && G.hireCounts.spatherapist) || 0, care: __HA_M6715__.careAll(),
        framesLoaded: !!(f0 && f0.im && f0.im.naturalWidth > 0), stats: __HA_M6715__.getStats(), m6715: !!window.__HA_M6715__ };
    }""")
    assert_true(after['status'] == 'valid' and after['doors'] == before['doors4'], ('S5: reload 후 스파 구역 valid · 문 그대로', after, before))
    assert_true(len(after['th']) == 1 and after['th'][0]['floor'] == 3 and after['hireCount'] == 1, ('S5: reload 후 테라피스트 유지', after))
    assert_true(after['framesLoaded'] and after['m6715'] and len(after['care']) == 0, ('S5: reload 후 프레임 로드 · 케어 잔여 0', after))
    assert_true(after['stats']['repairs'] == 0 and len(errs) == 0, ('S5: reload 시 불필요한 문 복구 0 · 오류 0', after['stats'], errs[:3]))
    report['S5'] = {'before': before, 'after': after}
    print('[S5 OK] reload 후 테라피스트·문·valid 유지 · hireCounts 보존 · 잔여 케어 0')
    ctx.close()


# ---------------------------------------------------------------------------
# S6 — 문 없는 기존 세이브: 경고 + 원클릭 [🚪 문 자동 달기] + 재부팅 자동 복구
# ---------------------------------------------------------------------------
def scenario_s6_doorless_repair(b, URL, report):
    ctx, pg, errs = boot_fresh(b, URL, w=384, h=824)
    st = pg.evaluate(SETUP_SPA_JS)
    assert_true(st['spa'] and st['spa']['status'] == 'valid', ('S6: 준비 스파 valid', st))
    pg.evaluate(CLOSE_MODALS_JS)
    # 문 제거(사용자 세이브와 같은 문 없는 스파 상태 재현)
    sab = pg.evaluate("""() => {
      const G = __HA.G; const z = G.zones.find(z => z.type === 'spa');
      const removed = [];
      for (let y=z.y1-1; y<=z.y2+1; y++) for (let x=z.x1-1; x<=z.x2+1; x++) {
        if (x>=z.x1 && x<=z.x2 && y>=z.y1 && y<=z.y2) continue;
        const t = G.tiles[y] && G.tiles[y][x]; if (t && t.door) { t.door = false; t.wall = true; t.pw = false; t.pd = false; removed.push([x,y]); }
      }
      const zid = z.id;
      __HA.refreshZones();
      return { removed, zid };
    }""")
    assert_true(len(sab['removed']) >= 1, ('S6: 문 제거', sab))
    pg.wait_for_timeout(700)
    sab2 = pg.evaluate("""(zid) => { const G = __HA.G; const z2 = G.zones.find(q => q.id === zid);
      const chip = document.getElementById('alertStrip');
      return { status: z2 ? z2.status : null, rc: z2 ? (z2.reasonCodes||[]).slice() : [], chipText: chip ? chip.innerText.replace(/\\s+/g,' ').trim() : '', chipVis: !!(chip && getComputedStyle(chip).display !== 'none') }; }""", sab['zid'])
    sab.update(sab2)
    assert_true(sab['status'] == 'invalid' and 'no_door' in sab['rc'], ('S6: 문 제거 → no_door 경고', sab))
    assert_true(sab['chipVis'] and '⚠' in sab['chipText'], ('S6: ⚠ 경고 칩 표시', sab))
    # 구역 탭 → 경고 카드 + [🚪 문 자동 달기] 원클릭
    pg.evaluate("""() => { const G = __HA.G; const z = G.zones.find(z => z.type === 'spa');
      __HA_M6710__.afterTap(0, 0, { x: Math.round((z.x1 + z.x2) / 2), y: Math.round((z.y1 + z.y2) / 2) }); }""")
    pg.wait_for_timeout(350)
    card = pg.evaluate("""() => { const w = document.getElementById('m6710InfoWrap'); const b = document.querySelector('[data-m6710act="autodoor"]');
      return { wrapVis: !!(w && !w.hidden), title: (document.getElementById('m6710InfoTitle') || {}).textContent || (w ? w.innerText.slice(0, 80) : ''),
        autodoorBtn: !!b, btnText: b ? b.textContent : '', info: __HA_M6710__.cardState() }; }""")
    assert_true(card['autodoorBtn'] and '문 자동' in card['btnText'], ('S6: 경고 카드에 [🚪 문 자동 달기] 버튼', card))
    pg.evaluate("() => { const b = document.querySelector('[data-m6710act=\"autodoor\"]'); b.click(); }")
    pg.wait_for_timeout(700)
    fixed = pg.evaluate("""() => { const G = __HA.G; const z = G.zones.find(z => z.type === 'spa');
      let doors = [];
      for (let y=z.y1-1; y<=z.y2+1; y++) for (let x=z.x1-1; x<=z.x2+1; x++) {
        if (x>=z.x1 && x<=z.x2 && y>=z.y1 && y<=z.y2) continue;
        const t = G.tiles[y] && G.tiles[y][x]; if (t && t.door) doors.push([x,y]);
      }
      return { status: z.status, rc: (z.reasonCodes||[]).slice(), doors, lastRepair: __HA_M6715__.lastRepair }; }""")
    assert_true(fixed['status'] == 'valid' and len(fixed['doors']) >= 1, ('S6: [🚪 문 자동 달기] → 문 복구 · valid', fixed))
    # 재부팅 자동 복구: 다시 문 제거 → 저장 → reload
    pg.evaluate("""() => { const G = __HA.G; const z = G.zones.find(z => z.type === 'spa');
      for (let y=z.y1-1; y<=z.y2+1; y++) for (let x=z.x1-1; x<=z.x2+1; x++) {
        if (x>=z.x1 && x<=z.x2 && y>=z.y1 && y<=z.y2) continue;
        const t = G.tiles[y] && G.tiles[y][x]; if (t && t.door) { t.door = false; t.wall = true; t.pw = false; t.pd = false; }
      }
      __HA.refreshZones(); try { __HA_M34__.save(); } catch(e) {} }""")
    pg.wait_for_timeout(400)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(3600)
    pg.evaluate(q.CLEAN_JS)
    pg.wait_for_timeout(400)
    pg.evaluate(STAMP_ATT_JS)
    pg.wait_for_timeout(500)
    boot = pg.evaluate("""() => { const M = __HA_M61__; const fl = M.__M.floors[3]; const z = fl.zones.find(z => z.type === 'spa');
      let doors = [];
      for (let y=z.y1-1; y<=z.y2+1; y++) for (let x=z.x1-1; x<=z.x2+1; x++) {
        if (x>=z.x1 && x<=z.x2 && y>=z.y1 && y<=z.y2) continue;
        const t = fl.tiles[y] && fl.tiles[y][x]; if (t && t.door) doors.push([x,y]);
      }
      return { floor: M.active(), status: z.status, rc: (z.reasonCodes||[]).slice(), doors, lastRepair: __HA_M6715__.lastRepair, stats: __HA_M6715__.getStats() }; }""")
    assert_true(boot['status'] == 'valid' and len(boot['doors']) >= 1, ('S6: 재부팅 자동 문 복구 → valid', boot))
    assert_true(boot['lastRepair'] and boot['lastRepair']['added'] >= 1 and boot['stats']['repairs'] >= 1, ('S6: 부팅 자동 복구 added≥1', boot))
    assert_true(len(errs) == 0, ('S6: 콘솔 오류 0', errs[:4]))
    report['S6'] = {'sabotage': sab, 'card': card, 'fixed': fixed, 'boot': boot}
    print('[S6 OK] ⚠ 경고 + 원클릭 [🚪 문 자동 달기] · 재부팅 자동 복구 PASS')
    ctx.close()


# ---------------------------------------------------------------------------
# S7 — ? 도움말 버튼 vs 코칭 알림 카드 겹침 0 (동적 카드 즉시 반영)
# ---------------------------------------------------------------------------
OVERLAP_JS = """() => {
  const rectOf = (el) => { if (!el) return null; if (el.hidden) return null; const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') return null; const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return null; return { l: r.left, t: r.top, r: r.right, b: r.bottom, w: r.width, h: r.height }; };
  const btn = document.getElementById('m6713HelpBtn');
  const br = rectOf(btn);
  const vp = document.getElementById('viewport'); const vr = vp.getBoundingClientRect();
  const rel = (r) => r ? [Math.round(r.l), Math.round(r.t), Math.round(r.r), Math.round(r.b)] : null;
  const hits = [];
  const out = { btn: rel(br), vp: rel(vr), btnTop: btn ? btn.style.top : null, last: __HA_M6713__.lastLayout || null };
  if (br) {
    const targets = ['alertStrip', 'm62Hud', 'm62GoalChip', 'm66Coach', 'm62ReviewCard', 'm66MissionChip'];
    for (const id of targets) {
      const r = rectOf(document.getElementById(id)); if (!r) continue;
      out[id] = rel(r);
      if (!(br.r <= r.l + 0.5 || br.l >= r.r - 0.5 || br.b <= r.t + 0.5 || br.t >= r.b - 0.5)) hits.push(id);
    }
    const st = rectOf(document.querySelector('.side-tools'));
    if (st && !(br.r <= st.l + 0.5 || br.l >= st.r - 0.5 || br.b <= st.t + 0.5 || br.t >= st.b - 0.5)) hits.push('side-tools');
    if (br.l < vr.left - 0.5 || br.r > vr.right + 0.5 || br.t < vr.top - 0.5 || br.b > vr.bottom + 0.5) hits.push('out-of-vp');
  } else hits.push('no-btn');
  out.hits = hits;
  const coach = document.getElementById('m66Coach');
  out.coachVisible = !!rectOf(coach);
  out.coachText = coach && out.coachVisible ? coach.innerText.replace(/\\s+/g, ' ').trim().slice(0, 50) : null;
  return out;
}"""


def scenario_s7_help_card_overlap(b, URL, report):
    res = {}
    for (w, h) in [(360, 640), (384, 640), (384, 824)]:
        ctx, pg, errs = q.new_page(b, w=w, h=h, ls=fixture_ls())
        pg.goto(URL + '?qa_m6715h=' + str(int(time.time() * 1000) % 100000), wait_until='load')
        pg.wait_for_timeout(2200)
        pg.evaluate(q.CLEAN_JS)
        pg.wait_for_timeout(400)
        pg.evaluate(CLOSE_MODALS_JS)
        pg.wait_for_timeout(250)
        try:
            pg.click('.spd-btn[data-spd="0"]', timeout=1500)
        except Exception:
            pass
        pg.evaluate("() => { try { __HA_M66__.resetRun(); } catch(e){} }")
        # 코칭 카드가 뜰 때까지 (자연 표시)
        shown = None
        for _ in range(25):
            pg.wait_for_timeout(150)
            o = pg.evaluate(OVERLAP_JS)
            if o.get('coachVisible'):
                shown = o
                break
        assert_true(shown is not None, ('S7: 코칭 카드 표시', w, h, shown))
        pg.wait_for_timeout(350)  # 레이아웃 안정 후
        stable = pg.evaluate(OVERLAP_JS)
        assert_true(stable['hits'] == [], ('S7: 코칭 카드 표시 중 ? 겹침 0', w, h, stable))
        assert_true(stable['last'] and any('m66Coach' in bl for bl in (stable['last'].get('blockers') or [])), ('S7: 레이아웃 계산에 m66Coach 반영', stable['last']))
        # 카드 깜빡임(숨김 → 표시) 직후 60ms 안에 즉시 아래로 재배치 (MutationObserver + rAF)
        worst = []
        for i in range(3):
            pg.evaluate("() => { const el = document.getElementById('m66Coach'); if (el) { el.hidden = true; el.classList.remove('show'); } }")
            pg.wait_for_timeout(45)
            pg.evaluate("""() => { const el = document.getElementById('m66Coach'); if (el) {
                el.hidden = false; el.classList.add('show'); el.style.top = '';
                if (!el.innerHTML) el.innerHTML = '<div class="m66-coach-top"><span class="m66-coach-ico">🧹</span><span class="m66-coach-msg">청소가 늦어 평판이 내려가고 있어요</span></div><div class="m66-coach-sub">더러운 객실 3개 · 청소 직원 10명</div><div class="m66-coach-btns"><button type="button" class="m66-coach-btn go">청소 직원 고용 · 16,493원</button></div>';
              } }""")
            pg.wait_for_timeout(60)
            o2 = pg.evaluate(OVERLAP_JS)
            worst.append({'hits': o2['hits'], 'btnTop': o2['btnTop'], 'coach': o2.get('m66Coach')})
            assert_true(o2['hits'] == [], ('S7: 카드 재표시 60ms 내 ? 겹침 0', w, h, o2))
        assert_true(len(errs) == 0, ('S7: 콘솔 오류 0', w, h, errs[:4]))
        res['%dx%d' % (w, h)] = {'stable': stable, 'toggle': worst}
        print('[S7 OK]', '%dx%d' % (w, h), '? top', stable['btnTop'], '· coach', stable.get('m66Coach'), '· hits', stable['hits'])
        ctx.close()
    report['S7'] = res


# ---------------------------------------------------------------------------
# S8 — 산출물 확인
# ---------------------------------------------------------------------------
def scenario_s8_artifacts(report):
    ok1 = SHOT_IN_SPA.exists() and SHOT_IN_SPA.stat().st_size > 150000
    ok2 = SHOT_HIRE.exists() and SHOT_HIRE.stat().st_size > 50000
    dims = {}
    for p in (SHOT_IN_SPA, SHOT_HIRE):
        if p.exists():
            dims[p.name] = Image.open(p).size
    assert_true(ok1 and ok2, ('S8: 스크린샷 2장 저장', str(SHOT_IN_SPA), str(SHOT_HIRE)))
    assert_true(ATLAS.exists() and ATLAS_META.exists(), ('S8: 아틀라스 webp/meta 존재', str(ATLAS)))
    report['S8'] = {'shots': {SHOT_IN_SPA.name: SHOT_IN_SPA.stat().st_size, SHOT_HIRE.name: SHOT_HIRE.stat().st_size}, 'dims': dims,
                    'atlas': {'bytes': ATLAS.stat().st_size, 'meta_bytes': ATLAS_META.stat().st_size}}
    print('[S8 OK] 스크린샷 2장 · webp 아틀라스 확인', json.dumps(report['S8'], ensure_ascii=False))


def main():
    report = {'build': BUILD, 'at': datetime.datetime.now().isoformat(timespec='seconds')}
    scenario_s0_static(report)
    srv, port = q.server(str(ROOT))
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        scenario_s1_new_spa_always_door(b, URL, report)
        ctx, pg, errs, st = scenario_s2_hire_and_sprite(b, URL, report)
        scenario_s3_care_and_bonus(b, ctx, pg, st, errs, report)
        scenario_s4_no_therapist(b, URL, report)
        scenario_s5_reload(b, URL, report)
        scenario_s6_doorless_repair(b, URL, report)
        scenario_s7_help_card_overlap(b, URL, report)
        scenario_s8_artifacts(report)
        b.close()
    srv.shutdown()
    (DATA / 'm6715_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('[ALL PASS] M6.7.15 QA S0~S8')


if __name__ == '__main__':
    main()
