#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.8.8 QA — 「나홀로 도시 키우기」 city_v2 (소프트회사 빈 책상 3석 · 원터치 채용 착석 · 모니터 ON 시스템)

  S0  정적: BUILD=M6.8.8 · SOFT8 아틀라스(18셀: 베이스3·빈자리3·착석4프레임×3) · 앵커 · 빈자리(꺼진 모니터/사람 없음) vs 착석(타이핑)
      픽셀 차이 · 3석 간격 · M6.8.7 인물 비율 유지(F=0.56 공통) · 시스템 토큰 · city.v1.* 불변·새 저장 키 0 · 실시간 WebGL 0 · 빌드 격리/결정성
      + 구 세이브(자리 정보 없음 · 직원 8명 · 자리 6개) 마이그레이션: 자동 순서 재배정 · 유실 0 · 초과 2명 대기
  S1  부팅 → 소프트 3종 건설 → 채용 전(빈 책상 3석: 꺼진 모니터 · 코드/타이핑 애니메이션 0 · 픽셀 정지 실측)
      → 빈 책상 원터치 탭 → 자리 채용 카드(처리 속도 +40% · 8,000원) → 1석·2석·3석 채용(2초 내 착석 · 모니터 전원 ON 플래시 · 코드 스크롤 픽셀 변화 · 타이핑 4프레임)
      → 처리량 배율 실측(70%→100%→170%→230% · 만석 팀워크 +10%) → 만석 카드 '자리 없음 — 사무실을 더 지어 주세요' 비활성 확인
  S2  reload 후 자리·직원 1:1 일치 · 걸어오는 중(reserved) reload 복원·이중 차감 0 · 해고 후 모니터 즉시 OFF·빈자리 복구
      · 만석 연타 차단 · 기존 고용 5종(작업자/엔지니어) 자동 착석 통합
  S3  384×824 레이아웃(3석 겹침/잘림 0 · 레일/툴 겹침 0) · 기존 구역/트럭 도로 영향 0 · 스크린샷 2장
      (m688_soft_empty_vs_seated.png · m688_soft_full_3seats_teamwork.png) · 회귀 qa_m687.py ALL PASS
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

SOFT8_KEYS = []
for _t in ('app', 'srv', 'ai'):
    SOFT8_KEYS += ['soft8_%s_base' % _t, 'soft8_%s_off' % _t, 'soft8_%s_on' % _t,
                   'soft8_%s_on_1' % _t, 'soft8_%s_on_2' % _t, 'soft8_%s_on_3' % _t]
SHOT_SLOTS = [['5,4', 'app'], ['5,7', 'server'], ['10,7', 'ailab']]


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


def new_page(b, w=384, h=824, clear_ls=False, seed_tag='m688'):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    if clear_ls:
        seed = ("(function(){ try { if (sessionStorage.getItem('__%s_seeded')) return; sessionStorage.setItem('__%s_seeded','1'); localStorage.clear(); } catch(e){} })();" % (seed_tag, seed_tag))
        ctx.add_init_script(seed)
    return ctx, pg, errs


