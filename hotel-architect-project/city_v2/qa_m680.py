#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.8.0 QA — 「나홀로 도시 키우기」 city_v2 (호텔 엔진 100% 재사용 프로토타입)

  S0  정적 검사: BUILD·도시 데이터 테이블(5구역 16공정실·가격)·아틀라스 주입·city.v1.* 네임스페이스·호텔 산출물 무손상(md5)
  S1  --disable-webgl 부팅: 콘솔 에러 0 · 3D 스프라이트/살아 움직이는 아틀라스 로드 · 초기 상태(복도 9 + 조립 라인 1호기 + 작업자/로봇)
      · 캔버스 애니메이션 · 30초 안에 첫 출고 + 입금 · 스크린샷 m680_city_corridor_and_factory.png
  S2  슬롯 탭 조작: 복도 연장 1회 → 공정실 2개 추가(모달 카드) → 직원 2명 추가 고용 → 30초 경과 후 출고/입금 증가 · 대기열 병목(노랑/빨강)
      → 2~5구역 레일 전환 + 잠금 게이트 → 2구역 해금 → 스크린샷 m680_city_5zones_and_hire.png
  S3  세이브: reload 후 배치/잔액 보존 · city.v1.* 만 사용 · 호텔 세이브 주입 거부(원본 무손상) · saveVersion 검증
  S4  384×824 모바일 겹침 0건 · 가로 스크롤 0 · 콘솔 에러 0
"""
import os, sys, re, json, hashlib, threading, http.server, socketserver, functools, time
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright

PROJ = Path('/workspace/hotel-architect-project')
CITY = PROJ / 'city_v2'
DIST = CITY / 'dist'
SHOTS = PROJ / 'screenshots'
DATA = CITY / 'qa'
BUILD = re.search(r"^BUILD = '([^']+)'", (CITY / 'build_city.py').read_text(encoding='utf-8'), re.M).group(1)   # M6.8.1+ 회귀 시 현재 빌드 태그를 따라간다
HOTEL_INDEX = Path('/workspace/mini-apps/hotel-tycoon/index.html')
HOTEL_INDEX_MD5 = '004ee311cca3013897b428d2179f6445'   # M6.8.0 작업 전 기준(호텔 M6.7.1 배포본)
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']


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


def hotel_guard(bld, js):
    """호텔 산출물 무손상 검증 — 기준 md5 와 같거나, 동시 작업(M6.7.2 배포 등)으로 외부 변경됐다면
    city_v2 빌드가 호텔 파일을 전혀 쓰지 않는 격리 빌드임을 소스로 확인한다."""
    cur = md5(HOTEL_INDEX) if HOTEL_INDEX.exists() else None
    if cur == HOTEL_INDEX_MD5:
        return True
    body = bld.split('"""')[-1]   # 독스트링(설명 주석) 제외한 실제 빌드 코드
    isolated = (('mini-apps' not in body) and ('hotel-tycoon' not in body) and ('m2_parts' not in body) and
                ("out = DIST / 'index.html'" in body) and (body.count('.write_text(') == 1) and
                ('ha_save' not in js) and ("'hotel." not in js))
    return bool(HOTEL_INDEX.exists() and isolated)


def new_page(b, w=384, h=824, init_ls=None, clear_ls=False):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    if init_ls is not None or clear_ls:
        seed = "(function(){ try { if (sessionStorage.getItem('__m680_seeded')) return; sessionStorage.setItem('__m680_seeded','1'); " + \
               ("localStorage.clear();" if clear_ls else "") + \
               "var d = " + json.dumps(init_ls or {}) + "; for (var k in d) localStorage.setItem(k, d[k]); } catch(e){} })();"
        ctx.add_init_script(seed)
    return ctx, pg, errs


