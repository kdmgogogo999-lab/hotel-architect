#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.8.9 QA — 「나홀로 도시 키우기」 city_v2 (수동 지금 출고 버튼 제거 · 자동 트럭 상태 바 · 병목 안내 정리)

  S0  정적: BUILD=M6.8.9 · 하단 수동 [지금 출고] 버튼(wbShip/wh-ship/'지금 출고') 완전 제거(HTML) · 수동 출고 함수/액션 제거(JS)
      · 자동 트럭 상태 바 DOM/CSS(whTruck·whTruckTxt·whTruckAmt·whTruckBar · .wh-truck/.depart) · city.v1.* 불변 · 실시간 WebGL 0 · 빌드 격리/결정성
  S1  부팅/콘솔 에러 0 · WebGL 0 · 하단 DOM에 '지금 출고' 0건 · 수동 클릭 0회로 자동 트럭 사이클(대기→도착→상차 n/4→출발! +N원 입금) 완주
      · 하단 상태 바 문구/진행 바가 대기→도착→상차→출발에 맞게 실시간 갱신 · 입금액 = 실제 상차 가치
  S2  M6.8.3 창고 포화(85%/100%) 병목 가이드: 수동 '지금 출고' 대신 [창고 확장]·[운송직원 고용] 안내·원터치 동작
      · 스크린샷 m689_warehouse_bottleneck_guide.png
  S3  384×824 겹침/잘림 0 · M6.8.8 3석 착석 정상(70%→230%·팀워크·reload) · 자리 채용 카드 실제 전/후 수치(지금 70% → 100% 등)
      · 잔액 부족(8,000원 미만) 버튼 비활성 + 부족액 표시 · 스크린샷 m689_auto_truck_bar.png · 회귀 qa_m688.py ALL PASS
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


def new_page(b, w=384, h=824, clear_ls=False, seed_tag='m689'):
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


def bar_state(pg):
    return pg.evaluate("""() => { const C = __CITY680__;
      const q = id => document.getElementById(id);
      const t = C.truckInfo(), s = C.stats();
      return { st: t.st, ld: t.ld, cap: t.cap, val: t.val, lastPay: t.lastPay, lastN: t.lastN,
               txt: q('whTruckTxt').textContent, amt: q('whTruckAmt').textContent, cls: q('whTruck').className,
               barW: q('whTruckBar').style.width, lbl: q('whLbl').textContent, whN: q('whN').textContent,
               cash: s.cash, shipped: s.shipped, whCount: s.whN,
               shipEl: !!q('whShip'), shipText: document.body.innerText.includes('지금 출고') }; }""")


BUILD_ROOMS = """() => { const C = __CITY680__; C.debugSetCash(5000000); C.switchZone(1);
  const okU = C.unlockZone(1); const built = []; const offered = [];
  for (const [k, d] of %s) { const sl = C.slotList().room.map(s => s.key); offered.push(sl.indexOf(k) >= 0); built.push(C.buildRoom(k, d)); }
  return { okU, built, offered, cur: C.state().cur,
           rooms: C.state().zones[1].rooms.map(r => ({ uid: r.uid, defId: r.defId, bx: r.bx, by: r.by })) }; }""" % json.dumps(SHOT_SLOTS)


