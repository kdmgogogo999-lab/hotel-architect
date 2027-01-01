#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.8.1 QA — 「나홀로 도시 키우기」 city_v2 (Factory 회사 타이쿤 레퍼런스: 제품 티어 즉시 교체 · 컨베이어 · 출고 창고)

  S0  정적: BUILD=M6.8.1 · 구역별 제품 티어(로봇 4단계 + 4구역 3단계) · 창고/원터치 출고 토큰 · city.v1.* 전용
      · 빌드 격리(호텔 산출물 md5 가 빌드 전후로 무변경) · dist 1.2MB 미만
  S1  부팅: 콘솔 에러 0 · 초기 공장(복도 9 · 공정실 1 · 작업자 2) · 티어 0 박스가 컨베이어를 따라 이동
      · 완성 박스가 출고 창고에 적재(whN↑ · whVal↑) · 자동 트럭 출고(잔액 증가 · 재고 0)
  S2  공정실 탭 → [생산 제품 교체] 모달: 티어 0→1 즉시 교체(대기 없음, 1.5초 내 반영) · 수익 배수 ×1.8 즉시 상승
      · 잔액 차감 15,000 · 모달 ✅ 생산 중 이동 · HUD 원/분 ×1.8 · 대기 상자 색 즉시 변경 · 잔액 부족 거부
      · 스크린샷 screenshots/m681_product_tier_switch_modal.png
  S3  출고 창고: 2개 공정실(티어 2·3) + 로봇/엔지니어 → 컨베이어 가속 · 티어별 박스(금/마젠타) 흐름
      · 창고 적재 → 80% 노랑 배지 → 만적 100% 빨강 배지 + 도크 대기(hold) → [🚚 지금 출고] 원터치 대량 정산
      · 잔액 증가 · 재고 0 리셋 · 트럭/버스트 연출 · 창고 확장(용량 20→30, -30,000) · 자동 트럭
      · 스크린샷 screenshots/m681_factory_conveyor_and_warehouse.png
  S4  reload 후 티어·창고·잔액 보존 · M6.8.0 구 세이브 호환(티어 0 · 창고 기본값 자동 보정) · 384×824 겹침 0건 · 콘솔 에러 0