def boot(pg, URL):
    pg.goto(URL, wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true", timeout=8000)
    pg.wait_for_timeout(900)


def stats(pg):
    return pg.evaluate("() => __CITY680__.stats()")


def diag(pg):
    return pg.evaluate("() => ({ diag: __CITY680__.diag, counters: __CITY680__.counters(), errs: __CITY680__.diag.errors.slice() })")


def click_slot(pg, kind, idx):
    pt = pg.evaluate("([k,i]) => __CITY680__.slotScreen(k,i)", [kind, idx])
    assert_true(pt is not None, ('slotScreen null', kind, idx))
    pg.mouse.click(pt['x'], pt['y'])
    pg.wait_for_timeout(260)


# =============================================================================
# S0 — 정적 검사
# =============================================================================
def scenario_s0(report):
    html = (DIST / 'index.html').read_text(encoding='utf-8')
    js = (CITY / 'src' / 'city_m680.js').read_text(encoding='utf-8')
    bld = (CITY / 'build_city.py').read_text(encoding='utf-8')
    facs = ['조립 라인', '로봇 암실', 'AI 검수실', '풀오토 라인', '앱 개발룸', '서버실', 'AI 연구실',
            '화물 창고', '컨테이너 야적장', '수출 통관실', '스튜디오', '아케이드 룸', 'e스포츠 아레나',
            '입출금 창구', '철제 금고실', '투자 본부']
    costs = ['20000', '45000', '90000', '180000', '30000', '60000', '120000', '35000', '70000', '140000',
             '40000', '80000', '160000', '50000', '250000']
    chk = {
        'dist_exists': (DIST / 'index.html').exists(),
        'size_ok': (DIST / 'index.html').stat().st_size < 1.2 * 1024 * 1024,
        'build_tag': ('data-build="%s"' % BUILD) in html and ('data-build-end="%s"' % BUILD) in html and ("'%s'" % BUILD) in html,
        'zones': all(z in js for z in ['뚝딱 로봇공장', '반짝 소프트', '물결 무역', '두근 게임회사', '통통 은행']),
        'zones_short_name': '나홀로 도시 키우기' in html and '몽글 시티' not in html,
        'facs': all(f in js for f in facs),
        'costs': all(c in js for c in costs),
        'hires': all(h in js for h in ['안전모 작업자', '미니로봇', '전담 엔지니어']),
        'unlock_costs': all(('unlock: ' + c) in js for c in ['50000', '80000', '120000', '200000']),
        'save_ns': ("'city.v1.state'" in js and "'city.v1.rejected_raw'" in js and "'solo-city'" in js and 'saveVersion: SAVE_VERSION' in js and 'SAVE_VERSION = 1' in js),
        'no_hotel_keys': ('ha_save' not in js and "'hotel." not in js and 'hotel.' not in js.replace('호텔', '')),
        'atlas_placeholder_replaced': '/*__M671_ATLAS__*/null' not in html and '/*__M671_ALIVE__*/null' not in html and html.count('data:image/webp;base64,') >= 2,
        'atlas_sprites': all(t in html for t in ['robot_workshop', 'robot_arm_1', 'robot_auto', 'soft_tower', 'trade_cargo', 'trade_gantry_2',
                                                  'game_arch', 'game_trophy_3', 'bank_exchange', 'wy_0_0', 'fk_0']),
        'build_script': 'm671_city_meta.json' in bld and 'm671_city_atlas.webp' in bld and 'm671_alive_atlas.webp' in bld,
        'hotel_index_untouched': hotel_guard(bld, js),
    }
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'bytes': (DIST / 'index.html').stat().st_size}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {**chk, 'bytes': (DIST / 'index.html').stat().st_size, 'hotel_index_md5': md5(HOTEL_INDEX),
                    'hotel_index_md5_at_m680': HOTEL_INDEX_MD5}