# =============================================================================
# S0 — 정적: 수동 지금 출고 제거 · 자동 트럭 상태 바 · 빌드 격리/결정성
# =============================================================================
def scenario_s0(b, URL, report):
    html = (DIST / 'index.html').read_text(encoding='utf-8')
    js = (CITY / 'src' / 'city_m680.js').read_text(encoding='utf-8')
    css = (CITY / 'src' / 'city_m680.css').read_text(encoding='utf-8')
    bld = (CITY / 'build_city.py').read_text(encoding='utf-8')

    chk = {
        'dist_exists': (DIST / 'index.html').exists(),
        'size_ok': (DIST / 'index.html').stat().st_size < 1.2 * 1024 * 1024,
        'build_tag': ('data-build="%s"' % BUILD) in html and ('data-build-end="%s"' % BUILD) in html and ("'%s'" % BUILD) in js and ("BUILD = '%s'" % BUILD) in bld and BUILD >= 'M6.8.9',
        'placeholders_replaced': all(p not in html for p in ['/*__M688_ATLAS__*/null', '/*__M686_ATLAS__*/null', '/*__M684_ATLAS__*/null', '/*__M682_ATLAS__*/null', '/*__M671_ATLAS__*/null'])
                                  and html.count('data:image/webp;base64,') >= 6,
        # M6.8.9 — 하단 수동 [지금 출고] 버튼 완전 제거
        'no_manual_ship_dom': ('whShip' not in html) and ('whShipVal' not in html) and ('지금 출고' not in html) and ('wh-ship' not in html) and ('wh-ship' not in css) and ('data-act="whShip"' not in html),
        'no_manual_ship_js': ('function shipWhNow' not in js) and ('function dispatchTruck' not in js) and ("act: 'ship'" not in js) and ("'ship'" not in js) and ('shipWhNow' not in js),
        # 새 자동 트럭 상태 바
        'auto_bar_dom': all(t in html for t in ['id="whBar"', 'id="whInfo"', 'id="whFill"', 'id="whN"', 'id="whTruck"', 'id="whTruckIco"', 'id="whTruckTxt"', 'id="whTruckAmt"', 'id="whTruckBar"'])
                        and ('role="status"' in html) and ('aria-label="자동 출고 트럭 상태"' in html),
        'auto_bar_css': all(t in css for t in ['.wh-truck', '.wh-truck-txt', '.wh-truck-amt', '.wh-truck-track', '.wh-truck.depart', '.wh-truck.load', '.wh-truck.ready', '.wh-bar { display: flex; flex-direction: column']),
        'm689_tokens': all(t in js for t in ['M6.8.9', 'function whTruckState', '다음 트럭 ', '상차 ', '출발!', '원 입금', '상차 완료! 출발 준비', '트럭 도착! 상차 준비 중',
                                             'function renderWH', 'whHireCourier', 'debugClearWh', 'M6.8.9 출고 바']),
        'bottleneck_guide_tokens': all(t in js for t in ['창고 확장 또는 운송직원 채용으로 비우세요', '창고 확장·운송직원 채용으로 빠르게 비우세요', "label: '창고 확장'", "label: '운송직원 고용'", '상차 속도 2배'])
                                   and ('지금 출고하' not in js) and ('지금 출고!' not in js),
        # M6.8.8 유지 + 자리 채용 카드 전/후 수치 · 잔액 부족 비활성
        'seat_gain_tokens': all(t in js for t in ["SEAT_GAIN_TXT = ['지금 70% → 100%', '지금 100% → 170%', '지금 170% → 230%']", 'seat-range', 'seat-poor', 'seat-short',
                                                  '잔액이 ', '원 부족해요 — 보유 ', '원 · 필요 ']),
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
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'bytes': (DIST / 'index.html').stat().st_size,
                                     'has_manual_text': ('지금 출고' in html), 'whShip_in_html': ('whShip' in html)}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 검사 실패', bad))
    report['S0'] = {**chk, 'bytes': (DIST / 'index.html').stat().st_size, 'md5': md5(DIST / 'index.html')}


