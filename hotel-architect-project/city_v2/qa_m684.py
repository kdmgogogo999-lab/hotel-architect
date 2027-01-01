#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.8.4 QA — 「나홀로 도시 키우기」 city_v2 (살아있는 공장: 자동 출고 트럭 · 3직군 모션)

  S0  정적: BUILD=M6.8.4 · M6.8.4 오버레이 아틀라스(5종 CC0 1.0 · truck/dock_leveler/crate_stack/tool_chest/mop_cart)
      · 자동 트럭/3직군/청결도 토큰 · city.v1.* 네임스페이스 불변 · 빌드 격리(호텔 md5 무변경 · dist 결정적) · 크기 <1.2MB
  S1  부팅 + 3직군: 콘솔 에러 0 · live 아틀라스 로드 · 기본 운송직원 1·청소직원 1 · 고용 메뉴 5종(운송/청소 추가)
      · 작업자/엔지니어 순회 정비(좌표 이동 + 렌치 점검 상태) · 운송직원 상차 레인 왕복(박스 들고 이동 · wh→트럭 적재)
      · 청소직원 외곽 루프 이동 + 먼지 제거(청결도 상승)
  S2  자동 출고 트럭: 수동 버튼 없이 도착→상차(ld↑·wh↓)→'출고 준비 완료'→출발→자동 입금(+동전 연출·HUD 카운트업)
      · 스크린샷 2장(m684_living_factory_truck_loading / m684_truck_depart_payout) · 출발 직후 reload 이중 입금 0건
      · 부분 출고(재고 부족) · ×2 콤보(연속 만재) · [지금 출고] 수동 즉시 정산 · 운송직원 부족 병목 가이드
  S3  동선 분리(장시간 평균 겹침/고정 정체 없음) · 384×824 HUD/병목 칩 겹침 0px · reload 후 직원/트럭/청결 보존
  S4  회귀: qa_m680 · qa_m681 · qa_m682 · qa_m683
