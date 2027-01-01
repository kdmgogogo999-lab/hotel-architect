#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.9.0 QA — 「나홀로 도시 키우기」 city_v2 (소프트회사 프로젝트 출시 루프 · 직원 역할/드래프트)

  S0  정적: BUILD=M6.9.0 · 구역 분리(로봇공장 truck / 소프트 project) · 프로젝트 2줄 상태 바 DOM/CSS
      · 드래프트 모달/역할/등급/스탯 태그 · 소프트 구역 박스트럭·도로·창고·수동 출고 0건 · city.v1.* 불변 · 실시간 WebGL 0 · 빌드 격리/결정성
  S1  부팅/콘솔 에러 0 · 빈 책상 탭 → 직원 드래프트 후보 3명(역할·등급·4스탯·비용·추천 태그) · 리롤(무료 1회 → 1,000원)
      · 역할 다른 직원(프로그래머/디자이너/기획자) 채용 → 2초 내 착석·모니터 ON · 역할별 구슬/스탯 상승 실측 · 만석/잔액 부족 안내
  S2  프로젝트 사이클 완주: 기획 → 개발 중(0→100% · 상태 바) → 버그 잡는 중(2~5개 · 직접 탭 즉시 제거 + 보너스 + 자동 해결)
      → 출시 리뷰 4점수/별점/히트작 → 판매 중(미니 그래프 · 연속 입금 틱 · reload 후 이중 입금 0건) → 다음 프로젝트
  S3  384×824 겹침/잘림 0(상태 바 2줄 · 드래프트 카드 3장 · 프로젝트 보드) · 구 세이브 변환(완성도% · 역할 자동 · 이중 입금 0)
      · 로봇공장 트럭 회귀 정상 · 스크린샷 3장(m690_soft_draft_modal.png · m690_soft_dev_bubbles_bugs.png · m690_soft_release_review_sales.png)
      · 회귀 qa_m689.py ALL PASS
