#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.8.7 QA — 「나홀로 도시 키우기」 city_v2 (소프트회사 사람 비율 축소 · 앵커 재베이크 · 출고 직전 강약 연출)

  S0  정적: BUILD=M6.8.7 · SOFT 아틀라스(12셀) 메타/앵커/셀 픽셀 · 사람 비율 축소 수치(0.50~0.62배) ·
      머리 높이 기준(앉음: 모니터 상단~약간 위 · 엄: 서버랙 높이의 65~75%) · head/kbd 앵커 이동(축소 반영) ·
      강약 연출 토큰(softShipBoost·softFxBoost·boostRule) · city.v1.* 불변 · 실시간 WebGL 0 · 빌드 격리/결정성
  S1  부팅 + 소프트회사 3종 건설(게임이 제안한 슬롯 5,4 → 5,7 → 10,7) → 3D 오피스 스프라이트·화면 오버레이·타이핑 프레임 변화 실측
  S2  프로그래밍 화면 연출 · 위상 차이 · 말풍선 과밀 방지(최대 1개) + M6.8.7 출고 직전 강약 연출(ready·depart 에서만 boost>0,
      같은 시각 대비 화면 픽셀 변화 실측 · idle/arrive/load 에서는 0)
  S3  384×824 레이아웃 · 스크린샷 2장(m687_soft_human_scale.png · m687_soft_with_truck_staff.png) · 회귀 qa_m686.py ALL PASS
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
SOFT_KEYS = ['soft_pc', 'soft_pc_1', 'soft_pc_2', 'soft_pc_3',
             'soft_rack', 'soft_rack_1', 'soft_rack_2', 'soft_rack_3',
             'soft_tower', 'soft_tower_1', 'soft_tower_2', 'soft_tower_3']
SOFT_BASES = ['soft_pc', 'soft_rack', 'soft_tower']
SCENES = {'soft_pc': ['code', 'ui', 'build'], 'soft_rack': ['term', 'build', 'net'], 'soft_tower': ['train', 'neural', 'matrix']}
# M6.8.6(축소 전) 아틀라스 앵커 — 축소 후 head 가 내려오고 kbd 가 키보드 새 위치로 이동했는지 비교 기준
OLD_HEAD = {'soft_pc': 141.14, 'soft_rack': 157.17, 'soft_tower': 151.36}
OLD_KBD = {'soft_pc': 211.9, 'soft_rack': 223.63, 'soft_tower': 222.09}
# M6.8.7 — 게임이 실제로 제안하는 슬롯 순서(5,4 → 5,7 → 10,7): 세 사람이 이웃 다이오라마에 가리지 않고 모두 보이는 배치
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


def new_page(b, w=384, h=824, clear_ls=False):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    if clear_ls:
        seed = ("(function(){ try { if (sessionStorage.getItem('__m687_seeded')) return; sessionStorage.setItem('__m687_seeded','1'); localStorage.clear(); } catch(e){} })();")
        ctx.add_init_script(seed)
    return ctx, pg, errs