# =============================================================================
# S1 — 수동 클릭 0회 자동 트럭 사이클 실시간 상태 바 갱신
# =============================================================================
def scenario_s1(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True, seed_tag='m689_s1')
    boot(pg, URL)
    dg = diag(pg)
    assert_true(dg['diag']['build'] == BUILD, ('S1 BUILD', dg['diag']['build']))
    c = dg['counters']
    assert_true(c['atlasReady'] and c['aliveReady'] and c['overlayReady'] and c['liveReady'] and c['softReady'] and c['soft8Ready'], ('S1 아틀라스 로드 실패', c))
    assert_true(c['atlasErr'] == 0 and c['aliveErr'] == 0 and c['overlayErr'] == 0 and c['liveErr'] == 0 and c['softErr'] == 0 and c['soft8Err'] == 0, ('S1 아틀라스 에러', c))
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S1 부팅 에러', dg['errs'], errs))
    assert_true(not any('webgl' in str(x).lower() for x in dg['errs']), ('S1 WebGL 사용 흔적', dg['errs']))

    # 하단 DOM에 수동 버튼/문구 0건
    dom0 = pg.evaluate("""() => ({ ship: !!document.getElementById('whShip'), shipIdCount: document.querySelectorAll('#whShip').length,
      dockButtons: Array.from(document.querySelectorAll('#dock button')).map(b => b.innerText.replace(/\\n/g,' ')),
      bodyHas: document.body.innerText.includes('지금 출고'), bar: document.getElementById('whBar').innerText.replace(/\\n/g,' ') })""")
    assert_true(dom0['ship'] is False and dom0['shipIdCount'] == 0 and dom0['bodyHas'] is False, ('S1 하단 수동 지금 출고 DOM 0건', dom0))
    assert_true(all('지금 출고' not in t for t in dom0['dockButtons']), ('S1 도크 버튼에 수동 출고 없음', dom0['dockButtons']))
    assert_true(('다음 트럭' in dom0['bar']) and ('창고' in dom0['bar']), ('S1 초기 대기 상태 바', dom0['bar']))

    # 자동 트럭 사이클 — 클릭/터치 없이 실시간(rAF 틱)으로만 진행
    init = bar_state(pg)
    cash_before = init['cash']; shipped_before = init['shipped']
    pg.evaluate("() => { const C = __CITY680__; C.debugSetWh(4, 1800); C.debugSetAutoT(0.05); }")
    seen = {'arrive': None, 'load': None, 'ready': None, 'depart': None}
    load_txts = []; load_bars = []; arrive_txt = ''
    t0 = time.time()
    while time.time() - t0 < 30:
        s = bar_state(pg)
        assert_true(s['shipEl'] is False and s['shipText'] is False, ('S1 사이클 중 수동 출고 DOM/문구 발견', s))
        cls = s['cls']
        # 하단 바 DOM이 실제로 어떤 상태를 그렸는지(cls+문구)로 관찰 — 250ms 주기 갱신
        if ('arrive' in cls) and ('트럭 도착' in s['txt']) and seen['arrive'] is None:
            seen['arrive'] = s; arrive_txt = s['txt']
        if ('load' in cls) and ('상차 ' in s['txt']):
            if s['txt'] not in load_txts: load_txts.append(s['txt'])
            if s['barW'] and s['barW'] not in load_bars: load_bars.append(s['barW'])
            seen['load'] = s
        if ('ready' in cls) and ('출발 준비' in s['txt']) and seen['ready'] is None:
            seen['ready'] = s
        if ('depart' in cls) and ('출발!' in s['txt']) and ('입금' in s['amt']):
            seen['depart'] = s
            break
        pg.wait_for_timeout(45)
    assert_true(seen['arrive'] is not None, ('S1 자동 트럭 도착 미관찰', seen))
    assert_true(seen['load'] is not None and len(load_txts) >= 2, ('S1 상차 n/4 상태 바 갱신 미관찰', load_txts, seen['load']))
    assert_true(seen['depart'] is not None, ('S1 자동 트럭 출발 미관찰', seen))
    assert_true('트럭 도착' in arrive_txt and 'arrive' in seen['arrive']['cls'], ('S1 도착 상태 바 문구/클래스', arrive_txt, seen['arrive']['cls']))
    assert_true(all(('상차 ' in t) and ('/4' in t) and ('창고 ' in t) for t in load_txts), ('S1 상차 상태 바 문구(상차 n/4 · 창고 X/20)', load_txts))
    assert_true(any(re.match(r'상차 [1-3]/4', t) for t in load_txts), ('S1 상차 진행 수치 갱신', load_txts))
    assert_true(len(load_bars) >= 2 and all(w.endswith('%') for w in load_bars), ('S1 상차 진행 바 실시간 갱신', load_bars))
    dep = seen['depart']
    assert_true('출발!' in dep['txt'] and 'depart' in dep['cls'], ('S1 출발 상태 바 문구/강조', dep['txt'], dep['cls']))
    assert_true(re.search(r'\+\d[\d,]*원 입금', dep['amt']) is not None, ('S1 출발! +N원 입금 문구', dep['amt']))
    amt_n = int(re.sub(r'[^0-9]', '', dep['amt']))
    assert_true(dep['lastN'] == 4 and dep['lastPay'] == 1800 and amt_n == dep['lastPay'], ('S1 자동 상차 4박스·입금액 일치', dep))
    assert_true(dep['cash'] == cash_before + dep['lastPay'] and dep['shipped'] == shipped_before + 4, ('S1 수동 클릭 없이 자동 입금', cash_before, dep))
    # 출발 후 idle 복귀 → 다시 '다음 트럭 N초' 대기 표시
    pg.wait_for_function("() => __CITY680__.truckInfo().st === 'idle'", timeout=4000)
    pg.wait_for_timeout(320)
    after = bar_state(pg)
    assert_true(('다음 트럭' in after['txt']) and ('idle' in after['cls']) and re.search(r'다음 트럭 \d+초 · 창고 \d+/20', after['txt']) is not None, ('S1 출발 후 대기 상태 바 복귀', after))
    dg2 = diag(pg)
    assert_true(len(dg2['errs']) == 0 and len(errs) == 0, ('S1 실행 에러', dg2['errs'], errs))
    print('[S1 auto truck bar]', json.dumps({'init': dom0['bar'], 'arrive': arrive_txt, 'loadTxts': load_txts, 'loadBars': load_bars,
                                              'depart': dep['txt'] + ' ' + dep['amt'], 'depCls': dep['cls'], 'pay': dep['lastPay'],
                                              'after': after['txt'], 'cash': [cash_before, dep['cash']]}, ensure_ascii=False))
    report['S1'] = {'initBar': dom0['bar'], 'arrive': arrive_txt, 'loadTxts': load_txts, 'loadBars': load_bars,
                    'departTxt': dep['txt'], 'departAmt': dep['amt'], 'departCls': dep['cls'], 'lastN': dep['lastN'], 'lastPay': dep['lastPay'],
                    'cashBefore': cash_before, 'cashAfter': dep['cash'], 'afterBar': after['txt'], 'afterCls': after['cls']}
    ctx.close()