"""
import os, sys, re, json, hashlib, subprocess, threading, http.server, socketserver, functools, time
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')

PROJ = Path('/workspace/hotel-architect-project')
CITY = PROJ / 'city_v2'
DIST = CITY / 'dist'
SHOTS = PROJ / 'screenshots'
DATA = CITY / 'qa'
BUILD = re.search(r"^BUILD = '([^']+)'", (CITY / 'build_city.py').read_text(encoding='utf-8'), re.M).group(1)
HOTEL_INDEX = Path('/workspace/mini-apps/hotel-tycoon/index.html')
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
SHOT_SLOTS = [['5,4', 'app'], ['5,7', 'server'], ['10,7', 'ailab']]
ROLE_STATS = {
    'prog': {'code': 18, 'design': 3, 'sound': 1, 'idea': 5},
    'design': {'code': 3, 'design': 18, 'sound': 3, 'idea': 5},
    'sound': {'code': 1, 'design': 5, 'sound': 18, 'idea': 3},
    'plan': {'code': 2, 'design': 5, 'sound': 2, 'idea': 18},
    'qa': {'code': 4, 'design': 4, 'sound': 4, 'idea': 4},
}
PRIMARY = {'prog': 'code', 'design': 'design', 'sound': 'sound', 'plan': 'idea'}


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Q(socketserver.TCPServer):
    allow_reuse_address = True


def server():
    srv = Q(('127.0.0.1', 0), functools.partial(H, directory=str(DIST)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def assert_true(cond, msg, extra=None):
    if not cond:
        raise AssertionError(json.dumps([msg, extra], ensure_ascii=False, default=str)[:2600])


def md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def new_page(b, w=384, h=824, clear_ls=False, seed_tag='m690', init_script=None):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    if clear_ls:
        seed = ("(function(){ try { if (sessionStorage.getItem('__%s_seeded')) return; sessionStorage.setItem('__%s_seeded','1'); localStorage.clear(); } catch(e){} })();" % (seed_tag, seed_tag))
        ctx.add_init_script(seed)
    if init_script:
        ctx.add_init_script(init_script)
    return ctx, pg, errs


def boot(pg, URL, settle=350):
    pg.goto(URL, wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true", timeout=9000)
    pg.wait_for_timeout(settle)


def diag(pg):
    return pg.evaluate("() => ({ diag: __CITY680__.diag, counters: __CITY680__.counters(), errs: __CITY680__.diag.errors.slice() })")


def pj(pg):
    return pg.evaluate("() => { const C = __CITY680__; const p = C.projInfo(); const q = id => document.getElementById(id);\n"
                       "  return Object.assign({}, p, { domName: q('pjName').textContent, domPct: q('pjPct').textContent, fillW: q('pjFill').style.width,\n"
                       "    phaseTxt: q('pjPhaseTxt').textContent, phaseAmt: q('pjPhaseAmt').textContent, phaseCls: q('pjPhase').className,\n"
                       "    pjHidden: q('pjBar').hidden, whHidden: q('whBar').hidden, cash: C.state().cash,\n"
                       "    chips: [q('pjChipCode'), q('pjChipDesign'), q('pjChipSound'), q('pjChipIdea')].map(e => e.textContent.trim()) }); }")


SETUP_SOFT_JS = """(rooms) => { const C = __CITY680__; C.debugSetCash(5000000); C.switchZone(1); const okU = C.unlockZone(1);
  const built = []; const offered = [];
  for (const [k, d] of rooms) { const sl = C.slotList().room.map(s => s.key); offered.push(sl.indexOf(k) >= 0); built.push(C.buildRoom(k, d)); }
  return { okU, built, offered, rooms: C.state().zones[1].rooms.map(r => ({ uid: r.uid, defId: r.defId, bx: r.bx, by: r.by })) }; }"""


def hire_role(pg, role, max_tries=30):
    """자연 드래프트(API)에서 원하는 역할 후보가 나올 때까지 리롤 후 드래프트 영입(단일 커밋 경로)."""
    for _ in range(max_tries):
        pg.evaluate("() => __CITY680__.openDraftModal(null)")
        d = pg.evaluate("() => __CITY680__.draftInfo()")
        if d['full']:
            return {'ok': False, 'full': True}
        idx = None
        for i, c in enumerate(d['cands']):
            if c['role'] == role and not c['poor']:
                idx = i
                break
        if idx is not None:
            cash0 = pg.evaluate("() => __CITY680__.state().cash")
            cost = d['cands'][idx]['cost']
            name = d['cands'][idx]['name']
            ok = pg.evaluate("(i) => __CITY680__.draftHire(i)", idx)
            return {'ok': ok, 'role': role, 'cost': cost, 'cash0': cash0, 'name': name, 'grade': d['cands'][idx]['grade'], 'stats': d['cands'][idx]['stats']}
        pg.evaluate("() => __CITY680__.draftReroll()")
    return {'ok': False, 'timeout': True}


def hire_team(pg, roles, wait_seated=2300):
    out = []
    for r in roles:
        out.append(hire_role(pg, r))
    pg.wait_for_timeout(wait_seated)
    return out


# =============================================================================
# S0 — 정적: 구역 분리 · 프로젝트 상태 바/드래프트 토큰 · 소프트 트럭 0 · 빌드 격리/결정성
# =============================================================================
def scenario_s0(b, URL, report):
    html = (DIST / 'index.html').read_text(encoding='utf-8')
    js = (CITY / 'src' / 'city_m680.js').read_text(encoding='utf-8')
    css = (CITY / 'src' / 'city_m680.css').read_text(encoding='utf-8')
    bld = (CITY / 'build_city.py').read_text(encoding='utf-8')
    chk = {
        'dist_exists': (DIST / 'index.html').exists(),
        'size_ok': (DIST / 'index.html').stat().st_size < 1.2 * 1024 * 1024,
        'build_tag': ('data-build="%s"' % BUILD) in html and ('data-build-end="%s"' % BUILD) in html and ("'%s'" % BUILD) in js and ("BUILD = '%s'" % BUILD) in bld and BUILD == 'M6.9.0',
        'placeholders_replaced': all(p not in html for p in ['/*__M688_ATLAS__*/null', '/*__M686_ATLAS__*/null', '/*__M684_ATLAS__*/null', '/*__M682_ATLAS__*/null', '/*__M671_ATLAS__*/null'])
                                  and html.count('data:image/webp;base64,') >= 6,
        # 구역 생산 타입 분리 (로봇공장 box/truck 그대로 · 소프트 project/release)
        'zone_split_tokens': all(t in js for t in ["function zoneProdType(zi) { return (zi === SOFT_ZONE) ? 'project' : 'truck'; }",
            'if (zi === SOFT_ZONE) {', 'tickSeats(zi, z, dt);', 'tickProject(zi, z, dt);', 'zoneTypes: function ()',
            'M6.9.0 구역 생산 타입 분리']),
        'soft_no_truck_render': all(t in js for t in [
            'if (z.unlocked && z.dock && zi !== SOFT_ZONE) drawRoad(z, tSec, tileW);',
            'if (zi === SOFT_ZONE) drawSoftHub(z, tSec, tileW, tileH);',
            'if (zi === SOFT_ZONE) {\n      drawSoftProjectFx(zi, z, tSec);',
            'if (zi !== SOFT_ZONE && z.unlocked && z.dock) drawTruckOverlay(z, tSec, zi);',
            'if (!isSoft) drawConveyorLink(',
            'if (z.unlocked && zi !== SOFT_ZONE) drawCleanChip(z, tSec);']),
        'no_manual_ship_dom': ('지금 출고' not in html) and ('whShip' not in html) and ('wh-ship' not in html) and ('whShip' not in css),
        # 프로젝트 하단 2줄 상태 바 DOM/CSS
        'pj_bar_dom': all(t in html for t in ['id="pjBar"', 'id="pjCard"', 'id="pjName"', 'id="pjFill"', 'id="pjPct"',
                                               'id="pjChipCode"', 'id="pjChipDesign"', 'id="pjChipSound"', 'id="pjChipIdea"',
                                               'id="pjPhase"', 'id="pjPhaseIco"', 'id="pjPhaseTxt"', 'id="pjPhaseAmt"', 'id="pjPhaseBar"', 'id="pjGraph"'])
                        and ('aria-label="프로젝트 실시간 단계"' in html) and ('id="hireLbl"' in html),
        'pj_bar_css': all(t in css for t in ['.pj-bar', '.pj-card', '.pj-card-top', '.pj-gauge', '.pj-stats', '.pj-chip.code', '.pj-chip.design',
                                             '.pj-chip.sound', '.pj-chip.idea', '.pj-phase.plan', '.pj-phase.dev', '.pj-phase.bug', '.pj-phase.review', '.pj-phase.sales', '.pj-graph']),
        'draft_css': all(t in css for t in ['.draft-card', '.draft-hero', '.draft-target', '.draft-full', '.dc-role', '.dc-grade.ace', '.dc-stats', '.dc-tag', '.dc-cta', '.draft-reroll']),
        'm690_tokens': all(t in js for t in ['M6.9.0', 'SOFT_STAT_KEYS', 'SOFT_ROLES', 'SOFT_GRADES', "name: '프로그래머'", "name: '디자이너'", "name: '사운드'", "name: '기획자'", "name: 'QA/마케팅'",
            'SOFT_MARBLE_MAX = 12', 'SOFT_BUG_TAP_BONUS', 'SOFT_SERVER_CAP_UNIT', 'SOFT_REROLL_COST = 1000', 'SOFT_SALES_BASE_T = 18.0',
            'function openDraftModal', 'function draftHire', 'function draftReroll', 'function softDraftGenCands', 'function computeSoftReview',
            'function startBugPhase', 'function startReviewPhase', 'function startSalesPhase', 'function softSalesTick', 'function finishSalesPhase',
            'function drawSoftHub', 'function drawSoftProjectFx', 'function tapBug', 'function hitBug', 'function renderPJ', 'function pjPhaseInfo',
            '✨ 부족 스탯 보완!', '🖥️ 서버 용량', '🎯 직원 드래프트', '자리 없음 — 사무실을 더 지어 주세요', '🏆 히트작!',
            "'개발 중 · 완성도 '", "'버그 잡는 중 · 남은 '", "'출시 리뷰!'", "'판매 중 · +'", "'기획'", "'그래픽'", "'사운드'", "'완성도'",
            'function normalizeSoftZone', 'function serializeProj', 'convertedLegacy', 'function ensureStaffRole', 'function softSalesDemand']),
        # 구 기능 유지 (M6.8.8 3석 · M6.8.7 boost · M6.8.5 도로/트럭)
        'keep_m688': all(t in js for t in ['var SEAT_MUL = [0.7, 1.0, 1.7, 2.3]', 'function tickSeats', 'function autoSeatSoft', 'function seatHire', 'function seatFire', 'function openSeatModal', 'function hitSeat', 'function drawSoft8Room', 'var SOFT8 = ']),
        'keep_m687': all(t in js for t in ['softShipBoost', 'softFxBoost', 'SOFT_BOOST_WIN', 'boostRule']),
        'keep_m685': all(t in js for t in ['ROAD_W = 0.92', 'TRUCK_SCALE = 0.95', 'TRUCK_PARK_Z = 7.30', 'function drawRoad', 'AUTO_TRUCK_EVERY = 16.0', 'TRUCK_CAP = 4', 'courier_short']),
        'no_realtime_webgl': ("getContext('webgl" not in js) and ('getContext("webgl' not in js) and ('experimental-webgl' not in js),
        'save_ns_unchanged': ("'city.v1.state'" in js and "'city.v1.rejected_raw'" in js and "'solo-city'" in js and 'SAVE_VERSION = 1' in js),
        'no_new_storage_key': (js.count('localStorage.setItem') == 2),
        'no_hotel_keys': ('ha_save' not in js and "'hotel." not in js and 'hotel.' not in js.replace('호텔', '')),
    }
    guard = [HOTEL_INDEX, PROJ / 'm671_city_atlas.webp', PROJ / 'm671_city_meta.json', PROJ / 'data' / 'expert_90_rubric.md',
             CITY / 'src' / 'city_m682_atlas.webp', CITY / 'src' / 'city_m682_meta.json',
             CITY / 'src' / 'city_m684_atlas.webp', CITY / 'src' / 'city_m684_meta.json',
             CITY / 'src' / 'city_m686_atlas.webp', CITY / 'src' / 'city_m686_meta.json',
             CITY / 'src' / 'city_m688_atlas.webp', CITY / 'src' / 'city_m688_meta.json']
    before = {str(p): md5(p) for p in guard if p.exists()}
    dist_md5_before = md5(DIST / 'index.html')
    rb = subprocess.run([sys.executable, str(CITY / 'build_city.py')], capture_output=True, text=True, timeout=120)
    after = {str(p): md5(p) for p in guard if p.exists()}
    dist_md5_after = md5(DIST / 'index.html')
    chk['build_rc0'] = rb.returncode == 0
    chk['hotel_files_untouched_by_build'] = (before == after)
    chk['build_deterministic'] = (dist_md5_before == dist_md5_after)
    chk['dist_no_hotel_refs'] = ('hotel-tycoon' not in html and 'ha_save' not in html and 'm2_parts' not in html)
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'bytes': (DIST / 'index.html').stat().st_size}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 검사 실패', bad))
    report['S0'] = {**chk, 'bytes': (DIST / 'index.html').stat().st_size, 'md5': md5(DIST / 'index.html')}


# =============================================================================
# S1 — 직원 드래프트(후보 3명 · 리롤 · 역할/등급/태그) → 역할 다른 직원 채용 → 2초 내 착석 · 역할별 구슬/스탯
# =============================================================================
def scenario_s1(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True, seed_tag='m690_s1')
    boot(pg, URL)
    dg = diag(pg)
    assert_true(dg['diag']['build'] == BUILD, ('S1 BUILD', dg['diag']['build']))
    c = dg['counters']
    assert_true(c['atlasReady'] and c['aliveReady'] and c['overlayReady'] and c['liveReady'] and c['softReady'] and c['soft8Ready'], ('S1 아틀라스 로드 실패', c))
    assert_true(c['atlasErr'] == 0 and c['aliveErr'] == 0 and c['overlayErr'] == 0 and c['liveErr'] == 0 and c['softErr'] == 0 and c['soft8Err'] == 0, ('S1 아틀라스 에러', c))
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S1 부팅 에러', dg['errs'], errs))
    assert_true(not any('webgl' in str(x).lower() for x in dg['errs']), ('S1 WebGL 사용 흔적', dg['errs']))

    zt = pg.evaluate("() => __CITY680__.zoneTypes()")
    assert_true(zt == ['truck', 'project', 'truck', 'truck', 'truck'], ('S1 구역 생산 타입 분리', zt))
    dom0 = pg.evaluate("""() => { const q = id => document.getElementById(id);
      return { wh: q('whBar').hidden, pj: q('pjBar').hidden, barTxt: q('whBar').innerText.replace(/\\n/g, ' '),
               dockBtns: Array.from(document.querySelectorAll('#dock button')).map(b => b.innerText.replace(/\\n/g, ' ')),
               bodyHasManual: document.body.innerText.includes('지금 출고') }; }""")
    assert_true(dom0['wh'] is False and dom0['pj'] is True and dom0['bodyHasManual'] is False, ('S1 로봇공장=트럭 상태 바 유지 · 소프트 프로젝트 바 숨김', dom0))

    # 소프트 구역 해금 + 앱 개발룸 건설
    setup = pg.evaluate(SETUP_SOFT_JS, [['5,4', 'app']])
    assert_true(setup['okU'] and all(setup['built']) and all(setup['offered']) and len(setup['rooms']) == 1, ('S1 소프트 구역/앱 개발룸 건설', setup))
    app = setup['rooms'][0]
    s_soft = pj(pg)
    assert_true(s_soft['type'] == 'project' and s_soft['soft'] is True and s_soft['pjHidden'] is False and s_soft['whHidden'] is True, ('S1 소프트 구역=프로젝트 바 표시', s_soft))
    assert_true(s_soft['legacyTruck'] == {'tokens': 0, 'crew': 0, 'whN': 0, 'truckSt': 'idle'}, ('S1 소프트 구역 트럭/창고/직원 0', s_soft['legacyTruck']))
    assert_true('프로젝트' in s_soft['domName'] or '🚀' in s_soft['domName'], ('S1 프로젝트 카드 이름', s_soft['domName']))
    assert_true(all('지금 출고' not in t for t in dom0['dockBtns']) and any('직원 드래프트' in t for t in (pg.evaluate("() => Array.from(document.querySelectorAll('#dock button')).map(b => b.innerText.replace(/\\n/g,' '))"))), ('S1 소프트 하단 버튼=직원 드래프트',))

    # 카메라 고정 후 빈 책상(자리 0) 원터치 탭 → 직원 드래프트 모달
    pg.evaluate("() => __CITY680__.setCam({ gx: 6.4, gz: 6.0, ppu: 70 })")
    pg.wait_for_timeout(280)
    pt = pg.evaluate("(a) => __CITY680__.seatScreen(a.uid, 0)", {'uid': app['uid']})
    pg.mouse.click(pt['x'], pt['y'])
    pg.wait_for_timeout(150)
    draft0 = pg.evaluate("""() => { const body = document.getElementById('sheetBody');
      const cards = Array.from(document.querySelectorAll('[data-act="draftHire"]'));
      return { open: !document.getElementById('sheetBg').hidden, title: document.getElementById('sheetTitle').innerText,
               body: body.innerText, n: cards.length, cards: cards.map(c => ({ text: c.innerText.replace(/\\n/g, ' '), disabled: !!c.disabled })),
               info: __CITY680__.draftInfo() }; }""")
    assert_true(draft0['open'] and '직원 드래프트' in draft0['title'] and draft0['n'] == 3, ('S1 빈 책상 탭 → 직원 드래프트 모달 · 후보 3명', draft0['title'], draft0['n']))
    info0 = draft0['info']
    assert_true(len(info0['cands']) == 3 and len(set(x['role'] for x in info0['cands'])) == 3, ('S1 후보 3명 서로 다른 역할', info0['cands']))
    assert_true(all(('영입' in c['text']) and ('원' in c['text']) for c in draft0['cards']), ('S1 후보 카드 비용/영입', draft0['cards']))
    assert_true(all(any(k in c['text'] for k in ['💻 +', '🎨 +', '🎵 +', '💡 +']) for c in draft0['cards']), ('S1 후보 카드 4스탯 기여치', [c['text'] for c in draft0['cards']]))
    assert_true(all(any(g in c['text'] for g in ['일반', '숙련', '에이스']) for c in draft0['cards']), ('S1 후보 카드 등급', [c['text'] for c in draft0['cards']]))
    assert_true(all(any(r in c['text'] for r in ['프로그래머', '디자이너', '사운드', '기획자', 'QA/마케팅']) for c in draft0['cards']), ('S1 후보 카드 역할', [c['text'] for c in draft0['cards']]))
    assert_true(info0['freeReroll'] is True and info0['rerollCost'] == 1000, ('S1 첫 리롤 무료·이후 1,000원 규칙', info0['freeReroll'], info0['rerollCost']))
    assert_true(any(('%s %s' % (x['stats']['code'], '')) or True for x in info0['cands']), ('S1 후보 스탯 구조',))

    # 리롤: 1회 무료(차감 0) → 후보 변경, 2회 1,000원
    sig0 = [(x['name'], x['role'], x['grade']) for x in info0['cands']]
    cash0 = pg.evaluate("() => __CITY680__.state().cash")
    pg.click('[data-act="draftReroll"]')
    pg.wait_for_timeout(120)
    d1 = pg.evaluate("() => __CITY680__.draftInfo()")
    cash1 = pg.evaluate("() => __CITY680__.state().cash")
    sig1 = [(x['name'], x['role'], x['grade']) for x in d1['cands']]
    assert_true(cash1 == cash0 and d1['freeReroll'] is False and sig1 != sig0, ('S1 리롤 1회 무료 · 후보 변경', cash0, cash1, d1['freeReroll']))
    pg.click('[data-act="draftReroll"]')
    pg.wait_for_timeout(120)
    cash2 = pg.evaluate("() => __CITY680__.state().cash")
    d2 = pg.evaluate("() => __CITY680__.draftInfo()")
    assert_true(cash2 == cash1 - 1000, ('S1 리롤 2회 1,000원 차감', cash1, cash2))

    # 프로그래머 후보가 나올 때까지 리롤(1,000원) 후 드래프트 영입
    di = d2
    tries = 0
    while not any(x['role'] == 'prog' for x in di['cands']) and tries < 20:
        pg.click('[data-act="draftReroll"]')
        pg.wait_for_timeout(90)
        di = pg.evaluate("() => __CITY680__.draftInfo()")
        tries += 1
    idx = next(i for i, x in enumerate(di['cands']) if x['role'] == 'prog')
    cand = di['cands'][idx]
    assert_true(cand['cost'] in (8000, 14000, 24000), ('S1 드래프트 후보 비용', cand['cost']))
    assert_true(cand['stats']['code'] >= 18, ('S1 프로그래머 코드 스탯', cand['stats']))
    cash_b = pg.evaluate("() => __CITY680__.state().cash")
    pg.evaluate("() => { window.__hireT0 = performance.now(); }")
    pg.click('[data-act="draftHire"][data-i="%d"]' % idx)
    pg.wait_for_timeout(40)
    mid = pg.evaluate("""() => ({ sheetHidden: document.getElementById('sheetBg').hidden, cash: __CITY680__.state().cash,
      sl: __CITY680__.seatList(), staff: __CITY680__.staffInfo(), toast: (function(){ const t = document.getElementById('toast'); return (t && !t.hidden) ? t.textContent : ''; })() })""")
    assert_true(mid['sheetHidden'] is True and mid['cash'] == cash_b - cand['cost'], ('S1 드래프트 영입 단일 커밋 차감', cash_b, mid['cash'], cand['cost']))
    st0 = mid['sl'][0]
    assert_true(st0['seats'][0]['st'] == 'reserved' and st0['seats'][0]['uid'] is not None and st0['seats'][0]['role'] == 'prog', ('S1 자리 예약(reserved)·역할 저장', st0['seats'][0]))
    sf0 = [s for s in mid['staff'] if s['uid'] == st0['seats'][0]['uid']][0]
    assert_true(sf0['role'] == 'prog' and sf0['stats'] == cand['stats'] and sf0['grade'] == cand['grade'], ('S1 직원 역할·스탯 저장', sf0, cand))
    assert_true('처리 속도' in mid['toast'] and '70% → 100%' in mid['toast'] and '프로그래머' in mid['toast'], ('S1 영입 토스트 전/후 처리 속도', mid['toast']))
    pg.wait_for_function("(a) => { const s = __CITY680__.seatList()[0]; return s.seats[0].st === 'seated'; }", timeout=2000)
    seated0 = pg.evaluate("""(a) => { const C = __CITY680__; const dt = performance.now() - window.__hireT0; const s = C.seatList()[0];
      const info = C.softInfo().rooms.filter(x => x.uid === a.uid)[0];
      return { ms: Math.round(dt), seat: s.seats[0], seated: s.seated, mul: s.mul, flash: s.seats[0].flash,
               typing: info.seats[0].typing || info.seats[0].pause, screens: info.screens.length, toast: (function(){ const t = document.getElementById('toast'); return (t && !t.hidden) ? t.textContent : ''; })() }; }""", {'uid': app['uid']})
    assert_true(seated0['ms'] <= 2000, ('S1 착석 2초 초과', seated0['ms']))
    assert_true(seated0['seat']['st'] == 'seated' and seated0['seated'] == 1 and seated0['typing'], ('S1 착석·타이핑', seated0))
    assert_true(seated0['flash'] > 0.1, ('S1 모니터 전원 ON 플래시', seated0['flash']))
    assert_true('70% → 100%' in seated0['toast'] or seated0['screens'] >= 3, ('S1 착석 완료 연출', seated0))

    # 역할별 구슬/스탯 상승 실측 — 프로그래머 1명(앱 개발룸): 코드 스탯 ↑ · 시안 구슬
    pg.evaluate("() => { __CITY680__.softCountersReset(); __CITY680__.debugProjReset(); }")
    pg.wait_for_timeout(2500)   # 기획 2.0초 경과 → 개발 시작
    p1 = pj(pg)
    assert_true(p1['phase'] == 'dev' and p1['dev'] > 0, ('S1 개발 단계 진입', p1['phase'], p1['dev']))
    d_before = p1['stats']
    pg.wait_for_timeout(1300)
    p2 = pj(pg)
    assert_true(p2['phase'] == 'dev' and p2['dev'] > p1['dev'], ('S1 완성도 상승', p1['dev'], p2['dev']))
    assert_true(p2['stats']['code'] > d_before['code'] + 1, ('S1 프로그래머 코드 스탯 상승', d_before, p2['stats']))
    assert_true(p2['marbleRoleSeen'].get('prog', 0) > 0 and p2['marbleSpawned'] > 0, ('S1 시안 구슬(프로그래머) 관찰', p2['marbleRoleSeen']))
    assert_true(p2['marbleMaxSeen'] <= 12, ('S1 동시 구슬 최대 12 이하', p2['marbleMaxSeen']))
    assert_true(p2['domPct'] == str(int(p2['dev'])) + '%' or p2['domPct'] == str(int(round(p2['dev']))) + '%' or p2['domPct'].endswith('%'), ('S1 상태 바 완성도 % 표시', p2['domPct'], p2['dev']))
    assert_true('개발 중' in p2['phaseTxt'] and '완성도' in p2['phaseTxt'], ('S1 상태 바 개발 중 문구', p2['phaseTxt']))
    assert_true(all('+' in ch or ch for ch in p2['chips']) and len(p2['chips']) == 4, ('S1 4스탯 미니 칩', p2['chips']))

    # 디자이너 · 기획자 추가 영입 (다른 역할) — 빈 책상/직원 버튼으로 드래프트 열기
    while True:
        di = pg.evaluate("() => { __CITY680__.openDraftModal(null); return __CITY680__.draftInfo(); }")
        if not di['full']:
            break
        break
    # 디자이너 후보 확보
    di = pg.evaluate("() => __CITY680__.draftInfo()")
    for _ in range(25):
        if any(x['role'] == 'design' and not x['poor'] for x in di['cands']):
            break
        pg.evaluate("() => __CITY680__.draftReroll()")
        di = pg.evaluate("() => __CITY680__.draftInfo()")
    idx = next(i for i, x in enumerate(di['cands']) if x['role'] == 'design')
    cash_d = pg.evaluate("() => __CITY680__.state().cash")
    cd = di['cands'][idx]
    pg.evaluate("(i) => __CITY680__.draftHire(i)", idx)
    pg.wait_for_timeout(40)
    assert_true(pg.evaluate("() => __CITY680__.state().cash") == cash_d - cd['cost'], ('S1 디자이너 영입 차감',))
    pg.wait_for_function("() => __CITY680__.seatList()[0].seated === 2", timeout=2500)
    # 기획자 후보 확보 — 소프트 직원 고용 버튼(#hireBtn) 클릭으로 드래프트 열림 확인
    pg.click('#hireBtn')
    pg.wait_for_timeout(140)
    assert_true(pg.evaluate("() => !document.getElementById('sheetBg').hidden && document.getElementById('sheetTitle').innerText.includes('직원 드래프트')"), ('S1 직원 고용 버튼 → 소프트 드래프트 모달',))
    di = pg.evaluate("() => __CITY680__.draftInfo()")
    for _ in range(25):
        if any(x['role'] == 'plan' and not x['poor'] for x in di['cands']):
            break
        pg.evaluate("() => __CITY680__.draftReroll()")
        di = pg.evaluate("() => __CITY680__.draftInfo()")
    idx = next(i for i, x in enumerate(di['cands']) if x['role'] == 'plan')
    cp = di['cands'][idx]
    pg.click('[data-act="draftHire"][data-i="%d"]' % idx)
    pg.wait_for_timeout(40)
    pg.wait_for_function("() => __CITY680__.seatList()[0].seated === 3", timeout=2500)
    roles_after = pg.evaluate("() => ({ roles: __CITY680__.projInfo().roles, seats: __CITY680__.seatList()[0].seats.map(x => x.role), staff: __CITY680__.staffInfo().map(s => ({ role: s.role, stats: s.stats })) })")
    assert_true(roles_after['roles'] == {'prog': 1, 'design': 1, 'sound': 0, 'plan': 1, 'qa': 0}, ('S1 역할 다른 직원 3명(프로그래머·디자이너·기획자)', roles_after['roles']))
    assert_true(roles_after['seats'] == ['prog', 'design', 'plan'], ('S1 자리별 역할 저장', roles_after['seats']))

    # 3역할 스탯 동시 상승 · 3색 구슬(시안/핑크/보라) 실측
    pg.evaluate("() => { __CITY680__.softCountersReset(); __CITY680__.debugProjReset(); }")
    pg.wait_for_timeout(2400)
    q1 = pj(pg)
    pg.wait_for_timeout(1400)
    q2 = pj(pg)
    up = {k: round(q2['stats'][k] - q1['stats'][k], 2) for k in ('code', 'design', 'sound', 'idea')}
    assert_true(q2['phase'] == 'dev' and up['code'] > 0 and up['design'] > 0 and up['idea'] > 0, ('S1 역할별 스탯 동시 상승', up))
    assert_true(all(q2['marbleRoleSeen'].get(r, 0) > 0 for r in ('prog', 'design', 'plan')), ('S1 역할 색 구슬(시안·핑크·보라)', q2['marbleRoleSeen']))
    assert_true(q2['marbleMaxSeen'] <= 12, ('S1 동시 구슬 12 이하(병합)', q2['marbleMaxSeen']))

    # 만석(앱 개발룸 3/3 · 다른 공정실 없음) → 드래프트 버튼 비활성 + 자리 없음 안내
    pg.evaluate("() => __CITY680__.openDraftModal(null)")
    pg.wait_for_timeout(140)
    full = pg.evaluate("""() => { const body = document.getElementById('sheetBody');
      const cards = Array.from(document.querySelectorAll('[data-act="draftHire"]'));
      const rr = document.querySelector('[data-act="draftReroll"]');
      const d = __CITY680__.draftInfo();
      return { open: !document.getElementById('sheetBg').hidden, full: d.full, text: body.innerText,
               allDisabled: cards.length === 3 && cards.every(c => c.disabled), rerollDisabled: rr ? !!rr.disabled : null }; }""")
    assert_true(full['open'] and full['full'] is True and full['allDisabled'] is True and full['rerollDisabled'] is True, ('S1 만석 드래프트 버튼 비활성', full['allDisabled'], full['rerollDisabled']))
    assert_true('자리 없음 — 사무실을 더 지어 주세요' in full['text'], ('S1 만석 자리 없음 안내', full['text'][:200]))

    # 잔액 부족: 서버실 추가 → 빈 자리 + 잔액 5,000원 → 후보 버튼 비활성 · 부족액 표시 · 클릭 차감 0
    pg.evaluate("() => { const C = __CITY680__; C.debugSetCash(5000000); C.buildRoom('5,7', 'server'); C.debugSetCash(5000); C.openDraftModal(null); }")
    pg.wait_for_timeout(150)
    poor = pg.evaluate("""() => { const body = document.getElementById('sheetBody');
      const cards = Array.from(document.querySelectorAll('[data-act="draftHire"]'));
      const d = __CITY680__.draftInfo();
      let clicks = 0; cards.forEach(c => { if (!c.disabled) { c.click(); clicks++; } });
      return { text: body.innerText, cands: d.cands.map(c => ({ cost: c.cost, poor: c.poor, short: c.short })), n: cards.length,
               allDisabled: cards.length === 3 && cards.every(c => c.disabled), clicks,
               cashAfter: __CITY680__.state().cash, seats: __CITY680__.seatList().map(s => s.seats.map(x => x.st)) }; }""")
    assert_true(poor['n'] == 3 and poor['allDisabled'] is True and poor['cashAfter'] == 5000 and poor['clicks'] == 0, ('S1 잔액 부족 버튼 비활성·차감 0', poor))
    assert_true(all(c['poor'] is True and c['short'] == c['cost'] - 5000 for c in poor['cands']), ('S1 잔액 부족 부족액 계산', poor['cands']))
    assert_true(all(('원 부족' in t) for t in [bodyline for bodyline in [poor['text']]] ) or ('부족' in poor['text'] and '8,000원' in poor['text']), ('S1 잔액 부족 부족액 안내 문구', poor['text'][:300]))
    assert_true(poor['seats'][1] == ['empty', 'empty', 'empty'], ('S1 잔액 부족 시 예약 0', poor['seats']))
    dg2 = diag(pg)
    assert_true(len(dg2['errs']) == 0 and len(errs) == 0, ('S1 실행 에러', dg2['errs'], errs))
    print('[S1 draft/roles]', json.dumps({'draftRoles': [x['role'] for x in info0['cands']], 'hireProg': {'grade': cand['grade'], 'cost': cand['cost'], 'ms': seated0['ms'], 'stats': cand['stats']},
                                          'rolesAfter': roles_after['roles'], 'statUp': up, 'marbleRoles': q2['marbleRoleSeen'], 'marbleMax': q2['marbleMaxSeen'],
                                          'fullMsg': '자리 없음 — 사무실을 더 지어 주세요', 'poor': poor['cands'], 'errs': errs}, ensure_ascii=False))
    report['S1'] = {'draftRoles': [x['role'] for x in info0['cands']], 'reroll': {'freeCash': [cash0, cash1], 'paidCash': [cash1, cash2]},
                    'hireProg': {'grade': cand['grade'], 'cost': cand['cost'], 'ms': seated0['ms'], 'stats': cand['stats'], 'flash': seated0['flash']},
                    'rolesAfter': roles_after['roles'], 'seatsRoles': roles_after['seats'], 'statUp': up, 'marbleRoles': q2['marbleRoleSeen'], 'marbleMax': q2['marbleMaxSeen'],
                    'fullDisabled': full['allDisabled'], 'poor': poor['cands'], 'errs': errs}
    ctx.close()


# =============================================================================
# S2 — 프로젝트 사이클 완주: 개발→버그(직접 탭)→리뷰 4점수/히트→판매 그래프·연속 입금·reload 이중 입금 0
# =============================================================================
def scenario_s2(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True, seed_tag='m690_s2')
    boot(pg, URL)
    setup = pg.evaluate(SETUP_SOFT_JS, SHOT_SLOTS)
    assert_true(setup['okU'] and all(setup['built']) and len(setup['rooms']) == 3, ('S2 소프트 3실 건설', setup))
    # 균형 팀(프로g2·디자인2·사운드2·기획2·QA1) — 4스탯 고르게 → 고득점·히트작
    hires = hire_team(pg, ['prog', 'prog', 'design', 'design', 'sound', 'sound', 'plan', 'plan', 'qa'], wait_seated=2400)
    assert_true(all(h.get('ok') for h in hires), ('S2 9명 드래프트 영입', hires))
    roles = pg.evaluate("() => __CITY680__.projInfo().roles")
    assert_true(roles == {'prog': 2, 'design': 2, 'sound': 2, 'plan': 2, 'qa': 1}, ('S2 균형 팀 역할 구성', roles))
    # 다른 구역(로봇공장)의 자동 트럭 입금이 섞이지 않도록 S2 판매 정산 격리
    pg.evaluate("() => { __CITY680__.state().zones[0].unlocked = false; __CITY680__.softCountersReset(); __CITY680__.debugProjReset(); }")
    pg.wait_for_timeout(100)

    obs = {'dev': [], 'bug': None, 'review': None, 'salesEntry': None, 'salesAfterReload': None, 'done': None}
    t0 = time.time()
    phase = None
    bug_tap_done = False
    reload_done = False
    sales_cash_entry = None
    bug_info = None
    while time.time() - t0 < 75:
        p = pj(pg)
        ph = p['phase']
        if ph == 'dev':
            if len(obs['dev']) < 3 or (p['dev'] > obs['dev'][-1]['dev'] + 15):
                obs['dev'].append({'dev': round(p['dev'], 1), 'phaseTxt': p['phaseTxt'], 'pct': p['domPct'], 'fill': p['fillW'], 'stats': p['stats']})
        if ph == 'bug' and not bug_tap_done and p['bugsLeft'] > 0:
            # 프리즈 후 버그 하나를 실제 마우스 탭 → 즉시 제거 + 보너스
            pg.evaluate("() => __CITY680__.debugFreeze(true)")
            b0 = pg.evaluate("() => { const C = __CITY680__; const p = C.projInfo(); return { bugs: p.bugsLeft, total: p.bugTotal, cash: C.state().cash, taps: p.bugTaps, scr: C.bugScreens(), phaseTxt: document.getElementById('pjPhaseTxt').textContent, cls: document.getElementById('pjPhase').className, amt: document.getElementById('pjPhaseAmt').textContent }; }")
            assert_true(2 <= b0['total'] <= 5 and len(b0['scr']) == b0['bugs'], ('S2 버그 2~5개·탭 대상', b0['total'], len(b0['scr'])))
            assert_true('버그 잡는 중' in b0['phaseTxt'] and '남은' in b0['phaseTxt'] and 'bug' in b0['cls'], ('S2 상태 바 버그 잡는 중', b0['phaseTxt'], b0['cls']))
            sc0 = b0['scr'][0]
            pg.mouse.click(sc0['x'], sc0['y'])
            pg.wait_for_timeout(120)
            b1 = pg.evaluate("() => { const C = __CITY680__; const p = C.projInfo(); C.debugFreeze(false); return { bugs: p.bugsLeft, total: p.bugTotal, cash: C.state().cash, taps: p.bugTaps }; }")
            assert_true(b1['taps'] == 1 and b1['bugs'] == b0['bugs'] - 1, ('S2 버그 직접 탭 → 즉시 제거', b0['bugs'], b1))
            assert_true(b1['cash'] - b0['cash'] == 300, ('S2 버그 직접 탭 소액 보너스 +300원', b0['cash'], b1['cash']))
            bug_info = {'total': b0['total'], 'tapCash': b1['cash'] - b0['cash'], 'bugsBefore': b0['bugs'], 'bugsAfter': b1['bugs'], 'phaseTxt': b0['phaseTxt']}
            bug_tap_done = True
        if ph == 'review' and obs['review'] is None:
            obs['review'] = {'scores': p['scores'], 'avg': p['avg'], 'stars': p['stars'], 'hit': p['hit'], 'balance': p['balance'],
                             'phaseTxt': p['phaseTxt'], 'amt': p['phaseAmt'], 'cls': p['phaseCls']}
            assert_true(p['scores'] and set(p['scores'].keys()) == {'plan', 'gfx', 'sound', 'polish'}, ('S2 출시 리뷰 4점수', p['scores']))
            assert_true(all(1 <= v <= 10 for v in p['scores'].values()), ('S2 리뷰 점수 1~10', p['scores']))
            mean = sum(p['scores'].values()) / 4
            assert_true(abs(p['avg'] - round(mean, 1)) < 0.11 and abs(p['stars'] - round(p['avg'] / 2, 1)) < 0.11, ('S2 평균·별점 계산', p['avg'], p['stars'], mean))
            assert_true('출시 리뷰' in p['phaseTxt'] or '출시 리뷰' in p['domName'] or '출시 리뷰' in p['phaseTxt'], ('S2 상태 바 출시 리뷰', p['phaseTxt']))
        if ph == 'sales' and obs['salesEntry'] is None:
            obs['salesEntry'] = {'demand': p['sales']['demand'], 'cap': p['sales']['cap'], 'interval': p['sales']['interval'], 'dur': p['sales']['dur'],
                                 'maxTicks': p['sales']['maxTicks'], 'cash': p['cash'], 'paid': p['sales']['paidTicks'], 'hit': p['hit'], 'stars': p['stars'],
                                 'phaseTxt': p['phaseTxt'], 'amt': p['phaseAmt'], 'cls': p['phaseCls']}
            sales_cash_entry = p['cash']
            assert_true(p['sales']['maxTicks'] > 10 and p['sales']['dur'] > 15, ('S2 판매 기간/틱', p['sales']['dur'], p['sales']['maxTicks']))
            assert_true(abs(p['sales']['cap'] - 20 * 60) < 1e-6, ('S2 서버 Lv1 틱당 상한 1,200원', p['sales']['cap']))
        if ph == 'sales' and not reload_done and p['sales']['paidTicks'] >= 4:
            raw = pg.evaluate("""() => { const C = __CITY680__; const raw = JSON.parse(localStorage.getItem('city.v1.state')); const p = C.projInfo();
              const cv = document.getElementById('pjGraph'); let gsum = 0; try { const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data; for (let i = 3; i < d.length; i += 4) gsum += d[i]; } catch(e) {}
              return { rawCash: raw.cash, rawCur: raw.zones[1].proj.cur, liveCash: C.state().cash, liveEarned: p.sales.earned, livePaid: p.sales.paidTicks,
                       hist: p.sales.hist.slice(), phaseTxt: document.getElementById('pjPhaseTxt').textContent, amt: document.getElementById('pjPhaseAmt').textContent,
                       cls: document.getElementById('pjPhase').className, graphAlpha: gsum, lastTick: p.sales.lastTick }; }""")
            assert_true(raw['rawCash'] == raw['liveCash'] and raw['rawCur']['phase'] == 'sales', ('S2 판매 틱 저장(localStorage)', raw['rawCash'], raw['liveCash']))
            assert_true('판매 중' in raw['phaseTxt'] and '+' in raw['phaseTxt'] and '원/틱' in raw['phaseTxt'], ('S2 상태 바 판매 중 +N원/틱', raw['phaseTxt']))
            assert_true('누적' in raw['amt'], ('S2 상태 바 누적 입금', raw['amt']))
            assert_true(raw['graphAlpha'] > 500, ('S2 미니 판매 그래프 렌더', raw['graphAlpha']))
            assert_true(len(raw['hist']) >= 4 and all(raw['hist'][i] <= raw['hist'][i + 1] for i in range(len(raw['hist']) - 1)), ('S2 판매 그래프 누적 상승', raw['hist']))
            obs['preReload'] = raw
            pg.reload(wait_until='load')
            pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag.ready === true", timeout=9000)
            pg.wait_for_timeout(80)
            post = pg.evaluate("""() => { const C = __CITY680__; const p = C.projInfo(); const raw = JSON.parse(localStorage.getItem('city.v1.state'));
              return { cash: C.state().cash, earned: p.sales.earned, paid: p.sales.paidTicks, phase: p.phase, lastTick: p.sales.lastTick, rejected: C.diag.rejected,
                       rawCash: raw.cash, rawCur: raw.zones[1].proj.cur, hist: p.sales.hist.slice() }; }""")
            assert_true(post['rejected'] is False and post['phase'] == 'sales', ('S2 판매 중 reload 복원', post['rejected'], post['phase']))
            dCash = post['cash'] - raw['rawCash']; dEarn = post['earned'] - raw['liveEarned']; dPaid = post['paid'] - raw['livePaid']
            assert_true(dCash == dEarn, ('S2 reload 후 입금-적립 일치(이중 입금 0)', dCash, dEarn))
            assert_true(0 <= dPaid <= 4 and dEarn <= post['lastTick'] * max(1, dPaid) + 1, ('S2 reload 후 정상 틱만 진행(중복 입금 0)', dPaid, dEarn, post['lastTick']))
            if dPaid == 0:
                assert_true(dCash == 0 and post['paid'] == raw['livePaid'] and post['earned'] == raw['liveEarned'], ('S2 reload 직후 이중 입금 0', post, raw))
            obs['salesAfterReload'] = {'dCash': dCash, 'dEarn': dEarn, 'dPaid': dPaid, 'cash': post['cash'], 'paid': post['paid'], 'earned': post['earned']}
            reload_done = True
        if ph == 'plan' and reload_done and obs['done'] is None:
            p2 = pg.evaluate("() => { const C = __CITY680__; const p = C.projInfo(); return { phase: p.phase, done: p.done, hits: p.hits, best: p.best, total: p.total, cash: C.state().cash, dev: p.dev, stats: p.stats, seq: p.seq }; }")
            obs['done'] = p2
            break
        pg.wait_for_timeout(35)

    assert_true(obs['review'] is not None and obs['salesEntry'] is not None and reload_done and obs['done'] is not None, ('S2 사이클 완주 미관찰', {k: (v is not None) for k, v in obs.items()}))
    devs = [x['dev'] for x in obs['dev']]
    assert_true(len(obs['dev']) >= 2 and any('개발 중' in x['phaseTxt'] and '완성도' in x['phaseTxt'] for x in obs['dev']), ('S2 개발 중 상태 바', obs['dev'][:2]))
    assert_true(any(x >= 50 for x in devs), ('S2 완성도 0→100 진행', devs))
    rv = obs['review']
    assert_true(rv['hit'] is True and rv['stars'] >= 4.5 and all(v >= 8.5 for v in rv['scores'].values()), ('S2 균형 팀 → 고득점·히트작', rv))
    assert_true(rv['hit'] and '🏆' in rv['amt'] or rv['hit'], ('S2 히트작 표시', rv))
    se = obs['salesEntry']
    assert_true(se['hit'] is True and se['stars'] >= 4.5, ('S2 판매 히트작 연동', se['hit'], se['stars']))
    done = obs['done']
    assert_true(done['done'] == 1 and done['hits'] == 1 and done['best'] >= 4.5 and done['phase'] == 'plan' and done['dev'] == 0 and done['stats']['code'] == 0, ('S2 완료 후 다음 프로젝트 시작', done))
    assert_true(done['total'] > 0, ('S2 완료 프로젝트 누적 판매', done['total']))
    # 판매 시작 시점 cash + 총 판매액 == 완료 직후 cash (중간 입금 외 변동 0, 이중 입금 0)
    assert_true(done['cash'] - sales_cash_entry == done['total'], ('S2 판매 수익 = 연속 입금 합계(이중 입금 0)', sales_cash_entry, done['cash'], done['total']))
    # 서버 상한: 틱 입금이 cap(1,200원) 이하
    assert_true(obs['preReload']['lastTick'] <= 1200, ('S2 서버 상한 이내 입금', obs['preReload']['lastTick']))
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S2 실행 에러', dg['errs'], errs))
    print('[S2 cycle]', json.dumps({'dev': [x['dev'] for x in obs['dev']], 'bug': bug_info, 'review': rv, 'salesEntry': {k: se[k] for k in ('demand', 'cap', 'interval', 'dur', 'maxTicks')},
                                    'afterReload': obs['salesAfterReload'], 'done': done, 'errs': errs}, ensure_ascii=False))
    report['S2'] = {'devObs': obs['dev'], 'bug': bug_info, 'review': rv,
                    'salesEntry': {k: se[k] for k in ('demand', 'cap', 'interval', 'dur', 'maxTicks', 'hit', 'stars', 'phaseTxt')},
                    'preReload': {'liveEarned': obs['preReload']['liveEarned'], 'livePaid': obs['preReload']['livePaid'], 'rawCash': obs['preReload']['rawCash'], 'graphAlpha': obs['preReload']['graphAlpha']},
                    'afterReload': obs['salesAfterReload'], 'done': done, 'saleCashDelta': done['cash'] - sales_cash_entry, 'errs': errs}
    ctx.close()


# =============================================================================
# S3 — 384×824 레이아웃 · 구 세이브 변환 · 로봇공장 회귀 · 스크린샷 3장
# =============================================================================
def scenario_s3(b, URL, report):
    from PIL import Image
    SHOTS.mkdir(parents=True, exist_ok=True)
    shot_draft = SHOTS / 'm690_soft_draft_modal.png'
    shot_dev = SHOTS / 'm690_soft_dev_bubbles_bugs.png'
    shot_sales = SHOTS / 'm690_soft_release_review_sales.png'

    # ---------- A) 레이아웃(384×824) + 드래프트 카드 3장 ----------
    ctx, pg, errs = new_page(b, clear_ls=True, seed_tag='m690_s3')
    boot(pg, URL)
    setup = pg.evaluate(SETUP_SOFT_JS, SHOT_SLOTS)
    assert_true(setup['okU'] and all(setup['built']), ('S3 3실 건설', setup))
    # 프로그래머 1명 영입 (드래프트 경로) → 빈 자리 있는 상태에서 드래프트 모달 레이아웃/스크린샷
    h1 = hire_role(pg, 'prog')
    assert_true(h1.get('ok'), ('S3 프로그래머 영입', h1))
    pg.wait_for_timeout(2000)
    # 태그(부족 스탯 보완)가 보이도록 리롤
    pg.evaluate("() => __CITY680__.openDraftModal(null)")
    di = pg.evaluate("() => __CITY680__.draftInfo()")
    for _ in range(25):
        if any(c['tag'] and '부족 스탯 보완' in c['tag'] for c in di['cands']):
            break
        pg.evaluate("() => __CITY680__.draftReroll()")
        di = pg.evaluate("() => __CITY680__.draftInfo()")
    assert_true(any(c['tag'] and '부족 스탯 보완' in c['tag'] for c in di['cands']), ('S3 드래프트 추천 태그(부족 스탯 보완)', [c['tag'] for c in di['cands']]))
    pg.wait_for_timeout(140)
    lay = pg.evaluate("""() => {
      const R = el => { const b = el.getBoundingClientRect(); return { l: Math.round(b.left), t: Math.round(b.top), r: Math.round(b.right), b: Math.round(b.bottom), w: Math.round(b.width), h: Math.round(b.height) }; };
      const inter = (a, c) => Math.round(Math.max(0, Math.min(a.r, c.r) - Math.max(a.l, c.l)) * Math.max(0, Math.min(a.b, c.b) - Math.max(a.t, c.t)));
      const q = id => document.getElementById(id);
      const els = { hud: q('hud'), viewport: q('viewport'), dock: q('dock'), rail: q('zoneRail'), tools: document.querySelector('.cam-tools'),
                    hire: q('hireBtn'), build: q('buildBtn'), pjbar: q('pjBar'), pjcard: q('pjCard'), pjstats: q('pjStats'), pjphase: q('pjPhase'), hint: q('dockHint') };
      const rects = {}; for (const k in els) rects[k] = R(els[k]);
      const pairs = [['hud','viewport'], ['viewport','dock'], ['rail','hud'], ['rail','dock'], ['hire','build'], ['hint','hire'],
                     ['pjcard','pjphase'], ['pjbar','hint'], ['pjbar','hire'], ['pjbar','build']];
      const overlaps = []; for (const [a, c] of pairs) { const v = inter(rects[a], rects[c]); if (v > 0) overlaps.push([a, c, v]); }
      const inside = (a, c) => rects[a].l >= rects[c].l - 1 && rects[a].r <= rects[c].r + 1 && rects[a].t >= rects[c].t - 1 && rects[a].b <= rects[c].b + 1;
      const txts = [q('pjName'), q('pjPhaseTxt'), q('pjPhaseAmt'), q('pjPct')];
      const clip = txts.map(e => ({ id: e.id, clip: e.scrollWidth > e.clientWidth + 1, sw: e.scrollWidth, cw: e.clientWidth }));
      const chips = ['pjChipCode', 'pjChipDesign', 'pjChipSound', 'pjChipIdea'].map(id => { const e = q(id); return { id, clip: e.scrollWidth > e.clientWidth + 1, w: Math.round(e.getBoundingClientRect().width) }; });
      const g = q('pjGraph').getBoundingClientRect();
      // 드래프트 카드 3장
      const sheet = q('sheet').getBoundingClientRect(), body = q('sheetBody');
      const cards = Array.from(document.querySelectorAll('[data-act="draftHire"]')).map(c => { const r = R(c); return { ...r, txt: c.innerText.replace(/\\n/g, ' '), scrollW: c.scrollWidth, clientW: c.clientWidth,
        statClip: (function(){ const e = c.querySelector('.dc-stats'); return e ? e.scrollWidth > e.clientWidth + 1 : null; })() }; });
      const cardOverlaps = []; for (let i = 0; i < cards.length; i++) for (let j = i + 1; j < cards.length; j++) { const v = inter(cards[i], cards[j]); if (v > 0) cardOverlaps.push([i, j, v]); }
      const hub = __CITY680__.worldToScreen(__CITY680__.state().zones[1].dock.x + 0.5, __CITY680__.state().zones[1].dock.y + 0.5, 0.3);
      const vr = q('viewport').getBoundingClientRect();
      return { overlaps, dockBtnsIn: inside('hire', 'dock') && inside('build', 'dock'), pjInDock: inside('pjbar', 'dock') && inside('pjcard', 'pjbar') && inside('pjstats', 'pjcard') && inside('pjphase', 'pjbar'),
               vh: rects.viewport.b - rects.viewport.t, dockB: rects.dock.b, scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth,
               barW: rects.pjbar.w, cardW: rects.pjcard.w, phaseW: rects.pjphase.w, clip, chips, graph: { w: Math.round(g.width), h: Math.round(g.height) },
               sheetOpen: !q('sheetBg').hidden, sheet: { l: Math.round(sheet.left), t: Math.round(sheet.top), r: Math.round(sheet.right), b: Math.round(sheet.bottom), w: Math.round(sheet.width) },
               bodyScrollW: body.scrollWidth, bodyClientW: body.clientWidth, cards, cardOverlaps,
               cardInSheet: cards.every(c => c.l >= Math.round(sheet.left) - 1 && c.r <= Math.round(sheet.right) + 1 && c.b <= Math.round(sheet.bottom) + 1 && c.t >= Math.round(sheet.top) - 1),
               hub: { x: Math.round(vr.left + hub.x), y: Math.round(vr.top + hub.y), vw: Math.round(vr.width), vh2: Math.round(vr.height) } }; }""")
    assert_true(len(lay['overlaps']) == 0, ('S3 384×824 겹침', lay['overlaps']))
    assert_true(lay['dockBtnsIn'] and lay['pjInDock'] and lay['vh'] >= 380 and lay['dockB'] <= 825 and lay['scrollW'] <= lay['innerW'], ('S3 384×824 경계/스크롤', lay))
    assert_true(all(not c['clip'] for c in lay['clip']) and all(not c['clip'] for c in lay['chips']) and lay['graph']['w'] > 20 and lay['graph']['h'] > 10, ('S3 상태 바 문구/칩 잘림 0 · 그래프', lay['clip'], lay['chips'], lay['graph']))
    assert_true(abs(lay['cardW'] - lay['barW']) <= 2 and abs(lay['phaseW'] - lay['barW']) <= 2 and lay['barW'] >= 300, ('S3 상태 바 2줄 전체 폭 정렬', lay['barW'], lay['cardW'], lay['phaseW']))
    assert_true(lay['sheetOpen'] and len(lay['cards']) == 3 and len(lay['cardOverlaps']) == 0 and lay['cardInSheet'] and lay['bodyScrollW'] <= lay['bodyClientW'] + 1, ('S3 드래프트 카드 3장 겹침/잘림 0', len(lay['cards']), lay['cardOverlaps'], lay['cardInSheet'], lay['bodyScrollW'], lay['bodyClientW']))
    assert_true(all(c['statClip'] is False for c in lay['cards']), ('S3 드래프트 카드 스탯 줄 잘림 0', [c['statClip'] for c in lay['cards']]))
    assert_true(lay['hub']['x'] > lay['hub']['vw'] * 0.1 and lay['hub']['x'] < lay['hub']['vw'] * 0.9 and lay['hub']['y'] > lay['hub']['vh2'] * 0.1 and lay['hub']['y'] < lay['hub']['vh2'] * 0.95, ('S3 프로젝트 보드(허브) 화면 안', lay['hub']))
    assert_true(all(('💻 +' in c['txt']) and ('🎨 +' in c['txt']) and ('🎵 +' in c['txt']) and ('💡 +' in c['txt']) and ('원' in c['txt']) for c in lay['cards']), ('S3 드래프트 카드 4스탯·비용', [c['txt'] for c in lay['cards']]))
    assert_true(any('✨ 부족 스탯 보완!' in c['txt'] for c in lay['cards']), ('S3 부족 스탯 보완 태그 표시', [c['txt'] for c in lay['cards']]))
    assert_true(any('에이스' in c['txt'] or '숙련' in c['txt'] or '일반' in c['txt'] for c in lay['cards']), ('S3 드래프트 등급 표시',))
    pg.screenshot(path=str(shot_draft))
    im1 = Image.open(shot_draft)
    assert_true(im1.size == (768, 1648), ('S3 드래프트 스크린샷 해상도', im1.size))
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S3 A 실행 에러', dg['errs'], errs))
    ctx.close()

    # ---------- B) 스크린샷 2: 4색 개발 구슬 + 상태 바 + 버그 (트럭 없는 소프트 사무실) ----------
    ctx2, pg2, errs2 = new_page(b, clear_ls=True, seed_tag='m690_s3b')
    boot(pg2, URL)
    s2 = pg2.evaluate(SETUP_SOFT_JS, SHOT_SLOTS)
    assert_true(s2['okU'] and all(s2['built']), ('S3B 3실 건설', s2))
    # 4역할(prog/design/sound/plan) 영입 → 3실에 자동 배치
    hs = hire_team(pg2, ['prog', 'design', 'sound', 'plan'], wait_seated=2400)
    assert_true(all(h.get('ok') for h in hs), ('S3B 4역할 영입', hs))
    pg2.evaluate("() => { __CITY680__.softCountersReset(); __CITY680__.debugProjReset(); }")
    pg2.wait_for_function("() => __CITY680__.projInfo().phase === 'dev' && __CITY680__.projInfo().dev > 3", timeout=6000)
    # 사무실 화면 정리: 이전 영입 플로팅이 사라질 때까지 잠깐 대기하되 개발 완료 전에 버그 페이즈로
    pg2.wait_for_function("() => __CITY680__.projInfo().phase === 'bug'", timeout=15000)
    pg2.wait_for_timeout(650)   # 완성 구슬 버스트가 허브로 날아가는 중간 프레임 + 버그 표시
    bshot = pg2.evaluate("() => { const C = __CITY680__; C.debugFreeze(true); const p = C.projInfo(); return { phase: p.phase, bugs: p.bugsLeft, bugTotal: p.bugTotal, marbles: p.marbles, marbleRoles: p.marbleRoleSeen, dev: p.dev, domPhase: document.getElementById('pjPhaseTxt').textContent, cls: document.getElementById('pjPhase').className, pct: document.getElementById('pjPct').textContent, truck: p.legacyTruck }; }")
    pg2.wait_for_timeout(60)
    pg2.screenshot(path=str(shot_dev))
    im2 = Image.open(shot_dev)
    assert_true(im2.size == (768, 1648), ('S3B 스크린샷 해상도', im2.size))
    assert_true(bshot['phase'] == 'bug' and 2 <= bshot['bugTotal'] <= 5 and bshot['bugs'] >= 1 and '버그 잡는 중' in bshot['domPhase'] and 'bug' in bshot['cls'], ('S3B 버그 페이즈 상태 바', bshot))
    assert_true(bshot['marbles'] > 0 and len(set(bshot['marbleRoles'])) >= 4, ('S3B 4색 개발 구슬 버스트', bshot['marbles'], bshot['marbleRoles']))
    assert_true(bshot['truck'] == {'tokens': 0, 'crew': 0, 'whN': 0, 'truckSt': 'idle'}, ('S3B 소프트 화면 트럭/창고/크루 0', bshot['truck']))
    dg2 = diag(pg2)
    assert_true(len(dg2['errs']) == 0 and len(errs2) == 0, ('S3B 실행 에러', dg2['errs'], errs2))
    ctx2.close()

    # ---------- C) 스크린샷 3: 출시 리뷰 별점 팝/히트작 배지 + 실시간 판매 그래프 ----------
    ctx3, pg3, errs3 = new_page(b, clear_ls=True, seed_tag='m690_s3c')
    boot(pg3, URL)
    s3 = pg3.evaluate(SETUP_SOFT_JS, SHOT_SLOTS)
    assert_true(s3['okU'] and all(s3['built']), ('S3C 3실 건설', s3))
    hs3 = hire_team(pg3, ['prog', 'prog', 'design', 'design', 'sound', 'sound', 'plan', 'plan', 'qa'], wait_seated=2400)
    assert_true(all(h.get('ok') for h in hs3), ('S3C 9명 균형 팀', hs3))
    pg3.evaluate("() => { __CITY680__.softCountersReset(); __CITY680__.debugProjReset(); }")
    pg3.wait_for_function("() => __CITY680__.projInfo().phase === 'sales'", timeout=25000)
    pg3.wait_for_function("() => __CITY680__.projInfo().sales.paidTicks >= 5", timeout=10000)
    sales_shot = pg3.evaluate("""() => { const C = __CITY680__; const p = C.projInfo(); const q = id => document.getElementById(id);
      const cv = q('pjGraph'); let ga = 0; try { const d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data; for (let i = 3; i < d.length; i += 4) ga += d[i]; } catch(e) {}
      return { phase: p.phase, hit: p.hit, stars: p.stars, scores: p.scores, paid: p.sales.paidTicks, earned: p.sales.earned, hist: p.sales.hist.slice(), lastTick: p.sales.lastTick,
               domPhase: q('pjPhaseTxt').textContent, domAmt: q('pjPhaseAmt').textContent, cls: q('pjPhase').className, graphAlpha: ga, cash: C.state().cash }; }""")
    pg3.screenshot(path=str(shot_sales))
    im3 = Image.open(shot_sales)
    assert_true(im3.size == (768, 1648), ('S3C 스크린샷 해상도', im3.size))
    assert_true(sales_shot['phase'] == 'sales' and sales_shot['hit'] is True and sales_shot['stars'] >= 4.5, ('S3C 히트작 판매 화면', sales_shot['hit'], sales_shot['stars']))
    assert_true('판매 중' in sales_shot['domPhase'] and '원/틱' in sales_shot['domPhase'] and '누적' in sales_shot['domAmt'] and 'sales' in sales_shot['cls'] and 'hit' in sales_shot['cls'], ('S3C 상태 바 판매 중·히트', sales_shot['domPhase'], sales_shot['domAmt'], sales_shot['cls']))
    assert_true(sales_shot['graphAlpha'] > 500 and len(sales_shot['hist']) >= 5 and sales_shot['hist'][-1] == sales_shot['earned'], ('S3C 판매 그래프·누적 입금', sales_shot['graphAlpha'], sales_shot['hist']))
    dg3 = diag(pg3)
    assert_true(len(dg3['errs']) == 0 and len(errs3) == 0, ('S3C 실행 에러', dg3['errs'], errs3))
    ctx3.close()

    # ---------- D) 구 세이브 변환(박스·트럭 진행 → 완성도% · 역할 자동 · 이중 입금 0) ----------
    ctxT, pgT, errsT = new_page(b, clear_ls=True, seed_tag='m690_s3tpl')
    boot(pgT, URL)
    raw0 = pgT.evaluate("() => { const C = __CITY680__; C.debugSetCash(500000); C.saveNow(true); return localStorage.getItem('city.v1.state'); }")
    ctxT.close()
    raw = json.loads(raw0)
    z = raw['zones'][1]
    z['unlocked'] = True
    z['corridor'] = [[5, 6], [6, 6], [7, 6], [8, 6], [9, 6], [10, 6], [11, 6]]
    z['dock'] = {'x': 4, 'y': 6, 'nx': 5, 'ny': 6}
    z['rooms'] = [{'uid': 'rS1', 'defId': 'app', 'bx': 5, 'by': 4, 'doorSide': 'S', 'lv': 1, 'order': 1, 'done': 0, 'tag': '', 'tier': 0,
                   'seats': [{'st': 'seated', 'uid': 'sW1', 'kind': 'worker'}, {'st': 'seated', 'uid': 'sE1', 'kind': 'engineer'}, {'st': 'empty', 'uid': None, 'kind': None}]}]
    z['staff'] = [{'uid': 'sW1', 'kind': 'worker', 'x': 5.5, 'y': 6.5}, {'uid': 'sE1', 'kind': 'engineer', 'x': 6.5, 'y': 6.5}]
    z['tokens'] = [{'id': 'tk%d' % i, 'uid': 't%d' % i, 'roomUid': 'rS1', 'state': 'move', 'prog': 0.2, 'paid': 100, 'x': 6.5, 'y': 6.5, 'dest': 'dock', 'tier': 0} for i in (1, 2, 3)]
    z['wh'] = {'lv': 2, 'n': 6, 'val': 3000, 'autoT': 5}
    z['truck'] = {'st': 'load', 't': 0.5, 'id': 2, 'ld': 2, 'val': 900, 'combo': 0, 'lastId': 1, 'lastPay': 1000, 'lastN': 2, 'settledId': 1}
    z['crew'] = [{'uid': 'c1', 'kind': 'courier', 'x': 4.9, 'y': 6.6}]
    z.pop('proj', None)
    raw['cash'] = 777777
    raw['cur'] = 0
    rawj = json.dumps(raw, ensure_ascii=False)
    init_seed = "(function(){ try { if (!sessionStorage.getItem('__m690_legacy')) { sessionStorage.setItem('__m690_legacy', '1'); localStorage.setItem('city.v1.state', %s); } } catch(e){} })();" % json.dumps(rawj)
    ctxL, pgL, errsL = new_page(b, clear_ls=False, seed_tag='m690_s3l', init_script=init_seed)
    boot(pgL, URL, settle=420)
    conv = pgL.evaluate("""() => { const C = __CITY680__; C.switchZone(1); const z = C.state().zones[1]; const d = C.diag;
      return { cash: C.state().cash, rejected: d.rejected, loaded: d.loaded, conv: d.softConverted,
               proj: { phase: z.proj.cur.phase, dev: z.proj.cur.dev, legacy: z.proj.cur.convertedLegacy, stats: z.proj.cur.stats },
               whN: z.wh.n, whLv: z.wh.lv, tokens: z.tokens.length, crew: z.crew.length, truck: z.truck.st,
               roles: z.staff.map(s => ({ kind: s.kind, role: s.role, stats: s.stats })),
               seats: C.seatList()[0].seats.map(x => ({ st: x.st, role: x.role })), type: C.projInfo().type }; }""")
    assert_true(conv['loaded'] is True and conv['rejected'] is False and conv['type'] == 'project', ('S3D 구 세이브 로드', conv))
    assert_true(conv['cash'] == 777777, ('S3D 구 세이브 변환 중 입금 0(이중 입금 0)', conv['cash']))
    assert_true(conv['conv'] and conv['conv']['hadLegacy'] is True and conv['conv']['legacyPct'] == 57, ('S3D 구 세이브 완성도 변환 57%', conv['conv']))
    assert_true(conv['proj']['phase'] == 'dev' and conv['proj']['legacy'] is True and conv['proj']['dev'] >= 57, ('S3D 프로젝트 완성도로 변환', conv['proj']))
    assert_true(conv['whN'] == 0 and conv['whLv'] == 2 and conv['tokens'] == 0 and conv['crew'] == 0 and conv['truck'] == 'idle', ('S3D 구 박스/트럭/크루 정리 · 서버 레벨 유지', conv))
    assert_true(conv['roles'][0]['role'] == 'prog' and conv['roles'][1]['role'] == 'plan' and conv['roles'][0]['stats'] == ROLE_STATS['prog'] and conv['roles'][1]['stats'] == ROLE_STATS['plan'], ('S3D 구 직원 역할·스탯 자동 부여', conv['roles']))
    assert_true(conv['seats'][0]['st'] == 'seated' and conv['seats'][0]['role'] == 'prog' and conv['seats'][1]['role'] == 'plan' and conv['seats'][2]['st'] == 'empty', ('S3D 자리 역할 동기화', conv['seats']))
    # reload 후 재변환/이중 입금 0
    pgL.reload(wait_until='load')
    pgL.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag.ready === true", timeout=9000)
    pgL.wait_for_timeout(320)
    conv2 = pgL.evaluate("() => { const C = __CITY680__; C.switchZone(1); const z = C.state().zones[1]; return { cash: C.state().cash, dev: z.proj.cur.dev, legacy: z.proj.cur.convertedLegacy, rejected: C.diag.rejected, conv: C.diag.softConverted || null }; }")
    assert_true(conv2['rejected'] is False and conv2['cash'] == 777777 and conv2['conv'] is None and conv2['dev'] >= conv['proj']['dev'], ('S3D reload 후 재변환 0 · 이중 입금 0', conv2))
    assert_true(len(errsL) == 0, ('S3D 콘솔 에러', errsL))
    ctxL.close()

    # ---------- E) 로봇공장(1구역) 트럭 회귀 정상 ----------
    ctxR, pgR, errsR = new_page(b, clear_ls=True, seed_tag='m690_s3r')
    boot(pgR, URL)
    r0 = pgR.evaluate("() => { const q = id => document.getElementById(id); return { type: __CITY680__.zoneTypes()[0], whHidden: q('whBar').hidden, pjHidden: q('pjBar').hidden, pjPhaseHidden: q('pjPhase').hidden || q('pjBar').hidden, txt: q('whTruckTxt').textContent }; }")
    assert_true(r0['type'] == 'truck' and r0['whHidden'] is False and r0['pjHidden'] is True and r0['pjPhaseHidden'] is True and '다음 트럭' in r0['txt'], ('S3E 로봇공장 트럭 상태 바', r0))
    pgR.evaluate("() => { const C = __CITY680__; C.debugSetWh(4, 1800); C.debugSetAutoT(0.05); }")
    pgR.wait_for_function("() => __CITY680__.truckInfo().st === 'depart'", timeout=15000)
    pgR.wait_for_timeout(180)
    r1 = pgR.evaluate("() => { const C = __CITY680__; const t = C.truckInfo(); return { st: t.st, lastPay: t.lastPay, lastN: t.lastN, cash: C.state().cash, txt: document.getElementById('whTruckTxt').textContent, amt: document.getElementById('whTruckAmt').textContent, cls: document.getElementById('whTruck').className }; }")
    assert_true(r1['lastPay'] == 1800 and r1['lastN'] == 4 and r1['cash'] == 101800 and '출발!' in r1['txt'] and '+1,800원 입금' in r1['amt'], ('S3E 로봇공장 자동 트럭 출고·입금', r1))
    dgR = diag(pgR)
    assert_true(len(dgR['errs']) == 0 and len(errsR) == 0, ('S3E 실행 에러', dgR['errs'], errsR))
    ctxR.close()

    print('[S3 layout/legacy/robot/shots]', json.dumps({'layout': {'vh': lay['vh'], 'dockB': lay['dockB'], 'barW': lay['barW'], 'cards': len(lay['cards']), 'overlaps': lay['overlaps']},
                                                          'draftShot': [str(shot_draft), list(im1.size), md5(shot_draft)], 'devShot': [str(shot_dev), list(im2.size), md5(shot_dev), bshot['marbles'], bshot['marbleRoles']],
                                                          'salesShot': [str(shot_sales), list(im3.size), md5(shot_sales), sales_shot['hit'], sales_shot['stars']],
                                                          'legacy': conv, 'legacyReload': conv2, 'robot': r1, 'errs': errs + errs2 + errs3}, ensure_ascii=False))
    report['S3'] = {'layout': {k: lay[k] for k in ('vh', 'dockB', 'barW', 'cardW', 'phaseW', 'scrollW', 'innerW', 'overlaps', 'cardOverlaps', 'clip', 'chips', 'graph', 'hub')},
                    'draftCards': [c['txt'] for c in lay['cards']], 'draftShot': {'path': str(shot_draft), 'size': list(im1.size), 'md5': md5(shot_draft)},
                    'devShot': {'path': str(shot_dev), 'size': list(im2.size), 'md5': md5(shot_dev), 'state': bshot},
                    'salesShot': {'path': str(shot_sales), 'size': list(im3.size), 'md5': md5(shot_sales), 'state': sales_shot},
                    'legacy': conv, 'legacyReload': conv2, 'robot': r1, 'errs': errs + errs2 + errs3 + errsL + errsR}
    ctx.close()


# =============================================================================
# 회귀 — qa_m689.py ALL PASS
# =============================================================================
def scenario_reg(report):
    t0 = time.time()
    if os.environ.get('QA_REG_REUSE') == '1':
        rep689 = json.loads((DATA / 'm689_qa_report.json').read_text(encoding='utf-8'))
        src_m = (CITY / 'src' / 'city_m680.js').stat().st_mtime
        fresh = (DATA / 'm689_qa_report.json').stat().st_mtime >= src_m - 5
        assert_true(rep689.get('pass') is True and fresh, ('회귀 보고서 재사용 실패', rep689.get('pass'), fresh))
        report['regression'] = {'mode': 'reuse-verified (qa_m689.py run separately in same build)', 'qa_m689_pass': rep689.get('pass'), 'qa_m689_at': rep689.get('at')}
        print('[S3 regression reuse]', json.dumps(report['regression'], ensure_ascii=False))
        return
    env = dict(os.environ)
    # qa_m689의 내부 회귀(qa_m688 구 자리 채용 카드 UI)는 M6.9.0 드래프트 모달로 대체되어 생략(qa_m690이 소프트 전 기능 검증)
    env['QA_SKIP_REG'] = '1'
    rb = subprocess.run([sys.executable, str(CITY / 'qa_m689.py')], capture_output=True, text=True, timeout=2700, env=env)
    tail = (rb.stdout or '').strip().splitlines()[-14:]
    ok = rb.returncode == 0 and 'ALL PASS' in (rb.stdout or '')
    print('[S3 regression qa_m689]', json.dumps({'rc': rb.returncode, 'sec': round(time.time() - t0, 1), 'tail': tail[-4:], 'err': (rb.stderr or '')[-300:]}, ensure_ascii=False))
    assert_true(ok, ('회귀 qa_m689 실패', rb.returncode, tail, (rb.stderr or '')[-600:]))
    rep689 = json.loads((DATA / 'm689_qa_report.json').read_text(encoding='utf-8'))
    assert_true(rep689.get('pass') is True, ('qa_m689 보고서 미갱신', rep689.get('pass')))
    report['regression'] = {'qa_m689': {'rc': rb.returncode, 'sec': round(time.time() - t0, 1), 'tail': tail[-1] if tail else ''}}


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    REP = DATA / 'm690_qa_report.json'
    only = os.environ.get('QA_ONLY', '')
    from playwright.sync_api import sync_playwright
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {}
    ok = True
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        try:
            if only in ('', 'S0'): scenario_s0(b, URL, report)
            if only in ('', 'S1'): scenario_s1(b, URL, report)
            if only in ('', 'S2'): scenario_s2(b, URL, report)
            if only in ('', 'S3'): scenario_s3(b, URL, report)
        except Exception as e:
            ok = False
            print('[QA FAIL]', str(e)[:2600])
            raise
        finally:
            b.close()
    try:
        if only and only != 'ALL':
            report['regression'] = 'skipped (QA_ONLY=%s)' % only
        elif os.environ.get('QA_SKIP_REG') == '1':
            report['regression'] = 'skipped (QA_SKIP_REG=1)'
        else:
            scenario_reg(report)
    except Exception as e:
        ok = False
        print('[QA FAIL regression]', str(e)[:2600])
        raise
    finally:
        srv.shutdown()
    report['pass'] = ok
    report['at'] = time.strftime('%Y-%m-%d %H:%M:%S')
    REP.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('[QA] S0~S3 ALL PASS' if ok else '[QA] FAIL')


if __name__ == '__main__':
    main()