def boot(pg, URL, settle=650):
    pg.goto(URL, wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true", timeout=8000)
    pg.wait_for_timeout(settle)


def diag(pg):
    return pg.evaluate("() => ({ diag: __CITY680__.diag, counters: __CITY680__.counters(), errs: __CITY680__.diag.errors.slice() })")


BUILD_SOFT = """() => { const C = __CITY680__; C.debugSetCash(5000000); C.switchZone(1);
  const okU = C.unlockZone(1); const built = []; const offered = [];
  for (const [k, d] of %s) { const sl = C.slotList().room.map(s => s.key); offered.push(sl.indexOf(k) >= 0); built.push(C.buildRoom(k, d)); }
  /* M6.8.8: 소프트 3석 책상 — 각 공정실 3자리 채용 후 착석 완료까지 틱(빈자리는 모니터 OFF 이므로 연출 검증은 착석 상태에서) */
  const seated = [];
  for (const s of C.seatList()) { for (let i = 0; i < 3; i++) seated.push(C.seatHire(s.uid, i, 'worker')); }
  C.debugTick(0.05, 40);
  C.debugSetTruck('idle', 0);
  C.debugFreeze(true);
  return { okU, built, offered, seated, cur: C.state().cur,
           rooms: C.state().zones[1].rooms.map(r => ({ uid: r.uid, defId: r.defId, bx: r.bx, by: r.by, lv: r.lv, order: r.order })) }; }""" % json.dumps(SHOT_SLOTS)


# =============================================================================
# S0 — 정적 + 아틀라스 픽셀 + 사람 비율 수치 + 빌드 격리
# =============================================================================
def scenario_s0(report):
    import numpy as np
    from PIL import Image
    html = (DIST / 'index.html').read_text(encoding='utf-8')
    js = (CITY / 'src' / 'city_m680.js').read_text(encoding='utf-8')
    bld = (CITY / 'build_city.py').read_text(encoding='utf-8')
    bake = (CITY / 'bake_m686_city.py').read_text(encoding='utf-8')
    harness = (CITY / 'bake' / 'harness_m686.html').read_text(encoding='utf-8')
    smeta = json.loads((CITY / 'src' / 'city_m686_meta.json').read_text(encoding='utf-8'))
    ssrc = json.loads((CITY / 'city_m686_atlas_sources.json').read_text(encoding='utf-8'))
    ap = CITY / 'src' / 'city_m686_atlas.webp'
    im = Image.open(ap).convert('RGBA')
    arr = np.asarray(im, dtype=np.int16)
    cov = {}
    frame_diff = {}
    for row, base in enumerate(SOFT_BASES):
        cells = []
        for fi in range(4):
            c = arr[row * 320:(row + 1) * 320, fi * 192:(fi + 1) * 192]
            cells.append(c)
            cov['%s_%d' % (base, fi)] = round(float((c[:, :, 3] > 20).mean()), 3)
        ds = []
        for fi in range(1, 4):
            d = np.abs(cells[fi] - cells[0])
            mask = (cells[fi][:, :, 3] > 20) | (cells[0][:, :, 3] > 20)
            ds.append(int((d.sum(axis=2)[mask] > 40).sum()))
        frame_diff[base] = ds

    anchors = smeta.get('anchors') or {}

    def quad_area(q):
        s = 0.0
        for i in range(4):
            x1, y1 = q[i]; x2, y2 = q[(i + 1) % 4]
            s += x1 * y2 - x2 * y1
        return abs(s) / 2.0

    anc_ok = True
    anc_detail = {}
    for base in SOFT_BASES:
        a = anchors.get(base) or {}
        need = ['main', 'sub', 'kbd', 'head'] + (['board'] if base == 'soft_pc' else [])
        for k in need:
            if k not in a:
                anc_ok = False
        for k in ('main', 'sub') + (('board',) if base == 'soft_pc' else ()):
            q = a.get(k)
            if not q or len(q) != 4 or quad_area(q) < 120:
                anc_ok = False
            elif not (q[0][1] <= q[3][1] + 1e-6 and q[0][0] <= q[1][0] + 1e-6):
                anc_ok = False
        for k in ('kbd', 'head'):
            p = a.get(k)
            if not p or len(p) != 1 or not (0 <= p[0][0] <= 192 and 0 <= p[0][1] <= 320):
                anc_ok = False
        anc_detail[base] = {k: (len(v) if isinstance(v, list) else 0) for k, v in a.items()}
        anc_detail[base]['mainArea'] = round(quad_area(a.get('main', [[0, 0]] * 4)), 1)
        anc_detail[base]['head'] = a.get('head')
        anc_detail[base]['kbd'] = a.get('kbd')

    # M6.8.7 사람 비율 축소 수치
    hs = smeta.get('humanScale') or {}
    hm = smeta.get('humanMetrics') or {}
    ratios = hs.get('ratio') or {}
    def _c(name, default=None):
        m = re.search(r"^%s = ([0-9.]+)" % name, bake, re.M)
        return float(m.group(1)) if m else default
    scale_ok = (hs.get('pc') == _c('SCALE_PC') and hs.get('rack') == _c('SCALE_RACK') and hs.get('tower') == _c('SCALE_TOWER')
                and all(0.50 <= ratios.get(k, 0) <= 0.62 for k in ('pc', 'rack', 'tower'))
                and all(abs(hs.get('ratio')[k] - round(hs[k] / hs['prev'][k], 3)) < 1e-9 for k in ('pc', 'rack', 'tower')))
    pc_m = hm.get('soft_pc', {}); rk_m = hm.get('soft_rack', {}); tw_m = hm.get('soft_tower', {})
    metrics_ok = (
        -0.02 <= pc_m.get('vsMonitorTop', 99) <= 0.06          # 앉은 개발자 머리 = 듀얼 모니터 상단~약간 위
        and -0.02 <= tw_m.get('vsMonitorTop', 99) <= 0.06      # 앉은 연구원 머리 = 워크스테이션 모니터 상단~약간 위
        and 0.65 <= rk_m.get('headVsRack', 99) <= 0.75         # 선 엔지니어 머리 = 서버랙 높이의 65~75%
        and 0.60 <= rk_m.get('headVsRackCap', 99) <= 0.75      # 상단 캡 포함 기준도 65% 내외
        and hm.get('soft_pc', {}).get('stand') is False and hm.get('soft_rack', {}).get('stand') is True
        and hm.get('soft_tower', {}).get('stand') is False)
    head_lowered = {b: round(anchors[b]['head'][0][1] - OLD_HEAD[b], 2) for b in SOFT_BASES}
    kbd_moved = {b: round(anchors[b]['kbd'][0][1] - OLD_KBD[b], 2) for b in SOFT_BASES}

    chk = {
        'dist_exists': (DIST / 'index.html').exists(),
        'size_ok': (DIST / 'index.html').stat().st_size < 1.2 * 1024 * 1024,
        'build_tag': ('data-build="%s"' % BUILD) in html and ('data-build-end="%s"' % BUILD) in html and ("'%s'" % BUILD) in js and ("BUILD = '%s'" % BUILD) in bld,
        'placeholders_replaced': all(p not in html for p in ['/*__M686_ATLAS__*/null', '/*__M684_ATLAS__*/null', '/*__M682_ATLAS__*/null', '/*__M671_ATLAS__*/null'])
                                  and html.count('data:image/webp;base64,') >= 5,
        'soft_meta': smeta['v'] in ('M6.8.7', BUILD) and smeta['count'] == 12 and smeta['cols'] == 4 and smeta['rows'] == 3
                     and smeta['cw'] == 192 and smeta['ch'] == 320 and smeta['ax'] == 96 and smeta['ay'] == 256 and smeta['designW'] == 144,
        'soft_keys_12': sorted(smeta['sprites'].keys()) == sorted(SOFT_KEYS) and all(('"%s"' % k) in html for k in SOFT_KEYS),
        'soft_overrides': smeta.get('overrides') == SOFT_BASES,
        'soft_models_cc0': len(ssrc['models']) == 1 and ssrc['models'][0]['id'] == 'wave10-3d-scifi-corridors/station-server-rack'
                           and ssrc['models'][0]['licenseId'] == 'cc0-1.0' and len(ssrc['models'][0]['sha256']) == 64
                           and smeta['models'] == ['wave10-3d-scifi-corridors/station-server-rack'],
        'soft_sources_hash': ssrc['atlas']['sha256'] == hashlib.sha256(ap.read_bytes()).hexdigest() and ssrc['atlas']['bytes'] == ap.stat().st_size,
        'soft_atlas_size': im.size == (768, 960),
        'soft_cells_nonempty': all(v > 0.08 for v in cov.values()),
        'soft_frame_diff': all(min(frame_diff[b]) >= 60 for b in SOFT_BASES),
        'soft_anchors': anc_ok,
        'm687_scale_range': scale_ok,
        'm687_human_metrics': metrics_ok,
        'm687_head_lowered': all(v >= 20 for v in head_lowered.values()),
        'm687_kbd_moved': all(abs(v) >= 2.0 for v in kbd_moved.values()),
        'm687_bake_tokens': all(t in bake for t in ['SCALE_PC', 'SCALE_RACK', 'SCALE_TOWER', 'POSE_PC', 'POSE_RACK', 'POSE_TOWER', 'human_metrics', "'backScale'", "'noHeadrest'", "'backAccent'"])
                            and all(t in harness for t in ['o.backScale', 'o.noHeadrest', 'o.backAccent !== false']),
        'm687_boost_tokens': all(t in js for t in ['softShipBoost', 'softFxBoost', 'SOFT_BOOST_WIN', 'boostRule', 'softBoost:', 'boost: +boost.toFixed(3)',
                                                   'boostPulse', "rgba(190,245,255,", '출고 직전']),
        'zone_soft_uses_soft_keys': all(("spr: '%s'" % k) in js for k in SOFT_BASES) and all(name in js for name in ['앱 개발룸', '서버실', 'AI 연구실']),
        'soft_tokens': all(t in js for t in ['var SOFT = ', 'SOFT_ZONE = 1', 'SOFT_ANIM', 'SOFT_SCENES', 'SOFT_SUB_SCENES', 'SOFT_BUBBLES',
                                             'SOFT_BUBBLE_PERIOD = 9.2', 'SOFT_BUBBLE_DUR = 1.7', 'SOFT_BUBBLE_SLOT = 2.2',
                                             'function softTypingState', 'function softBubbleState', 'function drawSoftRoom',
                                             'function softSceneCode', 'function softSceneUi', 'function softSceneBuild', 'function softSceneTerm',
                                             'function softSceneNet', 'function softSceneTrain', 'function softSceneNeural', 'function softSceneMatrix',
                                             'function softSceneArch', 'function softDrawBubble', 'function softDrawScene',
                                             'function softScreenSetup', "'톡'", '🐛→✅', '</>', '🚀', 'CPU',
                                             'softInfo:', 'softHistory:', 'renderAt:', 'debugFreeze:', 'softFxScreens', 'softFxType', 'softFxBubble']),
        'soft_wall_palette': ("var isSoft = (zi === SOFT_ZONE);" in js) and ("if (isSoft) drawSoftRoom(" in js),
        'no_realtime_webgl': ("getContext('webgl" not in js) and ('getContext("webgl' not in js) and ('experimental-webgl' not in js),
        'save_ns_unchanged': ("'city.v1.state'" in js and "'city.v1.rejected_raw'" in js and "'solo-city'" in js and 'SAVE_VERSION = 1' in js),
        'no_new_storage_key': (js.count('localStorage.setItem') == 2),
        'no_hotel_keys': ('ha_save' not in js and "'hotel." not in js and 'hotel.' not in js.replace('호텔', '')),
        'm685_tokens_kept': all(t in js for t in ['ROAD_W = 0.92', 'TRUCK_SCALE = 0.95', 'TRUCK_PARK_Z = 7.30', 'function drawRoad',
                                                   'AUTO_TRUCK_EVERY = 16.0', 'TRUCK_CAP = 4', 'CLEAN_BUFF = 70', 'courier_short']),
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
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'bytes': (DIST / 'index.html').stat().st_size,
                                     'frame_diff': frame_diff, 'humanScale': hs, 'humanMetrics': hm,
                                     'headDelta': head_lowered, 'kbdDelta': kbd_moved}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 검사 실패', bad))
    report['S0'] = {**chk, 'bytes': (DIST / 'index.html').stat().st_size, 'cov': cov, 'frame_diff': frame_diff, 'anchors': anc_detail,
                    'atlas_bytes': ap.stat().st_size, 'atlas_md5': md5(ap), 'humanScale': hs, 'humanMetrics': hm,
                    'headDelta': head_lowered, 'kbdDelta': kbd_moved}


# =============================================================================
# S1 — 부팅 + 3종 건설(제안 슬롯) + 스프라이트/오버레이/타이핑 프레임 변화 실측
# =============================================================================
def scenario_s1(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    dg = diag(pg)
    c = dg['counters']
    assert_true(dg['diag']['build'] == BUILD, ('S1 BUILD', dg['diag']['build']))
    assert_true(c['atlasReady'] and c['aliveReady'] and c['overlayReady'] and c['liveReady'] and c['softReady'], ('S1 아틀라스 로드 실패', c))
    assert_true(c['atlasErr'] == 0 and c['aliveErr'] == 0 and c['overlayErr'] == 0 and c['liveErr'] == 0 and c['softErr'] == 0, ('S1 아틀라스 에러', c))
    ai = pg.evaluate("() => __CITY680__.atlasInfo()")
    assert_true(ai['softCount'] == 12 and sorted(ai['softKeys']) == sorted(SOFT_KEYS) and ai['softReady'] and ai['softErr'] == 0, ('S1 atlasInfo soft', {k: v for k, v in ai.items() if 'soft' in k}))
    assert_true(sorted(ai['softAnchors']) == sorted(SOFT_BASES), ('S1 softAnchors', ai['softAnchors']))
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S1 부팅 에러', dg['errs'], errs))

    bs = pg.evaluate(BUILD_SOFT)
    assert_true(bs['okU'] and all(bs['offered']), ('S1 제안 슬롯 확인', bs))
    assert_true(all(bs['built']) and len(bs['rooms']) == 3, ('S1 소프트 공정실 3종 건설', bs))
    assert_true([r['defId'] for r in bs['rooms']] == ['app', 'server', 'ailab'], ('S1 건설 defId', bs['rooms']))
    assert_true([[r['bx'], r['by']] for r in bs['rooms']] == [[5, 4], [5, 7], [10, 7]], ('S1 배치', bs['rooms']))
    pg.evaluate("() => { __CITY680__.setCam({ gx: 7.6, gz: 6.6, ppu: 54 }); }")
    pg.wait_for_timeout(120)

    res = pg.evaluate("""() => { const C = __CITY680__; C.resetCounters(); C.resetSoftHistory(); C.debugSetTruck('idle', 0);
      let t0 = null;
      for (let i = 0; i < 4000; i++) { const t = 40 + i * 0.01; const si = C.renderAt(t);
        const r0 = si.rooms.filter(r => r.defId === 'app')[0];
        if (r0 && r0.typing && r0.fi !== 0 && r0.hit >= 0.05 && r0.hit < 0.4) { t0 = t; break; }
      }
      if (t0 === null) return { error: 'no-typing-sample' };
      const cvs = document.getElementById('cityCanvas'); const x = cvs.getContext('2d');
      const A = C.renderAt(t0); const imgA = x.getImageData(0, 0, cvs.width, cvs.height); window.__qaA = imgA.data.slice();
      const B = C.renderAt(t0 + 0.13); const imgB = x.getImageData(0, 0, cvs.width, cvs.height);
      const a = window.__qaA, d = imgB.data; const W = cvs.width, H = cvs.height, dpr = 2;
      const r0 = A.rooms.filter(r => r.defId === 'app')[0];
      const rects = r0.screens.map(s => [Math.floor(s.rect.x0 * dpr), Math.floor(s.rect.y0 * dpr), Math.ceil(s.rect.x1 * dpr), Math.ceil(s.rect.y1 * dpr)]);
      let inside = 0, outside = 0, totalIn = 0;
      for (let i = 0; i < a.length; i += 4) {
        const dd = Math.abs(a[i] - d[i]) + Math.abs(a[i + 1] - d[i + 1]) + Math.abs(a[i + 2] - d[i + 2]);
        const p = i / 4, px = p % W, py = (p / W) | 0;
        let inRect = false;
        for (const rc of rects) { if (px >= rc[0] && px < rc[2] && py >= rc[1] && py < rc[3]) { inRect = true; totalIn++; break; } }
        if (dd > 30) { if (inRect) inside++; else outside++; }
      }
      const r0b = B.rooms.filter(r => r.defId === 'app')[0];
      return { t0, t1: t0 + 0.13, A: r0, B: r0b, rects, inside, outside, totalIn, W, H,
               counters: C.counters(), softReady: A.softReady, nRooms: A.rooms.length }; }""")
    assert_true('error' not in res, ('S1 타이핑 샘플 없음', res))
    assert_true(res['A']['frameKey'] != res['B']['frameKey'], ('S1 프레임 키 변화 없음', res['A']['frameKey'], res['B']['frameKey']))
    scr_ids = [s['id'] for s in res['A']['screens']]
    assert_true(len(scr_ids) == 7 and scr_ids[:6] == ['seat0_main', 'seat0_sub', 'seat1_main', 'seat1_sub', 'seat2_main', 'seat2_sub'] and scr_ids[6] == 'wall', ('S1 앱 개발룸 3석+벽면 화면', scr_ids))
    assert_true(res['A']['screens'][6]['scene'] in ['term', 'build', 'net'], ('S1 벽면 스크린 서브 씬', res['A']['screens'][6]))
    assert_true(res['inside'] >= 120, ('S1 앱 개발룸 화면 픽셀 변화 부족', res['inside'], res['rects']))
    assert_true(res['outside'] >= 40, ('S1 타이핑 스프라이트/이펙트 픽셀 변화 부족', res['outside']))
    assert_true(res['counters']['softDrawn'] > 0 and res['counters']['softFxScreens'] > 0, ('S1 soft 카운터 0', res['counters']))

    cyc = pg.evaluate("""() => { const C = __CITY680__; C.debugFreeze(true); C.resetCounters();
      const frames = {}, steps = {}; let nTyping = 0, nPause = 0, n = 0, fxAtTypingHit = 0, fxSamples = 0;
      for (let i = 0; i < 700; i++) { const t = 80 + i * 0.04; const si = C.renderAt(t);
        const r0 = si.rooms.filter(r => r.defId === 'app')[0]; if (!r0) continue; n++;
        frames[r0.frameKey] = (frames[r0.frameKey] || 0) + 1; steps[r0.step] = 1;
        if (r0.typing) nTyping++; else if (r0.pause) nPause++;
        if (r0.typing && r0.hit < 0.45) { fxSamples++; const c0 = C.counters().softFxType; C.renderAt(t + 0.0001); if (C.counters().softFxType > c0) fxAtTypingHit++; }
      }
      return { n, frames, steps: Object.keys(steps).length, nTyping, nPause, fxAtTypingHit, fxSamples, counters: C.counters() }; }""")
    assert_true(len(cyc['frames']) >= 4, ('S1 타이핑 4프레임 미관찰', cyc['frames']))
    assert_true(cyc['steps'] >= 20, ('S1 타이핑 스텝 진행 부족', cyc['steps']))
    assert_true(cyc['nTyping'] > cyc['n'] * 0.6, ('S1 타이핑 시간 비율 부족', cyc['nTyping'], cyc['n']))
    assert_true(cyc['nPause'] > 0, ('S1 가끔 멈춰 생각(pause) 미관찰', cyc['nPause']))
    assert_true(cyc['fxSamples'] > 0 and cyc['fxAtTypingHit'] == cyc['fxSamples'], ('S1 톡톡 이펙트가 타이핑 히트에만 그려지지 않음', cyc['fxAtTypingHit'], cyc['fxSamples']))
    assert_true(cyc['counters']['softFxType'] > 0, ('S1 softFxType 0', cyc['counters']))
    assert_true(cyc['counters']['softFxBoost'] == 0, ('S1 트럭 idle 인데 boost 카운트', cyc['counters']))

    seen = pg.evaluate("() => __CITY680__.sprSeen()")
    soft_seen = {k: v for k, v in seen.items() if k.startswith('soft8_')}
    base_fallback = {k: v for k, v in seen.items() if k.startswith('base:soft_')}
    assert_true(any(k.startswith('soft8_app_on') for k in soft_seen) and any(k.startswith('soft8_srv_on') for k in soft_seen) and any(k.startswith('soft8_ai_on') for k in soft_seen)
               and any(k.endswith('_base') for k in soft_seen),
               ('S1 SOFT8 프레임 미드로잉', soft_seen))
    assert_true(len(base_fallback) == 0, ('S1 기존 아틀라스로 폴백됨', base_fallback))

    pg.evaluate("() => { __CITY680__.debugFreeze(false); }")
    pg.wait_for_timeout(350)
    live = pg.evaluate("""() => { const cv = document.getElementById('cityCanvas'); const h0 = cv.toDataURL(); return new Promise(r => setTimeout(() => r(h0 !== cv.toDataURL()), 260)); }""")
    assert_true(live is True, ('S1 실시간 캔버스 애니메이션 정지',))
    dg2 = diag(pg)
    assert_true(len(dg2['errs']) == 0 and len(errs) == 0, ('S1 실행 에러', dg2['errs'], errs))
    print('[S1 typing/overlay]', json.dumps({'t0': res['t0'], 'frameA': res['A']['frameKey'], 'frameB': res['B']['frameKey'],
                                             'changedInScreens': res['inside'], 'changedOutside': res['outside'], 'rects': res['rects'],
                                             'frames': cyc['frames'], 'steps': cyc['steps'], 'typing': cyc['nTyping'], 'pause': cyc['nPause'],
                                             'fxSamples': cyc['fxSamples']}, ensure_ascii=False))
    report['S1'] = {'t0': res['t0'], 'frameA': res['A']['frameKey'], 'frameB': res['B']['frameKey'], 'changedInScreens': res['inside'],
                    'changedOutside': res['outside'], 'frames': cyc['frames'], 'typing': cyc['nTyping'], 'pause': cyc['nPause'],
                    'fxSamples': cyc['fxSamples'], 'softSeen': soft_seen, 'counters': cyc['counters'], 'layout': bs['rooms']}
    ctx.close()


# =============================================================================
# S2 — 여러 공정실의 서로 다른 프로그래밍 화면 + 위상 차이 + 말풍선 과밀 방지
# =============================================================================
def scenario_s2(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    bs = pg.evaluate(BUILD_SOFT)
    assert_true(all(bs['built']), ('S2 건설', bs))
    pg.evaluate("() => { __CITY680__.setCam({ gx: 7.6, gz: 6.6, ppu: 54 }); __CITY680__.debugSetTruck('idle', 0); }")

    r = pg.evaluate("""() => { const C = __CITY680__; C.debugFreeze(true); C.resetSoftHistory(); C.resetCounters(); C.debugSetTruck('idle', 0);
      const PERIOD = 9.2, T0 = 40.0, N = 500, DT = 2 * PERIOD / N;
      const S = { phases: {}, scenesSeen: {}, subSeen: {}, frames: {}, bubbles: [], maxActive: 0, activeSamples: 0,
                  multiSceneSamples: 0, n: 0, pauseSeen: 0, typingSeen: 0, bubblesPerDef: {}, iconChangesInWindow: 0, maxBoost: 0 };
      let prevBubble = null;
      for (let i = 0; i <= N; i++) {
        const t = T0 + i * DT; const si = C.renderAt(t); S.n++;
        if (si.bubblesActive > S.maxActive) S.maxActive = si.bubblesActive;
        if (si.bubblesActive > 0) S.activeSamples++;
        const mains = {};
        let act = null;
        for (const rm of si.rooms) {
          S.phases[rm.defId] = rm.phase;
          if (rm.boost > S.maxBoost) S.maxBoost = rm.boost;
          (S.scenesSeen[rm.defId] = S.scenesSeen[rm.defId] || {})[rm.sceneMain] = 1;
          (S.subSeen[rm.defId] = S.subSeen[rm.defId] || {})[rm.sceneSub] = 1;
          (S.frames[rm.defId] = S.frames[rm.defId] || {})[rm.frameKey] = 1;
          mains[rm.sceneMain] = 1;
          if (rm.typing) S.typingSeen++; else if (rm.pause) S.pauseSeen++;
          if (rm.bubble) act = { defId: rm.defId, icon: rm.bubbleIcon };
        }
        if (Object.keys(mains).length >= 2) S.multiSceneSamples++;
        if (act) {
          S.bubbles.push([+t.toFixed(2), act.defId, act.icon]);
          S.bubblesPerDef[act.defId] = (S.bubblesPerDef[act.defId] || 0) + 1;
          if (prevBubble && prevBubble.defId === act.defId && prevBubble.icon !== act.icon) S.iconChangesInWindow++;
        }
        prevBubble = act;
      }
      const a1 = JSON.stringify(C.renderAt(57.77).rooms.map(r => [r.frameKey, r.sceneMain, r.sceneSub, r.bubbleIcon]));
      const a2 = JSON.stringify(C.renderAt(57.77).rooms.map(r => [r.frameKey, r.sceneMain, r.sceneSub, r.bubbleIcon]));
      const hist = C.softHistory();
      for (const k in S.scenesSeen) S.scenesSeen[k] = Object.keys(S.scenesSeen[k]);
      for (const k in S.subSeen) S.subSeen[k] = Object.keys(S.subSeen[k]);
      for (const k in S.frames) S.frames[k] = Object.keys(S.frames[k]);
      return { S, deterministic: a1 === a2, hist, counters: C.counters() }; }""")
    S = r['S']
    phases = list(S['phases'].values())
    assert_true(len(set(round(p, 3) for p in phases)) == 3, ('S2 공정실 위상(phase)이 서로 다르지 않음', S['phases']))
    for base, defid in [('soft_pc', 'app'), ('soft_rack', 'server'), ('soft_tower', 'ailab')]:
        assert_true(sorted(S['scenesSeen'].get(defid, [])) == sorted(SCENES[base]), ('S2 메인 씬 3종 순환 미관찰', defid, S['scenesSeen'].get(defid)))
        assert_true(len(S['frames'].get(defid, [])) == 4, ('S2 4프레임 미관찰', defid, S['frames'].get(defid)))
    assert_true(all(len(S['subSeen'].get(d, [])) >= 2 for d in ('app', 'server', 'ailab')), ('S2 서브 화면 연출 순환 부족', S['subSeen']))
    assert_true(S['multiSceneSamples'] >= S['n'] * 0.6, ('S2 공정실마다 다른 씬을 보여주는 비율 부족', S['multiSceneSamples'], S['n']))
    assert_true(S['maxActive'] <= 1, ('S2 말풍선 과밀(>1)', S['maxActive'], S['bubbles'][:8]))
    assert_true(S['maxActive'] == 1, ('S2 말풍선 미관찰',))
    assert_true(S['iconChangesInWindow'] == 0, ('S2 말풍선 창 안에서 아이콘 변경', S['iconChangesInWindow']))
    assert_true(set(S['bubblesPerDef'].keys()) == {'app', 'server', 'ailab'}, ('S2 공정실별 말풍선 미관찰', S['bubblesPerDef']))
    assert_true(S['pauseSeen'] > 0 and S['typingSeen'] > 0, ('S2 pause/typing 관찰', S['pauseSeen'], S['typingSeen']))
    assert_true(S['maxBoost'] == 0, ('S2 트럭 idle 인데 boost>0', S['maxBoost']))
    assert_true(r['deterministic'] is True, ('S2 renderAt 비결정적',))
    assert_true(r['counters']['softFxBubble'] > 0 and r['counters']['softFxScreens'] > 0, ('S2 오버레이/말풍선 카운터 0', r['counters']))
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S2 실행 에러', dg['errs'], errs))
    bub_icons = sorted(set(x[2] for x in S['bubbles']))
    print('[S2 scenes/bubbles]', json.dumps({'phases': S['phases'], 'scenes': S['scenesSeen'], 'subScenes': S['subSeen'],
                                             'multiSceneRatio': round(S['multiSceneSamples'] / S['n'], 2), 'maxBubbles': S['maxActive'],
                                             'bubbleSamples': S['activeSamples'], 'bubblesPerDef': S['bubblesPerDef'], 'bubbleIcons': bub_icons,
                                             'frames': {k: len(v) for k, v in S['frames'].items()}}, ensure_ascii=False))
    report['S2'] = {'phases': S['phases'], 'scenes': S['scenesSeen'], 'subScenes': S['subSeen'], 'multiSceneSamples': S['multiSceneSamples'],
                    'samples': S['n'], 'maxBubbles': S['maxActive'], 'bubblesPerDef': S['bubblesPerDef'], 'bubbleIcons': bub_icons,
                    'iconChangesInWindow': S['iconChangesInWindow'], 'frames': S['frames'], 'pauseSeen': S['pauseSeen'], 'typingSeen': S['typingSeen'],
                    'deterministic': r['deterministic'], 'counters': r['counters'], 'maxBoostWhenIdle': S['maxBoost']}
    ctx.close()


# =============================================================================
# S2B — M6.8.7 출고 직전 강약 연출 (ready·depart 에서만 boost>0 · 화면 픽셀 변화 실측)
# =============================================================================
def scenario_s2b(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    bs = pg.evaluate(BUILD_SOFT)
    assert_true(all(bs['built']), ('S2B 건설', bs))
    pg.evaluate("() => { __CITY680__.setCam({ gx: 7.6, gz: 6.6, ppu: 54 }); }")
    res = pg.evaluate("""() => { const C = __CITY680__; C.debugFreeze(true); C.debugSetTruck('idle', 0); C.resetCounters();
      const z = C.state().zones[1]; const cv = document.getElementById('cityCanvas'), x = cv.getContext('2d');
      const t = 27.82;
      C.renderAt(t); const a = x.getImageData(0, 0, cv.width, cv.height).data.slice();
      const s0 = C.softInfo(); const f0 = C.counters().softFxBoost;
      C.debugSetTruck('ready', 3); z.truck.t = 0.42;
      C.renderAt(t); const b2 = x.getImageData(0, 0, cv.width, cv.height).data;
      const s1 = C.softInfo(); const f1 = C.counters().softFxBoost;
      const W = cv.width, H = cv.height, dpr = 2; let inside = 0, outside = 0;
      const rects = {};
      for (const rm of s1.rooms) for (const s of rm.screens) { if (s.id === 'seat0_main') rects[rm.defId] = [Math.floor(s.rect.x0 * dpr), Math.floor(s.rect.y0 * dpr), Math.ceil(s.rect.x1 * dpr), Math.ceil(s.rect.y1 * dpr)]; }
      const per = { app: 0, server: 0, ailab: 0 };
      for (let i = 0; i < a.length; i += 4) { const dd = Math.abs(a[i] - b2[i]) + Math.abs(a[i + 1] - b2[i + 1]) + Math.abs(a[i + 2] - b2[i + 2]); if (dd <= 24) continue;
        const p = i / 4, px = p % W, py = (p / W) | 0; let inR = false;
        for (const k in rects) { const rc = rects[k]; if (px >= rc[0] && px < rc[2] && py >= rc[1] && py < rc[3]) { per[k]++; inR = true; break; } }
        if (inR) inside++; else outside++; }
      const cfgs = {};
      for (const [st, tt] of [['idle', 0], ['arrive', 0.2], ['load', 1.0], ['ready', 0.1], ['ready', 0.5], ['depart', 0.1], ['depart', 1.0], ['depart', 1.8], ['depart', 1.85]]) {
        C.debugSetTruck(st, 2); z.truck.t = tt; cfgs[st + ':' + tt] = C.softBoost();
      }
      C.debugSetTruck('idle', 0); C.resetCounters();
      const after = C.renderAt(t); const f2 = C.counters().softFxBoost;
      return { idleBoost: s0.rooms.map(r => r.boost), readyBoost: s1.rooms.map(r => r.boost), f0, f1, f2,
               inside, outside, per, rects, cfgs, rule: s1.boostRule, afterIdle: after.rooms.map(r => r.boost),
               softFxBoostCounter: C.counters().softFxBoost }; }""")
    assert_true(all(v == 0 for v in res['idleBoost']), ('S2B idle 에서 boost', res['idleBoost']))
    assert_true(all(v > 0.5 for v in res['readyBoost']), ('S2B ready 에서 boost 0', res['readyBoost']))
    assert_true(res['f0'] == 0 and res['f1'] >= 3, ('S2B softFxBoost 카운터', res['f0'], res['f1']))
    assert_true(res['inside'] >= 60, ('S2B 강약 연출 화면 픽셀 변화 부족', res['inside']))
    assert_true(min(res['per'].values()) >= 10, ('S2B 공정실별 강약 연출 픽셀 변화 부족', res['per']))
    assert_true(res['outside'] >= 10, ('S2B 반짝임(트윙클) 픽셀 변화 부족', res['outside']))
    cf = res['cfgs']
    assert_true(cf['idle:0']['boost'] == 0 and cf['arrive:0.2']['boost'] == 0 and cf['load:1']['boost'] == 0, ('S2B 비출고 상태에서 boost', cf))
    assert_true(0.4 <= cf['ready:0.1']['boost'] <= 0.6 and cf['ready:0.5']['boost'] >= 0.9, ('S2B ready 강도 곡선', cf['ready:0.1'], cf['ready:0.5']))
    assert_true(cf['depart:0.1']['boost'] >= 0.95 and 0.4 <= cf['depart:1']['boost'] <= 0.7 and cf['depart:1.8']['boost'] <= 0.05, ('S2B depart 감쇠 곡선', cf['depart:0.1'], cf['depart:1'], cf['depart:1.8']))
    assert_true(res['rule']['windowSec'] == 2.4 and res['rule']['states'] == ['ready', 'depart'], ('S2B boostRule', res['rule']))
    assert_true(all(v == 0 for v in res['afterIdle']) and res['softFxBoostCounter'] == 0, ('S2B idle 복귀 후 boost 잔존', res['afterIdle'], res['softFxBoostCounter']))
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S2B 실행 에러', dg['errs'], errs))
    print('[S2B boost]', json.dumps({'idle': res['idleBoost'], 'ready': res['readyBoost'], 'fx0': res['f0'], 'fx1': res['f1'],
                                     'changedInside': res['inside'], 'changedOutside': res['outside'], 'perMainScreen': res['per'],
                                     'curve': {k: v['boost'] for k, v in cf.items()}, 'rule': res['rule']}, ensure_ascii=False))
    report['S2B'] = {'idleBoost': res['idleBoost'], 'readyBoost': res['readyBoost'], 'fx0': res['f0'], 'fx1': res['f1'],
                     'changedInsideMainScreens': res['inside'], 'changedOutside': res['outside'], 'perRoomMainScreen': res['per'],
                     'curve': {k: v['boost'] for k, v in cf.items()}, 'rule': res['rule'], 'afterIdleZero': all(v == 0 for v in res['afterIdle'])}
    ctx.close()


# =============================================================================
# S3 — 384×824 레이아웃 + 스크린샷 2장 + 회귀 qa_m686
# =============================================================================
def scenario_s3(b, URL, report):
    from PIL import Image
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    bs = pg.evaluate(BUILD_SOFT)
    assert_true(all(bs['offered']) and all(bs['built']), ('S3 건설', bs))
    SHOTS.mkdir(parents=True, exist_ok=True)
    shot1 = SHOTS / 'm687_soft_human_scale.png'
    shot2 = SHOTS / 'm687_soft_with_truck_staff.png'

    # --- 스크린샷 1: 소프트회사 3종 — 개발자·엔지니어·연구원이 모두 보이는 배치(제안 슬롯 5,4 / 5,7 / 10,7)에서 확대 ---
    pick = pg.evaluate("""() => { const C = __CITY680__; C.debugFreeze(true); C.debugSetTruck('idle', 0);
      let best = null;
      for (let i = 0; i < 6000; i++) {
        const t = 20 + i * 0.02; const si = C.renderAt(t);
        const app = si.rooms.filter(r => r.defId === 'app')[0];
        const srv = si.rooms.filter(r => r.defId === 'server')[0];
        const ai = si.rooms.filter(r => r.defId === 'ailab')[0];
        if (!app || !srv || !ai) continue;
        let sc = 0;
        if (app.typing && app.fi !== 0 && app.hit < 0.42) sc += 3;
        if (app.bubble) sc += 3;
        if (app.sceneMain === 'code') sc += 2; else if (app.sceneMain === 'ui') sc += 1;
        if (srv.sceneMain === 'term') sc += 2; else if (srv.sceneMain === 'build') sc += 1;
        if (ai.sceneMain === 'train') sc += 2; else if (ai.sceneMain === 'neural') sc += 1;
        if (new Set([app.sceneMain, srv.sceneMain, ai.sceneMain]).size >= 3) sc += 2;
        if (srv.typing && srv.fi !== 0) sc += 1;
        if (ai.typing && ai.fi !== 0) sc += 1;
        if (!best || sc > best.sc) best = { sc, t: +t.toFixed(2), app: app.frameKey, bubble: app.bubbleIcon,
          scenes: [app.sceneMain, srv.sceneMain, ai.sceneMain] };
      }
      C.setCam({ gx: 7.6, gz: 6.6, ppu: 52 });
      C.renderAt(best.t);
      const si = C.softInfo();
      const c = document.getElementById('cityCanvas').getBoundingClientRect();
      const rel = el => { const b = el.getBoundingClientRect(); return { l: b.left - c.left, t: b.top - c.top, r: b.right - c.left, b: b.bottom - c.top }; };
      const rail = rel(document.getElementById('zoneRail')), tools = rel(document.querySelector('.cam-tools'));
      const inter = (a, b) => Math.max(0, Math.min(a.x1, b.r) - Math.max(a.x0, b.l)) * Math.max(0, Math.min(a.y1, b.b) - Math.max(a.y0, b.t));
      let clipped = 0, railOv = 0, toolsOv = 0, screens = 0; const detail = [];
      for (const rm of si.rooms) for (const s of rm.screens) {
        screens++;
        const rc = s.rect;
        if (rc.x0 < 0 || rc.y0 < 0 || rc.x1 > c.width || rc.y1 > c.height) clipped++;
        railOv += inter(rc, rail); toolsOv += inter(rc, tools);
        detail.push({ def: rm.defId, id: s.id, scene: s.scene, w: +(rc.x1 - rc.x0).toFixed(1), h: +(rc.y1 - rc.y0).toFixed(1) });
      }
      best.layout = { screens, clipped, railOv, toolsOv, canvas: { w: c.width, h: c.height }, detail,
                      bubble: si.rooms.filter(r => r.bubble).map(r => r.bubbleIcon), scenes: si.rooms.map(r => r.defId + ':' + r.sceneMain),
                      frames: si.rooms.map(r => r.defId + ':' + r.frameKey), typing: si.rooms.map(r => r.defId + ':' + r.typing) };
      return best; }""")
    assert_true(pick is not None and pick['sc'] >= 5, ('S3 스크린샷1 후보 부족', pick))
    pg.wait_for_timeout(80)
    pg.screenshot(path=str(shot1))
    im1 = Image.open(shot1)
    assert_true(im1.size == (768, 1648), ('S3 스크린샷1 해상도', im1.size))
    lay = pick['layout']
    assert_true(lay['screens'] == 21, ('S3 화면 사각형 수(자리 3석×메인/서브=6 + 벽면 1 = 7 × 3실 = 21)', lay['screens'], lay['detail']))
    assert_true(lay['clipped'] == 0, ('S3 화면이 캔버스 밖으로 잘림', lay, lay['detail']))
    assert_true(lay['railOv'] == 0 and lay['toolsOv'] == 0, ('S3 레일/도구 버튼이 화면을 가림', lay['railOv'], lay['toolsOv']))

    # --- 스크린샷 2: 소프트회사 + 출고 도크·트럭·운송/청소직원이 함께 보이는 화면 ---
    ov = pg.evaluate("""() => { const C = __CITY680__; C.debugFreeze(false);
      C.debugSetWh(4, 1800); C.debugSetAutoT(0.05);
      for (let i = 0; i < 600; i++) { C.debugTick(0.02, 1); const t = C.truckInfo(); if (t.st === 'load' && t.ld >= 1) break; }
      C.debugFreeze(true);
      C.setCam({ gx: 6.4, gz: 6.6, ppu: 40 });
      const si = C.renderAt(33.3);
      const ts = C.truckScreen(), ds = C.dockScreen(), rd = C.roadInfo(), cl = C.cleanInfo();
      return { ts, ds, rd, clean: { couriers: cl.couriers, cleaners: cl.cleaners, buff: cl.buff }, crew: C.crewInfo().map(c => c.kind),
               scenes: si.rooms.map(r => r.defId + ':' + r.sceneMain), truck: C.truckInfo().st }; }""")
    assert_true(ov['ts'] is not None and ov['ds'] is not None, ('S3 개요 트럭/도크 화면 실패', ov))
    assert_true(ov['clean']['couriers'] >= 1 and ov['clean']['cleaners'] >= 1, ('S3 도크 운송/청소직원 없음', ov['clean'], ov['crew']))
    assert_true(ov['truck'] == 'load', ('S3 트럭 상차 상태 아님', ov['truck']))
    pg.wait_for_timeout(2300)   # 건설 토스트 자동 닫힘(2.2s) 대기
    pg.screenshot(path=str(shot2))
    im2 = Image.open(shot2)
    assert_true(im2.size == (768, 1648), ('S3 스크린샷2 해상도', im2.size))

    # --- 384×824 레이아웃 경계: HUD/레일/툴/도크/창고바 겹침 0 · 가로 스크롤 0 ---
    ctx2, pg2, errs2 = new_page(b, clear_ls=True)
    boot(pg2, URL)
    pg2.evaluate(BUILD_SOFT)
    res2 = pg2.evaluate("""() => {
      const R = el => { const b = el.getBoundingClientRect(); return { l: Math.round(b.left), t: Math.round(b.top), r: Math.round(b.right), b: Math.round(b.bottom) }; };
      const inter = (a, c) => Math.round(Math.max(0, Math.min(a.r, c.r) - Math.max(a.l, c.l)) * Math.max(0, Math.min(a.b, c.b) - Math.max(a.t, c.t)));
      const q = id => document.getElementById(id);
      const els = { hud: q('hud'), viewport: q('viewport'), dock: q('dock'), rail: q('zoneRail'), tools: document.querySelector('.cam-tools'),
                    hire: q('hireBtn'), build: q('buildBtn'), whbar: q('whBar'), whinfo: q('whInfo'), whtruck: q('whTruck'), hint: q('dockHint') };
      const rects = {}; for (const k in els) rects[k] = R(els[k]);
      const pairs = [['hud','viewport'], ['viewport','dock'], ['rail','hud'], ['rail','dock'], ['hire','build'], ['hint','hire'], ['whinfo','whtruck']];
      const overlaps = []; for (const [a, c] of pairs) { if (rects[a] && rects[c]) { const v = inter(rects[a], rects[c]); if (v > 0) overlaps.push([a, c, v]); } }
      const inside = (a, c) => rects[a].l >= rects[c].l - 1 && rects[a].r <= rects[c].r + 1 && rects[a].t >= rects[c].t - 1 && rects[a].b <= rects[c].b + 1;
      return { overlaps, vh: rects.viewport.b - rects.viewport.t, scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth,
               hireIn: inside('hire', 'dock') && inside('build', 'dock'), whIn: inside('whbar', 'dock') && inside('whtruck', 'whbar') }; }""")
    assert_true(len(res2['overlaps']) == 0, ('S3 384×824 겹침', res2['overlaps']))
    assert_true(res2['vh'] >= 380 and res2['scrollW'] <= res2['innerW'] and res2['hireIn'] and res2['whIn'], ('S3 레이아웃 경계', res2))
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0 and len(errs2) == 0, ('S3 페이지 에러', dg['errs'], errs, errs2))
    print('[S3 layout/shots]', json.dumps({'pick': {k: pick[k] for k in ('sc', 't', 'app', 'bubble', 'scenes')},
                                            'lay': {k: lay[k] for k in ('screens', 'clipped', 'railOv', 'toolsOv', 'scenes', 'bubble', 'typing')},
                                            'overview': {'truck': ov['truck'], 'scenes': ov['scenes'], 'clean': ov['clean']},
                                            'overlaps': res2['overlaps'], 'vh': res2['vh']}, ensure_ascii=False))
    report['S3'] = {'pick': {k: pick[k] for k in ('sc', 't', 'app', 'bubble', 'scenes')}, 'layout': lay,
                    'overview': {'truck': ov['truck'], 'scenes': ov['scenes'], 'clean': ov['clean'], 'crew': ov['crew']},
                    'overlaps': res2['overlaps'], 'vh': res2['vh'],
                    'shots': [str(shot1), str(shot2)], 'shot_sizes': [list(im1.size), list(im2.size)],
                    'shots_md5': [md5(shot1), md5(shot2)]}
    ctx.close(); ctx2.close()


# =============================================================================
# 회귀 — qa_m686.py (내부에서 qa_m685 → qa_m684 → qa_m680~683 포함) ALL PASS
# =============================================================================
def scenario_reg(report):
    t0 = time.time()
    env = dict(os.environ)
    env.pop('QA_REGRESSION', None)
    rb = subprocess.run([sys.executable, str(CITY / 'qa_m686.py')], capture_output=True, text=True, timeout=2700, env=env)
    tail = (rb.stdout or '').strip().splitlines()[-12:]
    ok = rb.returncode == 0 and 'ALL PASS' in (rb.stdout or '')
    print('[S3 regression qa_m686]', json.dumps({'rc': rb.returncode, 'sec': round(time.time() - t0, 1), 'tail': tail[-4:], 'err': (rb.stderr or '')[-300:]}, ensure_ascii=False))
    assert_true(ok, ('회귀 qa_m686 실패', rb.returncode, tail, (rb.stderr or '')[-600:]))
    rep686 = json.loads((DATA / 'm686_qa_report.json').read_text(encoding='utf-8'))
    assert_true(rep686.get('pass') is True and isinstance(rep686.get('S3'), dict), ('qa_m686 보고서 미갱신', rep686.get('pass')))
    report['regression'] = {'qa_m686': {'rc': rb.returncode, 'sec': round(time.time() - t0, 1), 'tail': tail[-1] if tail else '',
                                        's3_qa_m685': rep686['S3'].get('qa_m685')}}


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    REP = DATA / 'm687_qa_report.json'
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
            scenario_s2b(b, URL, report)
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