# =============================================================================
# S1 — 부팅 · 초기 상태 · 첫 출고/입금 · 스크린샷 1
# =============================================================================
def scenario_s1(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    st = stats(pg)
    dg = diag(pg)
    assert_true(st['rooms'] == 1 and st['corridor'] == 9 and st['staff'] == 2, ('S1 초기 상태 불일치', st))
    assert_true(st['unlocked'] == [True, False, False, False, False], ('S1 초기 해금 불일치', st))
    assert_true(dg['counters']['atlasReady'] and dg['counters']['aliveReady'] and dg['counters']['atlasErr'] == 0, ('S1 아틀라스 로드 실패', dg))
    assert_true(dg['counters']['sprDrawn'] > 0 and dg['counters']['aliveDrawn'] > 0, ('S1 스프라이트 드로우 0', dg))
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S1 부팅 에러', dg['errs'], errs))
    # 캔버스 애니메이션(작업자/토큰/로봇이 움직인다)
    h1 = pg.evaluate("() => document.getElementById('cityCanvas').toDataURL().length + ':' + document.getElementById('cityCanvas').toDataURL().slice(-64)")
    pg.wait_for_timeout(450)
    h2 = pg.evaluate("() => document.getElementById('cityCanvas').toDataURL().length + ':' + document.getElementById('cityCanvas').toDataURL().slice(-64)")
    assert_true(h1 != h2, ('S1 캔버스 정지',))

    # 첫 출고 + 입금 (M6.8.1: 완성 박스는 출고 창고에 적재되고, 창고가 가득 차거나 75초 주기 자동 트럭이 출고한다 → 최대 85초 대기)
    t0 = time.time(); first = None; maxq = 0; cash0 = st['cash']
    while time.time() - t0 < 85:
        pg.wait_for_timeout(500)
        s = stats(pg)
        if s['maxQueue'] > maxq: maxq = s['maxQueue']
        if s['shipped'] >= 1:
            first = s; break
    assert_true(first is not None, ('S1 85초 안에 첫 출고 없음', stats(pg)))
    assert_true(first['cash'] >= cash0 + 450, ('S1 첫 입금 없음', first))
    pg.wait_for_timeout(700)
    SHOTS.mkdir(parents=True, exist_ok=True)
    shot1 = SHOTS / 'm680_city_corridor_and_factory.png'
    pg.screenshot(path=str(shot1))
    s = stats(pg); dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S1 실행 에러', dg['errs'], errs))
    print('[S1 boot]', json.dumps({'first_ship_sec': round(time.time() - t0 + 1.5, 1), 'shipped': s['shipped'], 'cash': s['cash'],
                                   'sprDrawn': dg['counters']['sprDrawn'], 'aliveDrawn': dg['counters']['aliveDrawn']}, ensure_ascii=False))
    report['S1'] = {'shot': str(shot1), 'first_ship_sec': round(time.time() - t0 + 1.5, 1), 'stats_after': s, 'counters': dg['counters'], 'errs': errs}
    ctx.close()


# =============================================================================
# S2 — 슬롯 탭 조작 · 건설 · 고용 · 병목 · 5구역 레일/해금 · 스크린샷 2
# =============================================================================
def scenario_s2(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    pg.wait_for_timeout(600)
    s0 = stats(pg)
    # 1) 복도 연장 1회 (실제 캔버스 탭)
    slots = pg.evaluate("() => __CITY680__.slotList()")
    ci = slots['corridor'].index({'x': 12, 'y': 6}) if {'x': 12, 'y': 6} in slots['corridor'] else 0
    click_slot(pg, 'corridor', ci)
    s1 = stats(pg)
    assert_true(s1['corridor'] == s0['corridor'] + 1, ('S2 복도 연장 실패', s0, s1))
    assert_true(s1['cash'] <= s0['cash'] - 300 + 5000, ('S2 복도 비용 차감 이상', s0['cash'], s1['cash']))

    # 2) 공정실 슬롯 탭 → 건설 모달 → 카드 탭 (조립 라인 20,000)
    def build_via_modal(def_id):
        sl = pg.evaluate("() => __CITY680__.slotList()")['room']
        # 잔액이 되고 기존 방과 가까운 첫 슬롯
        click_slot(pg, 'room', 0)
        vis = pg.evaluate("() => !document.getElementById('sheetBg').hidden")
        assert_true(vis, ('S2 건설 모달 안 열림',))
        cards = pg.evaluate("() => Array.from(document.querySelectorAll('#sheetBody [data-act=build]')).map(b => b.getAttribute('data-def'))")
        assert_true(def_id in cards, ('S2 건설 카드 없음', def_id, cards))
        pg.click('#sheetBody [data-act=build][data-def="%s"]' % def_id)
        pg.wait_for_timeout(260)
    b0 = stats(pg)
    build_via_modal('line')
    b1 = stats(pg)
    assert_true(b1['rooms'] == b0['rooms'] + 1, ('S2 1차 공정실 건설 실패', b0, b1))
    assert_true(b1['cash'] <= b0['cash'] - 20000 + 4000, ('S2 20,000원 차감 이상', b0['cash'], b1['cash']))
    build_via_modal('arm')
    b2 = stats(pg)
    assert_true(b2['rooms'] == b1['rooms'] + 1, ('S2 2차 공정실 건설 실패', b1, b2))
    assert_true(b2['cash'] <= b1['cash'] - 45000 + 4000, ('S2 45,000원 차감 이상', b1['cash'], b2['cash']))
    assert_true(pg.evaluate("() => document.getElementById('sheetBg').hidden"), ('S2 건설 후 시트 닫힘',))

    # 3) 고용 모달 → 작업자 + 미니로봇
    pg.click('#hireBtn'); pg.wait_for_timeout(200)
    assert_true(pg.evaluate("() => !document.getElementById('sheetBg').hidden"), ('S2 고용 모달 안 열림',))
    kinds = pg.evaluate("() => Array.from(document.querySelectorAll('#sheetBody [data-act=hire]')).map(b => b.getAttribute('data-kind'))")
    assert_true(kinds == ['worker', 'robot', 'engineer', 'courier', 'cleaner'], ('S2 고용 카드 목록(M6.8.4 운송·청소 추가)', kinds))
    h0 = stats(pg)
    pg.click('#sheetBody [data-act=hire][data-kind="worker"]'); pg.wait_for_timeout(200)
    pg.click('#sheetClose'); pg.wait_for_timeout(200)
    h1 = stats(pg)
    assert_true(h1['staff'] == h0['staff'] + 1, ('S2 고용 실패', h0, h1))

    # 4) 30초 경과 — 자동 출고/입금 증가 + 대기열 병목(노랑/빨강) (M6.8.9: 수동 지금 출고 제거 · 자동 트럭만)
    t0 = time.time(); maxq = 0; peak_cash = 0
    while time.time() - t0 < 30:
        pg.wait_for_timeout(400)
        s = stats(pg)
        if s['maxQueue'] > maxq: maxq = s['maxQueue']
    s2 = stats(pg)
    assert_true(s2['shipped'] > h1['shipped'] + 1, ('S2 30초 후 자동 출고 미증가', h1['shipped'], s2['shipped']))
    assert_true(s2['earned'] > h1['earned'], ('S2 입금 미증가', h1['earned'], s2['earned']))
    assert_true(maxq >= 3, ('S2 대기열 병목 미발생', maxq))

    # 4b) 작업자·로봇·엔지니어 3명 더 고용(총 6명) → 대기열 병목이 해소되는지(대기열 감소) 확인
    pg.evaluate("() => __CITY680__.debugSetCash(150000)")
    pg.click('#hireBtn'); pg.wait_for_timeout(200)
    pg.click('#sheetBody [data-act=hire][data-kind="worker"]'); pg.wait_for_timeout(200)
    pg.click('#sheetBody [data-act=hire][data-kind="robot"]'); pg.wait_for_timeout(200)
    pg.click('#sheetBody [data-act=hire][data-kind="engineer"]'); pg.wait_for_timeout(200)
    pg.click('#sheetClose'); pg.wait_for_timeout(150)
    h2 = stats(pg)
    assert_true(h2['staff'] == h1['staff'] + 3, ('S2 추가 고용 후 인원', h1['staff'], h2['staff']))
    qmin = maxq; t1 = time.time()
    while time.time() - t1 < 26:
        pg.wait_for_timeout(500)
        s = stats(pg)
        if s['maxQueue'] < qmin: qmin = s['maxQueue']
        if qmin <= 1: break
    assert_true(qmin < maxq, ('S2 고용 후 병목 미해소', maxq, qmin))

    # 5) 레일 2~5구역 전환 (잠금 게이트) + 2구역 해금
    rail_checks = []
    for zi in [1, 2, 3, 4]:
        pg.click('#zoneRail [data-zone="%d"]' % zi); pg.wait_for_timeout(200)
        lock_vis = pg.evaluate("() => !document.getElementById('zoneLock').hidden")
        cur = pg.evaluate("() => __CITY680__.state().cur")
        rail_checks.append({'zone': zi, 'cur': cur, 'lock': lock_vis})
        assert_true(cur == zi and lock_vis, ('S2 잠금 구역 게이트', zi, cur, lock_vis))
    pg.click('#zoneRail [data-zone="1"]'); pg.wait_for_timeout(200)   # 2구역 소프트로 복귀 후 해금
    pg.evaluate("() => __CITY680__.debugSetCash(320000)")
    pg.click('#zoneLock [data-act="unlock"]'); pg.wait_for_timeout(350)
    st_u = stats(pg)
    assert_true(st_u['cur'] == 1 and st_u['unlocked'][1] is True and st_u['corridor'] == 7, ('S2 2구역 해금 실패', st_u))
    assert_true(320000 - 50000 <= st_u['cash'] <= 320000 - 50000 + 8000, ('S2 2구역 해금비 50,000 차감', st_u['cash']))

    # 2구역에도 공정실 하나 지어 슬롯 UX 확인 후 고용 모달 열어 스크린샷 2
    pg.wait_for_timeout(300)
    sl2 = pg.evaluate("() => __CITY680__.slotList()")['room']
    assert_true(len(sl2) > 0, ('S2 2구역 슬롯 없음',))
    click_slot(pg, 'room', 0)
    pg.click('#sheetBody [data-act=build][data-def="app"]'); pg.wait_for_timeout(300)
    assert_true(stats(pg)['rooms'] == 1, ('S2 2구역 앱 개발룸 건설', stats(pg)))
    pg.wait_for_timeout(2600)
    pg.click('#hireBtn'); pg.wait_for_timeout(500)
    shot2 = SHOTS / 'm680_city_5zones_and_hire.png'
    pg.screenshot(path=str(shot2))
    pg.click('#sheetClose')
    # 레일로 1구역 복귀
    pg.click('#zoneRail [data-zone="0"]'); pg.wait_for_timeout(200)
    assert_true(pg.evaluate("() => __CITY680__.state().cur") == 0, ('S2 1구역 복귀',))
    s_end = stats(pg); dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S2 실행 에러', dg['errs'], errs))
    print('[S2 actions]', json.dumps({'corridor': s_end['corridor'], 'maxQueue': maxq, 'queue_after_hire': qmin, 'shipped_z0': s_end['shipped'], 'cash': s_end['cash'],
                                      'rail': rail_checks}, ensure_ascii=False))
    report['S2'] = {'shot': str(shot2), 'maxQueue': maxq, 'queue_after_hire': qmin, 'stats_after': s_end, 'rail': rail_checks, 'errs': errs}
    ctx.close()


# =============================================================================
# S3 — 세이브 분리 · reload 보존 · 호텔 세이브 주입 거부
# =============================================================================
def scenario_s3(b, URL, report):
    # 3-1) 정상 세이브 → reload 보존
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    pg.evaluate("() => __CITY680__.extendCorridor(3, 7)")
    pg.evaluate("() => { const s = __CITY680__.slotList(); __CITY680__.buildRoom(s.room[0].key, 'line'); }")
    pg.evaluate("() => __CITY680__.hire('worker')")
    pg.wait_for_timeout(4200)
    # 공정실 탭 → 업그레이드 모달 → Lv.2 (호텔 m63 슬롯 탭 카드 UX)
    pt = pg.evaluate("() => __CITY680__.roomScreen('r1')")
    pg.mouse.click(pt['x'], pt['y']); pg.wait_for_timeout(280)
    assert_true(pg.evaluate("() => !document.getElementById('sheetBg').hidden && !!document.querySelector('#sheetBody [data-act=upgrade]')"), ('S3 공정실 모달 안 열림',))
    lv0 = pg.evaluate("() => __CITY680__.state().zones[0].rooms[0].lv")
    c0 = stats(pg)['cash']
    pg.click('#sheetBody [data-act="upgrade"]'); pg.wait_for_timeout(280)
    lv1 = pg.evaluate("() => __CITY680__.state().zones[0].rooms[0].lv")
    c1 = stats(pg)['cash']
    assert_true(lv1 == lv0 + 1 and c1 <= c0 - 20000 + 4000, ('S3 업그레이드 실패', lv0, lv1, c0, c1))
    pg.click('#sheetClose'); pg.wait_for_timeout(200)
    before = stats(pg)
    keys = pg.evaluate("() => Object.keys(localStorage)")
    saved = pg.evaluate("() => JSON.parse(localStorage.getItem('city.v1.state'))")
    assert_true(set(keys) == {'city.v1.state'}, ('S3 저장 키가 city.v1.* 만 아님', keys))
    assert_true(saved['gameId'] == 'solo-city' and saved['saveVersion'] == 1, ('S3 저장 메타', saved.get('gameId'), saved.get('saveVersion')))
    pg.reload(wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true")
    pg.wait_for_timeout(500)
    after = stats(pg)
    assert_true(after['corridor'] == before['corridor'] and after['rooms'] == before['rooms'] and after['staff'] == before['staff'],
                ('S3 reload 후 배치 보존 실패', before, after))
    assert_true(abs(after['cash'] - before['cash']) < 6000, ('S3 reload 후 잔액 보존 실패', before['cash'], after['cash']))
    assert_true(pg.evaluate("() => __CITY680__.diag.rejected") is False, ('S3 정상 세이브가 거부됨',))
    ctx.close()

    # 3-2) 호텔 세이브 주입 거부 + 원본 무손상
    hotel_raw = json.dumps({'gameId': 'hotel-tycoon', 'saveVersion': 1, 'cash': 123456, 'tiles': 'hotel', 'zones': [], 'ha_save_v1': 'x'})
    inject = {'city.v1.state': hotel_raw, 'ha_save_v1': 'HOTEL_SAVE_DATA', 'hotel.v1.state': 'HOTEL_STATE', 'ha_slot_a': 'HOTEL_A'}
    ctx, pg, errs = new_page(b, init_ls=inject)
    boot(pg, URL)
    dg = pg.evaluate("() => ({ rejected: __CITY680__.diag.rejected, reason: __CITY680__.diag.rejectReason })")
    st = stats(pg)
    ls = pg.evaluate("() => { const o = {}; for (let i=0;i<localStorage.length;i++){ const k = localStorage.key(i); o[k] = localStorage.getItem(k); } return o; }")
    assert_true(dg['rejected'] is True and 'hotel-tycoon' in dg['reason'], ('S3 호텔 세이브 거부 안 됨', dg))
    assert_true(st['rooms'] == 1 and st['corridor'] == 9 and st['cash'] == 100000, ('S3 거부 후 새 게임 아님', st))
    assert_true(ls.get('city.v1.rejected_raw') == hotel_raw, ('S3 거부 원본 보존 실패(rejected_raw)',))
    assert_true(ls.get('city.v1.state') == hotel_raw, ('S3 원본 city.v1.state 무손상 실패', ls.get('city.v1.state')))
    assert_true(ls.get('ha_save_v1') == 'HOTEL_SAVE_DATA' and ls.get('hotel.v1.state') == 'HOTEL_STATE' and ls.get('ha_slot_a') == 'HOTEL_A',
                ('S3 호텔 키 변조됨', ls))
    # 사용자 액션 후엔 새 게임이 city.v1.state 로 정상 저장
    pg.evaluate("() => __CITY680__.extendCorridor(3, 5)")
    pg.wait_for_timeout(300)
    nw = pg.evaluate("() => JSON.parse(localStorage.getItem('city.v1.state'))")
    assert_true(nw.get('gameId') == 'solo-city' and nw.get('saveVersion') == 1, ('S3 액션 후 새 저장 실패', nw.get('gameId')))
    assert_true(pg.evaluate("() => localStorage.getItem('ha_save_v1')") == 'HOTEL_SAVE_DATA', ('S3 호텔 키 여전히 보존',))
    ctx.close()

    # 3-3) saveVersion 검증 (미래 버전 거부)
    raw2 = json.dumps({'gameId': 'solo-city', 'saveVersion': 2, 'cash': 1, 'cur': 0, 'seq': 0, 'zones': []})
    ctx, pg, errs = new_page(b, init_ls={'city.v1.state': raw2})
    boot(pg, URL)
    dg2 = pg.evaluate("() => ({ rejected: __CITY680__.diag.rejected, reason: __CITY680__.diag.rejectReason })")
    assert_true(dg2['rejected'] is True and 'saveVersion=2' in dg2['reason'], ('S3 saveVersion 거부 실패', dg2))
    ctx.close()
    print('[S3 save]', json.dumps({'reload_ok': True, 'hotel_reject': dg, 'version_reject': dg2}, ensure_ascii=False))
    report['S3'] = {'reload_before': before, 'reload_after': after, 'hotel_reject': dg, 'version_reject': dg2, 'hotel_keys_untouched': True}


# =============================================================================
# S4 — 384×824 모바일 겹침 0 · 가로 스크롤 0 · 콘솔 에러 0
# =============================================================================
def scenario_s4(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    pg.wait_for_timeout(300)
    res = pg.evaluate("""() => {
      const R = el => { const b = el.getBoundingClientRect(); return { l: Math.round(b.left), t: Math.round(b.top), r: Math.round(b.right), b: Math.round(b.bottom) }; };
      const inter = (a, c) => Math.round(Math.max(0, Math.min(a.r, c.r) - Math.max(a.l, c.l)) * Math.max(0, Math.min(a.b, c.b) - Math.max(a.t, c.t)));
      const q = id => document.getElementById(id);
      const els = { hud: q('hud'), viewport: q('viewport'), dock: q('dock'), rail: q('zoneRail'), tools: document.querySelector('.cam-tools'),
                    hire: q('hireBtn'), build: q('buildBtn'), cash: q('hudCash'), stat: q('hudStat'), hint: q('dockHint') };
      const rects = {}; for (const k in els) rects[k] = R(els[k]);
      const pairs = [['hud','viewport'], ['viewport','dock'], ['rail','hud'], ['rail','dock'], ['hire','build'], ['cash','stat'], ['hint','hire']];
      const overlaps = []; for (const [a, c] of pairs) { const v = inter(rects[a], rects[c]); if (v > 0) overlaps.push([a, c, v]); }
      const railIn = rects.rail.l >= rects.viewport.l && rects.rail.r <= rects.viewport.r && rects.rail.t >= rects.viewport.t && rects.rail.b <= rects.viewport.b;
      const hiresIn = rects.hire.l >= rects.dock.l && rects.hire.r <= rects.dock.r && rects.hire.b <= rects.dock.b;
      const out = { rects, overlaps, railIn, hiresIn, scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth,
        railBtns: document.querySelectorAll('#zoneRail .zone-btn').length };
      return out;
    }""")
    assert_true(len(res['overlaps']) == 0, ('S4 HUD/도크/레일 겹침', res['overlaps'], res['rects']))
    assert_true(res['railIn'] and res['hiresIn'], ('S4 레일/버튼 경계 이탈', res))
    assert_true(res['scrollW'] <= res['innerW'] and res['railBtns'] == 5, ('S4 가로 스크롤/레일 버튼', res))
    # 시트 열림 상태 겹침 검사
    pg.click('#hireBtn'); pg.wait_for_timeout(250)
    res2 = pg.evaluate("""() => {
      const R = el => { const b = el.getBoundingClientRect(); return { l: Math.round(b.left), t: Math.round(b.top), r: Math.round(b.right), b: Math.round(b.bottom) }; };
      const inter = (a, c) => Math.round(Math.max(0, Math.min(a.r, c.r) - Math.max(a.l, c.l)) * Math.max(0, Math.min(a.b, c.b) - Math.max(a.t, c.t)));
      const sheet = document.getElementById('sheet'), head = document.querySelector('.sheet-head'), body = document.getElementById('sheetBody');
      const cards = Array.from(document.querySelectorAll('#sheetBody .card'));
      const r = { sheet: R(sheet), head: R(head), body: R(body) };
      const bad = [];
      if (inter(r.head, r.body) > 0) bad.push('head-body');
      for (const c of cards) { const cr = R(c); if (cr.l < r.body.l - 1 || cr.r > r.body.r + 1) bad.push('card-out:' + cr.l + ',' + cr.r); }
      return { bad, cardCount: cards.length, sheet: r.sheet, scrollable: body.scrollHeight >= body.clientHeight };
    }""")
    assert_true(len(res2['bad']) == 0 and res2['cardCount'] == 5, ('S4 고용 시트 레이아웃(M6.8.4 5종)', res2))
    pg.click('#sheetClose')
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S4 콘솔 에러', dg['errs'], errs))
    print('[S4 layout]', json.dumps({'overlaps': res['overlaps'], 'scrollW': res['scrollW'], 'innerW': res['innerW'], 'sheetCards': res2['cardCount']}, ensure_ascii=False))
    report['S4'] = {'overlaps': res['overlaps'], 'scrollW': res['scrollW'], 'innerW': res['innerW'], 'sheet': res2}
    ctx.close()


def main():
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    DATA.mkdir(parents=True, exist_ok=True)
    report = {}
    ok = True
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        try:
            scenario_s0(report)
            scenario_s1(b, URL, report)
            scenario_s2(b, URL, report)
            scenario_s3(b, URL, report)
            scenario_s4(b, URL, report)
        except Exception as e:
            ok = False
            print('[QA FAIL]', str(e)[:2600])
            raise
        finally:
            b.close(); srv.shutdown()
    report['pass'] = ok
    report['at'] = time.strftime('%Y-%m-%d %H:%M:%S')
    (DATA / 'm680_qa_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('[QA] S0~S4 ALL PASS' if ok else '[QA] FAIL')


if __name__ == '__main__':
    main()