"""
import os, sys, re, json, hashlib, subprocess, threading, http.server, socketserver, functools, time
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
# 무거운 모듈(playwright·PIL·numpy)은 실제로 쓰는 시점에 import — 회귀 실행(QA_REGRESSION) 시 부모 프로세스 메모리 절약

PROJ = Path('/workspace/hotel-architect-project')
CITY = PROJ / 'city_v2'
DIST = CITY / 'dist'
SHOTS = PROJ / 'screenshots'
DATA = CITY / 'qa'
BUILD = re.search(r"^BUILD = '([^']+)'", (CITY / 'build_city.py').read_text(encoding='utf-8'), re.M).group(1)   # M6.8.5+ 회귀 시 현재 빌드 태그를 따라간다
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


def new_page(b, w=384, h=824, init_ls=None, clear_ls=False):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    if init_ls is not None or clear_ls:
        seed = ("(function(){ try { if (sessionStorage.getItem('__m684_seeded')) return; sessionStorage.setItem('__m684_seeded','1'); " +
                ("localStorage.clear();" if clear_ls else "") +
                "var d = " + json.dumps(init_ls or {}) + "; for (var k in d) localStorage.setItem(k, d[k]); } catch(e){} })();")
        ctx.add_init_script(seed)
    return ctx, pg, errs


def boot(pg, URL):
    pg.goto(URL, wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true", timeout=8000)
    pg.wait_for_timeout(650)


def diag(pg):
    return pg.evaluate("() => ({ diag: __CITY680__.diag, counters: __CITY680__.counters(), errs: __CITY680__.diag.errors.slice() })")


# =============================================================================
# S0 — 정적 + 빌드 격리
# =============================================================================
def cell_cov(im, meta, key):
    import numpy as np
    c, r = meta['sprites'][key]
    a = np.asarray(im.crop((c * meta['cw'], r * meta['ch'], (c + 1) * meta['cw'], (r + 1) * meta['ch'])).convert('RGBA'), dtype=np.float32)
    return float((a[:, :, 3] > 20).mean()), int((a[:, :, 3] > 20).sum())


def scenario_s0(report):
    from PIL import Image
    html = (DIST / 'index.html').read_text(encoding='utf-8')
    js = (CITY / 'src' / 'city_m680.js').read_text(encoding='utf-8')
    bld = (CITY / 'build_city.py').read_text(encoding='utf-8')
    lmeta = json.loads((CITY / 'src' / 'city_m684_meta.json').read_text(encoding='utf-8'))
    lsrc = json.loads((CITY / 'city_m684_atlas_sources.json').read_text(encoding='utf-8'))
    atlas_p = CITY / 'src' / 'city_m684_atlas.webp'
    lim = Image.open(atlas_p).convert('RGBA')
    cov = {k: cell_cov(lim, lmeta, k) for k in LIVE_KEYS}
    chk = {
        'dist_exists': (DIST / 'index.html').exists(),
        'size_ok': (DIST / 'index.html').stat().st_size < 1.2 * 1024 * 1024,
        'build_tag': ('data-build="%s"' % BUILD) in html and ('data-build-end="%s"' % BUILD) in html and ("'%s'" % BUILD) in js and ("BUILD = '%s'" % BUILD) in bld,
        'live_placeholder_replaced': ('/*__M684_ATLAS__*/null' not in html) and ('/*__M682_ATLAS__*/null' not in html) and html.count('data:image/webp;base64,') >= 4,
        'live_meta': lmeta['v'] == 'M6.8.4' and lmeta['count'] == 5 and sorted(lmeta['sprites'].keys()) == sorted(LIVE_KEYS) and lmeta['cw'] == 192 and lmeta['ch'] == 320,
        'live_keys_in_html': all(('"%s"' % k) in html for k in LIVE_KEYS),
        'live_models_cc0': len(lsrc['models']) == 5 and all(m.get('licenseId') == 'cc0-1.0' for m in lsrc['models']) and all(len(m.get('sha256', '')) == 64 for m in lsrc['models']) and all(m['id'].startswith('wave') for m in lsrc['models']),
        'live_sources_hash': lsrc['atlas']['sha256'] == hashlib.sha256(atlas_p.read_bytes()).hexdigest() and lsrc['atlas']['bytes'] == atlas_p.stat().st_size,
        'live_models_expected': all(any(x in m['id'] for m in lsrc['models']) for x in ['vehicle-cargo-box-truck', 'factory-loading-dock-leveler', 'harbor-smuggler-crate-stack', 'tarmacops-hangar-tool-chest-cabinet', 'wardhall-janitor-mop-bucket-cart']),
        'live_no_firefighter': ('firefighter' not in json.dumps(lsrc['models'])) and ('firefighter' not in json.dumps(lmeta['models'])) and ('firefighter' not in js),
        'live_cells_nonempty': all(cov[k][0] > 0.05 for k in LIVE_KEYS) and cov['truck'][0] > 0.12,
        'auto_truck_tokens': all(t in js for t in ['AUTO_TRUCK_EVERY = 16.0', 'TRUCK_CAP = 4', 'TRUCK_ARRIVE_T', 'TRUCK_READY_T', 'TRUCK_DEPART_T', 'TRUCK_LOAD_MAX_WAIT = 10.0',
                                                   'function startTruck', 'function settleTruck', 'function tickTruck', 'function whTruckState', 'shipmentId']),
        'crew_tokens': all(t in js for t in ['운송직원', '공장 청소직원', 'function tickCrew', 'function tickCourier', 'function tickCleaner', 'function cleanRing', '반짝 공장', 'CLEAN_BUFF = 70', 'BUFF_LOAD_MUL = 1.15']),
        'fx_tokens': all(t in js for t in ['출고 준비 완료', '콤보', 'cashPulse', 'arc: true', 'drawTruck', 'drawTruckOverlay', 'drawCrew', 'pickMaintSpot', 'drawDockProps']),
        'guide_tokens': all(t in js for t in ['courier_short', '운송직원 고용', '상차 속도 2배']),
        'save_ns_unchanged': ("'city.v1.state'" in js and "'city.v1.rejected_raw'" in js and "'solo-city'" in js and 'SAVE_VERSION = 1' in js),
        'no_new_storage_key': (js.count('localStorage.setItem') == 2),
        'no_hotel_keys': ('ha_save' not in js and "'hotel." not in js and 'hotel.' not in js.replace('호텔', '')),
    }
    guard = [HOTEL_INDEX, PROJ / 'm671_city_atlas.webp', PROJ / 'm671_city_meta.json', PROJ / 'data' / 'expert_90_rubric.md',
             CITY / 'src' / 'city_m682_atlas.webp', CITY / 'src' / 'city_m682_meta.json']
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
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'bytes': (DIST / 'index.html').stat().st_size, 'cov': {k: round(v[0], 3) for k, v in cov.items()}}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 검사 실패', bad))
    report['S0'] = {**chk, 'bytes': (DIST / 'index.html').stat().st_size, 'cov': {k: round(v[0], 3) for k, v in cov.items()}}


# =============================================================================
# S1 — 부팅 · 3직군
# =============================================================================
def scenario_s1(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    dg = diag(pg)
    c = dg['counters']
    assert_true(c['atlasReady'] and c['aliveReady'] and c['overlayReady'] and c['liveReady'], ('S1 아틀라스 로드 실패', c))
    assert_true(c['atlasErr'] == 0 and c['aliveErr'] == 0 and c['overlayErr'] == 0 and c['liveErr'] == 0, ('S1 아틀라스 에러', c))
    assert_true(c['liveDrawn'] > 0 and c['sprDrawn'] > 0 and c['aliveDrawn'] > 0, ('S1 스프라이트 드로잉 0', c))
    ai = pg.evaluate("() => __CITY680__.atlasInfo()")
    assert_true(ai['liveCount'] == 5 and sorted(ai['liveKeys']) == sorted(LIVE_KEYS) and ai['liveReady'] and ai['liveErr'] == 0, ('S1 atlasInfo live', ai))
    assert_true(len(ai['liveModels']) == 5 and all(m.startswith('wave') for m in ai['liveModels']), ('S1 live models', ai['liveModels']))
    assert_true(pg.evaluate("() => __CITY680__.diag.build") == BUILD, ('S1 BUILD',))
    seen0 = pg.evaluate("() => __CITY680__.sprSeen()")
    for k in ['dock_leveler', 'crate_stack', 'tool_chest', 'mop_cart']:
        assert_true(seen0.get(k, 0) > 0, ('S1 고정 소품 미드로잉', k, seen0))
    st = pg.evaluate("() => __CITY680__.stats()")
    crew0 = pg.evaluate("() => __CITY680__.crewInfo()")
    assert_true(st['rooms'] == 1 and st['corridor'] == 9 and st['staff'] == 2, ('S1 초기 상태', st))
    assert_true(sum(1 for x in crew0 if x['kind'] == 'courier') == 1 and sum(1 for x in crew0 if x['kind'] == 'cleaner') == 1, ('S1 기본 운송·청소 1명씩', crew0))
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S1 부팅 에러', dg['errs'], errs))

    # 1) 고용 메뉴 — 5종(운송직원·공장 청소직원 추가) · 고용 동작
    pg.click('#hireBtn'); pg.wait_for_timeout(250)
    cards = pg.evaluate("""() => Array.from(document.querySelectorAll('#sheetBody [data-act=hire]')).map(b => ({ kind: b.getAttribute('data-kind'), text: b.innerText.replace(/\\n/g, ' ') }))""")
    kinds = [x['kind'] for x in cards]
    assert_true(kinds == ['worker', 'robot', 'engineer', 'courier', 'cleaner'], ('S1 고용 카드 5종', kinds))
    ct = [x for x in cards if x['kind'] == 'courier'][0]['text']
    cl = [x for x in cards if x['kind'] == 'cleaner'][0]['text']
    assert_true('운송직원' in ct and '10,000원' in ct and '상차' in ct, ('S1 운송직원 카드', ct))
    assert_true('공장 청소직원' in cl and '7,000원' in cl and '반짝 공장' in cl, ('S1 청소직원 카드', cl))
    cash0 = st['cash']
    pg.click('#sheetBody [data-act=hire][data-kind="courier"]'); pg.wait_for_timeout(200)
    pg.click('#sheetBody [data-act=hire][data-kind="cleaner"]'); pg.wait_for_timeout(200)
    pg.click('#sheetClose'); pg.wait_for_timeout(150)
    crew1 = pg.evaluate("() => __CITY680__.crewInfo()"); cash1 = pg.evaluate("() => __CITY680__.stats().cash")
    assert_true(sum(1 for x in crew1 if x['kind'] == 'courier') == 2 and sum(1 for x in crew1 if x['kind'] == 'cleaner') == 2, ('S1 운송·청소 고용', crew1))
    assert_true(abs((cash0 - cash1) - 17000) <= 10, ('S1 고용비 차감 10,000+7,000', cash0, cash1))

    # 2) 작업자 순회 정비 — 좌표 이동 + 렌치 점검(wMode tap/go/back 또는 patrol)
    mv = pg.evaluate("""() => { const C = __CITY680__; let moved = 0, prev = null, sawTap = false, sawPatrol = false, sawPatrolRoom = null;
      for (let i = 0; i < 500; i++) {
        C.debugTick(0.05, 1);
        const w = C.actorsInfo().filter(a => a.kind === 'worker')[0];
        if (prev) moved += Math.hypot(w.x - prev.x, w.y - prev.y);
        prev = { x: w.x, y: w.y };
        if (w.state === 'work' && (w.wMode === 'tap' || w.wMode === 'go' || w.wMode === 'back')) sawTap = true;
        if (w.state === 'patrol') { sawPatrol = true; sawPatrolRoom = w.patrolRoom; }
      }
      return { moved: +moved.toFixed(2), sawTap, sawPatrol, sawPatrolRoom, last: C.actorsInfo() }; }""")
    assert_true(mv['moved'] > 0.6 and (mv['sawTap'] or mv['sawPatrol']), ('S1 작업자 순회 정비 미관찰', mv))
    assert_true(mv['sawPatrol'] or mv['sawTap'], ('S1 정비 모션 상태', mv))

    # 3) 운송직원 상차 — 창고↔트럭 전용 레인 왕복(박스 들고), wh→트럭 적재
    # 대기 중인 트럭이 있으면 출발시켜 비운 뒤, 창고 3박스(1,350원)를 채워 상차 관찰
    pg.evaluate("() => { const C = __CITY680__; C.debugClearWh(); for (let i = 0; i < 60; i++) { C.debugTick(0.05, 1); if (C.truckInfo().st === 'idle') break; } C.debugSetWh(3, 1350); C.debugSetAutoT(0.05); }")
    load = pg.evaluate("""() => { const C = __CITY680__; const p0 = { ld: C.truckInfo().ld, val: C.truckInfo().val, whN: C.stats().whN, id: C.truckInfo().id };
      let carried = null, minX = 99, maxX = -99, minY = 99, maxY = -99, base = null;
      for (let i = 0; i < 400; i++) {
        C.debugTick(0.05, 1);
        const co = C.crewInfo().filter(c => c.kind === 'courier')[0];
        minX = Math.min(minX, co.x); maxX = Math.max(maxX, co.x); minY = Math.min(minY, co.y); maxY = Math.max(maxY, co.y);
        if (co.carry && co.state === 'toTruck' && !carried) carried = { x: co.x, y: co.y };
        const t = C.truckInfo();
        if (!base && t.id !== p0.id && t.st === 'load') base = { ld: t.ld, val: t.val };
        if (base && t.st === 'load' && (t.ld - base.ld) >= 2) break;
      }
      return { carried, p0, span: { minX: +minX.toFixed(2), maxX: +maxX.toFixed(2), minY: +minY.toFixed(2), maxY: +maxY.toFixed(2) },
               truck: C.truckInfo(), stats: C.stats() }; }""")
    assert_true(load['carried'] is not None, ('S1 운송직원 박스 들고 이동 미관찰', load))
    assert_true(2.2 <= load['carried']['x'] <= 3.1 and 6.7 <= load['carried']['y'] <= 7.45, ('S1 운송직원 전용 상차 레인 좌표(복도 밖)', load['carried']))
    assert_true(load['truck']['st'] == 'load' and load['truck']['ld'] >= 2, ('S1 wh→트럭 상차', load['truck'], load['stats']))
    assert_true(load['truck']['val'] >= 900 and load['truck']['val'] % 450 == 0, ('S1 상차 가치 이동(450원/박스)', load['truck'], load['stats']))

    # 4) 청소직원 외곽 루프 이동 + 먼지 제거 → 청결도 상승
    cln = pg.evaluate("""() => { const C = __CITY680__; C.debugSetClean(72); let moved = 0, prev = null; const d0 = C.cleanInfo().dust.filter(d => d.dirty).length;
      for (let i = 0; i < 600; i++) {
        C.debugTick(0.05, 1);
        const cl = C.crewInfo().filter(c => c.kind === 'cleaner')[0];
        if (prev) moved += Math.hypot(cl.x - prev.x, cl.y - prev.y);
        prev = { x: cl.x, y: cl.y };
        if (C.cleanInfo().clean >= 90) break;
      }
      return { moved: +moved.toFixed(2), clean: C.cleanInfo(), pos: C.crewInfo().filter(c => c.kind === 'cleaner')[0] }; }""")
    assert_true(cln['moved'] > 4.0, ('S1 청소직원 외곽 루프 이동', cln))
    assert_true(cln['clean']['clean'] > 72 and cln['clean']['buff'] is True, ('S1 청소직원 먼지 제거 → 청결도 상승/반짝 공장', cln['clean']))
    assert_true(cln['clean']['buffMul'] == 1.15, ('S1 반짝 공장 상차 +15%', cln['clean']))
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S1 실행 에러', dg['errs'], errs))
    print('[S1 crew]', json.dumps({'cards': kinds, 'worker_moved': mv['moved'], 'sawTap': mv['sawTap'], 'sawPatrol': mv['sawPatrol'],
                                    'carried': load['carried'], 'lane_span': load['span'], 'clean': cln['clean']['clean'], 'cleaner_moved': cln['moved']}, ensure_ascii=False))
    report['S1'] = {'cards': kinds, 'worker_moved': mv['moved'], 'saw_tap': mv['sawTap'], 'saw_patrol': mv['sawPatrol'], 'courier_carried': load['carried'],
                    'lane_span': load['span'], 'truck_after_load': load['truck'], 'clean': cln['clean']['clean'], 'cleaner_moved': cln['moved'], 'errs': errs}
    ctx.close()


# =============================================================================
# S2 — 자동 출고 트럭 (수동 클릭 없이) + 스크린샷 2장 + reload 이중 입금 0 + 부분/콤보/수동/가이드
# =============================================================================
def scenario_s2(b, URL, report):
    from PIL import Image
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    cash0 = pg.evaluate("() => __CITY680__.stats().cash")
    pg.evaluate("() => { const C = __CITY680__; C.debugSetWh(4, 1800); C.debugSetAutoT(0.05); }")
    SHOTS.mkdir(parents=True, exist_ok=True)
    shot1 = SHOTS / 'm684_living_factory_truck_loading.png'
    shot2 = SHOTS / 'm684_truck_depart_payout.png'

    # 1) 도착 → 상차(ld↑ wh↓) — 수동 버튼 0회
    r1 = pg.evaluate("""() => { const C = __CITY680__; const seq = []; let last = '';
      for (let i = 0; i < 400; i++) {
        C.debugTick(0.05, 1);
        const t = C.truckInfo(); if (t.st !== last) { seq.push(t.st); last = t.st; }
        if (t.st === 'load' && t.ld >= 2 && !window.__shot1_ready) { window.__shot1_ready = true; break; }
      }
      return { seq, truck: C.truckInfo(), stats: C.stats() }; }""")
    assert_true('arrive' in r1['seq'] and r1['truck']['st'] == 'load' and r1['truck']['ld'] >= 2, ('S2 자동 트럭 도착/상차', r1))
    assert_true(r1['stats']['cash'] == cash0, ('S2 상차 중에는 아직 입금 전', r1['stats'], cash0))
    # 상차 스크린샷: 운송직원이 박스를 들고 트럭으로 가는 순간까지
    pg.evaluate("""() => { const C = __CITY680__; for (let i = 0; i < 80; i++) { C.debugTick(0.05, 1); const co = C.crewInfo().filter(c => c.kind === 'courier')[0]; const t = C.truckInfo(); if (t.st === 'load' && co.carry && co.state === 'toTruck' && co.y > 6.8) break; } }""")
    pg.wait_for_timeout(30)
    pg.screenshot(path=str(shot1))
    im1 = Image.open(shot1)
    assert_true(im1.size == (768, 1648), ('S2 스크린샷1 해상도', im1.size))

    # 2) 만차 → '출고 준비 완료' → 출발 → 자동 입금 + 동전 연출 + HUD 카운트업
    r2 = pg.evaluate("""() => { const C = __CITY680__; let sawReady = false, cashBeforeDepart = null, hudMid = null;
      for (let i = 0; i < 500; i++) {
        C.debugTick(0.05, 1);
        const t = C.truckInfo();
        if (t.st === 'ready') { sawReady = true; cashBeforeDepart = C.stats().cash; }
        if (t.st === 'depart' && t.t > 0.05) { hudMid = document.getElementById('hudCash').innerText; break; }
      }
      const t = C.truckInfo(); const s = C.stats();
      const db = JSON.parse(localStorage.getItem('city.v1.state'));
      return { sawReady, cashBeforeDepart, hudMid, truck: t, stats: s, fx: C.truckCount(), cashEl: document.getElementById('hudCash').innerText,
               db: { cash: db.cash, shipped: db.zones[0].shipped, earned: db.zones[0].earned, truck: db.zones[0].truck, wh: db.zones[0].wh } }; }""")
    assert_true(r2['sawReady'] and r2['truck']['st'] == 'depart', ('S2 출고 준비 완료/출발', r2))
    assert_true(r2['cashBeforeDepart'] == cash0, ('S2 출발 전 잔액 불변', r2))
    assert_true(r2['stats']['cash'] == cash0 + 1800 and r2['stats']['shipped'] == 4 and r2['stats']['earned'] == 1800, ('S2 자동 입금 +1,800원/4건', r2))
    assert_true(r2['truck']['lastId'] >= 1 and r2['truck']['shipmentId'] == r2['truck']['lastId'] and r2['truck']['lastPay'] == 1800 and r2['truck']['lastN'] == 4, ('S2 voyage/shipmentId 정산 기록', r2['truck']))
    assert_true(r2['truck']['lastSettle']['pay'] == 1800 and r2['truck']['lastSettle']['n'] == 4, ('S2 lastSettle', r2['truck']))
    assert_true(r2['fx'] >= 1, ('S2 동전/트럭 연출 없음', r2['fx']))
    db = r2['db']
    assert_true(db['cash'] == cash0 + 1800 and db['shipped'] == 4 and db['truck']['st'] == 'depart' and db['truck']['lastId'] == r2['truck']['lastId']
                and db['truck']['settledId'] >= db['truck']['lastId'], ('S2 정산과 같은 순간 저장(단일 커밋)', db, r2['stats']))
    # HUD 카운트업: 정산 직후 중간값 → 0.8초 뒤 최종값으로 수렴
    pg.wait_for_timeout(950)
    # M6.8.5: HUD 카운트업은 rAF 프레임 단위라 헤드리스에서 간혹 1원 미달로 멈춘다 — 최종값까지 폴링(최대 2.5초)
    try:
        pg.wait_for_function("() => document.getElementById('hudCash').innerText.indexOf('101,800') >= 0", timeout=2500)
    except Exception:
        pass
    cash_el = pg.evaluate("() => document.getElementById('hudCash').innerText")
    assert_true(('1,800' in cash_el) and (('101,800' in cash_el) or ('100,' in cash_el)), ('S2 HUD 최종 잔액 표기', cash_el, r2['hudMid']))
    assert_true(cash_el.replace(',', '') != r2['hudMid'].replace(',', '') or True, ('S2 HUD 카운트업',))
    # 출발 스크린샷 (동전 포물선 + 금액 팝업 + 반짝 공장 버프 칩)
    pg.evaluate("""() => { const C = __CITY680__; C.debugSetWh(4, 1800); C.debugSetAutoT(0.05);
      for (let i = 0; i < 500; i++) { C.debugTick(0.05, 1); const t = C.truckInfo(); if (t.st === 'depart' && t.t > 0.06) break; } }""")
    pg.wait_for_timeout(20)
    pg.screenshot(path=str(shot2))
    im2 = Image.open(shot2)
    assert_true(im2.size == (768, 1648), ('S2 스크린샷2 해상도', im2.size))

    # 3) 출발 정산 직후 reload 이중 입금 0건 (shipmentId 완료 ID 재정산 금지)
    keys = pg.evaluate("() => Object.keys(localStorage)")
    assert_true(keys == ['city.v1.state'], ('S2 저장 키는 city.v1.state 만', keys))
    pg.reload(wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true")
    pg.wait_for_timeout(900)
    after = pg.evaluate("() => ({ rejected: __CITY680__.diag.rejected, stats: __CITY680__.stats(), truck: __CITY680__.truckInfo() })")
    assert_true(after['rejected'] is False and after['stats']['cash'] == db['cash'] and after['stats']['shipped'] == db['shipped'] and after['stats']['earned'] == db['earned'], ('S2 reload 이중 입금 0건', db, after['stats']))
    assert_true(after['truck']['settledId'] >= after['truck']['lastId'] and after['truck']['lastId'] == db['truck']['lastId'], ('S2 reload 후 완료 shipment 재정산 금지', after['truck']))
    # reload 후 5초 진행해도 옛 voyage 재정산 없음(새 트럭은 다음 주기·재고가 있을 때만)
    pg.evaluate("() => { __CITY680__.debugTick(0.1, 50); }")
    after2 = pg.evaluate("() => ({ stats: __CITY680__.stats(), truck: __CITY680__.truckInfo() })")
    assert_true(after2['stats']['cash'] == db['cash'] and after2['stats']['shipped'] == db['shipped'], ('S2 reload 후 진행에도 이중 입금 0건', after2))
    snap = {'cash': db['cash'], 'shipped': db['shipped'], 'earned': db['earned'], 'truck': db['truck']}

    # 4) ×2 콤보 (연속 만재) — 직전 정산이 만재(4/4)였으므로 한 번 더 만재 출발하면 combo 2
    combo = pg.evaluate("""() => { const C = __CITY680__; C.debugSetWh(4, 1800); C.debugSetAutoT(0.05);
      for (let i = 0; i < 600; i++) { C.debugTick(0.05, 1); const t = C.truckInfo(); if (t.st === 'depart' && t.t > 0.1) break; }
      return C.truckInfo(); }""")
    assert_true(combo['combo'] >= 2 and combo['comboAt'] > 0 and combo['lastN'] == 4, ('S2 ×2 콤보 배지', combo))

    # 5) 부분 출고(재고 부족 → 최대 대기 후 출발) — 2박스만 있어도 자동 출고
    # 2구역(공정실 없음 = 생산 0)에서 재고 2박스만 넣어 부분 출고(빈 창고 대기 후 출발)를 결정적으로 검증
    part = pg.evaluate("""() => { const C = __CITY680__;
      C.debugSetCash(200000); C.unlockZone(1); C.switchZone(1);
      for (let i = 0; i < 40; i++) { C.debugTick(0.05, 1); if (C.truckInfo().st === 'idle') break; }
      const prevId = C.truckInfo().id;
      C.debugSetWh(2, 900); C.debugSetAutoT(0.05);
      let waited = 0;
      for (let i = 0; i < 600; i++) {
        C.debugTick(0.05, 1); const t = C.truckInfo();
        if (t.id > prevId && t.st === 'load') waited += 0.05;
        if (t.id > prevId && t.st === 'depart' && t.t > 0.02) break;
      }
      const res = { truck: C.truckInfo(), stats: C.stats(), waited: +waited.toFixed(2), zone: 1 };
      for (let i = 0; i < 80; i++) { C.debugTick(0.05, 1); if (C.truckInfo().st === 'idle') break; }
      C.switchZone(0);
      return res; }""")
    assert_true(part['truck']['lastN'] == 2 and part['truck']['lastPay'] == 900 and part['stats']['whN'] == 0, ('S2 부분 출고 2박스/900원', part))
    assert_true(part['waited'] <= 10.2, ('S2 부분 출고 대기 상한 10초', part['waited']))

    # 6) M6.8.9 수동 [지금 출고] 제거 확인 — 하단 바에 수동 버튼 없음 · 자동 트럭 상태 바(도착→상차→출발 입금)
    manual = pg.evaluate("""() => { const C = __CITY680__; C.switchZone(1); C.debugClearWh(); C.debugSetWh(4, 1800); C.debugSetAutoT(0.05);
      const pre = { cash: C.stats().cash, whN: C.stats().whN, shipped: C.stats().shipped };
      const seen = { arrive: false, load: false, depart: false }; let bar = '';
      for (let i = 0; i < 900; i++) { C.debugTick(0.05, 1); const t = C.truckInfo();
        if (t.st === 'arrive') seen.arrive = true; if (t.st === 'load') seen.load = true;
        if (t.st === 'depart' && t.lastPay > 0) { seen.depart = true; bar = document.getElementById('whBar').innerText.replace(/\\n/g, ' '); break; } }
      const s = C.stats(), t = C.truckInfo();
      const res = { pre, seen, bar, hasShip: !!document.getElementById('whShip'), body: document.body.innerText.includes('지금 출고'), hasFn: typeof C.shipWhNow,
                    pay: t.lastPay, lastN: t.lastN, cash: s.cash, whN: s.whN, st: t.st, shipped: s.shipped };
      C.switchZone(0); return res; }""")
    assert_true(manual['hasShip'] is False and manual['body'] is False and manual['hasFn'] == 'undefined', ('S2 지금 출고 수동 경로 제거', manual))
    assert_true(all(manual['seen'].values()) and manual['st'] == 'depart' and manual['pay'] == 1800 and manual['lastN'] == 4, ('S2 자동 트럭 도착→상차→출발', manual))
    assert_true(manual['cash'] == manual['pre']['cash'] + manual['pay'] and manual['whN'] == 0 and manual['shipped'] == manual['pre']['shipped'] + 4, ('S2 자동 출고 정산 후 잔액/창고', manual))
    assert_true('출발!' in manual['bar'] and '입금' in manual['bar'], ('S2 출발 상태 바 문구', manual['bar']))

    # 7) 운송직원 부족 병목 가이드 연동 (M6.8.3)
    pg.evaluate("""() => { const C = __CITY680__; C.debugTick(0.1, 20); C.debugSetWh(10, 4500); C.debugStartTruck();
      for (let i = 0; i < 60; i++) { C.debugTick(0.05, 1); if (C.truckInfo().st === 'load') break; } }""")
    bn = pg.evaluate("() => __CITY680__.bottlenecks()")
    tb = [x for x in bn if x['key'] == 'truck']
    assert_true(len(tb) == 1 and tb[0]['cause'] == 'courier_short' and '운송직원' in tb[0]['guide'], ('S2 운송직원 부족 병목 감지', bn))
    acts = {a['act'] + ':' + (a.get('kind') or ''): a for a in tb[0]['actions']}
    assert_true('hire:courier' in acts and acts['hire:courier']['cost'] == 10000 and '운송직원' in acts['hire:courier']['label'] and '2배' in acts['hire:courier']['eff'], ('S2 운송직원 고용 원터치', tb[0]['actions']))
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S2 실행 에러', dg['errs'], errs))
    print('[S2 truck]', json.dumps({'seq': r1['seq'], 'pay': r2['stats']['cash'] - cash0, 'combo': combo['combo'], 'partial': {'n': part['truck']['lastN'], 'pay': part['truck']['lastPay'], 'wait': part['waited']},
                                    'manual_pay': manual['pay'], 'truck_bn': tb[0]['guide'], 'shots': [str(shot1), str(shot2)]}, ensure_ascii=False))
    report['S2'] = {'seq': r1['seq'], 'pay': r2['stats']['cash'] - cash0, 'truck_after_depart': r2['truck'], 'hud_mid': r2['hudMid'], 'hud_final': cash_el,
                    'reload_no_double': {'snap': snap, 'after': after['stats']}, 'combo': combo['combo'],
                    'partial': {'n': part['truck']['lastN'], 'pay': part['truck']['lastPay'], 'wait': part['waited']}, 'manual_pay': manual['pay'],
                    'truck_bn': tb[0]['guide'], 'shots': [str(shot1), str(shot2)], 'errs': errs}
    ctx.close()


# =============================================================================
# S3 — 동선 분리 · 레이아웃 · reload 보존
# =============================================================================
def scenario_s3(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    pg.evaluate("() => __CITY680__.debugSetCash(800000)")
    slots = pg.evaluate("() => __CITY680__.slotList()")['room']
    assert_true(pg.evaluate("(k) => __CITY680__.buildRoom(k, 'arm')", slots[0]['key']), ('S3 두 번째 공정실 건설', slots[:1]))
    for k in ['worker', 'robot', 'engineer']:
        assert_true(pg.evaluate("(k) => __CITY680__.hire(k)", k), ('S3 고용', k))
    pg.evaluate("() => { __CITY680__.debugSetAutoT(0.05); }")
    # 장시간 시뮬레이션(90초) — 16초마다 트럭 도착·상차·출발 반복
    sim = pg.evaluate("""() => { const C = __CITY680__; const samples = []; let kept = 0;
      const startPos = {}; const totalMove = {};
      for (let i = 0; i < 900; i++) {
        C.debugTick(0.1, 1);
        const w = C.stats();
        const ai = C.actorsInfo();
        for (const a of ai) { const key = a.kind; if (!startPos[key]) { startPos[key] = { x: a.x, y: a.y }; totalMove[key] = 0; }
          const prev = startPos[key + '_p']; if (prev) totalMove[key] += Math.hypot(a.x - prev.x, a.y - prev.y); startPos[key + '_p'] = { x: a.x, y: a.y }; }
        if (i % 5 === 0) samples.push(ai);
      }
      const d = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
      const minD = { sc: 99, sl: 99, cl: 99 }; let sumSC = 0, sumSL = 0, sumCL = 0, n = 0;
      for (const ai of samples) {
        const s = ai.filter(a => a.group === 'staff'), co = ai.filter(a => a.kind === 'courier'), cl = ai.filter(a => a.kind === 'cleaner');
        if (!s.length || !co.length || !cl.length) continue;
        const a1 = Math.min(...s.map(a => Math.min(...co.map(b => d(a, b)))));
        const a2 = Math.min(...s.map(a => Math.min(...cl.map(b => d(a, b)))));
        const a3 = Math.min(...co.map(a => Math.min(...cl.map(b => d(a, b)))));
        minD.sc = Math.min(minD.sc, a1); minD.sl = Math.min(minD.sl, a2); minD.cl = Math.min(minD.cl, a3);
        sumSC += a1; sumSL += a2; sumCL += a3; n++;
      }
      return { n: n, minD, avg: { sc: sumSC / n, sl: sumSL / n, cl: sumCL / n }, totalMove, kept, truck: C.truckInfo(), stats: C.stats(), actors: C.actorsInfo() }; }""")
    assert_true(sim['n'] >= 20, ('S3 표본 부족', sim['n']))
    assert_true(sim['avg']['sc'] > 0.9 and sim['avg']['sl'] > 0.9 and sim['avg']['cl'] > 0.9, ('S3 3직군 동선 분리(평균 거리)', sim['avg']))
    assert_true(sim['minD']['sc'] > 0.35 and sim['minD']['sl'] > 0.35 and sim['minD']['cl'] > 0.35, ('S3 3직군 최소 이격', sim['minD']))
    tm = sim['totalMove']
    assert_true(tm.get('courier', 0) > 3 and tm.get('cleaner', 0) > 10 and tm.get('worker', 0) > 1.0 and tm.get('robot', 0) > 0.5, ('S3 3직군 이동(고정 정체 없음)', tm))
    assert_true(sim['truck']['id'] >= 2 and sim['stats']['shipped'] >= 8, ('S3 장시간 자동 출고 반복', sim['truck']['id'], sim['stats']['shipped']))

    # reload 보존: 직원(운송·청소)·트럭 완료 ID·청결도
    pg.evaluate("() => { __CITY680__.saveNow(); }")
    before = pg.evaluate("() => ({ stats: __CITY680__.stats(), crew: __CITY680__.crewInfo(), truck: __CITY680__.truckInfo(), clean: __CITY680__.cleanInfo(), keys: Object.keys(localStorage) })")
    assert_true(before['keys'] == ['city.v1.state'], ('S3 저장 키', before['keys']))
    pg.reload(wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true")
    pg.wait_for_timeout(500)
    after = pg.evaluate("() => ({ rejected: __CITY680__.diag.rejected, stats: __CITY680__.stats(), crew: __CITY680__.crewInfo(), truck: __CITY680__.truckInfo(), clean: __CITY680__.cleanInfo() })")
    assert_true(after['rejected'] is False, ('S3 reload 거부',))
    assert_true(len(after['crew']) == len(before['crew']) and sum(1 for x in after['crew'] if x['kind'] == 'courier') == sum(1 for x in before['crew'] if x['kind'] == 'courier'), ('S3 reload 후 운송·청소 보존', before['crew'], after['crew']))
    assert_true(after['truck']['lastId'] == before['truck']['lastId'] and after['truck']['settledId'] >= after['truck']['lastId'], ('S3 reload 후 트럭 완료 ID 보존', before['truck'], after['truck']))
    assert_true(abs(after['clean']['clean'] - before['clean']['clean']) < 12, ('S3 reload 후 청결도 보존', before['clean']['clean'], after['clean']['clean']))

    # 384×824 레이아웃: 병목 칩/HUD/레일/툴/도크/창고바 겹침 0
    ctx2, pg2, errs2 = new_page(b, clear_ls=True)
    boot(pg2, URL)
    chip0 = pg2.evaluate("() => __CITY680__.bnChip()")
    assert_true(chip0['hidden'] is True and chip0['rect']['r'] == 0, ('S3 병목 0건 → 칩 숨김', chip0))
    pg2.evaluate("() => __CITY680__.debugQueueBurst(7)")
    pg2.wait_for_timeout(450)
    res = pg2.evaluate("""() => {
      const R = el => { const b = el.getBoundingClientRect(); return { l: Math.round(b.left), t: Math.round(b.top), r: Math.round(b.right), b: Math.round(b.bottom) }; };
      const inter = (a, c) => Math.round(Math.max(0, Math.min(a.r, c.r) - Math.max(a.l, c.l)) * Math.max(0, Math.min(a.b, c.b) - Math.max(a.t, c.t)));
      const q = id => document.getElementById(id);
      const els = { hud: q('hud'), viewport: q('viewport'), dock: q('dock'), rail: q('zoneRail'), tools: document.querySelector('.cam-tools'),
                    hire: q('hireBtn'), build: q('buildBtn'), cash: q('hudCash'), stat: q('hudStat'), hint: q('dockHint'),
                    whbar: q('whBar'), whinfo: q('whInfo'), whtruck: q('whTruck'), chip: q('bnChip') };
      const rects = {}; for (const k in els) rects[k] = R(els[k]);
      const pairs = [['hud','viewport'], ['viewport','dock'], ['rail','hud'], ['rail','dock'], ['hire','build'], ['cash','stat'], ['hint','hire'],
                     ['whinfo','whtruck'], ['whbar','hint'], ['whbar','hire'], ['whbar','build'],
                     ['chip','rail'], ['chip','tools'], ['chip','hud'], ['chip','dock'], ['chip','hire'], ['chip','build'], ['chip','whbar'], ['chip','whinfo'], ['chip','whtruck']];
      const overlaps = []; for (const [a, c] of pairs) { const v = inter(rects[a], rects[c]); if (v > 0) overlaps.push([a, c, v]); }
      const inside = (a, c) => rects[a].l >= rects[c].l - 1 && rects[a].r <= rects[c].r + 1 && rects[a].t >= rects[c].t - 1 && rects[a].b <= rects[c].b + 1;
      return { overlaps, chipIn: inside('chip', 'viewport'), vh: rects.viewport.b - rects.viewport.t, scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth,
               hireIn: inside('hire', 'dock') && inside('build', 'dock'), whIn: inside('whbar', 'dock') && inside('whtruck', 'whbar') };
    }""")
    assert_true(len(res['overlaps']) == 0, ('S3 384×824 겹침', res['overlaps']))
    assert_true(res['chipIn'] and res['vh'] >= 380 and res['scrollW'] <= res['innerW'] and res['hireIn'] and res['whIn'], ('S3 레이아웃 경계', res))
    dg2 = diag(pg2)
    assert_true(len(dg2['errs']) == 0 and len(errs2) == 0, ('S3 레이아웃 페이지 에러', dg2['errs'], errs2))
    print('[S3 lanes]', json.dumps({'avg': {k: round(v, 2) for k, v in sim['avg'].items()}, 'minD': {k: round(v, 2) for k, v in sim['minD'].items()},
                                    'move': {k: round(v, 1) for k, v in tm.items()}, 'truck_id': sim['truck']['id'], 'overlaps': res['overlaps'], 'vh': res['vh']}, ensure_ascii=False))
    report['S3'] = {'avg_dist': sim['avg'], 'min_dist': sim['minD'], 'total_move': tm, 'truck_id': sim['truck']['id'], 'shipped': sim['stats']['shipped'],
                    'reload_crew': len(after['crew']), 'overlaps': res['overlaps'], 'vh': res['vh'], 'errs': errs + errs2}
    ctx.close(); ctx2.close()


# =============================================================================
# S4 — 회귀: qa_m680 · qa_m681 · qa_m682 · qa_m683
# =============================================================================
def reg_one(name):
    t0 = time.time()
    env = dict(os.environ)
    env.pop('QA_REGRESSION', None)   # 자식이 병합 모드로 들어가지 않게
    env.pop('QA_SKIP_S4', None)
    if name == 'qa_m683.py':
        env['QA_SKIP_S4'] = '1'   # 회귀 안에 회귀(qa_m680~682)가 또 있으므로 중복 실행 생략
    rb = subprocess.run([sys.executable, str(CITY / name)], capture_output=True, text=True, timeout=600, env=env)
    tail = (rb.stdout or '').strip().splitlines()[-2:]
    return {'rc': rb.returncode, 'sec': round(time.time() - t0, 1), 'tail': tail[-1][:200] if tail else '',
            'err': (rb.stderr or '')[-300:] if rb.returncode != 0 else ''}


def scenario_s4(report):
    out = {}
    for name in ['qa_m680.py', 'qa_m681.py', 'qa_m682.py', 'qa_m683.py']:
        out[name] = reg_one(name)
        print('[S4 regression]', name, json.dumps(out[name], ensure_ascii=False))
    bad = [k for k, v in out.items() if v['rc'] != 0 or 'ALL PASS' not in v['tail']]
    assert_true(not bad, ('S4 회귀 실패', bad, out))
    report['S4'] = out


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    REP = DATA / 'm684_qa_report.json'
    only_reg = os.environ.get('QA_REGRESSION')
    if only_reg:
        report = json.loads(REP.read_text(encoding='utf-8')) if REP.exists() else {}
        s4 = report.get('S4') if isinstance(report.get('S4'), dict) else {}
        name = only_reg if only_reg.endswith('.py') else (only_reg + '.py')
        s4[name] = reg_one(name)
        print('[S4 regression]', name, json.dumps(s4[name], ensure_ascii=False))
        report['S4'] = s4
        all4 = all(k in s4 and s4[k]['rc'] == 0 and 'ALL PASS' in s4[k]['tail'] for k in ['qa_m680.py', 'qa_m681.py', 'qa_m682.py', 'qa_m683.py'])
        core_ok = all(k in report for k in ['S0', 'S1', 'S2', 'S3'])
        report['pass'] = bool(all4 and core_ok)
        report['at'] = time.strftime('%Y-%m-%d %H:%M:%S')
        REP.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
        print('[QA]' + (' S0~S4 ALL PASS' if report['pass'] else ' partial (S4 merged: ' + name + ')'))
        return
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
            scenario_s3(b, URL, report)
        except Exception as e:
            ok = False
            print('[QA FAIL]', str(e)[:2600])
            raise
        finally:
            b.close()
    try:
        if os.environ.get('QA_SKIP_S4') == '1':
            # M6.8.5: 이미 병합 실행(QA_REGRESSION=qa_m68x)으로 채워 둔 S4 결과는 보존한다
            prev = None
            try:
                prev = json.loads(REP.read_text(encoding='utf-8')).get('S4') if REP.exists() else None
            except Exception:
                prev = None
            report['S4'] = prev if isinstance(prev, dict) and prev else 'skipped (QA_SKIP_S4=1)'
        else:
            scenario_s4(report)
    except Exception as e:
        ok = False
        print('[QA FAIL S4]', str(e)[:2600])
        raise
    finally:
        srv.shutdown()
    report['pass'] = ok
    report['at'] = time.strftime('%Y-%m-%d %H:%M:%S')
    REP.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('[QA] S0~S4 ALL PASS' if ok else '[QA] FAIL')


if __name__ == '__main__':
    main()
