#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.8.2 QA — 「나홀로 도시 키우기」 city_v2 (로봇공장 과자집 퇴출 → 진짜 3D 산업용 설비 교체)

  S0  정적: BUILD=M6.8.2 · 오버레이 아틀라스 주입(city_m682_atlas.webp 16셀) · 로봇공장 4종이 전부 오버레이 키 ·
      오버레이 models 에 동화풍 과자집(casual-models/workshop) 0건 · CC0 1.0 · 아틀라스 픽셀이 옛 과자집과 다름(히스토그램 교집합)
      · 4프레임 애니메이션 차이 · 빌드 격리(호텔 산출물 md5 무변경) · dist 1.2MB 미만
  S1  부팅: --disable-webgl · 384×824 DPR2 · 콘솔 에러 0 · 기본/얼라이브/오버레이 아틀라스 로드(에러 0)
      · 오버레이 스프라이트 실드로잉(overlayDrawn>0) · 로봇공장 4종 spriteMap 전부 overlay+allFrames ·
      · 옛 과자집 키(base:robot_workshop / base:robot_auto) 는 그려지지 않음
  S2  4종 건설 + 스크린샷: 조립 라인 1호기 · 로봇 암실 · AI 검수실 · 풀오토 라인 을 한 화면에 모두 건설
      · 4개 공정실 모두 오버레이 스프라이트로 그려짐(키별 sprSeen 확인 · 과자집 0회)
      · 스크린샷 screenshots/m682_real_industrial_factory.png (384×824 DPR2 = 768×1648)
  S3  건설 모달 썸네일: 빈 자리 탭 → 4장 카드 썸네일이 전부 오버레이 아틀라스(data:image/webp) 배경 사용
  S4  저장/reload 후 4개 공정실 유지 · 오버레이 재로드 · 384×824 겹침 0건 · 콘솔 에러 0