# =============================================================================
# S2 — M6.8.3 창고 포화 병목 가이드: 수동 출고 대신 [창고 확장]·[운송직원 고용]
# =============================================================================
def scenario_s2(b, URL, report):
    from PIL import Image
    SHOTS.mkdir(parents=True, exist_ok=True)
    shot = SHOTS / 'm689_warehouse_bottleneck_guide.png'
    ctx, pg, errs = new_page(b, clear_ls=True, seed_tag='m689_s2')
    boot(pg, URL)

    # 1) 85% 경고
    pg.evaluate("() => __CITY680__.debugSetWh(17, 7650)")
    pg.wait_for_timeout(450)
    bns = pg.evaluate("() => __CITY680__.bottlenecks()")
    whb = [x for x in bns if x['key'] == 'wh']
    assert_true(len(whb) == 1, ('S2 창고 85% 병목 미감지', bns))
    whb = whb[0]
    assert_true(whb['level'] == 'warn' and whb['cause'] == 'warehouse_warn' and '창고 85%' in whb['guide'], ('S2 창고 경고 분류/가이드', whb))
    assert_true('창고 확장' in whb['guide'] and '운송직원' in whb['guide'] and '지금 출고' not in whb['guide'], ('S2 창고 경고 가이드 문구(확장·운송직원)', whb['guide']))
    acts = whb['actions']
    acts_k = {a['act']: a for a in acts}
    assert_true('ship' not in acts_k and all('지금 출고' not in a['label'] for a in acts), ('S2 병목 액션에 수동 출고 없음', acts))
    assert_true('whUp' in acts_k and acts_k['whUp']['label'] == '창고 확장' and acts_k['whUp']['cost'] == 30000 and '+10칸' in acts_k['whUp']['eff'], ('S2 창고 확장 액션', acts))
    assert_true(acts_k['whUp']['primary'] is True, ('S2 창고 확장이 기본 원터치', acts))
    assert_true('hire' in acts_k and acts_k['hire']['kind'] == 'courier' and acts_k['hire']['label'] == '운송직원 고용' and acts_k['hire']['cost'] == 10000 and acts_k['hire']['eff'] == '상차 속도 2배', ('S2 운송직원 고용 액션', acts))

    # 가이드 카드 DOM — 수동 버튼 0건 · [창고 확장][운송직원 고용]
    chip = pg.evaluate("() => __CITY680__.bnChip()")
    assert_true((not chip['hidden']) and '병목 1건' in chip['text'] and 'warn' in chip['cls'], ('S2 창고 경고 칩', chip))
    pg.click('#bnChip'); pg.wait_for_timeout(400)
    g = pg.evaluate("() => __CITY680__.bnGuideState()")
    assert_true(g['open'] and g['key'] == 'wh' and g['title'] == '출고 창고', ('S2 가이드 열림', g))
    card_txt = pg.evaluate("() => document.getElementById('bnCard').innerText")
    assert_true('지금 출고' not in card_txt, ('S2 가이드 카드에 지금 출고 0건', card_txt))
    assert_true('창고 확장' in card_txt and '운송직원 고용' in card_txt and '10,000원' in card_txt and '상차 속도 2배' in card_txt, ('S2 가이드 카드 버튼(창고 확장·운송직원 고용)', card_txt))
    cash0 = pg.evaluate("() => __CITY680__.stats().cash")
    pg.click('#bnCard .bn-act.primary'); pg.wait_for_timeout(300)   # [창고 확장]
    wi = pg.evaluate("() => __CITY680__.whInfo()"); g2 = pg.evaluate("() => __CITY680__.bnGuideState()")
    st = pg.evaluate("() => __CITY680__.stats()")
    assert_true(wi['lv'] == 2 and wi['cap'] == 30 and st['cash'] == cash0 - 30000, ('S2 창고 확장 원터치(20→30칸)', wi, st, cash0))
    assert_true(g2['solved'] is True and '20→30칸' in g2['flash'], ('S2 확장 후 병목 해제 연출', g2['flash']))
    pg.wait_for_timeout(2300)   # 토스트/해소 카드 정리

    # 2) 30/30 만적 → 가이드 + 스크린샷
    pg.evaluate("() => __CITY680__.debugSetWh(30, 13500)")
    pg.wait_for_timeout(500)
    bns = pg.evaluate("() => __CITY680__.bottlenecks()")
    whb2 = [x for x in bns if x['key'] == 'wh'][0]
    assert_true(whb2['level'] == 'bad' and whb2['cause'] == 'warehouse_full' and '창고 가득' in whb2['guide'], ('S2 창고 만적 분류/가이드', whb2))
    assert_true('창고 확장' in whb2['guide'] and '운송직원' in whb2['guide'] and '지금 출고' not in whb2['guide'], ('S2 창고 만적 가이드 문구', whb2['guide']))
    chip2 = pg.evaluate("() => __CITY680__.bnChip()")
    assert_true((not chip2['hidden']) and 'bad' in chip2['cls'], ('S2 창고 만적 칩', chip2))
    pg.click('#bnChip'); pg.wait_for_timeout(650)
    g3 = pg.evaluate("() => __CITY680__.bnGuideState()")
    assert_true(g3['open'] and g3['key'] == 'wh' and '가득' in g3['line'], ('S2 창고 만적 가이드', g3))
    card_txt3 = pg.evaluate("() => document.getElementById('bnCard').innerText")
    assert_true('지금 출고' not in card_txt3 and '창고 확장' in card_txt3 and '운송직원 고용' in card_txt3, ('S2 만적 카드 문구', card_txt3))
    pg.screenshot(path=str(shot))
    im = Image.open(shot)
    assert_true(im.size == (768, 1648), ('S2 스크린샷 해상도', im.size))

    # 3) [운송직원 고용] 원터치 동작 — 차감 10,000원 · 운송직원 +1 · 여전히 만적 병목
    cou0 = pg.evaluate("() => __CITY680__.cleanInfo().couriers")
    cash1 = pg.evaluate("() => __CITY680__.stats().cash")
    pg.click('#bnCard [data-bnact="hire"][data-kind="courier"]'); pg.wait_for_timeout(300)
    cou1 = pg.evaluate("() => __CITY680__.cleanInfo().couriers")
    cash2 = pg.evaluate("() => __CITY680__.stats().cash")
    assert_true(cou1 == cou0 + 1 and cash1 - cash2 == 10000, ('S2 운송직원 고용 원터치(10,000원 · +1명)', cou0, cou1, cash1, cash2))
    g4 = pg.evaluate("() => __CITY680__.bnGuideState()")
    assert_true(g4['open'] and g4['key'] == 'wh', ('S2 운송직원 고용 후 만적 병목 유지', g4))
    assert_true('지금 출고' not in pg.evaluate("() => document.getElementById('bnCard').innerText"), ('S2 고용 후에도 수동 버튼 0건',))

    # 4) [창고 확장] 30→40칸으로 해소
    upcost = pg.evaluate("() => __CITY680__.whInfo().upCost")
    cash3 = pg.evaluate("() => __CITY680__.stats().cash")
    pg.click('#bnCard .bn-act.primary'); pg.wait_for_timeout(300)
    wi2 = pg.evaluate("() => __CITY680__.whInfo()"); st2 = pg.evaluate("() => __CITY680__.stats()"); g5 = pg.evaluate("() => __CITY680__.bnGuideState()")
    assert_true(wi2['lv'] == 3 and wi2['cap'] == 40 and abs((cash3 - st2['cash']) - upcost) <= 10, ('S2 창고 확장 30→40칸', wi2, st2, cash3, upcost))
    assert_true(g5['solved'] is True and '30→40칸' in g5['flash'], ('S2 확장 후 병목 해제', g5['flash']))
    pg.wait_for_timeout(300)
    bns2 = pg.evaluate("() => __CITY680__.bottlenecks()")
    assert_true(all(x['key'] != 'wh' for x in bns2), ('S2 확장 후 창고 병목 제거', bns2))
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S2 실행 에러', dg['errs'], errs))
    print('[S2 bottleneck guide]', json.dumps({'warnGuide': whb['guide'], 'fullGuide': whb2['guide'], 'acts': [a['label'] + '|' + a.get('eff', '') for a in acts],
                                               'expandFlash': g2['flash'], 'courier': [cou0, cou1], 'expand2': g5['flash'], 'shot': str(shot), 'size': list(im.size)}, ensure_ascii=False))
    report['S2'] = {'warnGuide': whb['guide'], 'fullGuide': whb2['guide'], 'actions': [{'act': a['act'], 'label': a['label'], 'eff': a.get('eff', ''), 'cost': a['cost'], 'primary': bool(a.get('primary'))} for a in acts],
                    'expandFlash': g2['flash'], 'courier': [cou0, cou1], 'expand2Flash': g5['flash'], 'shot': str(shot), 'shotSize': list(im.size), 'shotMd5': md5(shot), 'errs': errs}
    ctx.close()


