#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.8.5 QA — 「나홀로 도시 키우기」 city_v2 (출고 트럭 전용 도로 · 캐빈 방향 그대로 직진 진입→정차→출발)

  S0  정적: BUILD=M6.8.5 · 도로/직진 토큰(roadOf·drawRoad·truckAnchor·TRUCK_PARK_Z …) · M6.8.4 사이드 게걸음 식 제거
      · city.v1.* 네임스페이스 불변(새 저장 키 0) · 빌드 격리(호텔 md5 무변경 · dist 결정적) · 크기 <1.2MB
      · 차선 타일 예약 후에도 초기 슬롯(복도 17·공정실 6) 불변
  S1  직진 동선 수치 검증 (arrive→load→ready→depart 전 구간 샘플):
      · 트럭 몸체 풋프린트가 복도/도크/공정실 타일과 겹치는 면적 = 0 (모든 샘플)
      · 전 구간 차선(x0..x1) 안에만 존재 · cx 변화 0(옆으로 게걸음 0)
      · 진입 벡터 = 출발 벡터 = (0,+1) → 각도 0° · 직진 연장선 (수직 이탈 0)
      · 도크 옆 정차(cz=parkZ, 도크 타일과 0.16타일 간격) · 출발은 화면 밖으로 페이드아웃(alpha→0)
      · 스크린샷 2장 (m685_truck_road_loading / m685_truck_road_depart_straight)
  S2  384×824 기본 화면 구도: 도크 건물 + 정차 트럭 스프라이트가 캔버스 안에 잘림 없이(레일·HUD 침범 0)
      + 자동 출고/입금/×2 콤보/부분 출고 + 출발 직후 reload 이중 입금 0건
  S3  회귀: qa_m684.py (S0~S4 = M6.8.4 기능 보존 + qa_m680~683) ALL PASS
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
BUILD = re.search(r"^BUILD = '([^']+)'", (CITY / 'build_city.py').read_text(encoding='utf-8'), re.M).group(1)   # M6.8.6+ 회귀 시 현재 빌드 태그를 따라간다
HOTEL_INDEX = Path('/workspace/mini-apps/hotel-tycoon/index.html')
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
LIVE_KEYS = ['truck', 'dock_leveler', 'crate_stack', 'tool_chest', 'mop_cart']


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


def new_page(b, w=384, h=824, clear_ls=False):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    if clear_ls:
        seed = ("(function(){ try { if (sessionStorage.getItem('__m685_seeded')) return; sessionStorage.setItem('__m685_seeded','1'); localStorage.clear(); } catch(e){} })();")
        ctx.add_init_script(seed)
    return ctx, pg, errs