"""
import os, sys, re, json, hashlib, subprocess, threading, http.server, socketserver, functools, time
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
BUILD = re.search(r"^BUILD = '([^']+)'", (CITY / 'build_city.py').read_text(encoding='utf-8'), re.M).group(1)   # M6.8.2+ 회귀 시 현재 빌드 태그를 따라간다
HOTEL_INDEX = Path('/workspace/mini-apps/hotel-tycoon/index.html')
HOTEL_INDEX_MD5_AT_M680 = '004ee311cca3013897b428d2179f6445'   # M6.8.0 작업 시점 기준(호텔 M6.7.1 배포본)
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


def new_page(b, w=384, h=824, init_ls=None, clear_ls=False):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    if init_ls is not None or clear_ls:
        seed = "(function(){ try { if (sessionStorage.getItem('__m681_seeded')) return; sessionStorage.setItem('__m681_seeded','1'); " + \
               ("localStorage.clear();" if clear_ls else "") + \
               "var d = " + json.dumps(init_ls or {}) + "; for (var k in d) localStorage.setItem(k, d[k]); } catch(e){} })();"
        ctx.add_init_script(seed)
    return ctx, pg, errs


def boot(pg, URL):
    pg.goto(URL, wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true", timeout=8000)
    pg.wait_for_timeout(700)


def stats(pg):
    return pg.evaluate("() => __CITY680__.stats()")


def diag(pg):
    return pg.evaluate("() => ({ diag: __CITY680__.diag, counters: __CITY680__.counters(), errs: __CITY680__.diag.errors.slice() })")


def tokens(pg, zi=0):
    return pg.evaluate("(zi) => __CITY680__.state().zones[zi].tokens.map(t => ({ id: t.id, state: t.state, tier: t.tier, x: +t.x.toFixed(2), y: +t.y.toFixed(2), roomUid: t.roomUid, dest: t.dest, paid: t.paid }))", zi)


def hud_per_min(pg):
    txt = pg.evaluate("() => document.getElementById('hudStat').innerText")
    m = re.search(r'약 \+([\d,]+)원/분', txt)
    return (int(m.group(1).replace(',', '')) if m else None), txt


def click_room(pg, uid):
    pt = pg.evaluate("(u) => __CITY680__.roomScreen(u)", uid)
    assert_true(pt is not None, ('roomScreen null', uid))
    pg.mouse.click(pt['x'], pt['y'])
    pg.wait_for_timeout(280)


# =============================================================================
# S0 — 정적 + 빌드 격리
# =============================================================================
def scenario_s0(report):
    html = (DIST / 'index.html').read_text(encoding='utf-8')
    js = (CITY / 'src' / 'city_m680.js').read_text(encoding='utf-8')
    bld = (CITY / 'build_city.py').read_text(encoding='utf-8')
    tier_names = ['장난감 모듈', '센서 키트', '가정용 미니봇', '프리미엄 AI 로봇',
                  '미니 앱', '클라우드', 'AI 모델',
                  '소포', '컨테이너', '대형 선적',
                  '인디 게임', '모바일 게임', 'AAA 타이틀',
                  '적금', '펀드', '프라이빗뱅킹']
    tier_costs = ['15000', '50000', '150000', '20000', '60000', '25000', '75000', '30000', '90000', '35000', '120000']
    chk = {
        'dist_exists': (DIST / 'index.html').exists(),
        'size_ok': (DIST / 'index.html').stat().st_size < 1.2 * 1024 * 1024,
        'build_tag': ('data-build="%s"' % BUILD) in html and ('data-build-end="%s"' % BUILD) in html and ("'%s'" % BUILD) in js and ("BUILD = '%s'" % BUILD) in bld,
        'tier_names_all_zones': all(t in js for t in tier_names),
        'tier_muls': ('mul: 1.8' in js and 'mul: 3.0' in js and 'mul: 5.0' in js and 'mul: 2.0' in js and 'mul: 3.5' in js),
        'tier_costs': all(('cost: ' + c) in js for c in tier_costs),
        'tier_switch_ui': all(t in js for t in ['생산 제품 교체', '즉시 교체', 'data-act="tier"', 'switchTier']),
        'warehouse': all(t in js for t in ['출고 창고', 'WH_BASE_CAP = 20', 'whCapOf', 'settleTruck', 'unloadToken', 'tickZoneWh', 'WH_WARN_FRAC = 0.8', 'function whTruckState']),
        'warehouse_ui': all(t in html for t in ['id="whBar"', 'id="whFill"', 'id="whN"', 'id="whTruck"', 'id="whTruckTxt"', 'id="whTruckBar"']) and ('whShip' not in html) and ('지금 출고' not in html),
        'wh_css': all(t in html for t in ['.wh-bar', '.wh-truck', '.wh-truck-track', '.tier-card', '.tier-sec']),
        'save_ns': ("'city.v1.state'" in js and "'city.v1.rejected_raw'" in js and "'solo-city'" in js and 'SAVE_VERSION = 1' in js),
        'no_hotel_keys': ('ha_save' not in js and "'hotel." not in js),
        'atlas_placeholder_replaced': '/*__M671_ATLAS__*/null' not in html and '/*__M671_ALIVE__*/null' not in html and html.count('data:image/webp;base64,') >= 2,
    }
    # 빌드 격리: build_city.py 재실행 전후로 호텔 산출물 md5 무변경 + dist 결정적 동일
    guard = [HOTEL_INDEX, PROJ / 'data' / 'expert_90_rubric.md']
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
    hotel_md5_now = md5(HOTEL_INDEX) if HOTEL_INDEX.exists() else None
    note = None
    if hotel_md5_now != HOTEL_INDEX_MD5_AT_M680:
        note = '호텔 배포본이 M6.8.0 기준 md5(%s)에서 바뀜 → 동시 진행 중인 M6.7.2 호텔 작업의 재배포로 판단(빌드 격리로 city_v2 무관 확인)' % HOTEL_INDEX_MD5_AT_M680[:8]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'bytes': (DIST / 'index.html').stat().st_size,
                                     'hotel_md5_now': hotel_md5_now, 'hotel_md5_at_m680': HOTEL_INDEX_MD5_AT_M680, 'note': note}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {**chk, 'bytes': (DIST / 'index.html').stat().st_size, 'hotel_md5_now': hotel_md5_now,
                    'hotel_md5_at_m680': HOTEL_INDEX_MD5_AT_M680, 'note': note}


# =============================================================================
# S1 — 부팅 · 초기 공장 · 티어 0 박스 이동 · 창고 적재 · 자동 트럭
# =============================================================================
def scenario_s1(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    st = stats(pg); dg = diag(pg)
    assert_true(st['rooms'] == 1 and st['corridor'] == 9 and st['staff'] == 2, ('S1 초기 상태 불일치', st))
    assert_true(st['whN'] == 0 and st['whCap'] == 20 and st['whLv'] == 1, ('S1 창고 초기값', st))
    assert_true(pg.evaluate("() => __CITY680__.roomInfo('r1').tier") == 0, ('S1 초기 티어 0',))
    assert_true(dg['counters']['atlasReady'] and dg['counters']['aliveReady'] and dg['counters']['atlasErr'] == 0, ('S1 아틀라스 로드 실패', dg))
    assert_true(dg['counters']['sprDrawn'] > 0 and dg['counters']['aliveDrawn'] > 0, ('S1 스프라이트 0', dg))
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S1 부팅 에러', dg['errs'], errs))
    # 캔버스 애니메이션
    h1 = pg.evaluate("() => document.getElementById('cityCanvas').toDataURL().length + ':' + document.getElementById('cityCanvas').toDataURL().slice(-64)")
    pg.wait_for_timeout(450)
    h2 = pg.evaluate("() => document.getElementById('cityCanvas').toDataURL().length + ':' + document.getElementById('cityCanvas').toDataURL().slice(-64)")
    assert_true(h1 != h2, ('S1 캔버스 정지',))

    # 티어 0 박스가 컨베이어를 따라 실제로 이동
    moved = None; t0 = time.time()
    while time.time() - t0 < 8:
        a = tokens(pg)
        pg.wait_for_timeout(450)
        b2 = tokens(pg)
        am = {t['id']: t for t in a}
        for t in b2:
            if t['id'] in am and t['state'] == 'move' and am[t['id']]['state'] == 'move':
                d = abs(t['x'] - am[t['id']]['x']) + abs(t['y'] - am[t['id']]['y'])
                if d > 0.25 and t['tier'] == 0:
                    moved = {'id': t['id'], 'from': am[t['id']], 'to': t, 'd': round(d, 2)}
                    break
        if moved:
            break
    assert_true(moved is not None, ('S1 티어 0 박스 이동 없음', tokens(pg)))

    # 창고 적재(whN↑ · whVal↑) — 잔액은 출고 전까지 그대로
    cash0 = st['cash']; loaded = None; t0 = time.time()
    while time.time() - t0 < 25:
        pg.wait_for_timeout(400)
        s = stats(pg)
        if s['whN'] >= 2:
            loaded = s; break
    assert_true(loaded is not None, ('S1 25초 안에 창고 적재 없음', stats(pg)))
    assert_true(loaded['whVal'] >= 900 and loaded['cash'] == cash0, ('S1 적재 가치/잔액 이상', loaded, cash0))
    wh_before = pg.evaluate("() => __CITY680__.whInfo()")

    # 자동 트럭: 자동 트럭 주기(75초)를 짧게 당겨 사용자 입력 없이 자동 출고 확인
    pg.evaluate("() => __CITY680__.debugSetAutoT(0.4)")
    # M6.8.4: 자동 트럭은 도착→운송직원 상차→출발 사이클을 거쳐 정산된다(최대 15초 대기)
    # M6.8.5: 트럭 사이클이 길어져(도착 1.55s + 상차 + 출발 1.85s) 그 사이 창고가 다시 찬다 — '빈 창고' 대신 '출고 건수 증가 + 입금'으로 판정
    shipped0 = st['shipped']
    t_a = time.time(); s_auto = stats(pg)
    while time.time() - t_a < 20:
        pg.wait_for_timeout(300)
        s_auto = stats(pg)
        if s_auto['shipped'] >= shipped0 + 2 and s_auto['cash'] >= cash0 + wh_before['val']:
            break
    assert_true(s_auto['shipped'] >= shipped0 + 2, ('S1 자동 트럭 출고 실패', wh_before, s_auto))
    assert_true(s_auto['cash'] >= cash0 + wh_before['val'], ('S1 자동 트럭 입금 실패', wh_before, s_auto))
    assert_true(pg.evaluate("() => __CITY680__.truckCount()") >= 1, ('S1 트럭 이펙트 없음',))
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S1 실행 에러', dg['errs'], errs))
    print('[S1 boot]', json.dumps({'moved': moved, 'loaded': {'whN': loaded['whN'], 'whVal': loaded['whVal']},
                                   'auto_ship': {'shipped': s_auto['shipped'], 'cash': s_auto['cash']}}, ensure_ascii=False))
    report['S1'] = {'moved': moved, 'loaded': loaded, 'auto_ship': s_auto, 'counters': dg['counters'], 'errs': errs}
    ctx.close()


# =============================================================================
# S2 — 공정실 탭 → [생산 제품 교체] 티어 0→1 즉시 교체 + 수익 배수 + 스크린샷
# =============================================================================
def scenario_s2(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    pg.evaluate("() => __CITY680__.debugSetCash(500000)")
    # 작업자·로봇이 1호기에 배정되어 처리 속도가 기준값(0.42건/초)에 이를 때까지 대기
    pg.wait_for_function("() => document.getElementById('hudStat').innerText.indexOf('11,250') >= 0", timeout=8000)
    pg.wait_for_timeout(300)
    permin0, hud0 = hud_per_min(pg)
    c0 = stats(pg)['cash']

    click_room(pg, 'r1')
    assert_true(pg.evaluate("() => !document.getElementById('sheetBg').hidden"), ('S2 공정실 모달 안 열림',))
    title = pg.evaluate("() => document.getElementById('sheetTitle').innerText")
    assert_true('조립 라인' in title, ('S2 모달 제목', title))
    body_txt = pg.evaluate("() => document.getElementById('sheetBody').innerText")
    assert_true('생산 제품 교체' in body_txt, ('S2 [생산 제품 교체] 섹션 없음', body_txt[:200]))
    cards = pg.evaluate("""() => Array.from(document.querySelectorAll('#sheetBody [data-act=tier]')).map(b => ({
        tier: b.getAttribute('data-tier'), on: b.classList.contains('on'), disabled: b.disabled, text: b.innerText.replace(/\\n/g, ' ') }))""")
    assert_true(len(cards) == 4, ('S2 로봇공장 티어 카드 4장', cards))
    assert_true('장난감 모듈' in cards[0]['text'] and '센서 키트' in cards[1]['text'] and '가정용 미니봇' in cards[2]['text'] and '프리미엄 AI 로봇' in cards[3]['text'], ('S2 티어 카드 내용', cards))
    assert_true(cards[0]['on'] and cards[0]['disabled'] and '15,000' in cards[1]['text'] and '×1.8' in cards[1]['text'], ('S2 티어 0 활성/비용 표기', cards))
    ri0 = pg.evaluate("() => __CITY680__.roomInfo('r1')")
    assert_true(ri0['per'] == 450 and ri0['tier'] == 0 and ri0['tierMul'] == 1.0, ('S2 교체 전 수익', ri0))

    # 티어 0→1 교체: 즉시(대기 없음) 반영
    t_click = time.time()
    pg.click('#sheetBody [data-act="tier"][data-tier="1"]')
    pg.wait_for_function("() => __CITY680__.roomInfo('r1').tier === 1", timeout=1500)
    dt_switch = time.time() - t_click
    pg.wait_for_timeout(120)
    ri1 = pg.evaluate("() => __CITY680__.roomInfo('r1')")
    assert_true(dt_switch < 1.5, ('S2 즉시 교체 아님', dt_switch))
    assert_true(ri1['tier'] == 1 and ri1['tierName'] == '센서 키트' and ri1['tierMul'] == 1.8 and ri1['per'] == 810, ('S2 티어 1 반영/배수', ri1))
    c1 = stats(pg)['cash']
    assert_true(abs((c0 - c1) - 15000) <= 10, ('S2 교체비 15,000 차감', c0, c1))
    body2 = pg.evaluate("() => document.getElementById('sheetBody').innerText")
    assert_true('센서 키트 ×1.8' in body2 and '+810원/건' in body2, ('S2 모달 즉시 갱신', body2[:300]))
    assert_true('분당 생산량' in body2 and '약 +20,250원/분' in body2, ('S2 분당 생산량 즉시 갱신', body2[:300]))
    cards2 = pg.evaluate("""() => Array.from(document.querySelectorAll('#sheetBody [data-act=tier]')).map(b => ({ tier: b.getAttribute('data-tier'), on: b.classList.contains('on'), disabled: b.disabled, text: b.innerText.replace(/\\n/g, ' ') }))""")
    assert_true(cards2[1]['on'] and cards2[1]['disabled'] and not cards2[0]['disabled'], ('S2 활성 카드 이동', cards2))
    assert_true('현재보다 +' in cards2[2]['text'] and '원/분' in cards2[2]['text'], ('S2 티어별 분당 생산량/차이 표기', cards2))
    # 대기 없음: 교체 후에도 처리·대기열은 그대로 돌고 있고, 카운트다운 대기 UI가 없다
    assert_true(('남은 시간' not in body2) and ('초 후' not in body2), ('S2 대기 타이머 UI 존재', body2[:200]))
    pg.wait_for_timeout(350)
    permin1, hud1 = hud_per_min(pg)
    ratio = (permin1 / permin0) if permin0 else 0
    assert_true(abs(ratio - 1.8) <= 0.06, ('S2 HUD 원/분 ×1.8', permin0, permin1, hud1))

    # 대기 중·작업 중 상자가 새 티어로 즉시 바뀜
    tok_ok = False; t0 = time.time()
    while time.time() - t0 < 8:
        pg.wait_for_timeout(300)
        tk = [t for t in tokens(pg) if t['roomUid'] == 'r1' and t['state'] in ('queue', 'process', 'move')]
        if tk and all(t['tier'] == 1 for t in tk):
            tok_ok = True; break
    assert_true(tok_ok, ('S2 대기/작업 상자 티어 즉시 변경 안 됨', tokens(pg)))

    # 잔액 부족 땐 교체 거부
    pg.evaluate("() => __CITY680__.debugSetCash(1000)")
    pg.click('#sheetBody [data-act="tier"][data-tier="3"]'); pg.wait_for_timeout(200)
    assert_true(pg.evaluate("() => __CITY680__.roomInfo('r1').tier") == 1, ('S2 잔액 부족인데 교체됨',))
    assert_true(stats(pg)['cash'] == 1000, ('S2 잔액 부족 차감', stats(pg)['cash']))

    # 스크린샷용: 보기 좋은 잔액으로 되돌리고 모달 재렌더
    pg.evaluate("() => { __CITY680__.debugSetCash(243900); __CITY680__.openRoomModal('r1'); }")
    pg.wait_for_timeout(350)
    SHOTS.mkdir(parents=True, exist_ok=True)
    shot = SHOTS / 'm681_product_tier_switch_modal.png'
    pg.screenshot(path=str(shot))
    pg.click('#sheetClose'); pg.wait_for_timeout(200)
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S2 실행 에러', dg['errs'], errs))
    print('[S2 tier]', json.dumps({'switch_sec': round(dt_switch, 3), 'per_before': ri0['per'], 'per_after': ri1['per'],
                                   'permin_before': permin0, 'permin_after': permin1, 'cash_after': c1}, ensure_ascii=False))
    report['S2'] = {'shot': str(shot), 'switch_sec': round(dt_switch, 3), 'room_before': ri0, 'room_after': ri1,
                    'permin_before': permin0, 'permin_after': permin1, 'cash_after': c1, 'cards': cards2, 'errs': errs}
    ctx.close()


# =============================================================================
# S3 — 컨베이어 티어 박스 · 창고 적재(80% 노랑 → 만적 빨강) · 원터치 대량 정산 · 확장 · 스크린샷
# =============================================================================
def scenario_s3(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    pg.evaluate("() => __CITY680__.debugSetCash(1000000)")
    # 2번째 공정실(로봇 암실) 건설 — 훅으로
    slots = pg.evaluate("() => __CITY680__.slotList()")['room']
    assert_true(pg.evaluate("(k) => __CITY680__.buildRoom(k, 'arm')", slots[0]['key']), ('S3 로봇 암실 건설', slots[:2]))
    pg.wait_for_timeout(200)
    rooms = pg.evaluate("() => __CITY680__.state().zones[0].rooms.map(r => r.uid)")
    assert_true(len(rooms) == 2, ('S3 공정실 2개', rooms))
    r1, r2 = rooms[0], rooms[1]
    pg.evaluate("() => __CITY680__.setCam({ gx: 4.8, gz: 5.5, ppu: 50 })")   # 공정실 2개+컨베이어+창고가 한 화면에 꽉 차게
    pg.wait_for_timeout(500)
    # 직원 4명 추가(엔지니어 1 + 미니로봇 3) → 벨트 가속
    belt0 = stats(pg)['belt']
    for k in ['engineer', 'robot', 'robot', 'robot']:
        assert_true(pg.evaluate("(k) => __CITY680__.hire(k)", k), ('S3 고용', k))
    belt1 = stats(pg)['belt']
    assert_true(stats(pg)['staff'] == 6 and belt1 > belt0 + 0.1, ('S3 벨트 가속', belt0, belt1))
    # 티어 교체: r1 → 2(가정용 미니봇 ×3.0, 50,000), r2 → 3(프리미엄 AI 로봇 ×5.0, 150,000)
    c_before = stats(pg)['cash']
    assert_true(pg.evaluate("(u) => __CITY680__.switchTier(u, 2)", r1), ('S3 r1 티어2',))
    assert_true(pg.evaluate("(u) => __CITY680__.switchTier(u, 3)", r2), ('S3 r2 티어3',))
    ri1 = pg.evaluate("(u) => __CITY680__.roomInfo(u)", r1)
    ri2 = pg.evaluate("(u) => __CITY680__.roomInfo(u)", r2)
    assert_true(ri1['per'] == 1350 and ri1['tier'] == 2, ('S3 r1 수익 ×3.0', ri1))
    assert_true(ri2['per'] == 5250 and ri2['tier'] == 3, ('S3 r2 수익 ×5.0', ri2))
    cash_after_tiers = stats(pg)['cash']
    assert_true(abs((c_before - cash_after_tiers) - 200000) <= 10, ('S3 티어 교체비 합 200,000', c_before, cash_after_tiers))
    belt2 = stats(pg)['belt']
    assert_true(belt2 > belt1 + 0.1, ('S3 티어 상승 → 벨트 추가 가속', belt1, belt2))
    # switchTier 훅이 상세 모달을 다시 그리므로 닫는다 (실제 플레이에선 유저가 ✕ 탭)
    pg.click('#sheetClose'); pg.wait_for_timeout(150)
    assert_true(pg.evaluate("() => document.getElementById('sheetBg').hidden"), ('S3 모달 닫힘',))

    # 자동 트럭 시계를 리셋해 두고, 20개 박스를 한꺼번에 투입(실제 파이프라인으로 처리·적재)
    pg.evaluate("() => __CITY680__.debugSetAutoT(75)")
    spawned = pg.evaluate("() => __CITY680__.debugSpawnBurst(20)")
    assert_true(spawned >= 20, ('S3 박스 20개 투입', spawned))
    shot_done = False; saw_warn = False; shot = SHOTS / 'm681_factory_conveyor_and_warehouse.png'
    SHOTS.mkdir(parents=True, exist_ok=True)
    t0 = time.time(); full = None
    while time.time() - t0 < 120:
        pg.wait_for_timeout(350)
        s = stats(pg)
        cls = pg.evaluate("() => document.getElementById('whBar').className")
        if 'warn' in cls: saw_warn = True
        if not shot_done and s['whN'] >= 15 and 0.8 <= s['whN'] / s['whCap'] < 1.0:
            mv = pg.evaluate("() => __CITY680__.state().zones[0].tokens.filter(t => t.state === 'move').length")
            if mv >= 2 or s['whN'] >= 19:
                pg.screenshot(path=str(shot)); shot_done = True
                report['_shot_state'] = {'whN': s['whN'], 'whVal': s['whVal'], 'whBar': cls, 'moving': mv}
        if s['whN'] >= s['whCap']:
            full = (s, cls); break
    assert_true(full is not None, ('S3 창고 만적(20/20) 도달 실패', stats(pg)))
    assert_true(saw_warn, ('S3 80% 노랑 배지 미관찰',))
    s_full, cls_full = full
    pg.wait_for_timeout(350)   # renderHUD(250ms 주기)가 만적 배지 클래스를 그리게
    cls_full = pg.evaluate("() => document.getElementById('whBar').className")
    assert_true('bad' in cls_full and 'warn' in cls_full, ('S3 만적 빨강 배지', cls_full))
    assert_true(pg.evaluate("() => document.getElementById('whN').innerText") == '20/20', ('S3 게이지 20/20 텍스트',))
    # 만적 → 다음 박스는 도크 앞에서 대기(hold)하고 잔액은 아직 그대로
    util = None; t_h = time.time()
    while time.time() - t_h < 8:
        pg.wait_for_timeout(300)
        u = pg.evaluate("""() => { const s = __CITY680__.stats(); const st = __CITY680__.state().zones[0];
            return { hold: st.tokens.filter(t => t.state === 'hold').length, move: st.tokens.filter(t => t.state === 'move').length,
                     cash: s.cash, whVal: s.whVal, shipped: s.shipped, whN: s.whN }; }""")
        if u['hold'] >= 1:
            util = u; break
    assert_true(util is not None and util['whN'] == 20, ('S3 만적 시 도크 대기(hold) 박스 없음', util))
    pg.screenshot(path=str(shot)) if not shot_done else None
    if not shot_done:
        report['_shot_state'] = {'whN': s_full['whN'], 'whVal': s_full['whVal'], 'whBar': cls_full}

    # M6.8.9: 수동 [지금 출고] 버튼 없음 — 자동 트럭이 도착→상차(최대 4박스)→출발하며 자동 정산
    no_manual = pg.evaluate("""() => ({ ship: !!document.getElementById('whShip'), body: document.body.innerText.includes('지금 출고'),
        bar: document.getElementById('whBar').innerText.replace(/\\n/g, ' '), truckCls: document.getElementById('whTruck').className })""")
    assert_true((not no_manual['ship']) and (not no_manual['body']) and no_manual['bar'].find('다음 트럭') >= 0, ('S3 하단 바 수동 버튼 없음·자동 트럭 상태', no_manual))
    after = pg.evaluate("""() => {
        const C = __CITY680__; C.debugSetAutoT(0.05);
        const pre = { cash: C.stats().cash, whN: C.stats().whN, whVal: C.stats().whVal, shipped: C.stats().shipped, truck: C.truckCount() };
        const seen = { arrive: false, load: false, ready: false, depart: false }; let barAt = null, clsAt = null;
        for (let i = 0; i < 1600; i++) {
          C.debugTick(0.05, 1); const t = C.truckInfo();
          if (t.st === 'arrive') seen.arrive = true; if (t.st === 'load') seen.load = true; if (t.st === 'ready') seen.ready = true;
          if (t.st === 'depart' && t.lastPay > 0) {
            seen.depart = true; barAt = document.getElementById('whBar').innerText.replace(/\\n/g, ' '); clsAt = document.getElementById('whTruck').className; break;
          }
        }
        const s = C.stats(); const t = C.truckInfo();
        return { pre, seen, barAt, clsAt, cash: s.cash, whN: s.whN, shipped: s.shipped, truck: { st: t.st, lastPay: t.lastPay, lastN: t.lastN }, truckFx: C.truckCount() };
    }""")
    assert_true(all(after['seen'].values()), ('S3 자동 트럭 사이클(도착→상차→준비→출발)', after['seen']))
    assert_true(after['truck']['lastN'] == 4 and after['truck']['lastPay'] > 0, ('S3 자동 트럭 최대 4박스 출고', after['truck']))
    assert_true(after['cash'] == after['pre']['cash'] + after['truck']['lastPay'], ('S3 자동 출고 입금 = 실린 박스 가치', after['pre'], after['cash'], after['truck']))
    assert_true(after['pre']['whN'] == 20 and 12 <= after['whN'] <= 20 and after['shipped'] == after['pre']['shipped'] + 4, ('S3 자동 출고 20칸 만적 → 4박스 출고 · 잔여/재적재', after))
    assert_true(after['truckFx'] > after['pre']['truck'], ('S3 출고 트럭/버스트 이펙트', after))
    assert_true(('출발!' in after['barAt']) and ('입금' in after['barAt']) and ('depart' in after['clsAt']), ('S3 출발 상태 바 문구/강조', after['barAt'], after['clsAt']))
    # 창고에 남은 16박스가 계속 쌓임(도크 대기 박스 포함) — 자동 트럭만으로 출고가 이어진다
    pg.evaluate("() => { const C = __CITY680__; for (let i = 0; i < 60; i++) C.debugTick(0.05, 1); }")
    s_after = stats(pg)
    assert_true(s_after['whN'] >= 1, ('S3 출고 후 창고 잔여/재적재', s_after))
    pg.screenshot(path=str(shot)) if not shot_done else None

    # 창고 확장: 도크 탭 → 창고 모달 → 용량 +10칸 (20 → 30)
    ws = pg.evaluate("() => __CITY680__.whScreen()")
    pg.mouse.click(ws['x'], ws['y']); pg.wait_for_timeout(300)
    assert_true(pg.evaluate("() => !document.getElementById('sheetBg').hidden"), ('S3 도크 탭 창고 모달',))
    wt = pg.evaluate("() => document.getElementById('sheetTitle').innerText")
    assert_true('출고 창고' in wt, ('S3 창고 모달 제목', wt))
    wtxt = pg.evaluate("() => document.getElementById('sheetBody').innerText")
    assert_true('적재량' in wtxt and '용량 +10칸' in wtxt and '30,000' in wtxt, ('S3 창고 모달 내용', wtxt[:300]))
    cw0 = stats(pg)['cash']; wl0 = pg.evaluate("() => __CITY680__.whInfo().lv")
    pg.click('#sheetBody [data-act="whUp"]'); pg.wait_for_timeout(300)
    w1 = pg.evaluate("() => __CITY680__.whInfo()")
    assert_true(w1['lv'] == wl0 + 1 and w1['cap'] == 30, ('S3 창고 확장 20→30', w1))
    assert_true(abs((cw0 - stats(pg)['cash']) - 30000) <= 10, ('S3 창고 확장비 30,000', cw0, stats(pg)['cash']))
    pg.click('#sheetClose'); pg.wait_for_timeout(150)

    # 자동 트럭: 주기를 짧게 당기면 사용자 입력 없이 자동 출고
    w2 = pg.evaluate("() => __CITY680__.whInfo()")
    c2 = stats(pg)['cash']; sh2 = stats(pg)['shipped']
    if w2['n'] == 0:
        pg.evaluate("() => __CITY680__.debugSetWh(2, 2700)")
        w2 = pg.evaluate("() => __CITY680__.whInfo()"); c2 = stats(pg)['cash']; sh2 = stats(pg)['shipped']
    pg.evaluate("() => __CITY680__.debugSetAutoT(0.4)")
    # M6.8.9: 자동 트럭 사이클(도착→상차 최대 4박스→출발 정산) 1회 완료를 최대 20초 대기 — 수동 출고 없음
    t_a2 = time.time(); s3 = stats(pg); trip = None
    while time.time() - t_a2 < 20:
        pg.wait_for_timeout(300)
        s3 = stats(pg); ti = pg.evaluate("() => __CITY680__.truckInfo()")
        if s3['cash'] > c2 and s3['shipped'] > sh2 and ti['lastPay'] > 0 and s3['cash'] >= c2 + ti['lastPay']:
            trip = ti; break
    assert_true(trip is not None and 1 <= trip['lastN'] <= 4 and s3['shipped'] >= sh2 + trip['lastN'] and s3['cash'] >= c2 + trip['lastPay'], ('S3 자동 트럭 1회 출고 정산', w2, s3, trip))
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S3 실행 에러', dg['errs'], errs))
    print('[S3 warehouse]', json.dumps({'shot': str(shot), 'shot_state': report.get('_shot_state'), 'belt': [belt0, belt1, belt2],
                                        'ship': {'preWh': after['pre']['whN'], 'tripN': after['truck']['lastN'], 'pay': after['truck']['lastPay'], 'cash': after['cash']},
                                        'wh_after_up': w1}, ensure_ascii=False))
    report['S3'] = {'shot': str(shot), 'shot_state': report.pop('_shot_state', None), 'belt': [belt0, belt1, belt2],
                    'rooms': {'r1': ri1, 'r2': ri2}, 'ship': {'preWh': after['pre']['whN'], 'tripN': after['truck']['lastN'], 'pay': after['truck']['lastPay'], 'cash_before': after['pre']['cash'], 'cash_after': after['cash']},
                    'full_badge_class': cls_full, 'hold_at_full': util['hold'], 'wh_after_up': w1, 'errs': errs}
    ctx.close()


# =============================================================================
# S4 — reload 보존 · M6.8.0 구 세이브 호환 · 384×824 겹침 0 · 콘솔 에러 0
# =============================================================================
def scenario_s4(b, URL, report):
    # 4-1) 정상 세이브 → reload 후 티어·창고·잔액 보존
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    pg.evaluate("() => __CITY680__.debugSetCash(300000)")
    assert_true(pg.evaluate("() => __CITY680__.switchTier('r1', 1)"), ('S4 티어 교체',))
    pg.evaluate("() => __CITY680__.debugSetWh(4, 3240)")
    assert_true(pg.evaluate("() => __CITY680__.upgradeWh()"), ('S4 창고 확장',))
    pg.evaluate("() => __CITY680__.saveNow()")
    before = pg.evaluate("() => ({ stats: __CITY680__.stats(), room: __CITY680__.roomInfo('r1'), wh: __CITY680__.whInfo() })")
    saved = pg.evaluate("() => JSON.parse(localStorage.getItem('city.v1.state'))")
    keys = pg.evaluate("() => Object.keys(localStorage)")
    assert_true(set(keys) == {'city.v1.state'}, ('S4 저장 키는 city.v1.state 만', keys))
    assert_true(saved['gameId'] == 'solo-city' and saved['saveVersion'] == 1, ('S4 저장 메타', saved.get('gameId'), saved.get('saveVersion')))
    assert_true(saved['zones'][0]['rooms'][0].get('tier') == 1 and saved['zones'][0].get('wh', {}).get('lv') == 2, ('S4 저장 필드 tier/wh', saved['zones'][0].get('wh'), saved['zones'][0]['rooms'][0].get('tier')))
    pg.reload(wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true")
    pg.wait_for_timeout(400)
    after = pg.evaluate("() => ({ stats: __CITY680__.stats(), room: __CITY680__.roomInfo('r1'), wh: __CITY680__.whInfo(), rejected: __CITY680__.diag.rejected })")
    assert_true(after['rejected'] is False, ('S4 reload 거부',))
    assert_true(after['room']['tier'] == 1 and after['room']['tierMul'] == 1.8 and after['room']['per'] == 810, ('S4 reload 후 티어 보존', before['room'], after['room']))
    assert_true(after['wh']['lv'] == 2 and after['wh']['cap'] == 30 and after['wh']['n'] >= before['wh']['n'] and after['wh']['val'] >= before['wh']['val'], ('S4 reload 후 창고 보존', before['wh'], after['wh']))
    assert_true(abs(after['stats']['cash'] - before['stats']['cash']) < 50, ('S4 reload 후 잔액 보존', before['stats']['cash'], after['stats']['cash']))
    assert_true(after['stats']['rooms'] == 1 and after['stats']['corridor'] == 9 and after['stats']['staff'] == 2, ('S4 reload 후 배치', after['stats']))
    ctx.close()

    # 4-2) M6.8.0 구 세이브(티어·창고 필드 없음) 호환 → 기본 티어 0 · 창고 stock 0/cap 20 자동 보정
    old = {
        "gameId": "solo-city", "saveVersion": 1, "cash": 123450, "cur": 0, "seq": 9, "savedAt": 1,
        "zones": [
            {"unlocked": True, "corridor": [[3, 6], [4, 6], [5, 6], [6, 6], [7, 6], [8, 6], [9, 6], [10, 6], [11, 6]],
             "dock": {"x": 2, "y": 6, "nx": 3, "ny": 6},
             "rooms": [{"uid": "r1", "defId": "line", "bx": 5, "by": 4, "doorSide": "S", "lv": 2, "order": 1, "done": 7, "tag": "1호기"}],
             "staff": [{"uid": "s1", "kind": "worker", "x": 5.5, "y": 6.5}, {"uid": "s2", "kind": "robot", "x": 6.5, "y": 6.5}],
             "tokens": [{"id": "tk1", "uid": "t3", "roomUid": "r1", "state": "move", "prog": 0, "paid": 0, "x": 4.5, "y": 6.5, "dest": "room"}],
             "shipped": 12, "earned": 5400, "spawnT": 1.0},
            {"unlocked": False, "corridor": [], "dock": None, "rooms": [], "staff": [], "tokens": [], "shipped": 0, "earned": 0, "spawnT": 1.0},
            {"unlocked": False, "corridor": [], "dock": None, "rooms": [], "staff": [], "tokens": [], "shipped": 0, "earned": 0, "spawnT": 1.0},
            {"unlocked": False, "corridor": [], "dock": None, "rooms": [], "staff": [], "tokens": [], "shipped": 0, "earned": 0, "spawnT": 1.0},
            {"unlocked": False, "corridor": [], "dock": None, "rooms": [], "staff": [], "tokens": [], "shipped": 0, "earned": 0, "spawnT": 1.0}
        ]
    }
    ctx, pg, errs = new_page(b, init_ls={'city.v1.state': json.dumps(old)})
    boot(pg, URL)
    dg = pg.evaluate("() => ({ rejected: __CITY680__.diag.rejected, reason: __CITY680__.diag.rejectReason })")
    old_rej = dg
    st = stats(pg); ri = pg.evaluate("() => __CITY680__.roomInfo('r1')"); wh = pg.evaluate("() => __CITY680__.whInfo()")
    assert_true(dg['rejected'] is False, ('S4 M6.8.0 세이브 거부됨', dg))
    assert_true(st['cash'] == 123450 and st['rooms'] == 1 and st['corridor'] == 9 and st['staff'] == 2 and st['shipped'] == 12, ('S4 M6.8.0 세이브 값 보존', st))
    assert_true(ri['tier'] == 0 and ri['tierMul'] == 1.0 and ri['lv'] == 2 and ri['per'] == 495, ('S4 구 세이브 기본 티어 0', ri))
    assert_true(wh['lv'] == 1 and wh['n'] == 0 and wh['val'] == 0 and wh['cap'] == 20, ('S4 구 세이브 창고 기본 보정', wh))
    # 구 세이브에서도 박스가 흘러 창고에 적재된다
    got = None; t0 = time.time()
    while time.time() - t0 < 15:
        pg.wait_for_timeout(400)
        s = stats(pg)
        if s['whN'] >= 1:
            got = s; break
    assert_true(got is not None, ('S4 구 세이브 진행 후 적재 없음', stats(pg)))
    assert_true(len(diag(pg)['errs']) == 0 and len(errs) == 0, ('S4 구 세이브 콘솔 에러', errs))
    ctx.close()

    # 4-3) 384×824 레이아웃 겹침 0 (HUD · 도크 · 레일 · 창고 바 · 시트)
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    pg.wait_for_timeout(300)
    res = pg.evaluate("""() => {
      const R = el => { const b = el.getBoundingClientRect(); return { l: Math.round(b.left), t: Math.round(b.top), r: Math.round(b.right), b: Math.round(b.bottom) }; };
      const inter = (a, c) => Math.round(Math.max(0, Math.min(a.r, c.r) - Math.max(a.l, c.l)) * Math.max(0, Math.min(a.b, c.b) - Math.max(a.t, c.t)));
      const q = id => document.getElementById(id);
      const els = { hud: q('hud'), viewport: q('viewport'), dock: q('dock'), rail: q('zoneRail'), tools: document.querySelector('.cam-tools'),
                    hire: q('hireBtn'), build: q('buildBtn'), cash: q('hudCash'), stat: q('hudStat'), hint: q('dockHint'),
                    whbar: q('whBar'), whinfo: q('whInfo'), whtruck: q('whTruck') };
      const rects = {}; for (const k in els) rects[k] = R(els[k]);
      const pairs = [['hud','viewport'], ['viewport','dock'], ['rail','hud'], ['rail','dock'], ['hire','build'], ['cash','stat'], ['hint','hire'],
                     ['whinfo','whtruck'], ['whbar','hint'], ['whbar','hire'], ['whbar','build']];
      const overlaps = []; for (const [a, c] of pairs) { const v = inter(rects[a], rects[c]); if (v > 0) overlaps.push([a, c, v]); }
      const inside = (a, c) => rects[a].l >= rects[c].l - 1 && rects[a].r <= rects[c].r + 1 && rects[a].t >= rects[c].t - 1 && rects[a].b <= rects[c].b + 1;
      const out = { rects, overlaps, railIn: inside('rail', 'viewport'), dockBtnsIn: inside('hire', 'dock') && inside('build', 'dock'),
        whInDock: inside('whbar', 'dock') && inside('whinfo', 'whbar') && inside('whtruck', 'whbar'),
        dockInView: rects.dock.b <= 825 && rects.dock.t >= rects.viewport.b - 1,
        scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth, railBtns: document.querySelectorAll('#zoneRail .zone-btn').length,
        vh: rects.viewport.b - rects.viewport.t };
      return out;
    }""")
    assert_true(len(res['overlaps']) == 0, ('S4 겹침', res['overlaps'], res['rects']))
    assert_true(res['railIn'] and res['dockBtnsIn'] and res['whInDock'], ('S4 경계 이탈', res['rects']))
    assert_true(res['scrollW'] <= res['innerW'] and res['railBtns'] == 5 and res['dockInView'], ('S4 스크롤/레일/도크', res))
    assert_true(res['vh'] >= 380, ('S4 뷰포트 높이', res['vh']))
    # 티어 모달 카드가 시트 밖으로 넘치지 않는지
    click_room(pg, 'r1')
    res2 = pg.evaluate("""() => {
      const R = el => { const b = el.getBoundingClientRect(); return { l: Math.round(b.left), t: Math.round(b.top), r: Math.round(b.right), b: Math.round(b.bottom) }; };
      const sheet = R(document.getElementById('sheet')), body = document.getElementById('sheetBody');
      const cards = Array.from(document.querySelectorAll('#sheetBody .tier-card'));
      const bad = [];
      for (const c of cards) { const cr = R(c); if (cr.l < sheet.l - 1 || cr.r > sheet.r + 1 || cr.r > window.innerWidth + 1) bad.push([cr.l, cr.r]); }
      return { bad, count: cards.length, scrollW: body.scrollWidth, clientW: body.clientWidth, sheet: sheet };
    }""")
    assert_true(len(res2['bad']) == 0 and res2['count'] == 4, ('S4 티어 카드 레이아웃', res2))
    assert_true(res2['scrollW'] <= res2['clientW'] + 1, ('S4 시트 가로 스크롤', res2))
    pg.click('#sheetClose'); pg.wait_for_timeout(150)
    # 창고 모달 레이아웃
    pg.click('#whInfo'); pg.wait_for_timeout(250)
    res3 = pg.evaluate("""() => {
      const R = el => { const b = el.getBoundingClientRect(); return { l: Math.round(b.left), t: Math.round(b.top), r: Math.round(b.right), b: Math.round(b.bottom) }; };
      const sheet = R(document.getElementById('sheet'));
      const btns = Array.from(document.querySelectorAll('#sheetBody .btn-row button'));
      const bad = [];
      for (const c of btns) { const cr = R(c); if (cr.l < sheet.l - 1 || cr.r > sheet.r + 1) bad.push([cr.l, cr.r]); if (cr.r - cr.l < 80) bad.push('narrow'); }
      return { bad, btnCount: btns.length, scrollW: document.getElementById('sheetBody').scrollWidth, clientW: document.getElementById('sheetBody').clientWidth };
    }""")
    assert_true(len(res3['bad']) == 0 and res3['btnCount'] == 2 and res3['scrollW'] <= res3['clientW'] + 1, ('S4 창고 모달 레이아웃', res3))
    pg.click('#sheetClose')
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S4 콘솔 에러', dg['errs'], errs))
    print('[S4 save/layout]', json.dumps({'reload_ok': True, 'old_save': {'rejected': old_rej['rejected'], 'room': ri, 'wh': wh, 'loaded': got['whN'] if got else None},
                                          'overlaps': res['overlaps'], 'vh': res['vh'], 'tier_cards': res2['count'], 'wh_btns': res3['btnCount']}, ensure_ascii=False))
    report['S4'] = {'reload_before': before, 'reload_after': after, 'old_save': {'room': ri, 'wh': wh, 'stats': st},
                    'overlaps': res['overlaps'], 'vh': res['vh'], 'scrollW': res['scrollW'], 'tier_cards': res2, 'wh_modal': res3, 'errs': errs}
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
    (DATA / 'm681_qa_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('[QA] S0~S4 ALL PASS' if ok else '[QA] FAIL')


if __name__ == '__main__':
    main()
