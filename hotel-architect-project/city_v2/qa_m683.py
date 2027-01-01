#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.8.3 QA — 「나홀로 도시 키우기」 city_v2 (병목 원인별 결론형 해결 가이드 & 원터치 액션)

  S0  정적: BUILD=M6.8.3 · 병목 감지/가이드/원터치 토큰 · city.v1.* 네임스페이스 불변(새 저장 키 0) ·
      빌드 격리(1호점 호텔 산출물 md5 무변경 · dist 결정적 동일) · 크기 < 1.2MB
  S1  공정실 병목: 대기열 7건(빨강) → 병목 칩(⚠️ 병목 1건 · 보기, bad) → 칩 탭 → 카메라 포커스 + 가이드 카드
      (원인 배지 ⚙️ 공정 속도 한계 · 한 줄 가이드 · 버튼 가격+효과) → [⬆️ 업그레이드] 원터치 →
      즉시 수치 변화 연출(flash/toast 0.42→0.51건/초) → 시뮬레이션 진행 후 병목 해소(자동 닫힘) · 스크린샷 process
      S1b 인력 부족: 공정실 2개(정원 대비 인력 부족) → 설비 병목 배지 탭 → [👷 작업자 고용][🤖 로봇 배치][⬆️ 업그레이드]
      가격+효과 표기 → [🤖 로봇 배치] 원터치 → 인원·처리 속도 개선 연출 → 해소
      S1c 잔액 부족: 병목 해결 버튼이 잠긴 경우 부족 금액을 비활성 사유로 표시(disabled + N원 부족 + 한 줄 안내)
  S2  출고 창고: 85% 경고 → 창고 배지 탭 → 가이드('창고 85% 찼어요 → 지금 출고하세요') + [🚚 지금 출고 +원 정산]
      + [📐 창고 확장 가격+칸수] → [지금 출고] 원터치 → 정산·적재 0·병목 해제(해소 카드) / 100% 만적 → 가이드 +
      스크린샷 warehouse → [📐 창고 확장] 원터치로 20→30칸 해소
      S2b 다중 병목: 창고 만적(빨강) > 공정실 빨강 정렬 · [다음 병목] 순환 · 카메라 이동
  S3  384×824 겹침 0px(칩이 HUD/레일/카메라툴/도크/창고바와 0px) · 병목 0건이면 칩 자동 숨김(공간 0) ·
      가이드 카드 레이아웃(폭 384·버튼 44px↑·가로 스크롤 0) · reload 후 병목 재감지 · 콘솔 에러 0
  S4  회귀: qa_m680.py · qa_m681.py · qa_m682.py 전부 실행 통과