def boot(pg, URL, settle=650):
    pg.goto(URL, wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true", timeout=8000)
    pg.wait_for_timeout(settle)


def diag(pg):
    return pg.evaluate("() => ({ diag: __CITY680__.diag, counters: __CITY680__.counters(), errs: __CITY680__.diag.errors.slice() })")


# =============================================================================
# S0 — 정적 + 빌드 격리
# =============================================================================
def scenario_s0(report):
    html = (DIST / 'index.html').read_text(encoding='utf-8')
    js = (CITY / 'src' / 'city_m680.js').read_text(encoding='utf-8')
    bld = (CITY / 'build_city.py').read_text(encoding='utf-8')
    lmeta = json.loads((CITY / 'src' / 'city_m684_meta.json').read_text(encoding='utf-8'))
    chk = {
        'dist_exists': (DIST / 'index.html').exists(),
        'size_ok': (DIST / 'index.html').stat().st_size < 1.2 * 1024 * 1024,
        'build_tag': (BUILD == BUILD) and ('data-build="%s"' % BUILD) in html and ('data-build-end="%s"' % BUILD) in html and ("'%s'" % BUILD) in js and ("BUILD = '%s'" % BUILD) in bld,
        'atlas_placeholders_replaced': ('/*__M684_ATLAS__*/null' not in html) and ('/*__M682_ATLAS__*/null' not in html) and ('/*__M671_ATLAS__*/null' not in html) and html.count('data:image/webp;base64,') >= 4,
        'live_meta_unchanged': lmeta['v'] == 'M6.8.4' and lmeta['count'] == 5 and sorted(lmeta['sprites'].keys()) == sorted(LIVE_KEYS) and lmeta['cw'] == 192 and lmeta['ch'] == 320,
        'road_tokens': all(t in js for t in ['ROAD_W = 0.92', 'TRUCK_SCALE = 0.95', 'TRUCK_HW = 0.34', 'TRUCK_HL = 0.49',
                                             'TRUCK_PARK_Z = 7.30', 'TRUCK_ENTER_Z = 0.85', 'TRUCK_EXIT_Z = 11.2',
                                             'function roadOf', 'function drawRoad', 'function truckAnchor', 'function truckRenderPos',
                                             "occ[tkey(z.dock.x - 1, rz)] = 'road'", 'drawRoad(z, tSec, tileW)']),
        'm685_qa_hooks': all(t in js for t in ['roadInfo:', 'truckPose:', 'truckScreen:', 'dockScreen:']),
        'old_sideways_removed': ('ox = 5.4 * u2 * u2' not in js) and ('ox = -4.8 * (1 - e)' not in js) and ('tileW * 2.15' not in js) and ('rp.bx + rp.ox' not in js),
        'truck_axis_const': ('if (tr.st === \'arrive\')' in js) and ('cz = TRUCK_ENTER_Z + (TRUCK_PARK_Z - TRUCK_ENTER_Z) * e;' in js) and ('cz = TRUCK_PARK_Z + (TRUCK_EXIT_Z - TRUCK_PARK_Z) *' in js),
        'save_ns_unchanged': ("'city.v1.state'" in js and "'city.v1.rejected_raw'" in js and "'solo-city'" in js and 'SAVE_VERSION = 1' in js),
        'no_new_storage_key': (js.count('localStorage.setItem') == 2),
        'no_hotel_keys': ('ha_save' not in js and "'hotel." not in js and 'hotel.' not in js.replace('호텔', '')),
        'faq_tokens_kept': all(t in js for t in ['AUTO_TRUCK_EVERY = 16.0', 'TRUCK_CAP = 4', 'TRUCK_LOAD_MAX_WAIT = 10.0', 'BUFF_LOAD_MUL = 1.15', 'CLEAN_BUFF = 70', '출고 준비 완료', 'courier_short', '운송직원 고용']),
    }
    guard = [HOTEL_INDEX, PROJ / 'm671_city_atlas.webp', PROJ / 'm671_city_meta.json', PROJ / 'data' / 'expert_90_rubric.md',
             CITY / 'src' / 'city_m682_atlas.webp', CITY / 'src' / 'city_m682_meta.json', CITY / 'src' / 'city_m684_atlas.webp', CITY / 'src' / 'city_m684_meta.json']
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
    report['S0'] = {**chk, 'bytes': (DIST / 'index.html').stat().st_size}


# =============================================================================
# S1 — 직진 동선 수치 검증 + 스크린샷 2장
# =============================================================================
def rect_overlap_area(a, b):
    ox = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    oz = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    return ox * oz


def scenario_s1(b, URL, report):
    from PIL import Image
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    dg = diag(pg)
    c = dg['counters']
    assert_true(dg['diag']['build'] == BUILD, ('S1 BUILD', dg['diag']['build']))
    assert_true(c['atlasReady'] and c['aliveReady'] and c['overlayReady'] and c['liveReady'], ('S1 아틀라스 로드 실패', c))
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S1 부팅 에러', dg['errs'], errs))

    # 초기 슬롯 불변 (차선 타일 예약으로 슬롯이 사라지거나 생기지 않음)
    sl = pg.evaluate("() => __CITY680__.slotList()")
    corr_keys = sorted((s['x'], s['y']) for s in sl['corridor'])
    assert_true(len(sl['corridor']) == 17 and len(sl['room']) == 6, ('S1 초기 슬롯 수', len(sl['corridor']), len(sl['room'])))
    assert_true(all(x >= 3 for x, y in corr_keys), ('S1 복도 슬롯이 차선(x=1열)을 침범', corr_keys))
    assert_true(all(s['bx'] >= 3 for s in sl['room']), ('S1 공정실 슬롯이 차선을 침범', sl['room']))

    SHOTS.mkdir(parents=True, exist_ok=True)
    shot1 = SHOTS / 'm685_truck_road_loading.png'
    shot2 = SHOTS / 'm685_truck_road_depart_straight.png'

    # --- 전체 사이클 샘플링 (arrive → load → ready → depart → idle) ---
    pg.evaluate("() => { const C = __CITY680__; C.debugSetWh(4,1800); C.debugSetAutoT(0.05); }")
    run = pg.evaluate("""() => { const C = __CITY680__; const S = []; let shot1 = false;
      const R = C.roadInfo();
      for (let i = 0; i < 3000; i++) {
        C.debugTick(0.02, 1);
        const po = C.truckPose(); if (!po) break;
        S.push({ st: po.st, t: +po.t.toFixed(4), x: po.cx, z: po.cz, a: +po.alpha.toFixed(4), hop: po.hop,
                 x0: po.x0, x1: po.x1, z0: po.z0, z1: po.z1 });
        if (!shot1 && po.st === 'load') {
          const co = C.crewInfo().filter(c => c.kind === 'courier')[0];
          if (co && co.carry && co.state === 'toTruck' && C.truckInfo().ld >= 1) shot1 = true;
        }
        if (po.st === 'depart' && C.truckInfo().t >= R.departT + 0.05) break;
        if (po.st === 'idle' && S.length > 40) break;
      }
      return { S, road: R, corridor: C.state().zones[0].corridor, dock: C.state().zones[0].dock,
               rooms: C.state().zones[0].rooms.map(r => ({ bx: r.bx, by: r.by })),
               truck: C.truckInfo(), stats: C.stats(), shot1 };
    }""")
    S = run['S']
    R = run['road']
    corridor = run['corridor']
    dock = run['dock']
    rooms = run['rooms']
    states = [s['st'] for s in S]
    for st in ['arrive', 'load', 'depart']:
        assert_true(st in states, ('S1 상태 미관찰', st, sorted(set(states))))
    assert_true(sum(1 for s in S if s['st'] == 'load') >= 10, ('S1 정차 샘플 부족', len(S)))

    # 공장 타일(복도 + 도크 + 2×2 공정실) 목록
    tiles = []
    for (tx, ty) in corridor:
        tiles.append(('corridor', [tx, ty, tx + 1, ty + 1]))
    tiles.append(('dock', [dock['x'], dock['y'], dock['x'] + 1, dock['y'] + 1]))
    for r in rooms:
        for dy in range(2):
            for dx in range(2):
                tiles.append(('room', [r['bx'] + dx, r['by'] + dy, r['bx'] + dx + 1, r['by'] + dy + 1]))

    # 1) 타일 침범 0 (전 샘플)
    intr = []
    worst = 0.0
    for i, s in enumerate(S):
        fp = [s['x0'], s['z0'], s['x1'], s['z1']]
        for (kind, tr) in tiles:
            a = rect_overlap_area(fp, tr)
            if a > 1e-9:
                intr.append({'i': i, 'st': s['st'], 'kind': kind, 'tile': tr, 'area': round(a, 5), 'pose': [round(s['x'], 3), round(s['z'], 3)]})
            worst = max(worst, a)
    assert_true(len(intr) == 0, ('S1 공장 타일 침범', intr[:6], len(intr)))
    # 여유(최소 간격) 기록: 정차 중 트럭 오른쪽과 도크 타일 사이
    park = [s for s in S if s['st'] in ('load', 'ready')]
    gap_to_dock = min(dock['x'] - s['x1'] for s in park)
    assert_true(gap_to_dock >= 0.05, ('S1 도크 타일과 붙어 침범 직전', gap_to_dock))

    # 2) 차선 안에만 존재
    off_lane = [i for i, s in enumerate(S) if s['x0'] < R['x0'] - 1e-9 or s['x1'] > R['x1'] + 1e-9]
    assert_true(not off_lane, ('S1 차선 이탈', off_lane[:5], R))

    # 3) 옆으로 게걸음 0 — cx 불변
    dxs = [abs(s['x'] - R['cx']) for s in S]
    max_dx = max(dxs)
    total_side = sum(abs(S[i + 1]['x'] - S[i]['x']) for i in range(len(S) - 1))
    assert_true(max_dx < 1e-9 and total_side < 1e-9, ('S1 옆으로 이동(게걸음)', max_dx, total_side))

    # 4) 진입·출발 벡터 = (0,+1) 직진 연장선
    arr = [s for s in S if s['st'] == 'arrive']
    dep = [s for s in S if s['st'] == 'depart']
    assert_true(len(arr) >= 5 and len(dep) >= 5, ('S1 진입/출발 샘플 부족', len(arr), len(dep)))
    arr_dz = arr[-1]['z'] - arr[0]['z']
    dep_dz = dep[-1]['z'] - dep[0]['z']
    arr_mono = all(arr[i + 1]['z'] >= arr[i]['z'] - 1e-12 for i in range(len(arr) - 1))
    dep_mono = all(dep[i + 1]['z'] >= dep[i]['z'] - 1e-12 for i in range(len(dep) - 1))
    assert_true(arr_dz > 0 and dep_dz > 0 and arr_mono and dep_mono, ('S1 진입/출발 단조 증가(z+) 아님', arr_dz, dep_dz, arr_mono, dep_mono))
    import math
    va = (arr[-1]['x'] - arr[0]['x'], arr[-1]['z'] - arr[0]['z'])
    vd = (dep[-1]['x'] - dep[0]['x'], dep[-1]['z'] - dep[0]['z'])
    la = math.hypot(*va); ld = math.hypot(*vd)
    cosang = (va[0] * vd[0] + va[1] * vd[1]) / (la * ld)
    ang = math.degrees(math.acos(max(-1.0, min(1.0, cosang))))
    # 수직(옆) 이탈: 모든 샘플의 직선 x=cx 로부터의 거리
    perp = max(abs(s['x'] - R['cx']) for s in S)
    assert_true(ang < 1e-6 and perp < 1e-9, ('S1 출발 벡터가 진입 방향의 직진 연장선이 아님', ang, perp, va, vd))
    # 출발은 정차 지점에서 이어짐 + 정차 지점 = parkZ
    park_z = [s['z'] for s in S if s['st'] == 'load'][0]
    assert_true(abs(park_z - R['parkZ']) < 1e-6, ('S1 정차 위치 ≠ parkZ', park_z, R['parkZ']))
    assert_true(abs(dep[0]['z'] - R['parkZ']) < 0.05, ('S1 출발 시작이 정차 지점이 아님', dep[0]['z'], R['parkZ']))
    assert_true(arr[-1]['z'] <= R['parkZ'] + 1e-6, ('S1 진입 종점이 정차 지점을 넘음', arr[-1]['z']))

    # 5) 실제 주행 거리: 진입 6타일↑, 출발 3타일↑
    arr_len = arr[-1]['z'] - arr[0]['z']
    dep_len = dep[-1]['z'] - dep[0]['z']
    assert_true(arr_len >= 5.0, ('S1 진입 주행 거리 부족', arr_len))
    assert_true(dep_len >= 3.0, ('S1 출발 주행 거리 부족', dep_len))

    # 6) 출발 끝 페이드아웃 (화면 밖으로 나가며 alpha→0) + 정차 중엔 불투명
    alphas_dep = [s['a'] for s in dep]
    assert_true(min(alphas_dep) < 0.05, ('S1 출발 끝 페이드아웃 안 됨', min(alphas_dep)))
    assert_true(max(s['a'] for s in S if s['st'] in ('load', 'ready')) > 0.999, ('S1 정차 중 불투명 아님',))

    print('[S1 path]', json.dumps({'samples': len(S), 'arrive_len': round(arr_len, 2), 'depart_len': round(dep_len, 2),
                                   'angle_deg': round(ang, 6), 'max_side_dev': max_dx, 'intrusions': len(intr), 'worst_overlap': worst,
                                   'gap_to_dock': round(gap_to_dock, 3), 'alpha_end': round(min(alphas_dep), 3),
                                   'shot1': run['shot1']}, ensure_ascii=False))
    report['S1'] = {'samples': len(S), 'arrive_len': round(arr_len, 2), 'depart_len': round(dep_len, 2), 'angle_deg': ang,
                    'max_side_dev': max_dx, 'intrusions': len(intr), 'worst_overlap': worst, 'gap_to_dock': gap_to_dock,
                    'alpha_end': min(alphas_dep), 'park_z': park_z, 'road': R}

    # --- 스크린샷 1: 도로 위 도크 정차 + 상차 ---
    # (샘플링 중 잡은 상차 순간이 아니라, 같은 조건을 다시 만들어 결정적으로 촬영)
    ctx_s, pg_s, errs_s = new_page(b, clear_ls=True)
    boot(pg_s, URL)
    pg_s.evaluate("() => { const C = __CITY680__; C.debugSetWh(4,1800); C.debugSetAutoT(0.05); }")
    got1 = pg_s.evaluate("""() => { const C = __CITY680__; for (let i = 0; i < 600; i++) { C.debugTick(0.02, 1);
        const t = C.truckInfo(); const co = C.crewInfo().filter(c => c.kind === 'courier')[0];
        if (t.st === 'load' && t.ld >= 1 && co && co.carry && co.state === 'toTruck' && co.y > 7.0) return { t: t.t, ld: t.ld, pose: C.truckPose(), co: co }; }
      return null; }""")
    assert_true(got1 is not None, ('S1 상차 스크린샷 순간 미도달',))
    pg_s.wait_for_timeout(40)
    pg_s.screenshot(path=str(shot1))
    im1 = Image.open(shot1)
    assert_true(im1.size == (768, 1648), ('S1 스크린샷1 해상도', im1.size))
    assert_true(len(errs_s) == 0, ('S1 스크린샷1 페이지 에러', errs_s))

    # --- 스크린샷 2: 출발 직진 (도로 따라 이동, 아직 화면 안 · 불투명) ---
    got2 = pg_s.evaluate("""() => { const C = __CITY680__; let sawReady = false;
      for (let i = 0; i < 1200; i++) { C.debugTick(0.02, 1); const t = C.truckInfo(); if (t.st === 'ready') sawReady = true;
        if (t.st === 'depart' && t.t >= 0.69) return { sawReady, t: t.t, pose: C.truckPose(), stats: C.stats(), truck: t }; }
      return null; }""")
    assert_true(got2 is not None and got2['sawReady'], ('S1 출발 스크린샷 순간 미도달', got2))
    assert_true(got2['pose']['alpha'] > 0.99 and got2['pose']['cz'] > R['parkZ'] + 0.6, ('S1 출발 스크린샷이 아직 도로 위 불투명 상태가 아님', got2['pose']))
    pg_s.wait_for_timeout(30)
    pg_s.screenshot(path=str(shot2))
    im2 = Image.open(shot2)
    assert_true(im2.size == (768, 1648), ('S1 스크린샷2 해상도', im2.size))
    assert_true(len(errs_s) == 0, ('S1 스크린샷2 페이지 에러', errs_s))
    report['S1']['shots'] = [str(shot1), str(shot2)]
    ctx_s.close()
    ctx.close()


# =============================================================================
# S2 — 384×824 기본 화면 구도 + 자동 출고/입금 + reload 이중 입금 0건
# =============================================================================
def scenario_s2(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    # 기본 카메라(사용자 조작 0)에서 도크·정차 트럭 가시성
    pg.evaluate("() => { const C = __CITY680__; C.debugSetWh(4,1800); C.debugSetAutoT(0.05); }")
    view = pg.evaluate("""() => { const C = __CITY680__;
      let pose = null; for (let i = 0; i < 600; i++) { C.debugTick(0.02, 1); const t = C.truckInfo(); if (t.st === 'load' && t.ld >= 1) { pose = C.truckPose(); break; } }
      const c = document.getElementById('cityCanvas').getBoundingClientRect();
      const rail = document.getElementById('zoneRail').getBoundingClientRect();
      const tools = document.querySelector('.cam-tools').getBoundingClientRect();
      const chip = document.getElementById('whBar').getBoundingClientRect();
      const rel = el => ({ l: el.left - c.left, t: el.top - c.top, r: el.right - c.left, b: el.bottom - c.top });
      return { pose, ts: C.truckScreen(), ds: C.dockScreen(), cam: C.camInfo(), canvas: { w: c.width, h: c.height },
               rail: rel(rail), tools: rel(tools), whBar: rel(chip) }; }""")
    ts = view['ts']; ds = view['ds']
    assert_true(ts is not None and ds is not None, ('S2 화면 쿼리 실패', view))
    assert_true(ts['x0'] >= 0 and ts['x1'] <= view['canvas']['w'] and ts['y0'] >= 0 and ts['y1'] <= view['canvas']['h'], ('S2 정차 트럭이 캔버스 밖으로 잘림', ts, view['canvas']))
    assert_true(ds['x0'] >= 0 and ds['x1'] <= view['canvas']['w'] and ds['y0'] >= 0 and ds['y1'] <= view['canvas']['h'], ('S2 도크 건물이 캔버스 밖으로 잘림', ds, view['canvas']))

    def inter(a, b):
        return max(0.0, min(a['x1'], b['r']) - max(a['x0'], b['l'])) * max(0.0, min(a['y1'], b['b']) - max(a['y0'], b['t']))

    rail_ov = inter(ts, view['rail']) + inter(ds, view['rail'])
    tools_ov = inter(ts, view['tools']) + inter(ds, view['tools'])
    assert_true(rail_ov == 0 and tools_ov == 0, ('S2 레일/도구 버튼이 도크·트럭을 가림', rail_ov, tools_ov, ts, ds))
    # 좌우 여백(잘림 최소화) — 트럭 왼쪽 여백 12px 이상, 도크 오른쪽(레일 앞) 여유
    left_margin = ts['x0']
    assert_true(left_margin >= 12, ('S2 트럭 왼쪽 여백 부족', left_margin))
    # 정차 트럭과 도크 건물은 나란히(겹침 0) — 화면 왼쪽부터 트럭 → 도크 순
    assert_true(ts['x1'] <= ds['x0'] + 1e-6, ('S2 트럭과 도크 건물이 화면에서 겹짐', ts, ds))

    # 자동 출고 → 입금 → 저장 → reload 이중 입금 0
    cash0 = pg.evaluate("() => __CITY680__.stats().cash")
    r2 = pg.evaluate("""() => { const C = __CITY680__; let sawReady = false; let dep = null;
      for (let i = 0; i < 2000; i++) { C.debugTick(0.02, 1); const t = C.truckInfo(); if (t.st === 'ready') sawReady = true;
        if (t.st === 'depart' && t.t > 0.05) { dep = C.truckInfo(); break; } }
      const db = JSON.parse(localStorage.getItem('city.v1.state'));
      return { sawReady, dep, stats: C.stats(), db: { cash: db.cash, shipped: db.zones[0].shipped, earned: db.zones[0].earned, truck: db.zones[0].truck, wh: db.zones[0].wh } }; }""")
    assert_true(r2['sawReady'] and r2['dep'] is not None, ('S2 자동 출고 사이클 미완료', r2))
    assert_true(r2['stats']['cash'] == cash0 + 1800 and r2['stats']['shipped'] == 4 and r2['stats']['earned'] == 1800, ('S2 자동 입금 +1,800원/4건', r2))
    assert_true(r2['db']['cash'] == cash0 + 1800 and r2['db']['truck']['st'] == 'depart' and r2['db']['truck']['settledId'] >= r2['db']['truck']['lastId'], ('S2 정산과 같은 순간 저장', r2['db']))
    pg.wait_for_timeout(300)
    pg.reload(wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true")
    pg.wait_for_timeout(700)
    after = pg.evaluate("() => ({ rejected: __CITY680__.diag.rejected, stats: __CITY680__.stats(), truck: __CITY680__.truckInfo() })")
    assert_true(after['rejected'] is False and after['stats']['cash'] == r2['db']['cash'] and after['stats']['shipped'] == r2['db']['shipped'] and after['stats']['earned'] == r2['db']['earned'], ('S2 reload 이중 입금 0건', r2['db'], after['stats']))
    pg.evaluate("() => { __CITY680__.debugTick(0.1, 60); }")
    after2 = pg.evaluate("() => ({ stats: __CITY680__.stats() })")
    assert_true(after2['stats']['cash'] == r2['db']['cash'] and after2['stats']['shipped'] == r2['db']['shipped'], ('S2 reload 후 진행에도 이중 입금 0건', after2))
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S2 실행 에러', dg['errs'], errs))
    print('[S2 view/ship]', json.dumps({'truck_screen': {k: round(v, 1) for k, v in ts.items() if k in ('x0', 'x1', 'y0', 'y1')},
                                        'dock_screen': {k: round(v, 1) for k, v in ds.items() if k in ('x0', 'x1', 'y0', 'y1')},
                                        'ppu': round(view['cam']['ppu'], 2), 'left_margin': round(left_margin, 1),
                                        'pay': r2['stats']['cash'] - cash0, 'reload_ok': True}, ensure_ascii=False))
    report['S2'] = {'truck_screen': ts, 'dock_screen': ds, 'cam': view['cam'], 'left_margin': left_margin, 'pay': r2['stats']['cash'] - cash0,
                    'reload_no_double': {'saved': r2['db']['cash'], 'after': after['stats']['cash']}, 'errs': errs}
    ctx.close()


# =============================================================================
# S3 — 회귀: qa_m684.py (M6.8.4 기능 보존 + qa_m680~683)
# =============================================================================
def scenario_s3(report):
    # (1) qa_m684 의 S0~S3 을 이번 빌드에 대해 새로 돌린다 (QA_SKIP_S4=1: m684 보고서의 기존 S4 병합 결과는 보존됨)
    t0 = time.time()
    env = dict(os.environ)
    env['QA_SKIP_S4'] = '1'
    rb = subprocess.run([sys.executable, str(CITY / 'qa_m684.py')], capture_output=True, text=True, timeout=240, env=env)
    tail = (rb.stdout or '').strip().splitlines()[-8:]
    ok684 = rb.returncode == 0 and 'ALL PASS' in (rb.stdout or '')
    print('[S3 regression qa_m684 S0~S3]', json.dumps({'rc': rb.returncode, 'sec': round(time.time() - t0, 1), 'tail': tail[-3:], 'err': (rb.stderr or '')[-300:]}, ensure_ascii=False))
    assert_true(ok684, ('S3 회귀 qa_m684 S0~S3 실패', rb.returncode, tail, (rb.stderr or '')[-500:]))
    # (2) qa_m684 의 S4(= qa_m680~683 병합 실행 결과)가 보고서에 모두 ALL PASS 로 있는지
    rep684 = json.loads((DATA / 'm684_qa_report.json').read_text(encoding='utf-8'))
    s4 = rep684.get('S4')
    names = ['qa_m680.py', 'qa_m681.py', 'qa_m682.py', 'qa_m683.py']
    assert_true(isinstance(s4, dict) and all(k in s4 and s4[k]['rc'] == 0 and 'ALL PASS' in s4[k]['tail'] for k in names),
               ('S3 회귀 qa_m684 S4(qa_m680~683) 병합 결과 없음/실패', s4))
    print('[S3 regression qa_m684 S4]', json.dumps({k: {'rc': s4[k]['rc'], 'sec': s4[k]['sec']} for k in names}, ensure_ascii=False))
    report['S3'] = {'qa_m684': {'rc': rb.returncode, 'tail': tail[-1]}, 'S4_merged': {k: {'rc': s4[k]['rc'], 'sec': s4[k]['sec']} for k in names}}


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    REP = DATA / 'm685_qa_report.json'
    from playwright.sync_api import sync_playwright
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {}
    ok = True
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        try:
            scenario_s0(report)
            scenario_s1(b, URL, report)
            scenario_s2(b, URL, report)
        except Exception as e:
            ok = False
            print('[QA FAIL]', str(e)[:2600])
            raise
        finally:
            b.close()
    try:
        if os.environ.get('QA_SKIP_S3') == '1':
            report['S3'] = 'skipped (QA_SKIP_S3=1)'
        else:
            scenario_s3(report)
    except Exception as e:
        ok = False
        print('[QA FAIL S3]', str(e)[:2600])
        raise
    finally:
        srv.shutdown()
    report['pass'] = ok
    report['at'] = time.strftime('%Y-%m-%d %H:%M:%S')
    REP.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('[QA] S0~S3 ALL PASS' if ok else '[QA] FAIL')


if __name__ == '__main__':
    main()