"""
import os, sys, re, json, hashlib, subprocess, threading, http.server, socketserver, functools, time
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

PROJ = Path('/workspace/hotel-architect-project')
CITY = PROJ / 'city_v2'
DIST = CITY / 'dist'
SHOTS = PROJ / 'screenshots'
DATA = CITY / 'qa'
BUILD = re.search(r"^BUILD = '([^']+)'", (CITY / 'build_city.py').read_text(encoding='utf-8'), re.M).group(1)   # M6.8.3+ 회귀 시 현재 빌드 태그를 따라간다
HOTEL_INDEX = Path('/workspace/mini-apps/hotel-tycoon/index.html')
HOTEL_INDEX_MD5_AT_M680 = '004ee311cca3013897b428d2179f6445'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']

OVERLAY_KEYS = ['robot_workshop', 'robot_workshop_1', 'robot_workshop_2', 'robot_workshop_3',
                'robot_arm', 'robot_arm_1', 'robot_arm_2', 'robot_arm_3',
                'robot_inspect', 'robot_inspect_1', 'robot_inspect_2', 'robot_inspect_3',
                'robot_auto', 'robot_auto_1', 'robot_auto_2', 'robot_auto_3']
ROBOT_SPR = ['robot_workshop', 'robot_arm', 'robot_inspect', 'robot_auto']
CANDY = 'casual-models/workshop'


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
        seed = "(function(){ try { if (sessionStorage.getItem('__m682_seeded')) return; sessionStorage.setItem('__m682_seeded','1'); " + \
               ("localStorage.clear();" if clear_ls else "") + \
               "var d = " + json.dumps(init_ls or {}) + "; for (var k in d) localStorage.setItem(k, d[k]); } catch(e){} })();"
        ctx.add_init_script(seed)
    return ctx, pg, errs


def boot(pg, URL):
    pg.goto(URL, wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true", timeout=8000)
    pg.wait_for_timeout(700)


def diag(pg):
    return pg.evaluate("() => ({ diag: __CITY680__.diag, counters: __CITY680__.counters(), errs: __CITY680__.diag.errors.slice() })")


# =============================================================================
# S0 — 정적 + 아틀라스 픽셀 검수 + 빌드 격리
# =============================================================================
def _cell(im, meta, key):
    c, r = meta['sprites'][key]
    return np.asarray(im.crop((c * meta['cw'], r * meta['ch'], (c + 1) * meta['cw'], (r + 1) * meta['ch'])).convert('RGBA'), dtype=np.float32)


def _hist(a, bins=8):
    m = a[:, :, 3] > 120
    px = a[m][:, :3]
    h = np.zeros((bins, bins, bins))
    if not len(px):
        return h
    idx = (px // (256 // bins)).astype(int).clip(0, bins - 1)
    np.add.at(h, (idx[:, 0], idx[:, 1], idx[:, 2]), 1)
    return h / h.sum()


def _hist_inter(a, b):
    return float(np.minimum(_hist(a), _hist(b)).sum())


def scenario_s0(report):
    html = (DIST / 'index.html').read_text(encoding='utf-8')
    js = (CITY / 'src' / 'city_m680.js').read_text(encoding='utf-8')
    bld = (CITY / 'build_city.py').read_text(encoding='utf-8')
    ometa = json.loads((CITY / 'src' / 'city_m682_meta.json').read_text(encoding='utf-8'))
    osrc = json.loads((CITY / 'city_m682_atlas_sources.json').read_text(encoding='utf-8'))
    ov = Image.open(CITY / 'src' / 'city_m682_atlas.webp').convert('RGBA')
    base = Image.open(PROJ / 'm671_city_atlas.webp').convert('RGBA')
    bmeta = json.loads((PROJ / 'm671_city_meta.json').read_text(encoding='utf-8'))

    # 오버레이 픽셀 검수 — 옛 동화풍 과자집 셀과 얼마나 다른가
    candy_cell = _cell(base, bmeta, 'robot_workshop')
    pix = {}
    for k in ROBOT_SPR:
        a = _cell(ov, ometa, k)
        inter = _hist_inter(a, candy_cell)
        cov = float((a[:, :, 3] > 16).mean())
        b = _cell(ov, ometa, k + '_1')
        fdiff = int((np.abs(a - b).sum(axis=2) > 24).sum())
        pix[k] = {'hist_inter_vs_candy': round(inter, 3), 'alpha_cov': round(cov, 3), 'frame1_changed_px': fdiff}
    candy_cov = float((candy_cell[:, :, 3] > 16).mean())

    chk = {
        'build_tag': ('data-build="%s"' % BUILD) in html and ('data-build-end="%s"' % BUILD) in html and ("'%s'" % BUILD) in js and ("BUILD = '%s'" % BUILD) in bld,
        'size_ok': (DIST / 'index.html').stat().st_size < 1.2 * 1024 * 1024,
        'overlay_placeholder_replaced': ('/*__M682_ATLAS__*/null' not in html) and html.count('data:image/webp;base64,') >= 3,
        'm671_placeholders_replaced': ('/*__M671_ATLAS__*/null' not in html) and ('/*__M671_ALIVE__*/null' not in html),
        'overlay_meta': ometa['v'] == 'M6.8.2' and ometa['count'] == 16 and ometa['cols'] == 4 and ometa['rows'] == 4 and ometa['cw'] == 192 and ometa['ch'] == 320 and ometa['ax'] == 96 and ometa['ay'] == 256 and ometa['designW'] == 144,
        'overlay_keys_16': sorted(ometa['sprites'].keys()) == sorted(OVERLAY_KEYS),
        'overlay_keys_in_html': all(('"%s"' % k) in html for k in OVERLAY_KEYS),
        'overlay_no_candy': (CANDY not in ometa['models']) and len(ometa['models']) == 5 and all(m.startswith('wave') for m in ometa['models']),
        'overlay_overrides': ometa.get('overrides') == ROBOT_SPR,
        'sources_cc0': len(osrc['models']) == 5 and all(m.get('licenseId') == 'cc0-1.0' for m in osrc['models']) and all(len(m.get('sha256', '')) == 64 for m in osrc['models']),
        'sources_hash_match': osrc['atlas']['sha256'] == hashlib.sha256((CITY / 'src' / 'city_m682_atlas.webp').read_bytes()).hexdigest() and osrc['atlas']['bytes'] == (CITY / 'src' / 'city_m682_atlas.webp').stat().st_size,
        'zone_robot_uses_overlay_keys': all(("spr: '%s'" % k) in js for k in ROBOT_SPR) and all(("anim: '%s'" % k) in js for k in ROBOT_SPR),
        'robot_line_retired': "spr: 'robot_line'" not in js,
        'js_overlay_priority': all(t in js for t in ['var OVERLAY = ', 'sprRecOf(OVERLAY, key)', 'overlayDrawn', 'IND_ANIM', 'robot_inspect']),
        'pixel_not_candy': all(pix[k]['hist_inter_vs_candy'] < 0.40 for k in ROBOT_SPR) and all(pix[k]['alpha_cov'] > 0.10 for k in ROBOT_SPR),
        'frames_animate': all(pix[k]['frame1_changed_px'] > 40 for k in ROBOT_SPR),
        'base_atlas_untouched': candy_cov > 0.10 and bmeta['file'] == 'm671_city_atlas.webp' and bmeta['count'] == 38,
        'save_ns': ("'city.v1.state'" in js and "'city.v1.rejected_raw'" in js and 'SAVE_VERSION = 1' in js),
        'no_hotel_keys': ('ha_save' not in js and "'hotel." not in js),
    }
    # 빌드 격리: build_city.py 재실행 전후 호텔 산출물 md5 무변경 + dist 결정적 동일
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
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'bytes': (DIST / 'index.html').stat().st_size, 'pix': pix,
                                     'hotel_md5_now': hotel_md5_now}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적/픽셀 검사 실패', bad, pix))
    report['S0'] = {**chk, 'bytes': (DIST / 'index.html').stat().st_size, 'pix': pix, 'candy_alpha_cov': round(candy_cov, 3),
                    'overlay_models': ometa['models'], 'hotel_md5_now': hotel_md5_now}


# =============================================================================
# S1 — 부팅 · 오버레이 아틀라스 로드 · 로봇공장 4종 매핑
# =============================================================================
def scenario_s1(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    dg = diag(pg)
    c = dg['counters']
    assert_true(c['atlasReady'] and c['aliveReady'] and c['overlayReady'], ('S1 아틀라스 로드 실패', c))
    assert_true(c['atlasErr'] == 0 and c['aliveErr'] == 0 and c['overlayErr'] == 0, ('S1 아틀라스 에러', c))
    assert_true(c['sprDrawn'] > 0 and c['aliveDrawn'] > 0 and c['overlayDrawn'] > 0, ('S1 스프라이트 드로잉 0', c))
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S1 부팅 에러', dg['errs'], errs))
    ai = pg.evaluate("() => __CITY680__.atlasInfo()")
    assert_true(ai['baseCount'] == 38 and ai['overlayCount'] == 16 and ai['overlayReady'] and ai['overlayErr'] == 0, ('S1 atlasInfo', {k: v for k, v in ai.items() if k != 'overlayKeys'}))
    assert_true(CANDY not in ai['overlayModels'] and len(ai['overlayModels']) == 5, ('S1 오버레이 모델에 과자집?', ai['overlayModels']))
    sm = pg.evaluate("() => __CITY680__.spriteMap(0)")
    assert_true(len(sm) == 4, ('S1 로봇공장 공정실 4종', sm))
    assert_true([x['spr'] for x in sm] == ROBOT_SPR, ('S1 스프라이트 키', sm))
    assert_true(all(x['overlay'] and x['baseOverlayKey'] and x['overlayAllFrames'] for x in sm), ('S1 오버레이 적용/프레임 완비', sm))
    # 캔버스 애니메이션
    h1 = pg.evaluate("() => document.getElementById('cityCanvas').toDataURL().length + ':' + document.getElementById('cityCanvas').toDataURL().slice(-64)")
    pg.wait_for_timeout(450)
    h2 = pg.evaluate("() => document.getElementById('cityCanvas').toDataURL().length + ':' + document.getElementById('cityCanvas').toDataURL().slice(-64)")
    assert_true(h1 != h2, ('S1 캔버스 정지',))
    seen = pg.evaluate("() => __CITY680__.sprSeen()")
    ov_seen = {k: v for k, v in seen.items() if k.startswith('robot_workshop')}
    assert_true(len(ov_seen) > 0, ('S1 조립 라인이 오버레이로 안 그려짐', seen))
    assert_true(('base:robot_workshop' not in seen) and ('base:robot_auto' not in seen), ('S1 옛 과자집 스프라이트가 그려짐', seen))
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S1 실행 에러', dg['errs'], errs))
    print('[S1 boot]', json.dumps({'counters': dg['counters'], 'overlayKeysSeen': sorted(ov_seen.keys())}, ensure_ascii=False))
    report['S1'] = {'counters': dg['counters'], 'spriteMap': sm, 'sprSeen': seen, 'errs': errs}
    ctx.close()


# =============================================================================
# S2 — 4종 건설 + 스크린샷 (조립 라인 1호기 · 로봇 암실 · AI 검수실 · 풀오토 라인)
# =============================================================================
def build_all_robot(b, URL, pg):
    pg.evaluate("() => __CITY680__.debugSetCash(3000000)")
    prefer = {'arm': ['3,4'], 'inspect': ['7,4'], 'auto': ['9,4']}
    for defid in ['arm', 'inspect', 'auto']:
        built = False
        for attempt in range(5):
            slots = pg.evaluate("() => __CITY680__.slotList()")['room']
            order = sorted(slots, key=lambda s: (s['key'] not in prefer[defid],))
            for s in order:
                if pg.evaluate("([k,d]) => __CITY680__.buildRoom(k,d)", [s['key'], defid]):
                    built = True; break
            if built: break
            ext = pg.evaluate("() => { var c = __CITY680__.slotList().corridor; for (var i=0;i<c.length;i++){ if (__CITY680__.extendCorridor(c[i].x, c[i].y)) return c[i]; } return null; }")
            if not ext: break
            pg.wait_for_timeout(120)
        assert_true(built, ('S2 건설 실패', defid, pg.evaluate("() => __CITY680__.slotList()")))
        pg.wait_for_timeout(150)
    rooms = pg.evaluate("() => __CITY680__.state().zones[0].rooms.map(r => ({uid: r.uid, defId: r.defId, bx: r.bx, by: r.by, lv: r.lv, tag: r.tag || null}))")
    assert_true(len(rooms) == 4 and sorted(r['defId'] for r in rooms) == ['arm', 'auto', 'inspect', 'line'], ('S2 4종 공정실', rooms))
    return rooms


def scenario_s2(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    rooms = build_all_robot(b, URL, pg)
    # 건설 직후의 "-90,000원" 플로팅 텍스트·완공 토스트가 사라질 때까지 기다린 뒤 카메라를 잡는다
    pg.wait_for_timeout(2600)
    # 카메라: 4개 공정실 + 복도·창고가 한 화면에 꽉 차게
    pg.evaluate("() => __CITY680__.setCam({ gx: 7.25, gz: 4.75, ppu: 47 })")
    pg.wait_for_timeout(400)
    pg.evaluate("() => __CITY680__.resetCounters()")
    # 박스가 흘러 카운터가 쌓이고 스윙 프레임이 돌 때까지
    t0 = time.time(); ok = False
    while time.time() - t0 < 10:
        pg.wait_for_timeout(300)
        seen = pg.evaluate("() => __CITY680__.sprSeen()")
        keys = [k for k in seen if not k.startswith('base:')]
        frames_ok = all(any(k == sp or k.startswith(sp + '_') for k in keys) for sp in ROBOT_SPR)
        nframes = sum(1 for k in keys if re.match(r'^(robot_workshop|robot_arm|robot_inspect|robot_auto)_[123]$', k))
        if frames_ok and nframes >= 3:
            ok = True; break
    assert_true(ok, ('S2 4종 오버레이 스프라이트/프레임 미관찰', seen))
    c = pg.evaluate("() => __CITY680__.counters()")
    seen = pg.evaluate("() => __CITY680__.sprSeen()")
    assert_true(c['overlayDrawn'] >= 60, ('S2 overlayDrawn 부족', c))
    bad_keys = [k for k in seen if k in ('base:robot_workshop', 'base:robot_workshop_1', 'base:robot_workshop_2', 'base:robot_workshop_3',
                                         'base:robot_arm', 'base:robot_arm_1', 'base:robot_arm_2', 'base:robot_arm_3',
                                         'base:robot_auto', 'base:robot_auto_1', 'base:robot_auto_2', 'base:robot_auto_3', 'base:robot_line')]
    assert_true(len(bad_keys) == 0, ('S2 옛 과자집/라인 스프라이트 드로잉', bad_keys, seen))
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S2 실행 에러', dg['errs'], errs))
    SHOTS.mkdir(parents=True, exist_ok=True)
    shot = SHOTS / 'm682_real_industrial_factory.png'
    pg.screenshot(path=str(shot))
    im = Image.open(shot)
    assert_true(im.size == (768, 1648), ('S2 스크린샷 해상도(384×824 DPR2)', im.size))
    print('[S2 4종]', json.dumps({'rooms': rooms, 'counters': c, 'shot': str(shot), 'seen_overlay': {k: v for k, v in seen.items() if not k.startswith('base:')}}, ensure_ascii=False))
    report['S2'] = {'rooms': rooms, 'counters': c, 'shot': str(shot), 'shot_size': list(im.size), 'sprSeen': seen, 'errs': errs}
    ctx.close()


# =============================================================================
# S3 — 건설 모달 썸네일이 오버레이 아틀라스를 쓰는지
# =============================================================================
def scenario_s3(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    pg.evaluate("() => __CITY680__.debugSetCash(500000)")
    slots = pg.evaluate("() => __CITY680__.slotList()")['room']
    assert_true(len(slots) > 0, ('S3 빈 공정실 자리 없음',))
    pt = pg.evaluate("(k) => __CITY680__.slotScreen('room', 0)", slots[0]['key'])
    pg.mouse.click(pt['x'], pt['y']); pg.wait_for_timeout(350)
    assert_true(pg.evaluate("() => !document.getElementById('sheetBg').hidden"), ('S3 건설 모달 안 열림',))
    cards = pg.evaluate("""() => Array.from(document.querySelectorAll('#sheetBody .card')).map(c => ({
        text: c.innerText.replace(/\\n/g, ' '), thumb: c.querySelector('.thumb') ? c.querySelector('.thumb').getAttribute('style') || '' : '' }))""")
    assert_true(len(cards) == 4, ('S3 카드 4장', cards))
    assert_true(all('조립 라인' in cards[0]['text'] or '로봇 암실' in c['text'] for c in cards), ('S3 카드 내용', cards))
    assert_true(all(('data:image/webp;base64,' in c['thumb']) for c in cards), ('S3 썸네일이 오버레이 아틀라스 아님', [c['thumb'][:60] for c in cards]))
    sizes = [re.search(r'background-size:([0-9.]+)px', c['thumb']).group(1) for c in cards]
    pg.click('#sheetClose'); pg.wait_for_timeout(150)
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S3 실행 에러', dg['errs'], errs))
    print('[S3 modal]', json.dumps({'cards': [c['text'][:28] for c in cards], 'thumb_bg_overlay': True, 'bg_size_px': sizes}, ensure_ascii=False))
    report['S3'] = {'cards': [c['text'][:60] for c in cards], 'thumb_overlay': True, 'sizes': sizes}
    ctx.close()


# =============================================================================
# S4 — reload 유지 · 오버레이 재로드 · 384×824 겹침 0
# =============================================================================
def scenario_s4(b, URL, report):
    ctx, pg, errs = new_page(b, clear_ls=True)
    boot(pg, URL)
    rooms0 = build_all_robot(b, URL, pg)
    pg.evaluate("() => __CITY680__.saveNow()")
    pg.reload(wait_until='load')
    pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true")
    pg.wait_for_timeout(600)
    c = pg.evaluate("() => __CITY680__.counters()")
    rooms1 = pg.evaluate("() => __CITY680__.state().zones[0].rooms.map(r => ({uid: r.uid, defId: r.defId, bx: r.bx, by: r.by, lv: r.lv}))")
    assert_true(len(rooms1) == 4 and sorted(r['defId'] for r in rooms1) == ['arm', 'auto', 'inspect', 'line'], ('S4 reload 후 4종 유지', rooms1))
    assert_true([ (r['defId'], r['bx'], r['by']) for r in rooms0] == [ (r['defId'], r['bx'], r['by']) for r in rooms1], ('S4 reload 배치 보존', rooms0, rooms1))
    assert_true(c['overlayReady'] and c['overlayErr'] == 0 and c['overlayDrawn'] > 0, ('S4 reload 후 오버레이 재로드', c))
    seen = pg.evaluate("() => __CITY680__.sprSeen()")
    assert_true(any(k.startswith('robot_auto') for k in seen) and all(not k.startswith('base:robot_') for k in seen if 'workshop' in k or 'auto' in k or 'inspect' in k or k.startswith('base:robot_arm')), ('S4 reload 후 그려진 스프라이트', seen))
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
      return { overlaps, railIn: inside('rail', 'viewport'), dockBtnsIn: inside('hire', 'dock') && inside('build', 'dock'),
        whInDock: inside('whbar', 'dock') && inside('whinfo', 'whbar') && inside('whtruck', 'whbar'),
        scrollW: document.documentElement.scrollWidth, innerW: window.innerWidth, railBtns: document.querySelectorAll('#zoneRail .zone-btn').length,
        vh: rects.viewport.b - rects.viewport.t };
    }""")
    assert_true(len(res['overlaps']) == 0, ('S4 겹침', res['overlaps']))
    assert_true(res['railIn'] and res['dockBtnsIn'] and res['whInDock'] and res['scrollW'] <= res['innerW'] and res['railBtns'] == 5 and res['vh'] >= 380, ('S4 레이아웃', res))
    # 공정실 상세 모달(4종 중 하나)이 정상 열리고 티어 카드 4장
    pt = pg.evaluate("(u) => __CITY680__.roomScreen(u)", rooms1[0]['uid'])
    pg.mouse.click(pt['x'], pt['y']); pg.wait_for_timeout(300)
    title = pg.evaluate("() => document.getElementById('sheetTitle').innerText")
    cards = pg.evaluate("() => document.querySelectorAll('#sheetBody [data-act=tier]').length")
    assert_true(any(n in title for n in ['로봇 암실', '조립 라인', 'AI 검수실', '풀오토 라인']) and cards == 4, ('S4 공정실 모달', title, cards))
    pg.click('#sheetClose')
    dg = diag(pg)
    assert_true(len(dg['errs']) == 0 and len(errs) == 0, ('S4 콘솔 에러', dg['errs'], errs))
    print('[S4 save/layout]', json.dumps({'reload_rooms': len(rooms1), 'overlay': {'ready': c['overlayReady'], 'drawn': c['overlayDrawn']}, 'overlaps': res['overlaps'], 'vh': res['vh'], 'title': title}, ensure_ascii=False))
    report['S4'] = {'rooms': rooms1, 'counters': c, 'overlaps': res['overlaps'], 'vh': res['vh'], 'modal_title': title}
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
    (DATA / 'm682_qa_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('[QA] S0~S4 ALL PASS' if ok else '[QA] FAIL')


if __name__ == '__main__':
    main()