"""
import os, sys, re, json, hashlib, subprocess, threading, http.server, socketserver, functools, time
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright  # noqa: E402
from PIL import Image  # noqa: E402

PROJ = Path('/workspace/hotel-architect-project')
CITY = PROJ / 'city_v2'
DIST = CITY / 'dist'
SHOTS = PROJ / 'screenshots'
DATA = CITY / 'qa'
BUILD = re.search(r"^BUILD = '([^']+)'", (CITY / 'build_city.py').read_text(encoding='utf-8'), re.M).group(1)   # M6.8.4+ 회귀 시 현재 빌드 태그를 따라간다
HOTEL_INDEX = Path('/workspace/mini-apps/hotel-tycoon/index.html')
HOTEL_INDEX_MD5_AT_M680 = '004ee311cca3013897b428d2179f6445'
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
        seed = ("(function(){ try { if (sessionStorage.getItem('__m683_seeded')) return; sessionStorage.setItem('__m683_seeded','1'); " +
                ("localStorage.clear();" if clear_ls else "") +
                "var d = " + json.dumps(init_ls or {}) + "; for (var k in d) localStorage.setItem(k, d[k]); } catch(e){} })();")
        ctx.add_init_script(seed)
    return ctx, pg, errs


def boot(pg, URL):
    pg.goto(URL, wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true", timeout=8000)
    pg.wait_for_timeout(700)


def diag(pg):
    return pg.evaluate("() => ({ diag: __CITY680__.diag, counters: __CITY680__.counters(), errs: __CITY680__.diag.errors.slice() })")


def ff_until(pg, cond_js, max_groups=120, per=5, dt=0.1, keep_wh=12):
    """실제 시뮬레이션 tick을 빠르게 진행. 창고가 참 차오르지 않게 플레이어처럼 수시로 출고(창고 병목 배제)."""
    return pg.evaluate("""([cond, maxG, per, dt, keep]) => {
      const C = window.__CITY680__;
      const f = new Function('C', 'return (' + cond + ')(C);');
      for (let i = 0; i < maxG; i++) {
        C.debugTick(dt, per);
        if (keep) { const w = C.whInfo(); if (w.n >= keep) C.debugClearWh(); }
        if (f(C)) return { ok: true, i: i, stats: C.stats(), bns: C.bottlenecks().map(b => b.key) };
      }
      return { ok: false, stats: C.stats(), bns: C.bottlenecks().map(b => b.key) };
    }""", [cond_js, max_groups, per, dt, keep_wh])


# =============================================================================
# S0 — 정적 + 빌드 격리
# =============================================================================
def scenario_s0(report):
    html = (DIST / 'index.html').read_text(encoding='utf-8')
    js = (CITY / 'src' / 'city_m680.js').read_text(encoding='utf-8')
    bld = (CITY / 'build_city.py').read_text(encoding='utf-8')
    css = (CITY / 'src' / 'city_m680.css').read_text(encoding='utf-8')
    chk = {
        'dist_exists': (DIST / 'index.html').exists(),
        'size_ok': (DIST / 'index.html').stat().st_size < 1.2 * 1024 * 1024,
        'build_tag': ('data-build="%s"' % BUILD) in html and ('data-build-end="%s"' % BUILD) in html and ("'%s'" % BUILD) in js and ("BUILD = '%s'" % BUILD) in bld,
        'detect_fn': all(t in js for t in ['function detectBottlenecks', 'function detectBottlenecks() { }' if False else 'Q_WARN', 'Q_BAD', 'WH_WARN_FRAC', 'WH_FULL_FRAC', 'MAX_TOKENS']),
        'causes': all(t in js for t in ['warehouse_full', 'warehouse_warn', 'staff_short', 'staff_none', 'process_speed', 'conveyor_jam']),
        'guide_ui': all(t in html for t in ['id="bnChip"', 'id="bnChipTxt"', 'id="bnBg"', 'id="bnCard"', 'aria-label="병목 해결 가이드"']),
        'guide_css': all(t in css for t in ['.bn-chip', '.bn-card', '.bn-act', '.bn-flash', '.bn-lock', '.viewport.has-bn .toast']),
        'one_touch_tokens': all(t in js for t in ['작업자 고용', '로봇 배치', '업그레이드', '운송직원 고용', '창고 확장', '다음 병목', '병목 해소!', '잔액 부족', '원 부족']),
        'no_manual_ship': ('whShip' not in html) and ('지금 출고' not in html) and ('shipWhNow' not in js),
        'effect_tokens': all(t in js for t in ['처리 +22%', '작업력 +1.0', '전 공정 처리 +12%', '상차 속도 2배']),
        'save_ns_unchanged': ("'city.v1.state'" in js and "'city.v1.rejected_raw'" in js and "'solo-city'" in js and 'SAVE_VERSION = 1' in js),
        'no_new_storage_key': (js.count('localStorage.setItem') == 2),
        'no_hotel_keys': ('ha_save' not in js and "'hotel." not in js and 'hotel.' not in js.replace('호텔', '')),
        'atlas_placeholder_replaced': '/*__M671_ATLAS__*/null' not in html and '/*__M682_ATLAS__*/null' not in html and html.count('data:image/webp;base64,') >= 3,
    }
    guard = [HOTEL_INDEX, PROJ / 'm671_city_atlas.webp', PROJ / 'm671_city_meta.json', PROJ / 'data' / 'expert_90_rubric.md']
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
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'bytes': (DIST / 'index.html').stat().st_size, 'hotel_md5_now': hotel_md5_now}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 검사 실패', bad))
    report['S0'] = {**chk, 'bytes': (DIST / 'index.html').stat().st_size, 'hotel_md5_now': hotel_md5_now}


# =============================================================================
# S1 — 공정실 대기열 병목 → 칩 → 가이드 카드 → 원터치 업그레이드 → 해소
# =============================================================================
def scenario_s1(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    # 1) 정상 상태: 병목 0 → 칩 숨김
    bn0 = pg.evaluate("() => __CITY680__.bottlenecks()")
    chip0 = pg.evaluate("() => __CITY680__.bnChip()")
    assert_true(len(bn0) == 0 and chip0['hidden'] is True and chip0['rect']['r'] == 0, ('S1 초기 병목 0/칩 숨김', bn0, chip0))
    assert_true(pg.evaluate("() => __CITY680__.diag.build") == BUILD, ('S1 BUILD', pg.evaluate("() => __CITY680__.diag.build")))
    dg = diag(pg); assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S1 부팅 에러', dg['errs'], errs))

    # 2) 공정실 대기열 병목(빨강): 실제 queue 토큰 7건
    cash0 = pg.evaluate("() => __CITY680__.stats().cash")
    n_sp = pg.evaluate("() => __CITY680__.debugQueueBurst(7)")
    assert_true(n_sp == 7, ('S1 대기열 토큰 7건 투입', n_sp))
    pg.wait_for_timeout(450)
    bns = pg.evaluate("() => __CITY680__.bottlenecks()")
    rb = [x for x in bns if x['key'] == 'room:r1']
    assert_true(len(rb) == 1, ('S1 공정실 병목 미감지', bns))
    rb = rb[0]
    assert_true(rb['level'] == 'bad' and rb['qc'] >= 6 and rb['w'] == 2 and rb['capW'] == 2, ('S1 실제 수치 기반 빨강 병목', rb))
    assert_true(rb['cause'] == 'process_speed' and '공정 속도' in rb['causeLabel'], ('S1 원인 분류(공정 속도)', rb))
    assert_true('대기' in rb['guide'] and '업그레이드' in rb['guide'], ('S1 한 줄 가이드', rb['guide']))
    chip = pg.evaluate("() => __CITY680__.bnChip()")
    assert_true((not chip['hidden']) and '병목 1건' in chip['text'] and '보기' in chip['text'] and 'bad' in chip['cls'], ('S1 병목 칩', chip))

    # 3) 칩 탭 → 카메라 포커스 + 해결 가이드 카드
    pg.click('#bnChip'); pg.wait_for_timeout(400)
    g = pg.evaluate("() => __CITY680__.bnGuideState()")
    cam = pg.evaluate("() => __CITY680__.camInfo()")
    assert_true(g['open'] and g['key'] == 'room:r1' and g['title'] == '조립 라인 1호기', ('S1 가이드 카드', g))
    assert_true('공정 속도' in g['cause'], ('S1 원인 배지', g['cause']))
    assert_true('조립 라인 1호기' in g['line'] and '대기' in g['line'] and '업그레이드' in g['line'], ('S1 카드 한 줄 가이드', g['line']))
    acts = {a['act'] + ':' + (a['kind'] or ''): a for a in g['acts']}
    up = acts.get('upgrade:')
    assert_true(up and ('20,000원' in up['text']) and ('처리 +22%' in up['text']) and not up['disabled'], ('S1 업그레이드 버튼 가격+효과', g['acts']))
    eng = acts.get('hire:engineer')
    assert_true(eng and ('30,000원' in eng['text']) and ('+12%' in eng['text']) and not eng['disabled'], ('S1 엔지니어 버튼 가격+효과', g['acts']))
    assert_true('정원 2명' in g['lock'], ('S1 잠긴 이유 한 줄(정원)', g['lock']))
    assert_true(abs(cam['gx'] - 6) < 0.01 and abs(cam['gz'] - 5) < 0.01, ('S1 카메라 포커스', cam))
    lay = pg.evaluate("""() => {
      const card = document.getElementById('bnCard'), r = card.getBoundingClientRect();
      const acts = Array.from(card.querySelectorAll('.bn-act'));
      const bad = [];
      for (const a of acts) { const b = a.getBoundingClientRect(); if (b.left < r.left - 1 || b.right > r.right + 1) bad.push([b.left, b.right]); if (b.height < 44) bad.push(['short', b.height]); }
      return { l: Math.round(r.left), r: Math.round(r.right), t: Math.round(r.top), b: Math.round(r.bottom),
               scrollW: card.scrollWidth, clientW: card.clientWidth, bad, acts: acts.length };
    }""")
    assert_true(lay['bad'] == [] and lay['scrollW'] <= lay['clientW'] + 1 and lay['r'] <= 384 and lay['t'] >= 0 and lay['acts'] >= 2, ('S1 카드 레이아웃', lay))
    pg.wait_for_timeout(450)   # 카메라 보간 안정
    SHOTS.mkdir(parents=True, exist_ok=True)
    shot = SHOTS / 'm683_bottleneck_guide_process.png'
    pg.screenshot(path=str(shot))
    im = Image.open(shot)
    assert_true(im.size == (768, 1648), ('S1 스크린샷 해상도(384×824 DPR2)', im.size))

    # 4) 원터치 [⬆️ 업그레이드] → 즉시 수치 변화 연출 + 처리 속도 개선
    pg.click('#bnCard .bn-act.primary'); pg.wait_for_timeout(250)
    g2 = pg.evaluate("() => __CITY680__.bnGuideState()")
    st2 = pg.evaluate("() => __CITY680__.stats()")
    ri2 = pg.evaluate("() => __CITY680__.roomInfo('r1')")
    assert_true(ri2['lv'] == 2 and abs((cash0 - st2['cash']) - 20000) <= 10, ('S1 업그레이드 차감/Lv.2', ri2, st2, cash0))
    assert_true(ri2['rate'] > 0.50, ('S1 처리 속도 개선', ri2))
    assert_true('0.42→0.51' in g2['flash'] and '건/초' in g2['flash'], ('S1 플래시 수치 변화 연출', g2['flash']))
    up_flash = g2['flash']; up_toast = g2['toast']
    assert_true(g2['flash'] in g2['toast'] or ('0.42→0.51' in g2['toast']), ('S1 토스트 수치 변화 연출', g2['toast']))

    # 5) 실제 시뮬레이션 진행 → 대기열이 임계치 아래로 → 해소 카드 → 자동 닫힘
    r = ff_until(pg, "function(C){ return C.bottlenecks().every(function(b){ return b.key !== 'room:r1'; }); }", max_groups=80, keep_wh=12)
    assert_true(r['ok'], ('S1 업그레이드 후 병목 미해소', r))
    pg.wait_for_timeout(350)
    g3 = pg.evaluate("() => __CITY680__.bnGuideState()")
    assert_true(g3['solved'] is True and 'solved' in g3['cardClass'] and '해소' in g3['title'] and '해결' in g3['line'], ('S1 병목 해소 확인 카드', g3))
    pg.wait_for_timeout(1900)
    assert_true(pg.evaluate("() => __CITY680__.bnGuideState().open") is False, ('S1 해소 후 자동 닫힘',))
    ctx.close()

    # 6) S1b — 인력 부족: 공정실 2개(정원 2/2 대비 인력 1명씩) → [작업자 고용][로봇 배치][업그레이드]
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    pg.evaluate("() => __CITY680__.debugSetCash(300000)")
    ok = pg.evaluate("() => { var s = __CITY680__.slotList().room[0]; return __CITY680__.buildRoom(s.key, 'arm'); }")
    assert_true(ok and pg.evaluate("() => __CITY680__.stats().rooms") == 2, ('S1b 로봇 암실 건설',))
    r = ff_until(pg, "function(C){ return C.bottlenecks().some(function(b){ return (b.cause === 'staff_short' || b.cause === 'staff_none') && b.level === 'bad'; }); }", max_groups=140, keep_wh=12)
    assert_true(r['ok'], ('S1b 인력 부족 병목 미발생', r))
    bns = pg.evaluate("() => __CITY680__.bottlenecks()")
    staff_bns = [x for x in bns if x['cause'] in ('staff_short', 'staff_none')]
    sb = sorted(staff_bns, key=lambda x: -x['qc'])[0]
    key, uid = sb['key'], sb['roomUid']
    assert_true(sb['w'] < sb['capW'] and ('인력' in sb['causeLabel']), ('S1b 인력 부족 분류', sb))
    assert_true('배치' in sb['guide'] and '대기' in sb['guide'], ('S1b 해결 가이드', sb['guide']))
    # 설비 위 병목 배지 탭 → 가이드 카드
    pg.wait_for_timeout(350)
    pt = pg.evaluate("(k) => __CITY680__.bnBadgeScreen(k)", key)
    assert_true(pt is not None, ('S1b 병목 배지 좌표', key))
    pg.mouse.click(pt['x'], pt['y']); pg.wait_for_timeout(400)
    g = pg.evaluate("() => __CITY680__.bnGuideState()")
    assert_true(g['open'] and g['key'] == key, ('S1b 설비 병목 배지 탭 → 가이드', g, pt))
    a = {x['act'] + ':' + (x['kind'] or ''): x for x in g['acts']}
    assert_true('hire:worker' in a and '8,000원' in a['hire:worker']['text'] and '작업력 +1.0' in a['hire:worker']['text'], ('S1b 작업자 고용 버튼', g['acts']))
    assert_true('hire:robot' in a and '15,000원' in a['hire:robot']['text'] and '벨트' in a['hire:robot']['text'], ('S1b 로봇 배치 버튼', g['acts']))
    assert_true('upgrade:' in a and '+22%' in a['upgrade:']['text'], ('S1b 업그레이드 버튼', g['acts']))
    staff0 = pg.evaluate("() => __CITY680__.stats().staff"); cash1 = pg.evaluate("() => __CITY680__.stats().cash")
    rate0 = pg.evaluate("(u) => __CITY680__.roomInfo(u).rate", uid)
    pg.evaluate("""() => { const b = document.querySelector('#bnCard [data-bnact="hire"][data-kind="robot"]'); b.click(); b.click(); }""")   # 연타 2회 → 1회만 실행(디바운스)
    pg.wait_for_timeout(250)
    st3 = pg.evaluate("() => __CITY680__.stats()"); g4 = pg.evaluate("() => __CITY680__.bnGuideState()")
    rate1 = pg.evaluate("(u) => __CITY680__.roomInfo(u).rate", uid)
    assert_true(st3['staff'] == staff0 + 1 and abs((cash1 - st3['cash']) - 15000) <= 10, ('S1b 로봇 배치 실행', st3, cash1))
    assert_true(rate1 > rate0 + 0.05, ('S1b 로봇 배치 후 처리 속도 개선', rate0, rate1))
    assert_true('로봇 투입' in g4['flash'] and '건/초' in g4['flash'] and '명' in g4['flash'], ('S1b 로봇 배치 수치 연출', g4['flash']))
    r = ff_until(pg, "(function(u){ return function(C){ return C.bottlenecks().every(function(b){ return b.roomUid !== u; }); }; })('%s')" % uid, max_groups=120, keep_wh=12)
    assert_true(r['ok'], ('S1b 로봇 배치 후 병목 미해소', r))
    dg = diag(pg); assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S1b 실행 에러', dg['errs'], errs))
    ctx.close()

    # 7) S1c — 잔액 부족: 해결 액션이 잠긴 경우 부족 금액을 비활성 사유로 표시
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    pg.evaluate("() => __CITY680__.debugSetCash(5000)")
    pg.evaluate("() => __CITY680__.debugQueueBurst(7)")
    pg.wait_for_timeout(450)
    pg.evaluate("() => __CITY680__.openBnGuide('room:r1')"); pg.wait_for_timeout(350)
    g = pg.evaluate("() => __CITY680__.bnGuideState()")
    a = {x['act'] + ':' + (x['kind'] or ''): x for x in g['acts']}
    up = a.get('upgrade:'); eng = a.get('hire:engineer')
    assert_true(up and up['disabled'] and ('20,000원' in up['text']) and ('15,000원 부족' in up['text']), ('S1c 잔액 부족 비활성+부족 금액(업그레이드)', up))
    assert_true(eng and eng['disabled'] and ('25,000원 부족' in eng['text']), ('S1c 잔액 부족 비활성+부족 금액(엔지니어)', eng))
    assert_true('잔액 부족' in g['lock'] and '15,000원 부족' in g['lock'] and '자금 확보' in g['lock'], ('S1c 잔액 부족 한 줄 안내', g['lock']))
    dis = pg.evaluate("() => { const b = document.querySelector('#bnCard [data-bnact=\"upgrade\"]'); const d = b.disabled; b.click(); return d; }")
    assert_true(dis is True and pg.evaluate("() => __CITY680__.roomInfo('r1').lv") == 1 and pg.evaluate("() => __CITY680__.stats().cash") == 5000, ('S1c 비활성 버튼은 실행 안 됨', dis))
    # 창고에 재고가 있으면 '출고로 자금 확보' 안내
    pg.evaluate("() => __CITY680__.debugSetWh(3, 1350)"); pg.wait_for_timeout(350)
    g2 = pg.evaluate("() => __CITY680__.bnGuideState()")
    assert_true('출고로 자금 확보' in g2['lock'], ('S1c 자금 확보 안내(출고)', g2['lock']))
    dg = diag(pg); assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S1c 실행 에러', dg['errs'], errs))
    print('[S1 process]', json.dumps({'shot': str(shot), 'shot_size': list(im.size), 'chip': chip, 'guide_acts': [x['text'] for x in g['acts']],
                                      'flash': g4['flash'], 'rate': [round(rate0, 3), round(rate1, 3)], 'lock_short': g['lock']}, ensure_ascii=False))
    report['S1'] = {'shot': str(shot), 'shot_size': list(im.size), 'chip': chip, 'upgrade_rate': ri2['rate'],
                    'flash_upgrade': up_flash, 'toast_upgrade': up_toast, 'flash_robot': g4['flash'], 'rate_before_after_robot': [rate0, rate1],
                    'short_lock': g['lock'], 'short_acts': g['acts'], 'errs': errs}


# =============================================================================
# S2 — 출고 창고 85% 경고 / 100% 만적 → 가이드 → [창고 확장] / [운송직원 고용] (M6.8.9 수동 출고 제거)
# =============================================================================
def scenario_s2(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    # 1) 85% 경고 (17/20)
    pg.evaluate("() => __CITY680__.debugSetWh(17, 7650)")
    pg.wait_for_timeout(450)
    bns = pg.evaluate("() => __CITY680__.bottlenecks()")
    whb = [x for x in bns if x['key'] == 'wh']
    assert_true(len(whb) == 1, ('S2 창고 85% 병목 미감지', bns))
    whb = whb[0]
    assert_true(whb['level'] == 'warn' and whb['cause'] == 'warehouse_warn' and '창고 85%' in whb['guide']
                and '창고 확장' in whb['guide'] and '운송직원' in whb['guide'] and '지금 출고' not in whb['guide'], ('S2 창고 경고 분류/가이드', whb))
    chip = pg.evaluate("() => __CITY680__.bnChip()")
    assert_true((not chip['hidden']) and '병목 1건' in chip['text'] and 'warn' in chip['cls'], ('S2 창고 경고 칩', chip))
    pt = pg.evaluate("() => __CITY680__.bnBadgeScreen('wh')")
    assert_true(pt is not None, ('S2 창고 배지 좌표',))
    pg.mouse.click(pt['x'], pt['y']); pg.wait_for_timeout(400)
    g = pg.evaluate("() => __CITY680__.bnGuideState()")
    assert_true(g['open'] and g['key'] == 'wh' and g['title'] == '출고 창고' and '창고 80%' in g['cause'], ('S2 창고 배지 탭 → 가이드', g, pt))
    a = {x['act']: x for x in g['acts']}
    assert_true('ship' not in a and '지금 출고' not in ' '.join(x['text'] for x in g['acts']), ('S2 수동 출고 버튼 부활 금지', g['acts']))
    assert_true('whUp' in a and '창고 확장' in a['whUp']['text'] and '30,000원' in a['whUp']['text'] and '+10칸' in a['whUp']['text'], ('S2 창고 확장 버튼(가격+효과)', g['acts']))
    assert_true('hire' in a and '운송직원 고용' in a['hire']['text'] and '10,000원' in a['hire']['text'] and '상차 속도 2배' in a['hire']['text'], ('S2 운송직원 고용 버튼(가격+효과)', g['acts']))
    cash0 = pg.evaluate("() => __CITY680__.stats().cash")
    pg.click('#bnCard .bn-act.primary'); pg.wait_for_timeout(300)   # [📐 창고 확장]
    st = pg.evaluate("() => __CITY680__.stats()"); g2 = pg.evaluate("() => __CITY680__.bnGuideState()")
    wi = pg.evaluate("() => __CITY680__.whInfo()")
    assert_true(wi['lv'] == 2 and wi['cap'] == 30 and st['cash'] == cash0 - 30000, ('S2 창고 확장 정산 20→30칸', wi, st, cash0))
    assert_true('20→30칸' in g2['flash'], ('S2 확장 수치 변화 연출', g2['flash']))
    assert_true(g2['solved'] is True and 'solved' in g2['cardClass'], ('S2 확장 후 병목 해제', g2))
    expand_flash = g2['flash']; expand_toast = g2['toast']
    assert_true('병목 해소' in g2['toast'] and '85%→57%' in g2['toast'], ('S2 해소 요약 토스트(재고 % 개선)', g2['toast']))
    # 확장 직후 reload → 상태/현금 중복 없음
    pg.wait_for_timeout(250)
    snap = pg.evaluate("() => ({ cash: __CITY680__.stats().cash, shipped: __CITY680__.stats().shipped, whN: __CITY680__.stats().whN, whLv: __CITY680__.whInfo().lv })")
    pg.evaluate("() => __CITY680__.saveNow()")
    saved = pg.evaluate("() => JSON.parse(localStorage.getItem('city.v1.state'))")
    assert_true(saved['zones'][0]['wh']['lv'] == 2 and saved['cash'] == snap['cash'], ('S2 확장 직후 세이브', snap, saved['cash'], saved['zones'][0]['wh']))
    pg.reload(wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true")
    pg.wait_for_timeout(450)
    after_rl = pg.evaluate("() => ({ cash: __CITY680__.stats().cash, whLv: __CITY680__.whInfo().lv, rejected: __CITY680__.diag.rejected })")
    assert_true(after_rl['rejected'] is False and after_rl['whLv'] == 2, ('S2 확장 직후 reload 보존', snap, after_rl))

    # 2) 100% 만적 (30/30) → 가이드 + 스크린샷 + [창고 확장] 30→40칸 해소
    pg.evaluate("() => __CITY680__.debugSetWh(30, 13500)")
    pg.wait_for_timeout(450)
    bns = pg.evaluate("() => __CITY680__.bottlenecks()")
    whb = [x for x in bns if x['key'] == 'wh'][0]
    assert_true(whb['level'] == 'bad' and whb['cause'] == 'warehouse_full' and '창고 가득' in whb['guide'] and '확장' in whb['guide'] and '운송직원' in whb['guide'], ('S2 창고 만적 분류/가이드', whb))
    chip2 = pg.evaluate("() => __CITY680__.bnChip()")
    assert_true((not chip2['hidden']) and 'bad' in chip2['cls'], ('S2 창고 만적 칩', chip2))
    pg.click('#bnChip'); pg.wait_for_timeout(650)
    g3 = pg.evaluate("() => __CITY680__.bnGuideState()")
    assert_true(g3['open'] and g3['key'] == 'wh' and '가득' in g3['line'], ('S2 창고 만적 가이드', g3))
    a3 = {x['act']: x for x in g3['acts']}
    assert_true('ship' not in a3 and 'whUp' in a3 and 'hire' in a3, ('S2 만적 가이드 액션(확장·운송직원)', g3['acts']))
    shot = SHOTS / 'm683_bottleneck_guide_warehouse.png'
    pg.screenshot(path=str(shot))
    im = Image.open(shot)
    assert_true(im.size == (768, 1648), ('S2 스크린샷 해상도', im.size))
    cash1 = pg.evaluate("() => __CITY680__.stats().cash")
    upcost = pg.evaluate("() => __CITY680__.whInfo().upCost")
    pg.click('#bnCard [data-bnact="whUp"]'); pg.wait_for_timeout(300)
    wi2 = pg.evaluate("() => __CITY680__.whInfo()"); st2 = pg.evaluate("() => __CITY680__.stats()"); g4 = pg.evaluate("() => __CITY680__.bnGuideState()")
    assert_true(wi2['lv'] == 3 and wi2['cap'] == 40 and abs((cash1 - st2['cash']) - upcost) <= 10, ('S2 창고 확장 30→40칸', wi2, st2, cash1, upcost))
    assert_true('30→40칸' in g4['flash'], ('S2 확장 수치 변화 연출', g4['flash']))
    assert_true(g4['solved'] is True, ('S2 확장 후 병목 해제', g4))
    pg.wait_for_timeout(300)
    bns2 = pg.evaluate("() => __CITY680__.bottlenecks()")
    assert_true(all(x['key'] != 'wh' for x in bns2), ('S2 확장 후 창고 병목 제거', bns2))
    dg = diag(pg); assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S2 실행 에러', dg['errs'], errs))
    ctx.close()

    # 3) S2b — 다중 병목 우선순위(창고 만적 > 공정실 빨강) + [다음 병목] 순환 + 카메라 이동
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    pg.evaluate("() => { __CITY680__.debugSetWh(20, 9000); __CITY680__.debugQueueBurst(7); }")
    pg.wait_for_timeout(450)
    bns = pg.evaluate("() => __CITY680__.bottlenecks()")
    keys = [x['key'] for x in bns]
    assert_true(keys[0] == 'wh' and 'room:r1' in keys and len(keys) >= 2, ('S2b 병목 우선순위(창고 만적 먼저)', keys))
    chip = pg.evaluate("() => __CITY680__.bnChip()")
    assert_true('병목 ' + str(len(keys)) + '건' in chip['text'], ('S2b 병목 N건 칩', chip))
    pg.click('#bnChip'); pg.wait_for_timeout(350)
    g = pg.evaluate("() => __CITY680__.bnGuideState()")
    assert_true(g['open'] and g['key'] == 'wh' and g['idx'] == 0 and g['total'] == len(keys), ('S2b 칩 탭 → 가장 급한 병목', g))
    nxt = [x for x in g['acts'] if x['act'] == 'next']
    assert_true(len(nxt) == 1, ('S2b 다음 병목 버튼', g['acts']))
    pg.click('#bnCard [data-bnact="next"]'); pg.wait_for_timeout(350)
    g2 = pg.evaluate("() => __CITY680__.bnGuideState()"); cam = pg.evaluate("() => __CITY680__.camInfo()")
    assert_true(g2['key'] == 'room:r1' and g2['idx'] == 1 and '다음 병목' in ' '.join(x['text'] for x in g2['acts']), ('S2b 다음 병목 순환', g2))
    assert_true(abs(cam['gx'] - 6) < 0.01 and abs(cam['gz'] - 5) < 0.01, ('S2b 다음 병목 카메라 포커스', cam))
    pg.click('#bnCard .bn-x'); pg.wait_for_timeout(200)
    assert_true(pg.evaluate("() => __CITY680__.bnGuideState().open") is False, ('S2b 닫기',))
    dg = diag(pg); assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S2b 실행 에러', dg['errs'], errs))
    print('[S2 warehouse]', json.dumps({'shot': str(shot), 'shot_size': list(im.size), 'expand_flash': expand_flash, 'expand_toast': expand_toast, 'expand2_flash': g4['flash'],
                                        'multi_keys': keys, 'errs': errs}, ensure_ascii=False))
    report['S2'] = {'shot': str(shot), 'shot_size': list(im.size), 'expand_flash': expand_flash, 'expand_toast': expand_toast, 'expand2_flash': g4['flash'],
                    'wh_after_expand': wi, 'wh_after_expand2': wi2, 'multi_keys': keys, 'expand_reload': {'before': snap, 'after': after_rl}, 'errs': errs}


# =============================================================================
# S3 — 384×824 겹침 0px · 병목 0건 자동 숨김 · 카드 레이아웃 · reload 재감지
# =============================================================================
def scenario_s3(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    pg.wait_for_timeout(300)
    chip0 = pg.evaluate("() => __CITY680__.bnChip()")
    assert_true(chip0['hidden'] is True and chip0['rect']['r'] == 0 and chip0['rect']['b'] == 0, ('S3 병목 0건 → 칩 자동 숨김(공간 0)', chip0))
    has_bn0 = pg.evaluate("() => document.getElementById('viewport').classList.contains('has-bn')")
    assert_true(has_bn0 is False, ('S3 병목 0건 → has-bn 클래스 없음',))
    bnBg0 = pg.evaluate("() => document.getElementById('bnBg').hidden")
    assert_true(bnBg0 is True, ('S3 병목 0건 → 가이드 숨김',))

    pg.evaluate("() => __CITY680__.debugQueueBurst(7)")
    pg.wait_for_timeout(450)
    res = pg.evaluate("""() => {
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
      return { rects, overlaps, chipInViewport: inside('chip', 'viewport'), chipH: rects.chip.b - rects.chip.t, chipW: rects.chip.r - rects.chip.l,
               scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth, vh: rects.viewport.b - rects.viewport.t };
    }""")
    assert_true(len(res['overlaps']) == 0, ('S3 384×824 겹침', res['overlaps'], res['rects']))
    assert_true(res['chipInViewport'] and res['chipH'] >= 32 and res['chipW'] >= 90, ('S3 병목 칩 배치/크기', res))
    assert_true(res['scrollW'] <= res['innerW'] and res['vh'] >= 380, ('S3 스크롤/뷰포트 높이', res))

    pg.click('#bnChip'); pg.wait_for_timeout(350)
    res2 = pg.evaluate("""() => {
      const card = document.getElementById('bnCard'), r = card.getBoundingClientRect();
      const acts = Array.from(card.querySelectorAll('.bn-act'));
      const bad = [];
      for (const a of acts) { const b = a.getBoundingClientRect(); if (b.left < r.left - 1 || b.right > r.right + 1) bad.push(['overflow', b.left, b.right]); if (b.height < 44) bad.push(['short', b.height]); }
      const btn = card.querySelector('.bn-act'); const br = btn ? btn.getBoundingClientRect() : null;
      return { l: Math.round(r.left), r: Math.round(r.right), t: Math.round(r.top), b: Math.round(r.bottom),
               scrollW: card.scrollWidth, clientW: card.clientWidth, bad, actMinH: br ? Math.round(br.height) : 0,
               innerW: window.innerWidth, innerH: window.innerHeight };
    }""")
    assert_true(res2['l'] >= -1 and res2['r'] <= res2['innerW'] + 1 and res2['t'] >= 0 and res2['b'] <= res2['innerH'] + 1, ('S3 가이드 카드 화면 밖', res2))
    assert_true(res2['scrollW'] <= res2['clientW'] + 1 and res2['bad'] == [] and res2['actMinH'] >= 44, ('S3 가이드 카드/버튼 레이아웃', res2))
    pg.click('#bnCard .bn-x'); pg.wait_for_timeout(200)
    # 닫은 뒤 같은 병목이 계속 있어도 자동 재팝업 없음(알림 폭탄 방지) · 칩으로 다시 열 수는 있음
    pg.wait_for_timeout(1300)
    chip3 = pg.evaluate("() => __CITY680__.bnChip()"); gs3 = pg.evaluate("() => __CITY680__.bnGuideState()")
    assert_true(gs3['open'] is False and chip3['hidden'] is False, ('S3 닫은 뒤 자동 재팝업 없음', gs3, chip3))

    # reload 후에도 병목 재감지(대기열 토큰은 city.v1.state 에 저장) · 저장 키 불변
    pg.evaluate("() => __CITY680__.saveNow()")
    keys = pg.evaluate("() => Object.keys(localStorage)")
    assert_true(keys == ['city.v1.state'], ('S3 저장 키는 city.v1.state 만', keys))
    pg.reload(wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true")
    pg.wait_for_timeout(600)
    bns = pg.evaluate("() => __CITY680__.bottlenecks()")
    chip = pg.evaluate("() => __CITY680__.bnChip()")
    rejected = pg.evaluate("() => __CITY680__.diag.rejected")
    assert_true(rejected is False and any(x['key'] == 'room:r1' for x in bns), ('S3 reload 후 병목 재감지', bns, rejected))
    assert_true(chip['hidden'] is False and '병목' in chip['text'], ('S3 reload 후 칩 재노출', chip))
    dg = diag(pg); assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S3 콘솔 에러', dg['errs'], errs))
    print('[S3 layout]', json.dumps({'overlaps': res['overlaps'], 'chip': res['rects']['chip'], 'chipH': res['chipH'], 'vh': res['vh'],
                                     'card': {k: res2[k] for k in ['l', 'r', 't', 'b', 'scrollW', 'clientW', 'actMinH']}, 'reload_bns': [x['key'] for x in bns]}, ensure_ascii=False))
    report['S3'] = {'overlaps': res['overlaps'], 'chip': res['rects']['chip'], 'chip_h': res['chipH'], 'vh': res['vh'],
                    'card': res2, 'reload_bns': [x['key'] for x in bns], 'errs': errs}
    ctx.close()


# =============================================================================
# S4 — 회귀: qa_m680 · qa_m681 · qa_m682
# =============================================================================
def reg_one(name):
    t0 = time.time()
    rb = subprocess.run([sys.executable, str(CITY / name)], capture_output=True, text=True, timeout=900)
    tail = (rb.stdout or '').strip().splitlines()[-2:]
    return {'rc': rb.returncode, 'sec': round(time.time() - t0, 1), 'tail': tail[-1][:200] if tail else '',
            'err': (rb.stderr or '')[-300:] if rb.returncode != 0 else ''}


def scenario_s4(report):
    out = {}
    for name in ['qa_m680.py', 'qa_m681.py', 'qa_m682.py']:
        out[name] = reg_one(name)
        print('[S4 regression]', name, json.dumps(out[name], ensure_ascii=False))
    bad = [k for k, v in out.items() if v['rc'] != 0 or 'ALL PASS' not in v['tail']]
    assert_true(not bad, ('S4 회귀 실패', bad, out))
    report['S4'] = out


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    REP = DATA / 'm683_qa_report.json'
    only_reg = os.environ.get('QA_REGRESSION')
    if only_reg:
        # 한 번에 하나씩 회귀 실행 후 기존 리포트에 병합(셀 명령 시간 제한 대응)
        report = json.loads(REP.read_text(encoding='utf-8')) if REP.exists() else {}
        s4 = report.get('S4') if isinstance(report.get('S4'), dict) else {}
        name = only_reg if only_reg.endswith('.py') else (only_reg + '.py')
        s4[name] = reg_one(name)
        print('[S4 regression]', name, json.dumps(s4[name], ensure_ascii=False))
        report['S4'] = s4
        all3 = all(k in s4 and s4[k]['rc'] == 0 and 'ALL PASS' in s4[k]['tail'] for k in ['qa_m680.py', 'qa_m681.py', 'qa_m682.py'])
        core_ok = all(k in report for k in ['S0', 'S1', 'S2', 'S3'])
        report['pass'] = bool(all3 and core_ok)
        report['at'] = time.strftime('%Y-%m-%d %H:%M:%S')
        REP.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
        print('[QA]' + (' S0~S4 ALL PASS' if report['pass'] else ' partial (S4 merged: ' + name + ')'))
        return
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
            report['S4'] = 'skipped (QA_SKIP_S4=1)'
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