def boot(pg, URL, settle=600):
    pg.goto(URL, wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true", timeout=8000)
    pg.wait_for_timeout(settle)


def diag(pg):
    return pg.evaluate("() => ({ diag: __CITY680__.diag, counters: __CITY680__.counters(), errs: __CITY680__.diag.errors.slice() })")


BUILD_ROOMS = """() => { const C = __CITY680__; C.debugSetCash(5000000); C.switchZone(1);
  const okU = C.unlockZone(1); const built = []; const offered = [];
  for (const [k, d] of %s) { const sl = C.slotList().room.map(s => s.key); offered.push(sl.indexOf(k) >= 0); built.push(C.buildRoom(k, d)); }
  return { okU, built, offered, cur: C.state().cur,
           rooms: C.state().zones[1].rooms.map(r => ({ uid: r.uid, defId: r.defId, bx: r.bx, by: r.by })) }; }""" % json.dumps(SHOT_SLOTS)


# =============================================================================
# S0 — 정적 + 아틀라스 픽셀 + 빌드 격리 + 구 세이브 마이그레이션
# =============================================================================
def scenario_s0(b, URL, report):
    import numpy as np
    from PIL import Image
    html = (DIST / 'index.html').read_text(encoding='utf-8')
    js = (CITY / 'src' / 'city_m680.js').read_text(encoding='utf-8')
    bld = (CITY / 'build_city.py').read_text(encoding='utf-8')
    xmeta = json.loads((CITY / 'src' / 'city_m688_meta.json').read_text(encoding='utf-8'))
    xsrc = json.loads((CITY / 'city_m688_atlas_sources.json').read_text(encoding='utf-8'))
    ap = CITY / 'src' / 'city_m688_atlas.webp'
    im = Image.open(ap).convert('RGBA')
    arr = np.asarray(im, dtype=np.int16)

    def cell(key):
        c, r = xmeta['sprites'][key]
        return arr[r * 320:(r + 1) * 320, c * 192:(c + 1) * 192]

    cov = {k: round(float((cell(k)[:, :, 3] > 20).mean()), 3) for k in SOFT8_KEYS}
    # 빈자리 vs 착석 픽셀 차이 + 꺼진 모니터(어두움) 검증
    off_on = {}
    for t in ('app', 'srv', 'ai'):
        a = cell('soft8_%s_off' % t); o = cell('soft8_%s_on' % t)
        mask = (a[:, :, 3] > 20) | (o[:, :, 3] > 20)
        diff = int((np.abs(a - o).sum(axis=2)[mask] > 40).sum())
        off_on[t] = diff
    frame_diff = {}
    for t in ('app', 'srv', 'ai'):
        base = cell('soft8_%s_on' % t)
        ds = []
        for fi in range(1, 4):
            f = cell('soft8_%s_on_%d' % (t, fi))
            mask = (f[:, :, 3] > 20) | (base[:, :, 3] > 20)
            ds.append(int((np.abs(f - base).sum(axis=2)[mask] > 40).sum()))
        frame_diff[t] = ds

    anc = xmeta.get('anchors') or {}

    def quad_area(q):
        s = 0.0
        for i in range(4):
            x1, y1 = q[i]; x2, y2 = q[(i + 1) % 4]
            s += x1 * y2 - x2 * y1
        return abs(s) / 2.0

    anc_ok = True
    anc_detail = {}
    for t in ('app', 'srv', 'ai'):
        a_on = anc.get('soft8_%s_on' % t) or {}
        a_off = anc.get('soft8_%s_off' % t) or {}
        a_base = anc.get('soft8_%s_base' % t) or {}
        for k in ('main', 'sub'):
            q = a_on.get(k)
            if not q or len(q) != 4 or quad_area(q) < 20 or not (q[0][1] <= q[3][1] + 1e-6 and q[0][0] <= q[1][0] + 1e-6):
                anc_ok = False
            q2 = a_off.get(k)
            if not q2 or len(q2) != 4 or quad_area(q2) < 20:
                anc_ok = False
        for k in ('kbd', 'head'):
            p = a_on.get(k)
            if not p or len(p) != 1 or not (0 <= p[0][0] <= 192 and 0 <= p[0][1] <= 320):
                anc_ok = False
        qw = a_base.get('wall')
        if not qw or len(qw) != 4 or quad_area(qw) < 120:
            anc_ok = False
        anc_detail[t] = {'mainArea': round(quad_area(a_on.get('main', [[0, 0]] * 4)), 1),
                         'wallArea': round(quad_area(a_base.get('wall', [[0, 0]] * 4)), 1),
                         'head': a_on.get('head'), 'kbd': a_on.get('kbd')}

    rooms = xmeta.get('rooms') or {}
    rooms_ok = set(rooms.keys()) == {'app', 'srv', 'ai'} and all(
        len(rooms[t].get('seats', [])) == 3 and len(rooms[t].get('on', [])) == 4 and rooms[t].get('off') == 'soft8_%s_off' % t
        and rooms[t].get('base') == 'soft8_%s_base' % t for t in ('app', 'srv', 'ai'))
    seat_gap_cell = {}
    for t in ('app', 'srv', 'ai'):
        if rooms_ok:
            px = rooms[t]['px']
            g0 = (rooms[t]['seats'][1][0] - rooms[t]['seats'][0][0]) * px
            g1 = (rooms[t]['seats'][2][0] - rooms[t]['seats'][1][0]) * px
            seat_gap_cell[t] = [round(g0, 1), round(g1, 1)]
    gaps_ok = all(len(v) == 2 and min(v) >= 40 for v in seat_gap_cell.values())   # 자리 간격 ≥ 40 cell px (겹침 0)
    hs = xmeta.get('humanScale') or {}
    ratios = hs.get('ratio') or {}
    scale_ok = (all(0.55 <= ratios.get(k, 0) <= 0.62 for k in ('pc', 'rack', 'tower'))
                and hs.get('stationFactor') == 0.56 and xmeta.get('stationFactor') == 0.56
                and all(abs(hs['baked'][k] - round(hs[k] * 0.56, 4)) < 1e-9 for k in ('pc', 'rack', 'tower')))
    hm = xmeta.get('humanMetrics') or {}
    metrics_ok = (all(hm.get(k, {}).get('stationFactor') == 0.56 for k in ('soft_pc', 'soft_rack', 'soft_tower'))
                  and all(-0.02 <= hm[k].get('vsMonitorTop', 99) <= 0.06 for k in ('soft_pc', 'soft_rack', 'soft_tower'))
                  and all(hm[k].get('stand') is False for k in ('soft_pc', 'soft_rack', 'soft_tower')))

    chk = {
        'dist_exists': (DIST / 'index.html').exists(),
        'size_ok': (DIST / 'index.html').stat().st_size < 1.2 * 1024 * 1024,
        'build_tag': ('data-build="%s"' % BUILD) in html and ('data-build-end="%s"' % BUILD) in html and ("'%s'" % BUILD) in js and ("BUILD = '%s'" % BUILD) in bld and BUILD >= 'M6.8.8',
        'placeholders_replaced': all(p not in html for p in ['/*__M688_ATLAS__*/null', '/*__M686_ATLAS__*/null', '/*__M684_ATLAS__*/null', '/*__M682_ATLAS__*/null', '/*__M671_ATLAS__*/null'])
                                  and html.count('data:image/webp;base64,') >= 6,
        'soft8_meta': xmeta['v'] == 'M6.8.8' and xmeta['count'] == 18 and xmeta['cols'] == 4 and xmeta['rows'] == 5
                      and xmeta['cw'] == 192 and xmeta['ch'] == 320 and xmeta['ax'] == 96 and xmeta['ay'] == 256 and xmeta['designW'] == 144 and xmeta['seatCount'] == 3,
        'soft8_keys_18': sorted(xmeta['sprites'].keys()) == sorted(SOFT8_KEYS) and all(('"%s"' % k) in html for k in SOFT8_KEYS),
        'soft8_rooms_meta': rooms_ok,
        'soft8_models_cc0': xmeta['models'] == ['wave10-3d-scifi-corridors/station-server-rack']
                            and len(xsrc['models']) == 1 and xsrc['models'][0]['licenseId'] == 'cc0-1.0' and len(xsrc['models'][0]['sha256']) == 64,
        'soft8_sources_hash': xsrc['atlas']['sha256'] == hashlib.sha256(ap.read_bytes()).hexdigest() and xsrc['atlas']['bytes'] == ap.stat().st_size and xsrc['atlas']['sprites'] == 18,
        'soft8_atlas_size': im.size == (768, 1600),
        'soft8_cells_nonempty': all(v > 0.012 for v in cov.values()),
        'soft8_off_vs_on_diff': all(v >= 150 for v in off_on.values()),
        'soft8_frame_diff': all(min(v) >= 40 for v in frame_diff.values()),
        'soft8_anchors': anc_ok,
        'soft8_seat_gap': gaps_ok,
        'soft8_human_scale': scale_ok,
        'soft8_human_metrics': metrics_ok,
        'm688_tokens': all(t in js for t in ['M6.8.8', 'var SEAT_MUL = [0.7, 1.0, 1.7, 2.3]', 'var SEAT_WALK_T = 1.4', 'var SEAT_POWER_FLASH = 0.35',
                                             'SEAT_GAIN_TXT = [\'지금 70% → 100%\', \'지금 100% → 170%\', \'지금 170% → 230%\']', 'SEAT_TEAM_BONUS = 0.10', 'SOFT8_ROOM = { soft_pc: \'app\', soft_rack: \'srv\', soft_tower: \'ai\' }',
                                             'function tickSeats', 'function autoSeatSoft', 'function seatHire', 'function seatFire', 'function openSeatModal',
                                             'function hitSeat', 'function drawSoft8Room', 'function soft8SeatTyping', 'var SOFT8 = ',
                                             '자리 없음 — 사무실을 더 지어 주세요', '개발 중', '처리 속도', '팀워크 +10%', '빈자리',
                                             'seatList:', 'seatScreen:', 'seatHire:', 'seatFire:', 'seatInfo:', 'openSeatModal:', 'soft8Drawn', 'soft8Ready']),
        'soft8_keep_m687': all(t in js for t in ['softShipBoost', 'softFxBoost', 'SOFT_BOOST_WIN', 'boostRule', 'boost: +boost.toFixed(3)', 'boostPulse', 'rgba(190,245,255,']),
        'm685_tokens_kept': all(t in js for t in ['ROAD_W = 0.92', 'TRUCK_SCALE = 0.95', 'TRUCK_PARK_Z = 7.30', 'function drawRoad',
                                                   'AUTO_TRUCK_EVERY = 16.0', 'TRUCK_CAP = 4', 'CLEAN_BUFF = 70', 'courier_short']),
        'no_realtime_webgl': ("getContext('webgl" not in js) and ('getContext("webgl' not in js) and ('experimental-webgl' not in js),
        'save_ns_unchanged': ("'city.v1.state'" in js and "'city.v1.rejected_raw'" in js and "'solo-city'" in js and 'SAVE_VERSION = 1' in js),
        'no_new_storage_key': (js.count('localStorage.setItem') == 2),
        'no_hotel_keys': ('ha_save' not in js and "'hotel." not in js and 'hotel.' not in js.replace('호텔', '')),
    }
    guard = [HOTEL_INDEX, PROJ / 'm671_city_atlas.webp', PROJ / 'm671_city_meta.json', PROJ / 'data' / 'expert_90_rubric.md',
             CITY / 'src' / 'city_m682_atlas.webp', CITY / 'src' / 'city_m682_meta.json',
             CITY / 'src' / 'city_m684_atlas.webp', CITY / 'src' / 'city_m684_meta.json',
             CITY / 'src' / 'city_m686_atlas.webp', CITY / 'src' / 'city_m686_meta.json']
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
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'bytes': (DIST / 'index.html').stat().st_size,
                                     'offOnDiff': off_on, 'frameDiff': frame_diff, 'seatGapCell': seat_gap_cell,
                                     'cov': cov, 'anchors': anc_detail}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 검사 실패', bad))

    # ---- S0B 구 세이브(city.v1.* · 자리 정보 없음) 마이그레이션: 자동 순서 재배정 · 유실 0 · 초과 대기 ----
    ctx, pg, errs = new_page(b, clear_ls=True, seed_tag='m688_s0')
    boot(pg, URL)
    seeded = pg.evaluate("""() => { const C = __CITY680__; C.debugSetCash(9000000); C.switchZone(1); C.unlockZone(1);
      C.buildRoom('5,4', 'app'); C.buildRoom('5,7', 'server');
      C.debugFreeze(true);   /* 틱 멈춘 뒤 8명 고용 → 자리 배정 전 상태로 저장 */
      for (let i = 0; i < 8; i++) C.hire('worker');
      const z = C.state().zones[1];
      const staffUids = z.staff.map(s => s.uid);
      for (const r of z.rooms) { delete r.seats; }       /* M6.8.8 이전 세이브: 자리 정보 없음 */
      for (const s of z.staff) { s.state = 'idle'; s.roomUid = null; s.patrolRoom = null; }
      C.saveNow(true);
      const raw = JSON.parse(localStorage.getItem('city.v1.state'));
      const hasSeats = raw.zones[1].rooms.some(r => ('seats' in r));
      return { staff: z.staff.length, hasSeats, cash: C.state().cash, staffUids, rawStaff: raw.zones[1].staff.length }; }""")
    assert_true(seeded['staff'] == 8 and seeded['hasSeats'] is False and seeded['rawStaff'] == 8, ('S0B 구 세이브 시드', seeded))
    pg.reload(wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true", timeout=8000)
    pg.wait_for_timeout(120)
    mig0 = pg.evaluate("""() => { const C = __CITY680__; const z = C.state().zones[1];
      return { loaded: C.diag.loaded, rejected: C.diag.rejected, cash: C.state().cash, staff: z.staff.length,
               seats: C.seatList().map(s => ({ uid: s.uid, st: s.seats.map(x => x.st), uids: s.seats.map(x => x.uid) })) }; }""")
    assert_true(mig0['loaded'] is True and mig0['rejected'] is False, ('S0B 구 세이브 로드 거부', mig0))
    assert_true(mig0['staff'] == 8, ('S0B 직원 유실', mig0['staff']))
    resv = sum(st.count('reserved') for s in mig0['seats'] for st in [s['st']])
    assert_true(resv == 6, ('S0B 자동 재배정: 자리 6개 모두 예약되어야', mig0['seats']))
    pg.wait_for_timeout(1900)
    mig1 = pg.evaluate("""() => { const C = __CITY680__; const z = C.state().zones[1];
      const ls = C.seatList(); const bound = [];
      for (const s of ls) for (const x of s.seats) if (x.uid) bound.push(x.uid);
      const uniq = new Set(bound);
      const st = {}; for (const s of z.staff) st[s.state] = (st[s.state] || 0) + 1;
      return { staff: z.staff.length, seated: ls.reduce((a, s) => a + s.seated, 0), bound: bound.length, uniq: uniq.size,
               states: st, cash: C.state().cash, seats: ls.map(s => ({ def: s.defId, st: s.seats.map(x => x.st) })) }; }""")
    assert_true(mig1['staff'] == 8 and mig1['seated'] == 6 and mig1['bound'] == 6 and mig1['uniq'] == 6, ('S0B 재배정 1:1·유실 0', mig1))
    assert_true(mig1['states'].get('seated') == 6 and mig1['states'].get('idle') == 2, ('S0B 초과 2명 대기', mig1['states']))
    assert_true(mig1['cash'] == seeded['cash'], ('S0B 마이그레이션 중 과금', mig1['cash'], seeded['cash']))
    assert_true(mig1['seats'][0]['st'] == ['seated', 'seated', 'seated'] and mig1['seats'][1]['st'][0] == 'seated', ('S0B 순서 재배정', mig1['seats']))
    assert_true(len(errs) == 0, ('S0B 콘솔 에러', errs))
    print('[S0B migration]', json.dumps({'seededStaff': seeded['staff'], 'afterLoad': mig0['seats'], 'after': mig1}, ensure_ascii=False))
    report['S0'] = {**chk, 'bytes': (DIST / 'index.html').stat().st_size, 'cov': cov, 'offOnDiff': off_on, 'frameDiff': frame_diff,
                    'seatGapCell': seat_gap_cell, 'anchors': anc_detail, 'atlas_bytes': ap.stat().st_size, 'atlas_md5': md5(ap),
                    'migration': {'seededStaff': seeded['staff'], 'afterSeated': mig1['seated'], 'afterIdle': mig1['states'].get('idle'), 'cashSame': mig1['cash'] == seeded['cash']}}
    ctx.close()


# =============================================================================
# S1 — 빈 책상(정지) → 원터치 탭 채용 카드 → 1·2·3석 착석(2초 내 · 모니터 ON) → 만석 카드
# =============================================================================
SEAT_REGION_JS = """(roomUid) => { const C = __CITY680__; const r = C.state().zones[1].rooms.filter(x => x.uid === roomUid)[0];
  const info = C.softInfo().rooms.filter(x => x.uid === roomUid)[0];
  const lp = C.seatScreen(roomUid, 0), hp = C.seatScreen(roomUid, 2);
  /* 자리 3석 전체를 덮는 화면 영역: seatScreen(0) ~ seatScreen(2) 에서 역산 */
  const dx = hp.x - lp.x, k = dx / 1.12; /* lx 차 1.12 * px * k */
  const cellPx = dx / 1.12;
  return { lp, hp, cellPx }; }"""


def scenario_s1(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True, seed_tag='m688_s1')
    boot(pg, URL)
    dg = diag(pg)
    c = dg['counters']
    assert_true(dg['diag']['build'] == BUILD, ('S1 BUILD', dg['diag']['build']))
    assert_true(c['atlasReady'] and c['aliveReady'] and c['overlayReady'] and c['liveReady'] and c['softReady'] and c['soft8Ready'], ('S1 아틀라스 로드 실패', c))
    assert_true(c['atlasErr'] == 0 and c['aliveErr'] == 0 and c['overlayErr'] == 0 and c['liveErr'] == 0 and c['softErr'] == 0 and c['soft8Err'] == 0, ('S1 아틀라스 에러', c))
    ai = pg.evaluate("() => __CITY680__.atlasInfo()")
    assert_true(ai['soft8Count'] == 18 and sorted(ai['soft8Keys']) == sorted(SOFT8_KEYS) and ai['soft8Ready'] and ai['soft8Err'] == 0, ('S1 atlasInfo soft8', {k: v for k, v in ai.items() if 'soft8' in k}))
    assert_true(sorted(ai['soft8Rooms']) == ['ai', 'app', 'srv'], ('S1 soft8Rooms', ai['soft8Rooms']))
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S1 부팅 에러', dg['errs'], errs))

    # 1) 앱 개발룸만 먼저 건설 — 이웃 공정실·컨베이어가 없는 상태에서 빈 책상 픽셀 정지를 정확히 실측
    b0 = pg.evaluate("""() => { const C = __CITY680__; C.debugSetCash(5000000); C.switchZone(1); const okU = C.unlockZone(1);
      const sl = C.slotList().room.map(s => s.key); const offered = sl.indexOf('5,4') >= 0; const b1 = C.buildRoom('5,4', 'app');
      return { okU, offered, b1 }; }""")
    assert_true(b0['okU'] and b0['offered'] and b0['b1'], ('S1 앱 개발룸 건설', b0))
    si0 = pg.evaluate("() => __CITY680__.seatInfo()")
    assert_true(si0['seats'] == 3 and si0['mul'] == [0.7, 1.0, 1.7, 2.3] and si0['walkT'] == 1.4 and si0['flashT'] == 0.35 and si0['hireCost'] == 8000, ('S1 seatInfo 규칙', si0))

    pg.evaluate("() => { __CITY680__.setCam({ gx: 6.4, gz: 6.0, ppu: 70 }); }")
    pg.wait_for_timeout(260)

    # ---- 1) 채용 전: 빈 책상 3석 — 꺼진 모니터 · 코드/타이핑/말풍선 애니메이션 0 · 화면 픽셀 정지 실측 ----
    empty = pg.evaluate("""() => { const C = __CITY680__; C.debugFreeze(true); C.debugSetTruck('idle', 0); C.resetCounters(); C.resetSoftHistory();
      const t = 31.27;
      const s1 = C.renderAt(t); const si = C.softInfo();
      const cv = document.getElementById('cityCanvas'), x = cv.getContext('2d');
      const imgA = x.getImageData(0, 0, cv.width, cv.height).data.slice();
      C.renderAt(t + 0.47);
      const imgB = x.getImageData(0, 0, cv.width, cv.height).data;
      /* 소프트 3실 자리(책상·의자·모니터 = seatBox) 영역만 비교 */
      const W = cv.width, H = cv.height, dpr = 2; let regionChanged = 0, regionPx = 0;
      for (const room of si.rooms) for (let k = 0; k < 3; k++) {
        const bx = C.seatBox(room.uid, k);
        /* 상단 4px 은 스프라이트 투명 여백이라 배경 별 트윙클이 비친다 — 책상 자리 실제 영역만 비교 */
        const x0 = Math.floor(bx.x0 * dpr), x1 = Math.ceil(bx.x1 * dpr), y0 = Math.floor(bx.y0 * dpr) + 8, y1 = Math.ceil(bx.y1 * dpr);
        for (let py = Math.max(0, y0); py < Math.min(H, y1); py++) for (let px = Math.max(0, x0); px < Math.min(W, x1); px++) {
          const i = (py * W + px) * 4;
          const dd = Math.abs(imgA[i] - imgB[i]) + Math.abs(imgA[i + 1] - imgB[i + 1]) + Math.abs(imgA[i + 2] - imgB[i + 2]);
          regionPx++; if (dd > 18) regionChanged++;
        }
      }
      const seen = C.sprSeen();
      return { rooms: si.rooms.map(r => ({ defId: r.defId, seated: r.seated, reserved: r.reserved, screens: r.screens.length, teamwork: r.teamwork,
                                          seats: r.seats.map(s => ({ st: s.st, fi: s.fi, typing: s.typing, frameKey: s.frameKey })) })),
               counters: C.counters(), regionChanged, regionPx,
               softSeen: Object.keys(seen).filter(k => k.indexOf('soft8_') === 0),
               softFx: { screens: C.counters().softFxScreens, type: C.counters().softFxType, bubble: C.counters().softFxBubble, boost: C.counters().softFxBoost } }; }""")
    assert_true(all(r['seated'] == 0 and r['screens'] == 0 and all(s['st'] == 'empty' and s['fi'] == -1 and s['typing'] is False and s['frameKey'] is None for s in r['seats']) for r in empty['rooms']), ('S1 빈 자리 상태', empty['rooms']))
    assert_true(empty['softFx'] == {'screens': 0, 'type': 0, 'bubble': 0, 'boost': 0}, ('S1 빈 책상 애니메이션 정지', empty['softFx']))
    assert_true(empty['regionChanged'] == 0 and empty['regionPx'] > 2000, ('S1 빈 책상 픽셀 정지 실측', empty['regionChanged'], empty['regionPx']))
    assert_true(any(k.endswith('_base') for k in empty['softSeen']) and any(k.endswith('_off') for k in empty['softSeen']) and not any('_on' in k for k in empty['softSeen']),
               ('S1 빈 책상 스프라이트(base+off만)', empty['softSeen']))

    # ---- 1b) 나머지 소프트 2종도 건설 → 세 공정실 모두 빈 자리 3석 · 화면/애니메이션 0 ----
    pg.evaluate("() => { __CITY680__.debugFreeze(false); }")
    bs = pg.evaluate("""() => { const C = __CITY680__; const out = [];
      for (const [k, d] of [['5,7', 'server'], ['10,7', 'ailab']]) { const sl = C.slotList().room.map(s => s.key); out.push({ k, d, offered: sl.indexOf(k) >= 0, built: C.buildRoom(k, d) }); }
      return { out, rooms: C.state().zones[1].rooms.map(r => ({ uid: r.uid, defId: r.defId, bx: r.bx, by: r.by })) }; }""")
    assert_true(all(o['offered'] and o['built'] for o in bs['out']) and len(bs['rooms']) == 3, ('S1 소프트 3종 건설', bs))
    seats0 = pg.evaluate("() => __CITY680__.seatList()")
    assert_true(len(seats0) == 3 and all(s['seated'] == 0 and s['reserved'] == 0 and s['mul'] == 0.7 and s['seats'] == [{'i': i, 'st': 'empty', 'uid': None, 'kind': None, 't': 0, 'flash': 0} for i in range(3)] for s in seats0), ('S1 채용 전 빈 자리 3석', seats0))
    app = [s for s in seats0 if s['defId'] == 'app'][0]
    srv = [s for s in seats0 if s['defId'] == 'server'][0]
    ai_ = [s for s in seats0 if s['defId'] == 'ailab'][0]
    rate0 = {s['defId']: s['rate'] for s in seats0}

    # ---- 2) 빈 책상 원터치 탭 → 채용 카드 ----
    for step, (room, seat_i, seat_obj) in enumerate([(app, 0, 'app'), (app, 1, 'app'), (app, 2, 'app')]):
        pg.wait_for_timeout(80)
        pt = pg.evaluate("(a) => __CITY680__.seatScreen(a.uid, a.i)", {'uid': room['uid'], 'i': seat_i})
        pg.mouse.click(pt['x'], pt['y'])
        pg.wait_for_timeout(140)
        sheet = pg.evaluate("() => ({ open: !document.getElementById('sheetBg').hidden, title: document.getElementById('sheetTitle').innerText, body: document.getElementById('sheetBody').innerText })")
        assert_true(sheet['open'] and ('번 책상' in sheet['title']) and ('처리 속도' in sheet['body']) and ('8,000원' in sheet['body']), ('S1 빈 책상 탭 → 채용 카드', step, sheet))
        if seat_i == 0:
            assert_true('지금 70% → 100%' in sheet['body'], ('S1 1석 카드 결론형 전/후 효과 70%→100%', sheet['body']))
        elif seat_i == 1:
            assert_true('지금 100% → 170%' in sheet['body'], ('S1 2석 카드 결론형 전/후 효과 100%→170%', sheet['body']))
        else:
            assert_true('지금 170% → 230%' in sheet['body'] and '팀워크 +10%' in sheet['body'], ('S1 3석 카드 결론형 전/후 효과 170%→230%·팀워크 +10%', sheet['body']))
        # 채용 버튼 확인 후 클릭(실제 UI)
        btn = pg.evaluate("() => { const b = document.querySelector('[data-act=\"seatHire\"]'); return b ? { disabled: !!b.disabled, text: b.innerText } : null; }")
        assert_true(btn is not None and btn['disabled'] is False and '8,000원' in btn['text'], ('S1 채용 버튼', step, btn))
        cash_before = pg.evaluate("() => __CITY680__.state().cash")
        pg.evaluate("() => { window.__hireT0 = performance.now(); }")
        pg.click('[data-act="seatHire"]')
        pg.wait_for_timeout(40)
        mid = pg.evaluate("() => ({ sheetHidden: document.getElementById('sheetBg').hidden, cash: __CITY680__.state().cash, sl: __CITY680__.seatList() })")
        assert_true(mid['sheetHidden'] is True and mid['cash'] == cash_before - 8000, ('S1 채용 차감/시트 닫힘', mid['cash'], cash_before))
        st_room = [s for s in mid['sl'] if s['uid'] == room['uid']][0]
        assert_true(st_room['seats'][seat_i]['st'] == 'reserved' and st_room['seats'][seat_i]['uid'] is not None, ('S1 채용 직후 자리 예약(reserved)', st_room))
        # 2초 내 착석 대기 (실측)
        pg.wait_for_function("(a) => { const s = __CITY680__.seatList().filter(x => x.uid === a.uid)[0]; return s.seats[a.i].st === 'seated'; }", arg={'uid': room['uid'], 'i': seat_i}, timeout=2000)
        done = pg.evaluate("""(a) => { const C = __CITY680__; const dt = performance.now() - window.__hireT0;
          const s = C.seatList().filter(x => x.uid === a.uid)[0]; C.debugFreeze(true);
          const si = C.softInfo().rooms.filter(x => x.uid === a.uid)[0];
          return { ms: Math.round(dt), seat: s.seats[a.i], seated: s.seated, mul: s.mul, rate: s.rate, teamwork: s.full,
                   toast: (function(){ const t = document.getElementById('toast'); return (t && !t.hidden) ? t.textContent : ''; })(),
                   infoSeat: si.seats[a.i], screens: si.screens.length, flashPix: null }; }""", {'uid': room['uid'], 'i': seat_i})
        assert_true(done['ms'] <= 2000, ('S1 착석 2초 초과', step, done['ms']))
        assert_true(done['seat']['st'] == 'seated' and done['seated'] == seat_i + 1, ('S1 착석 상태', step, done))
        assert_true(done['seat']['flash'] > 0.15, ('S1 모니터 전원 ON 플래시', step, done['seat']))
        assert_true(done['infoSeat']['typing'] or done['infoSeat']['pause'], ('S1 착석 후 타이핑 상태', done['infoSeat']))
        assert_true(('처리 속도' in done['toast']) and (['70% → 100%', '100% → 170%', '170% → 230%'][seat_i] in done['toast']), ('S1 착석 완료 토스트', step, done['toast']))
        if seat_i == 0:
            # 모니터 ON 실측: 착석 자리 main/sub 화면 픽셀 변화(코드 스크롤) + 빈 상태 대비 밝은 픽셀
            mon = pg.evaluate("""(a) => { const C = __CITY680__; const t0 = 44.2;
              const cv = document.getElementById('cityCanvas'), x = cv.getContext('2d');
              const A = C.renderAt(t0); const a0 = x.getImageData(0, 0, cv.width, cv.height).data.slice();
              C.renderAt(t0 + 0.27); const b0 = x.getImageData(0, 0, cv.width, cv.height).data;
              const W = cv.width, H = cv.height, dpr = 2;
              const sc = A.rooms.filter(r => r.uid === a.uid)[0].screens.filter(s => s.id === 'seat0_main')[0];
              const rc = [Math.floor(sc.rect.x0 * dpr), Math.floor(sc.rect.y0 * dpr), Math.ceil(sc.rect.x1 * dpr), Math.ceil(sc.rect.y1 * dpr)];
              let ch = 0, bright = 0, tot = 0;
              for (let py = rc[1]; py < rc[3]; py++) for (let px = rc[0]; px < rc[2]; px++) {
                const i = (py * W + px) * 4; tot++;
                const dd = Math.abs(a0[i] - b0[i]) + Math.abs(a0[i + 1] - b0[i + 1]) + Math.abs(a0[i + 2] - b0[i + 2]);
                if (dd > 24) ch++;
                if (a0[i] + a0[i + 1] + a0[i + 2] > 210) bright++;
              }
              window.__seatFlash = A.rooms.filter(r => r.uid === a.uid)[0].seats[0].flash;
              return { ch, bright, tot, rect: rc, flashAtRender: A.rooms.filter(r => r.uid === a.uid)[0].seats[0].flash,
                       frameKeys: null, screens: A.rooms.filter(r => r.uid === a.uid)[0].screens.map(s => s.id + ':' + s.scene) }; }""", {'uid': room['uid']})
            assert_true(mon['tot'] >= 120 and mon['ch'] >= 12, ('S1 모니터 ON 코드 스크롤 픽셀 변화 부족', mon))
            assert_true(mon['bright'] >= 6, ('S1 모니터 ON 밝은 픽셀(꺼짐 대비) 부족', mon))
            assert_true(mon['flashAtRender'] > 0.05, ('S1 전원 ON 플래시가 렌더에 반영', mon['flashAtRender']))
            assert_true(any(s.startswith('seat0_main:') for s in mon['screens']) and any(s.startswith('wall:') for s in mon['screens']), ('S1 착석 자리·벽면 화면 ON', mon['screens']))
        pg.evaluate("() => { __CITY680__.debugFreeze(false); }")
        pg.wait_for_timeout(120)

    # ---- 3) 처리량 배율 실측(70% → 100% → 170% → 230%) + 타이핑 4프레임/비율 ----
    after = pg.evaluate("""() => { const C = __CITY680__; const s = C.seatList().filter(x => x.defId === 'app')[0];
      const z = C.state().zones[1]; const info = C.softInfo().rooms.filter(x => x.uid === s.uid)[0];
      C.debugFreeze(true); C.debugSetTruck('idle', 0);
      const frames = {}; let nT = 0, nP = 0, n = 0;
      for (let i = 0; i < 500; i++) { const t = 90 + i * 0.03; const si = C.renderAt(t);
        const r0 = si.rooms.filter(r => r.uid === s.uid)[0]; n++;
        for (const sd of r0.seats) if (sd.st === 'seated') { frames[sd.frameKey] = 1; if (sd.typing) nT++; else if (sd.pause) nP++; }
        if (r0.bubble) frames['__b'] = 1;
      }
      return { mul: s.mul, full: s.full, rate: s.rate, seated: s.seated, teamwork: info.teamwork, seatMul: info.seatMul,
               frames: Object.keys(frames), n, nT, nP, screens: info.screens.length,
               teamChip: info.teamwork === true && info.seated === 3 }; }""")
    assert_true(after['mul'] == 2.3 and after['full'] is True and after['seated'] == 3 and after['teamwork'] is True and after['seatMul'] == 2.3, ('S1 만석 3석 230%·팀워크', after))
    ratio1 = after['rate'] / rate0['app']
    assert_true(abs(ratio1 - 2.3 / 0.7) < 0.02, ('S1 처리량 배율 70%→230%', rate0['app'], after['rate'], ratio1))
    assert_true(rate0['app'] > 0 and after['rate'] > rate0['app'], ('S1 0명 자동 유지(데드락 없음)', rate0['app'], after['rate']))
    assert_true(len([f for f in after['frames'] if f.startswith('soft8_')]) >= 4, ('S1 착석 타이핑 4프레임', after['frames']))
    assert_true(after['nT'] > after['n'] * 0.6 * 3 * 0.6, ('S1 타이핑 시간 비율', after['nT'], after['n']))

    # ---- 4) 만석 카드: 채용 버튼 숨기지 않고 비활성 + 이유 명확 ----
    pg.evaluate("() => { __CITY680__.debugFreeze(false); }")
    pt = pg.evaluate("(a) => __CITY680__.seatScreen(a.uid, 0)", {'uid': app['uid']})
    pg.mouse.click(pt['x'], pt['y'])
    pg.wait_for_timeout(160)
    full = pg.evaluate("""() => { const C = __CITY680__;
      const body = document.getElementById('sheetBody');
      const b = body.querySelector('.seat-full-btn') || body.querySelector('[data-act="seatHire"]');
      return { open: !document.getElementById('sheetBg').hidden, title: document.getElementById('sheetTitle').innerText,
               text: body.innerText, btn: b ? { disabled: !!b.disabled, text: b.innerText } : null }; }""")
    assert_true(full['open'] and '팀워크 +10%' in full['text'], ('S1 만석 카드 팀워크', full['title'], full['text'][:300]))
    assert_true(full['btn'] is not None and full['btn']['disabled'] is True and '자리 없음 — 사무실을 더 지어 주세요' in full['btn']['text'], ('S1 만석 비활성 버튼+이유', full['btn']))
    pg.evaluate("() => { document.getElementById('sheetClose').click(); }")
    dg2 = diag(pg)
    assert_true(len(dg2['errs']) == 0 and len(errs) == 0, ('S1 실행 에러', dg2['errs'], errs))
    print('[S1 seats]', json.dumps({'emptyChanged': empty['regionChanged'], 'emptyPx': empty['regionPx'], 'rates': {'0': round(rate0['app'], 4), '3': round(after['rate'], 4), 'ratio': round(ratio1, 3)},
                                    'after': {k: after[k] for k in ('mul', 'seated', 'teamwork', 'frames', 'nT', 'n', 'nP')},
                                    'fullBtn': full['btn']}, ensure_ascii=False))
    report['S1'] = {'emptyRegionChanged': empty['regionChanged'], 'emptyRegionPx': empty['regionPx'], 'emptySoftFx': empty['softFx'],
                    'rate0': round(rate0['app'], 4), 'rateFull': round(after['rate'], 4), 'ratio': round(ratio1, 3),
                    'after': {k: after[k] for k in ('mul', 'seated', 'teamwork', 'frames', 'nT', 'n', 'nP', 'screens')},
                    'fullBtn': full['btn'], 'emptySeen': empty['softSeen']}
    ctx.close()


# =============================================================================
# S2 — reload 1:1 · reserved reload 복원·이중 차감 0 · 해고 즉시 OFF · 만석 연타 차단 · 기존 고용 통합
# =============================================================================
def scenario_s2(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True, seed_tag='m688_s2')
    boot(pg, URL)
    bs = pg.evaluate(BUILD_ROOMS)
    assert_true(all(bs['built']), ('S2 건설', bs))
    rooms = {r['defId']: r for r in bs['rooms']}
    app, srv, ail = rooms['app'], rooms['server'], rooms['ailab']

    # app 3석 채용 → 착석까지
    r = pg.evaluate("""(a) => { const C = __CITY680__; const res = [];
      for (let i = 0; i < 3; i++) res.push(C.seatHire(a.uid, i, 'worker'));
      return { res, cash: C.state().cash }; }""", app)
    assert_true(all(r['res']), ('S2 app 3석 채용', r))
    pg.wait_for_timeout(1750)
    st = pg.evaluate("""(a) => { const C = __CITY680__; const z = C.state().zones[1];
      const s = C.seatList().filter(x => x.uid === a.uid)[0];
      const ids = s.seats.map(x => x.uid); const staff = z.staff.filter(x => ids.indexOf(x.uid) >= 0);
      return { seats: s.seats, seated: s.seated, mul: s.mul, cash: C.state().cash, staffN: z.staff.length,
               staffStates: staff.map(x => x.state), uniq: new Set(ids).size, ids: ids,
               allBound1to1: ids.every(u => staff.filter(x => x.uid === u).length === 1) }; }""", app)
    assert_true(st['seated'] == 3 and st['uniq'] == 3 and st['allBound1to1'] and all(x == 'seated' for x in st['staffStates']), ('S2 자리·직원 1:1', st))
    # reload 후에도 1:1 유지
    pg.reload(wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true", timeout=8000)
    pg.wait_for_timeout(250)
    rl = pg.evaluate("""(a) => { const C = __CITY680__; const z = C.state().zones[1];
      const s = C.seatList().filter(x => x.uid === a.uid)[0]; const info = C.softInfo().rooms.filter(x => x.uid === a.uid)[0];
      const ids = s.seats.map(x => x.uid);
      return { seats: s.seats.map(x => ({ st: x.st, uid: x.uid })), seated: s.seated, mul: s.mul, cash: C.state().cash,
               staffN: z.staff.length, states: z.staff.map(x => x.state), uniq: new Set(ids).size,
               infoSeated: info.seated, infoScreens: info.screens.length, bound1to1: ids.every(u => z.staff.filter(x => x.uid === u).length === 1) }; }""", app)
    assert_true(rl['seated'] == 3 and rl['uniq'] == 3 and rl['bound1to1'] and rl['staffN'] == 3 and all(x == 'seated' for x in rl['states']), ('S2 reload 후 1:1', rl))
    assert_true(rl['cash'] == st['cash'] and rl['mul'] == 2.3 and rl['infoSeated'] == 3 and rl['infoScreens'] == 7, ('S2 reload 후 상태 보존', rl))
    assert_true(all(x['st'] == 'seated' for x in rl['seats']), ('S2 reload 후 착석 유지', rl['seats']))

    # ---- 걸어오는 중(reserved) reload: 예약 유지 · 복원 후 착석 완료 · 이중 차감 0 ----
    before = pg.evaluate("""(a) => { const C = __CITY680__; C.debugFreeze(false);
      const ok = C.seatHire(a.uid, 0, 'worker'); const s = C.seatList().filter(x => x.uid === a.uid)[0];
      const seatUid = s.seats[0].uid;
      return { ok, st: s.seats[0].st, seatUid, cash: C.state().cash, staffN: C.state().zones[1].staff.length }; }""", srv)
    assert_true(before['ok'] and before['st'] == 'reserved', ('S2 예약 상태', before))
    pg.reload(wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true", timeout=8000)
    pg.wait_for_timeout(90)
    mid = pg.evaluate("""(a) => { const C = __CITY680__; const s = C.seatList().filter(x => x.uid === a.uid)[0];
      return { st: s.seats[0].st, uid: s.seats[0].uid, cash: C.state().cash, staffN: C.state().zones[1].staff.length }; }""", srv)
    assert_true(mid['st'] in ('reserved', 'seated') and mid['uid'] == before['seatUid'], ('S2 reserved reload 예약 유지', mid, before))
    assert_true(mid['cash'] == before['cash'] and mid['staffN'] == before['staffN'], ('S2 reserved reload 이중 차감/유실 0', mid, before))
    pg.wait_for_timeout(1650)
    done = pg.evaluate("""(a) => { const C = __CITY680__; const z = C.state().zones[1];
      const s = C.seatList().filter(x => x.uid === a.uid)[0]; const info = C.softInfo().rooms.filter(x => x.uid === a.uid)[0];
      return { st: s.seats[0].st, uid: s.seats[0].uid, seated: s.seated, mul: s.mul, cash: C.state().cash, staffN: z.staff.length,
               staffSeatOk: z.staff.filter(x => x.uid === s.seats[0].uid && x.state === 'seated').length === 1,
               infoSeat0: info.seats[0].st, screens: info.screens.map(x => x.id) }; }""", srv)
    assert_true(done['st'] == 'seated' and done['uid'] == before['seatUid'] and done['seated'] == 1 and done['mul'] == 1.0, ('S2 reload 후 착석 완료', done))
    assert_true(done['cash'] == before['cash'] and done['staffN'] == before['staffN'] and done['staffSeatOk'], ('S2 reload 후 차감/직원 일치', done))
    assert_true('seat0_main' in done['screens'] and done['infoSeat0'] == 'seated', ('S2 reload 후 모니터 ON', done))

    # ---- 해고: 모니터 즉시 OFF · 빈자리 복구 · 처리량 하락 · 직원 제거 (빈 AI 연구실 자리에서 실측) ----
    pg.evaluate("(a) => { __CITY680__.seatHire(a.uid, 0, 'worker'); }", ail)
    pg.wait_for_timeout(1700)
    fired = pg.evaluate("""(a) => { const C = __CITY680__; C.debugFreeze(true); C.debugSetTruck('idle', 0);
      C.setCam({ gx: 10.6, gz: 7.7, ppu: 86 });
      const beforeCash = C.state().cash; const beforeN = C.state().zones[1].staff.length;
      const t = 77.7; C.renderAt(t);
      const cv = document.getElementById('cityCanvas'), x = cv.getContext('2d');
      const W = cv.width, H = cv.height, dpr = 2;
      const rc = C.seatRect(a.uid, 0, 'main');
      const x0 = Math.floor(rc.x0 * dpr), x1 = Math.ceil(rc.x1 * dpr), y0 = Math.floor(rc.y0 * dpr), y1 = Math.ceil(rc.y1 * dpr);
      let tot = 0, lsumOn = 0; const onImg = x.getImageData(0, 0, cv.width, cv.height).data;
      for (let py = y0; py < y1; py++) for (let px = x0; px < x1; px++) { const i = (py * W + px) * 4; tot++; lsumOn += onImg[i] + onImg[i + 1] + onImg[i + 2]; }
      const onLuma = tot ? +(lsumOn / tot / 3).toFixed(1) : 0;
      const ok = C.seatFire(a.uid, 0);
      C.renderAt(t); const si = C.softInfo().rooms.filter(x => x.uid === a.uid)[0];
      const a0 = x.getImageData(0, 0, cv.width, cv.height).data.slice();
      C.renderAt(t + 0.41); const b0 = x.getImageData(0, 0, cv.width, cv.height).data;
      let ch = 0, lsum = 0, tot2 = 0;
      for (let py = y0; py < y1; py++) for (let px = x0; px < x1; px++) { const i = (py * W + px) * 4; tot2++;
        const dd = Math.abs(a0[i] - b0[i]) + Math.abs(a0[i + 1] - b0[i + 1]) + Math.abs(a0[i + 2] - b0[i + 2]); if (dd > 18) ch++;
        lsum += a0[i] + a0[i + 1] + a0[i + 2]; }
      const offLuma = tot2 ? +(lsum / tot2 / 3).toFixed(1) : 0;
      const s = C.seatList().filter(y => y.uid === a.uid)[0];
      return { ok, cashSame: C.state().cash === beforeCash, staffDrop: beforeN - C.state().zones[1].staff.length,
               s0Seat: s.seats[0], mul: s.mul, seated: s.seated, infoSeat0: si.seats[0].st, seat0Screens: si.screens.filter(z => z.seat === 0).length,
               offChanged: ch, offPx: tot2, onLuma, offLuma }; }""", ail)
    assert_true(fired['ok'] and fired['s0Seat']['st'] == 'empty' and fired['s0Seat']['uid'] is None and fired['staffDrop'] == 1 and fired['mul'] == 0.7 and fired['seated'] == 0, ('S2 해고 빈자리 복구', fired))
    assert_true(fired['infoSeat0'] == 'empty' and fired['seat0Screens'] == 0 and fired['offChanged'] <= 2 and fired['offPx'] >= 150 and fired['onLuma'] >= fired['offLuma'] + 20 and fired['offLuma'] < 100, ('S2 해고 즉시 모니터 OFF·애니 정지(켜짐→꺼짐 어두워짐)', fired))
    assert_true(fired['cashSame'], ('S2 해고 환불 없음(현금 불변)', fired))

    # ---- 만석 연타 차단(프로그램 + UI 비활성 버튼) ----
    pg.evaluate("() => { __CITY680__.debugFreeze(false); }")
    full = pg.evaluate("""() => { const C = __CITY680__; const s = C.seatList().filter(x => x.defId === 'app')[0];
      const c0 = C.state().cash, n0 = C.state().zones[1].staff.length; let okN = 0;
      for (let i = 0; i < 6; i++) for (let k = 0; k < 3; k++) if (C.seatHire(s.uid, k, 'worker')) okN++;
      return { okN, cashSame: C.state().cash === c0, staffSame: C.state().zones[1].staff.length === n0, cash: C.state().cash }; }""")
    assert_true(full['okN'] == 0 and full['cashSame'] and full['staffSame'], ('S2 만석 연타 차단', full))
    pg.evaluate("(a) => { __CITY680__.openSeatModal(a.uid, 0); }", app)
    pg.wait_for_timeout(120)
    c0 = pg.evaluate("() => __CITY680__.state().cash")
    btn_txt = pg.evaluate("() => { const b = document.querySelector('.seat-full-btn'); return b ? { d: !!b.disabled, t: b.innerText } : null; }")
    assert_true(btn_txt is not None and btn_txt['d'] and '자리 없음 — 사무실을 더 지어 주세요' in btn_txt['t'], ('S2 만석 카드 비활성', btn_txt))
    pg.evaluate("() => { const b = document.querySelector('.seat-full-btn'); if (b) { b.click(); b.click(); } document.getElementById('sheetClose').click(); }")
    pg.wait_for_timeout(120)
    c1 = pg.evaluate("() => __CITY680__.state().cash")
    assert_true(c0 == c1, ('S2 만석 버튼 클릭 차감 0', c0, c1))

    # ---- 기존 고용 5종 통합: 일반 고용(작업자·엔지니어) → 빈 자리 자동 착석 ----
    gen = pg.evaluate("""() => { const C = __CITY680__; const n0 = C.state().zones[1].staff.length;
      const h1 = C.hire('worker'); const h2 = C.hire('engineer');
      return { h1, h2, staffN: C.state().zones[1].staff.length, n0 }; }""")
    assert_true(gen['h1'] and gen['h2'] and gen['staffN'] == gen['n0'] + 2, ('S2 일반 고용', gen))
    pg.wait_for_timeout(1750)
    gen2 = pg.evaluate("""(a) => { const C = __CITY680__; const s = C.seatList().filter(x => x.uid === a.uid)[0];
      const z = C.state().zones[1]; const bound = s.seats.map(x => x.uid);
      const staff = z.staff.filter(x => bound.indexOf(x.uid) >= 0);
      return { seats: s.seats.map(x => ({ st: x.st, kind: x.kind })), seated: s.seated, mul: s.mul,
               kindsSeated: staff.filter(x => x.state === 'seated').map(x => x.kind) }; }""", srv)
    assert_true(gen2['seated'] == 3 and all(x['st'] == 'seated' for x in gen2['seats']), ('S2 일반 고용 자동 착석(빈 자리 2개)', gen2))
    assert_true('worker' in gen2['kindsSeated'] and 'engineer' in gen2['kindsSeated'], ('S2 작업자·엔지니어 매핑 착석', gen2['kindsSeated']))
    assert_true(gen2['mul'] == 2.3, ('S2 만석 처리량 230%', gen2['mul']))
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S2 실행 에러', dg['errs'], errs))
    print('[S2 reload/fire/rapid/gen]', json.dumps({'reload': {k: rl[k] for k in ('seated', 'mul', 'cash', 'staffN')},
                                                    'reservedBefore': before, 'reservedAfter': done,
                                                    'fire': {k: fired[k] for k in ('mul', 'seated', 'offChanged', 'offPx', 'onLuma', 'offLuma')},
                                                    'rapid': full, 'gen': gen2}, ensure_ascii=False))
    report['S2'] = {'reloadSeated': rl['seated'], 'reloadMul': rl['mul'], 'reloadScreens': rl['infoScreens'],
                    'reservedReload': {'beforeCash': before['cash'], 'afterCash': done['cash'], 'uidKept': done['uid'] == before['seatUid'], 'seated': done['st'] == 'seated'},
                    'fire': {k: fired[k] for k in ('ok', 'mul', 'seated', 'offChanged', 'offPx', 'onLuma', 'offLuma', 'seat0Screens', 'cashSame')},
                    'rapidFull': full, 'genericHire': gen2}
    ctx.close()


# =============================================================================
# S3 — 384×824 레이아웃 + 기존 구역/트럭 도로 영향 0 + 스크린샷 2장 + 회귀 qa_m687
# =============================================================================
def scenario_s3(b, URL, report):
    from PIL import Image
    SHOTS.mkdir(parents=True, exist_ok=True)
    shot1 = SHOTS / 'm688_soft_empty_vs_seated.png'
    shot2 = SHOTS / 'm688_soft_full_3seats_teamwork.png'

    # ---- 스크린샷 1: 빈 책상(꺼진 모니터) vs 착석(켜진 모니터+타이핑) 한눈에 대비 ----
    ctx, pg, errs = new_page(b, clear_ls=True, seed_tag='m688_s3a')
    boot(pg, URL)
    bs = pg.evaluate(BUILD_ROOMS)
    assert_true(all(bs['built']), ('S3a 건설', bs))
    app = [r for r in bs['rooms'] if r['defId'] == 'app'][0]
    okh = pg.evaluate("(a) => __CITY680__.seatHire(a.uid, 0, 'worker')", app)
    assert_true(okh is True, ('S3a 1석 채용',))
    pg.wait_for_timeout(1750)
    pick1 = pg.evaluate("""(a) => { const C = __CITY680__; C.debugSetTruck('idle', 0);
      C.setCam({ gx: 6.06, gz: 4.94, ppu: 86 });
      const z = C.state().zones[1]; for (const r of z.rooms) r._fxAt = 0;
      /* 청소·운송 직원이 앱 개발룸 자리(책상) 앞을 지나가지 않는 순간까지 시뮬레이션 진행 */
      for (let g = 0; g < 1600; g++) {
        const boxes = [0, 1, 2].map(i => C.seatBox(a.uid, i));
        const bad = C.crewInfo().some(c => { const p = C.worldToScreen(c.x, c.y, 0.12);
          return boxes.some(b => p.x > b.x0 - 70 && p.x < b.x1 + 90 && p.y > b.y0 - 60 && p.y < b.y1 + 125); });
        if (!bad) break; C.debugTick(0.05, 1); for (const r of z.rooms) r._fxAt = 0;
      }
      C.debugFreeze(true);
      let best = null;
      for (let i = 0; i < 4000; i++) { const t = 20 + i * 0.02; const si = C.renderAt(t);
        const r0 = si.rooms.filter(x => x.uid === a.uid)[0]; if (!r0 || r0.seated !== 1) continue;
        const s0 = r0.seats[0];
        let sc = 0; if (s0.typing && s0.fi !== 0 && s0.hit < 0.42) sc += 3;
        if (r0.sceneMain === 'code') sc += 2; else if (r0.sceneMain === 'ui') sc += 1;
        if (r0.seats[1].st === 'empty' && r0.seats[2].st === 'empty') sc += 1;
        if (!best || sc > best.sc) best = { sc, t: +t.toFixed(2), frame: s0.frameKey, scene: r0.sceneMain, seats: r0.seats.map(x => x.st), scr: r0.screens.length }; }
      C.setCam({ gx: 6.06, gz: 4.94, ppu: 86 });
      C.renderAt(best.t);
      return best; }""", app)
    assert_true(pick1 is not None and pick1['seats'] == ['seated', 'empty', 'empty'] and pick1['scr'] == 3, ('S3a 스크린샷1 후보', pick1))
    pg.wait_for_timeout(2300)   # 토스트/플로팅 정리
    pg.evaluate("(o) => { const C = __CITY680__; const z = C.state().zones[1]; for (const r of z.rooms) r._fxAt = 0; C.renderAt(o); }", pick1['t'])
    pg.wait_for_timeout(90)
    pg.screenshot(path=str(shot1))
    im1 = Image.open(shot1)
    assert_true(im1.size == (768, 1648), ('S3 스크린샷1 해상도', im1.size))
    # 스크린샷1이 실제로 '1석 착석 + 2석 빈자리' 상태인지 픽셀 확인: 착석 자리 화면 vs 빈 자리 모니터 밝기
    px1 = pg.evaluate("""(a) => { const C = __CITY680__; const si = C.softInfo().rooms.filter(x => x.uid === a.uid)[0];
      const cv = document.getElementById('cityCanvas'), x = cv.getContext('2d');
      const cr = cv.getBoundingClientRect(); const dpr = 2;
      function luma(rect) { const im = x.getImageData(Math.floor(rect.x0 * dpr), Math.floor(rect.y0 * dpr), Math.max(1, Math.ceil((rect.x1 - rect.x0) * dpr)), Math.max(1, Math.ceil((rect.y1 - rect.y0) * dpr))); let s = 0; for (let i = 0; i < im.data.length; i += 4) s += im.data[i] + im.data[i + 1] + im.data[i + 2]; return +(s / (im.data.length / 4) / 3).toFixed(1); }
      const main = si.screens.filter(s => s.id === 'seat0_main')[0].rect;
      const wall = si.screens.filter(s => s.id === 'wall')[0].rect;
      return { seat0MainLuma: luma(main), wallLuma: luma(wall), screens: si.screens.map(s => s.id + ':' + s.scene) }; }""", app)
    assert_true(px1['seat0MainLuma'] >= 40 and len(px1['screens']) == 3, ('S3 스크린샷1 모니터 ON 밝기', px1))
    ctx.close()

    # ---- 스크린샷 2: 3석 만석(9명) + 팀워크 보너스 + 꽉 찬 사무실 + 384×824 레이아웃 ----
    ctx2, pg2, errs2 = new_page(b, clear_ls=True, seed_tag='m688_s3b')
    boot(pg2, URL)
    bs2 = pg2.evaluate(BUILD_ROOMS)
    assert_true(all(bs2['built']) and len(bs2['rooms']) == 3, ('S3b 건설', bs2))
    allseated = pg2.evaluate("""() => { const C = __CITY680__; const res = [];
      for (const s of C.seatList()) for (let i = 0; i < 3; i++) res.push(C.seatHire(s.uid, i, 'worker'));
      return res; }""")
    assert_true(len(allseated) == 9 and all(allseated), ('S3b 9석 채용', allseated))
    pg2.wait_for_timeout(1850)
    pick2 = pg2.evaluate("""() => { const C = __CITY680__; C.debugSetTruck('idle', 0);
      C.setCam({ gx: 7.6, gz: 6.6, ppu: 52 });
      const z = C.state().zones[1]; for (const r of z.rooms) r._fxAt = 0;
      /* 청소·운송 직원이 어느 공정실 자리도 가리지 않는 순간까지 진행 */
      for (let g = 0; g < 2000; g++) {
        const boxes = []; for (const s of C.seatList()) for (let i = 0; i < 3; i++) boxes.push(C.seatBox(s.uid, i));
        const bad = C.crewInfo().some(c => { const p = C.worldToScreen(c.x, c.y, 0.12);
          return boxes.some(b => p.x > b.x0 - 60 && p.x < b.x1 + 72 && p.y > b.y0 - 50 && p.y < b.y1 + 100); });
        if (!bad) break; C.debugTick(0.05, 1); for (const r of z.rooms) r._fxAt = 0;
      }
      C.debugFreeze(true);
      let best = null;
      for (let i = 0; i < 4000; i++) { const t = 60 + i * 0.02; const si = C.renderAt(t);
        const app = si.rooms.filter(r => r.defId === 'app')[0], srv = si.rooms.filter(r => r.defId === 'server')[0], ai = si.rooms.filter(r => r.defId === 'ailab')[0];
        if (!app || !srv || !ai) continue;
        if (!(app.teamwork && srv.teamwork && ai.teamwork)) continue;
        let sc = 0;
        const all = si.rooms.every(r => r.seated === 3 && r.seats.every(s => s.st === 'seated'));
        if (!all) continue;
        sc += 4;
        if (app.typing && app.fi !== 0 && app.hit < 0.42) sc += 2;
        if (new Set([app.sceneMain, srv.sceneMain, ai.sceneMain]).size >= 3) sc += 2;
        if (si.bubblesActive <= 1) sc += 1;
        for (const r of si.rooms) for (const s of r.seats) if (s.typing && s.fi !== 0) sc += 0.5;
        if (!best || sc > best.sc) best = { sc, t: +t.toFixed(2), scenes: [app.sceneMain, srv.sceneMain, ai.sceneMain], seated: [app.seated, srv.seated, ai.seated], teamwork: [app.teamwork, srv.teamwork, ai.teamwork] }; }
      return best; }""")
    assert_true(pick2 is not None and pick2['seated'] == [3, 3, 3] and all(pick2['teamwork']), ('S3b 만석 3실 후보', pick2))
    pg2.wait_for_timeout(2400)   # 토스트·플로팅 정리
    pg2.evaluate("""(t) => { const C = __CITY680__; const z = C.state().zones[1]; for (const r of z.rooms) r._fxAt = 0;
      C.setCam({ gx: 7.6, gz: 6.6, ppu: 52 }); C.renderAt(t); }""", pick2['t'])
    pg2.wait_for_timeout(100)
    layout = pg2.evaluate("""() => { const C = __CITY680__; const si = C.softInfo();
      const c = document.getElementById('cityCanvas').getBoundingClientRect();
      const rel = el => { const b = el.getBoundingClientRect(); return { l: b.left - c.left, t: b.top - c.top, r: b.right - c.left, b: b.bottom - c.top }; };
      const rail = rel(document.getElementById('zoneRail')), tools = rel(document.querySelector('.cam-tools'));
      const inter = (a, b) => Math.max(0, Math.min(a.x1, b.r) - Math.max(a.x0, b.l)) * Math.max(0, Math.min(a.y1, b.b) - Math.max(a.y0, b.t));
      let clipped = 0, railOv = 0, toolsOv = 0, screens = 0, seatOv = 0; const detail = [];
      const byRoom = {};
      for (const rm of si.rooms) {
        (byRoom[rm.uid] = byRoom[rm.uid] || []).push(...rm.screens);
        for (const s of rm.screens) {
          screens++;
          const rc = s.rect;
          if (rc.x0 < 0 || rc.y0 < 0 || rc.x1 > c.width || rc.y1 > c.height) clipped++;
          railOv += inter(rc, rail); toolsOv += inter(rc, tools);
        }
      }
      /* 같은 공정실 안 자리별 화면(seat0/1/2 main+sub)끼리 겹침 0 */
      for (const uid in byRoom) {
        const ss = byRoom[uid].filter(s => s.seat !== undefined);
        for (let i = 0; i < ss.length; i++) for (let j = i + 1; j < ss.length; j++) {
          if (ss[i].seat === ss[j].seat) continue;
          const a = ss[i].rect, b = ss[j].rect;
          const w = Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0), h = Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0);
          if (w > 0.5 && h > 0.5) seatOv += w * h;
        }
        const xs = C.seatList().filter(s => s.uid === uid)[0];
        detail.push({ def: xs ? xs.defId : uid, n: ss.length });
      }
      /* 3석 탭 영역(가로 폭) 겹침 0 확인 */
      let hitGapMin = 999;
      for (const rm of si.rooms) for (let i = 0; i < 2; i++) { const p0 = C.seatScreen(rm.uid, i), p1 = C.seatScreen(rm.uid, i + 1); hitGapMin = Math.min(hitGapMin, +(p1.localX - p0.localX).toFixed(1)); }
      return { screens, clipped, railOv, toolsOv, seatOv: +seatOv.toFixed(2), detail, hitGapMin, vw: c.width, vh: c.height,
               teamwork: si.rooms.map(r => r.teamwork), seated: si.rooms.map(r => r.seated), seatMul: si.rooms.map(r => r.seatMul) }; }""")
    assert_true(layout['screens'] == 21 and layout['clipped'] == 0 and layout['railOv'] == 0 and layout['toolsOv'] == 0, ('S3b 화면 잘림/겹침', layout))
    assert_true(layout['seatOv'] == 0 and layout['hitGapMin'] >= 20, ('S3b 3석 겹침 0', layout['seatOv'], layout['hitGapMin']))
    assert_true(layout['teamwork'] == [True, True, True] and layout['seated'] == [3, 3, 3] and layout['seatMul'] == [2.3, 2.3, 2.3], ('S3b 만석 팀워크', layout))
    pg2.screenshot(path=str(shot2))
    im2 = Image.open(shot2)
    assert_true(im2.size == (768, 1648), ('S3 스크린샷2 해상도', im2.size))

    # ---- 384×824 HUD/독/레일 겹침 0 · 가로 스크롤 0 ----
    res2 = pg2.evaluate("""() => {
      const R = el => { const b = el.getBoundingClientRect(); return { l: Math.round(b.left), t: Math.round(b.top), r: Math.round(b.right), b: Math.round(b.bottom) }; };
      const inter = (a, c) => Math.round(Math.max(0, Math.min(a.r, c.r) - Math.max(a.l, c.l)) * Math.max(0, Math.min(a.b, c.b) - Math.max(a.t, c.t)));
      const q = id => document.getElementById(id);
      const els = { hud: q('hud'), viewport: q('viewport'), dock: q('dock'), rail: q('zoneRail'), tools: document.querySelector('.cam-tools'),
                    hire: q('hireBtn'), build: q('buildBtn'), whbar: q('whBar'), whinfo: q('whInfo'), whtruck: q('whTruck'), hint: q('dockHint') };
      const rects = {}; for (const k in els) rects[k] = R(els[k]);
      const pairs = [['hud','viewport'], ['viewport','dock'], ['rail','hud'], ['rail','dock'], ['hire','build'], ['hint','hire'], ['whinfo','whtruck']];
      const overlaps = []; for (const [a, c] of pairs) { const v = inter(rects[a], rects[c]); if (v > 0) overlaps.push([a, c, v]); }
      const inside = (a, c) => rects[a].l >= rects[c].l - 1 && rects[a].r <= rects[c].r + 1 && rects[a].t >= rects[c].t - 1 && rects[a].b <= rects[c].b + 1;
      return { overlaps, vh: rects.viewport.b - rects.viewport.t, scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth,
               hireIn: inside('hire', 'dock') && inside('build', 'dock'), whIn: inside('whbar', 'dock') && inside('whtruck', 'whbar') }; }""")
    assert_true(len(res2['overlaps']) == 0 and res2['vh'] >= 380 and res2['scrollW'] <= res2['innerW'] and res2['hireIn'] and res2['whIn'], ('S3b 384×824 레이아웃 경계', res2))

    # ---- 기존 구역/트럭 도로 영향 0 (M6.8.5 도로 기하·각도 0.0° 무손상) ----
    road = pg2.evaluate("""() => { const C = __CITY680__; C.switchZone(0); C.debugFreeze(false);
      for (let i = 0; i < 80; i++) C.debugTick(0.05, 1);
      const rd = C.roadInfo(), tr = C.truckInfo(), tp = C.truckPose();
      C.switchZone(1);
      return { rd, truckSt: tr.st, pose: tp, dock0: C.state().zones[0].dock, rooms0: C.state().zones[0].rooms.length,
               lab1Rail: !!document.querySelector('[data-zone="1"]') }; }""")
    assert_true(road['rd']['w'] == 0.92 and abs(road['rd']['parkZ'] - 7.3) < 1e-6 and road['dock0'] is not None and road['rooms0'] >= 1, ('S3b 기존 구역/트럭 도로 무손상', road))
    if road['pose'] is not None:
        assert_true(abs(road['pose']['x1'] - road['pose']['x0'] - 2 * road['rd']['hw']) < 1e-6, ('S3b 트럭 각도 0도(전용 도로 직진)', road['pose']))
    dg = diag(pg2)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0 and len(errs2) == 0, ('S3b 페이지 에러', dg['errs'], errs, errs2))
    print('[S3 layout/shots]', json.dumps({'pick1': pick1, 'pick2': {k: pick2[k] for k in ('t', 'scenes', 'seated', 'teamwork')},
                                            'layout': {k: layout[k] for k in ('screens', 'clipped', 'railOv', 'toolsOv', 'seatOv', 'hitGapMin')},
                                            'overlaps': res2['overlaps'], 'vh': res2['vh'], 'road': {'w': road['rd']['w'], 'parkZ': road['rd']['parkZ'], 'truckSt': road['truckSt']}}, ensure_ascii=False))
    report['S3'] = {'pick1': pick1, 'pick1Pixels': px1, 'pick2': pick2, 'layout': {k: layout[k] for k in ('screens', 'clipped', 'railOv', 'toolsOv', 'seatOv', 'hitGapMin', 'teamwork', 'seated', 'seatMul')},
                    'overlaps': res2['overlaps'], 'vh': res2['vh'], 'road': {'w': road['rd']['w'], 'parkZ': road['rd']['parkZ'], 'truckSt': road['truckSt']},
                    'shots': [str(shot1), str(shot2)], 'shot_sizes': [list(im1.size), list(im2.size)], 'shots_md5': [md5(shot1), md5(shot2)]}
    ctx2.close()


# =============================================================================
# 회귀 — qa_m687.py (내부 qa_m686 → qa_m685 → qa_m684 → qa_m680~683 포함) ALL PASS
# =============================================================================
def scenario_reg(report):
    t0 = time.time()
    if os.environ.get('QA_REG_REUSE') == '1':
        # 실행 환경의 단일 명령 시간 제한으로 qa_m687.py 풀 체인(내부 qa_m686→qa_m685→qa_m684→qa_m680~683)을
        # 같은 빌드에서 먼저 실행해 둔 경우, 그 보고서(pass=true · 이번 dist 이후 생성)를 검증해 회귀 기록으로 남긴다.
        rep687 = json.loads((DATA / 'm687_qa_report.json').read_text(encoding='utf-8'))
        rep686 = json.loads((DATA / 'm686_qa_report.json').read_text(encoding='utf-8'))
        rep685 = json.loads((DATA / 'm685_qa_report.json').read_text(encoding='utf-8'))
        src_m = (CITY / 'src' / 'city_m680.js').stat().st_mtime
        fresh = all((DATA / f).stat().st_mtime >= src_m - 5 for f in ('m687_qa_report.json', 'm686_qa_report.json', 'm685_qa_report.json'))
        assert_true(rep687.get('pass') is True and rep686.get('pass') is True and rep685.get('pass') is True and fresh,
                    ('회귀 보고서 재사용 실패', rep687.get('pass'), rep686.get('pass'), rep685.get('pass'), fresh))
        report['regression'] = {'mode': 'reuse-verified (qa_m687.py full chain run separately in same build)', 'qa_m687': {'pass': True, 'at': rep687.get('at'), 'regression': rep687.get('regression')},
                                'qa_m686_pass': rep686.get('pass'), 'qa_m685_pass': rep685.get('pass'), 'qa_m687_report_at': rep687.get('at')}
        print('[S3 regression reuse]', json.dumps({'qa_m687_pass': rep687.get('pass'), 'qa_m686_pass': rep686.get('pass'), 'qa_m685_pass': rep685.get('pass'), 'fresh': fresh, 'at': rep687.get('at')}, ensure_ascii=False))
        return
    env = dict(os.environ)
    env.pop('QA_SKIP_REG', None)
    rb = subprocess.run([sys.executable, str(CITY / 'qa_m687.py')], capture_output=True, text=True, timeout=2700, env=env)
    tail = (rb.stdout or '').strip().splitlines()[-14:]
    ok = rb.returncode == 0 and 'ALL PASS' in (rb.stdout or '')
    print('[S3 regression qa_m687]', json.dumps({'rc': rb.returncode, 'sec': round(time.time() - t0, 1), 'tail': tail[-4:], 'err': (rb.stderr or '')[-300:]}, ensure_ascii=False))
    assert_true(ok, ('회귀 qa_m687 실패', rb.returncode, tail, (rb.stderr or '')[-600:]))
    rep687 = json.loads((DATA / 'm687_qa_report.json').read_text(encoding='utf-8'))
    assert_true(rep687.get('pass') is True and isinstance(rep687.get('S3'), dict), ('qa_m687 보고서 미갱신', rep687.get('pass')))
    rep686 = json.loads((DATA / 'm686_qa_report.json').read_text(encoding='utf-8'))
    assert_true(rep686.get('pass') is True, ('qa_m686 보고서 미갱신', rep686.get('pass')))
    report['regression'] = {'qa_m687': {'rc': rb.returncode, 'sec': round(time.time() - t0, 1), 'tail': tail[-1] if tail else ''},
                            'qa_m686_pass': rep686.get('pass'), 'qa_m685': rep687['S3'].get('qa_m685')}


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    REP = DATA / 'm688_qa_report.json'
    from playwright.sync_api import sync_playwright
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {}
    ok = True
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        try:
            scenario_s0(b, URL, report)
            scenario_s1(b, URL, report)
            scenario_s2(b, URL, report)
            scenario_s3(b, URL, report)
        except Exception as e:
            ok = False
            print('[QA FAIL]', str(e)[:2600])
            raise
        finally:
            b.close()
    try:
        if os.environ.get('QA_SKIP_REG') == '1':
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