# =============================================================================
# S3 — 384×824 레이아웃 · M6.8.8 3석 착석 · 자리 카드 전/후 수치 · 잔액 부족 · 스크린샷 자동 트럭 바
# =============================================================================
def scenario_s3(b, URL, report):
    from PIL import Image
    SHOTS.mkdir(parents=True, exist_ok=True)
    shot_truck = SHOTS / 'm689_auto_truck_bar.png'

    # ---- A) 384×824 레이아웃 + 3석 착석 + 자리 카드/잔액 부족 ----
    ctx, pg, errs = new_page(b, clear_ls=True, seed_tag='m689_s3')
    boot(pg, URL)
    bs = pg.evaluate(BUILD_ROOMS)
    assert_true(all(bs['built']) and len(bs['rooms']) == 3, ('S3 소프트 3실 건설', bs))
    rooms = {r['defId']: r for r in bs['rooms']}
    app = rooms['app']; srv = rooms['server']

    # 레이아웃 — 하단 바(창고 정보 + 자동 트럭 상태 바) · 독 버튼 · HUD/레일/툴 겹침 0
    # (M6.9.0: 소프트회사는 프로젝트 상태 바로 바뀌었고 qa_m690에서 검증 · 이 회귀는 1구역 로봇공장 트럭 바로 레이아웃 실측)
    pg.evaluate("() => __CITY680__.switchZone(0)")
    pg.wait_for_timeout(160)
    res = pg.evaluate("""() => {
      const R = el => { const b = el.getBoundingClientRect(); return { l: Math.round(b.left), t: Math.round(b.top), r: Math.round(b.right), b: Math.round(b.bottom) }; };
      const inter = (a, c) => Math.round(Math.max(0, Math.min(a.r, c.r) - Math.max(a.l, c.l)) * Math.max(0, Math.min(a.b, c.b) - Math.max(a.t, c.t)));
      const q = id => document.getElementById(id);
      const els = { hud: q('hud'), viewport: q('viewport'), dock: q('dock'), rail: q('zoneRail'), tools: document.querySelector('.cam-tools'),
                    hire: q('hireBtn'), build: q('buildBtn'), whbar: q('whBar'), whinfo: q('whInfo'), whtruck: q('whTruck'), hint: q('dockHint') };
      const rects = {}; for (const k in els) rects[k] = R(els[k]);
      const pairs = [['hud','viewport'], ['viewport','dock'], ['rail','hud'], ['rail','dock'], ['hire','build'], ['hint','hire'],
                     ['whinfo','whtruck'], ['whbar','hint'], ['whbar','hire'], ['whbar','build']];
      const overlaps = []; for (const [a, c] of pairs) { const v = inter(rects[a], rects[c]); if (v > 0) overlaps.push([a, c, v]); }
      const inside = (a, c) => rects[a].l >= rects[c].l - 1 && rects[a].r <= rects[c].r + 1 && rects[a].t >= rects[c].t - 1 && rects[a].b <= rects[c].b + 1;
      const txt = q('whTruckTxt'), bar = q('whTruckBar');
      const clipped = (el) => { const b = el.getBoundingClientRect(); return b.left < -0.5 || b.right > window.innerWidth + 0.5; };
      return { overlaps, dockBtnsIn: inside('hire', 'dock') && inside('build', 'dock'),
               whInDock: inside('whbar', 'dock') && inside('whinfo', 'whbar') && inside('whtruck', 'whbar'),
               vh: rects.viewport.b - rects.viewport.t, dockB: rects.dock.b, scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth,
               txtClip: txt.scrollWidth > txt.clientWidth + 1, barW: bar.parentElement.getBoundingClientRect().width, infoW: q('whInfo').getBoundingClientRect().width,
               truckW: q('whTruck').getBoundingClientRect().width, txtOverflowX: clipped(txt), whTruckText: txt.textContent }; }""")
    assert_true(len(res['overlaps']) == 0, ('S3 384×824 겹침', res['overlaps'], res))
    assert_true(res['dockBtnsIn'] and res['whInDock'] and res['vh'] >= 380 and res['dockB'] <= 825 and res['scrollW'] <= res['innerW'], ('S3 384×824 경계/스크롤', res))
    assert_true(res['txtClip'] is False and res['txtOverflowX'] is False, ('S3 자동 트럭 상태 문구 잘림 없음', res))
    assert_true(abs(res['truckW'] - res['infoW']) <= 2 and res['barW'] >= 300, ('S3 하단 바 전체 폭 정렬', res))
    pg.evaluate("() => __CITY680__.switchZone(1)")
    pg.wait_for_timeout(120)

    # M6.9.0: 소프트 자리 채용 UI는 직원 드래프트 모달(qa_m690 검증) · 회귀에서는 3석 착석·230%·팀워크·화면 7개·reload 유지 최소 확인
    full_labels = ['지금 70% → 100%', '지금 100% → 170%', '지금 170% → 230%']
    short_labels = ['70% → 100%', '100% → 170%', '170% → 230%']
    cards = []
    for i in range(3):
        pg.evaluate("(a) => __CITY680__.openSeatModal(a.uid, a.i)", {'uid': app['uid'], 'i': i})
        pg.wait_for_timeout(100)
        card = pg.evaluate("""() => { const body = document.getElementById('sheetBody');
          const b = body.querySelector('[data-act="draftHire"]');
          return { title: document.getElementById('sheetTitle').innerText, body: body.innerText,
                   btn: b ? { disabled: !!b.disabled, text: b.innerText } : null }; }""")
        assert_true(card['btn'] is not None, ('S3 빈 책상 탭 → M6.9.0 직원 드래프트 모달', i, card))
        assert_true('직원 드래프트' in card['title'], ('S3 드래프트 모달 제목', card['title']))
        assert_true(full_labels[i] in card['body'], ('S3 빈 자리 전/후 처리 속도 문구', i, full_labels[i], card['body'][:260]))
        if i == 2:
            assert_true('팀워크 +10%' in card['body'], ('S3 3석 카드 팀워크 안내', card['body'][:260]))
        cards.append(card)
        pg.evaluate("() => document.getElementById('sheetClose').click()")
        pg.wait_for_timeout(40)
        cash_b = pg.evaluate("() => __CITY680__.state().cash")
        pg.evaluate("(a) => __CITY680__.seatHire(a.uid, a.i, 'worker')", {'uid': app['uid'], 'i': i})
        pg.wait_for_timeout(40)
        cash_a = pg.evaluate("() => __CITY680__.state().cash")
        assert_true(cash_a == cash_b - 8000, ('S3 자리 채용 차감 8,000원', i, cash_b, cash_a))
        pg.wait_for_function("(a) => { const s = __CITY680__.seatList().filter(x => x.uid === a.uid)[0]; return s.seats[a.i].st === 'seated'; }",
                             arg={'uid': app['uid'], 'i': i}, timeout=2000)
        pg.wait_for_timeout(120)
    seated = pg.evaluate("(a) => { const s = __CITY680__.seatList().filter(x => x.uid === a.uid)[0]; const info = __CITY680__.softInfo().rooms.filter(x => x.uid === a.uid)[0]; return { seated: s.seated, mul: s.mul, full: s.full, seats: s.seats.map(x => x.st), screens: info.screens.length, teamwork: info.teamwork }; }", {'uid': app['uid']})
    assert_true(seated['seated'] == 3 and seated['mul'] == 2.3 and seated['full'] is True and seated['teamwork'] is True and seated['seats'] == ['seated', 'seated', 'seated'], ('S3 3석 착석·230%·팀워크', seated))
    assert_true(seated['screens'] == 7, ('S3 3석 화면 7개(메인/서브×3 + 벽면)', seated))

    # 잔액 부족 — 서버실 빈 자리 + 잔액 5,000원 → 드래프트 후보 버튼 비활성 · 부족액 표시 · 클릭 차감 0
    pg.evaluate("() => __CITY680__.debugSetCash(5000)")
    pg.evaluate("() => __CITY680__.openDraftModal(null)")
    pg.wait_for_timeout(120)
    poor = pg.evaluate("""() => { const body = document.getElementById('sheetBody');
      const bs = Array.from(document.querySelectorAll('[data-act="draftHire"]'));
      const d = __CITY680__.draftInfo();
      const out = { text: body.innerText, n: bs.length, allDisabled: bs.length === 3 && bs.every(b => b.disabled), sheetOpen: !document.getElementById('sheetBg').hidden,
                    cands: d.cands.map(c => ({ cost: c.cost, poor: c.poor, short: c.short })) };
      bs.forEach(b => { if (!b.disabled) b.click(); });
      out.cashAfter = __CITY680__.state().cash;
      out.seat0 = __CITY680__.seatList().filter(x => x.uid === __SEAT_UID__)[0].seats[0].st;
      return out; }""".replace('__SEAT_UID__', json.dumps(srv['uid'])))
    assert_true(poor['sheetOpen'] and poor['n'] == 3 and poor['allDisabled'] is True, ('S3 잔액 부족 드래프트 버튼 비활성', poor))
    assert_true(all(c['poor'] is True and c['short'] == c['cost'] - 5000 for c in poor['cands']), ('S3 잔액 부족 부족액 계산', poor['cands']))
    assert_true('원 부족' in poor['text'] and '부족' in poor['text'], ('S3 잔액 부족 부족액 안내 문구', poor['text'][-240:]))
    assert_true('지금 70% → 100%' in poor['text'], ('S3 잔액 부족 카드에도 전/후 수치', poor['text'][:260]))
    assert_true(poor['cashAfter'] == 5000 and poor['seat0'] == 'empty', ('S3 비활성 버튼 클릭 차감/예약 0', poor))
    pg.evaluate("() => { __CITY680__.debugSetCash(5000000); document.getElementById('sheetClose').click(); }")
    pg.wait_for_timeout(120)

    # reload 후에도 3석 착석 유지
    pg.reload(wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true", timeout=8000)
    pg.wait_for_timeout(300)
    rl = pg.evaluate("(a) => { const s = __CITY680__.seatList().filter(x => x.uid === a.uid)[0]; return { seated: s.seated, mul: s.mul, seats: s.seats.map(x => x.st), rejected: __CITY680__.diag.rejected }; }", {'uid': app['uid']})
    assert_true(rl['seated'] == 3 and rl['mul'] == 2.3 and rl['seats'] == ['seated', 'seated', 'seated'], ('S3 reload 후 3석 착석 유지', rl))
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S3 실행 에러', dg['errs'], errs))
    ctx.close()

    # ---- B) 스크린샷: 수동 버튼 없이 깔끔한 자동 트럭 상태 바(상차 중) ----
    ctx2, pg2, errs2 = new_page(b, clear_ls=True, seed_tag='m689_s3b')
    boot(pg2, URL)
    pg2.evaluate("() => { const C = __CITY680__; C.debugSetWh(4, 1800); C.debugSetAutoT(0.05); }")
    pg2.wait_for_function("""() => { const t = document.getElementById('whTruck'); const x = document.getElementById('whTruckTxt');
      return t.classList.contains('load') && /상차 [1-3]\\/4/.test(x.textContent); }""", timeout=20000)
    shot_state = bar_state(pg2)
    pg2.screenshot(path=str(shot_truck))
    im_t = Image.open(shot_truck)
    assert_true(im_t.size == (768, 1648), ('S3 스크린샷 자동 트럭 바 해상도', im_t.size))
    assert_true(shot_state['shipEl'] is False and shot_state['shipText'] is False, ('S3 스크린샷 시점 수동 버튼 0건', shot_state))
    assert_true(('상차 ' in shot_state['txt']) and ('창고 ' in shot_state['txt']) and 'load' in shot_state['cls'], ('S3 스크린샷 자동 트럭 상차 상태', shot_state))
    dg2 = diag(pg2)
    assert_true(len(dg2['errs']) == 0 and len(errs2) == 0, ('S3 스크린샷 페이지 에러', dg2['errs'], errs2))
    print('[S3 layout/seats/shots]', json.dumps({'layout': {k: res[k] for k in ('vh', 'dockB', 'whInDock', 'txtClip', 'barW', 'infoW', 'truckW')},
                                                 'seated': seated, 'poor': {'n': poor['n'], 'cashAfter': poor['cashAfter'], 'cands': poor['cands']},
                                                 'cards': [c['title'] for c in cards], 'reload': rl,
                                                 'truckShot': shot_state['txt'] + ' ' + shot_state['amt'] + ' / ' + shot_state['cls'],
                                                 'shots': [str(shot_truck)], 'shotSize': list(im_t.size)}, ensure_ascii=False))
    report['S3'] = {'layout': {k: res[k] for k in ('vh', 'dockB', 'whInDock', 'dockBtnsIn', 'txtClip', 'barW', 'infoW', 'truckW', 'scrollW', 'innerW')},
                    'seated': seated, 'cards': [c['title'] for c in cards],
                    'poorCands': poor['cands'], 'poorText': poor['text'][-140:], 'poorCashAfter': poor['cashAfter'], 'reload': rl,
                    'truckShot': {'txt': shot_state['txt'], 'amt': shot_state['amt'], 'cls': shot_state['cls'], 'barW': shot_state['barW']},
                    'shot': str(shot_truck), 'shotSize': list(im_t.size), 'shotMd5': md5(shot_truck), 'errs': errs + errs2}
    ctx2.close()


# =============================================================================
# 회귀 — qa_m688.py ALL PASS
# =============================================================================
def scenario_reg(report):
    t0 = time.time()
    if os.environ.get('QA_REG_REUSE') == '1':
        rep688 = json.loads((DATA / 'm688_qa_report.json').read_text(encoding='utf-8'))
        rep687 = json.loads((DATA / 'm687_qa_report.json').read_text(encoding='utf-8'))
        rep686 = json.loads((DATA / 'm686_qa_report.json').read_text(encoding='utf-8'))
        rep685 = json.loads((DATA / 'm685_qa_report.json').read_text(encoding='utf-8'))
        src_m = (CITY / 'src' / 'city_m680.js').stat().st_mtime
        fresh = all((DATA / f).stat().st_mtime >= src_m - 5 for f in ('m688_qa_report.json', 'm687_qa_report.json', 'm686_qa_report.json', 'm685_qa_report.json'))
        assert_true(all(r.get('pass') is True for r in (rep688, rep687, rep686, rep685)) and fresh,
                    ('회귀 보고서 재사용 실패', [r.get('pass') for r in (rep688, rep687, rep686, rep685)], fresh))
        report['regression'] = {'mode': 'reuse-verified (qa_m688.py and qa_m687.py chain run separately in same build)',
                                'qa_m688_pass': rep688.get('pass'), 'qa_m687_pass': rep687.get('pass'), 'qa_m686_pass': rep686.get('pass'), 'qa_m685_pass': rep685.get('pass'),
                                'qa_m688_at': rep688.get('at'), 'qa_m687_at': rep687.get('at')}
        print('[S3 regression reuse]', json.dumps(report['regression'], ensure_ascii=False))
        return
    env = dict(os.environ)
    env.pop('QA_SKIP_REG', None)
    rb = subprocess.run([sys.executable, str(CITY / 'qa_m688.py')], capture_output=True, text=True, timeout=2700, env=env)
    tail = (rb.stdout or '').strip().splitlines()[-14:]
    ok = rb.returncode == 0 and 'ALL PASS' in (rb.stdout or '')
    print('[S3 regression qa_m688]', json.dumps({'rc': rb.returncode, 'sec': round(time.time() - t0, 1), 'tail': tail[-4:], 'err': (rb.stderr or '')[-300:]}, ensure_ascii=False))
    assert_true(ok, ('회귀 qa_m688 실패', rb.returncode, tail, (rb.stderr or '')[-600:]))
    rep688 = json.loads((DATA / 'm688_qa_report.json').read_text(encoding='utf-8'))
    assert_true(rep688.get('pass') is True, ('qa_m688 보고서 미갱신', rep688.get('pass')))
    report['regression'] = {'qa_m688': {'rc': rb.returncode, 'sec': round(time.time() - t0, 1), 'tail': tail[-1] if tail else ''}}


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    REP = DATA / 'm689_qa_report.json'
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
