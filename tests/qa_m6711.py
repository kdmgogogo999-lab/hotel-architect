#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.11 QA — 「나홀로 호텔 키우기」 🚦 입구·서빙 병목 수리 (직원 병렬 응대)

  동명님 #20057 "처음입장시 한곳에서만 있어서 손님이 밀려 직원을 많이고용해도 병목현상일어나 확인해"

  S0  정적: BUILD=M6.7.11 · m6711_fixes 주입 · 체크인 다중 슬롯/바 서빙 서버 보조/고립 직원 구출/배정 안전화 토큰 ·
      m66 정확 진단 토큰 · m673 v6.7.11 최신(+v6.7.10 latest:false) · P2(기타 시설/보너스 · 내일 열려요) ·
      CITY_PUBLIC_ENABLED=false · #m664PreviewBtn 유지 · 홍보 JSON 무변경 · 새 저장 키 0 · 3.8MB 이하 · 클린 스캔 0
  S1  수정 전(v6.7.10) vs 수정 후(v6.7.11) 정량 비교 — 실제 20일차 세이브 픽스처(51명 고용 · 9바 · 8식당 · 46명) 60초 시뮬:
      체크인 동시 응대 수 · 프런트 대기 · 서빙 대기 · 막힌 서빙 작업 · 병렬 서빙 직원 수 · 서빙 완료 수 · 매출
      + 바 서빙을 서버(콩이)가 보조(assist) · 고립 직원 구출(rescued≥1) · 콘솔 오류 0
  S2  체크인 폭주 6팀 동시 입장 — 수정 전 최대 동시 체크인 1팀 vs 수정 후 2팀 이상 + 응대 칸 분산(겹침 완화)
      스크린샷: screenshots/m6711_checkin_parallel.png (+ before)
  S3  서빙 병렬 처리 현장(3F 바) + 평판 알림 정확성 + P2(돈 카드 합계 · 출석 '내일 열려요') + 저장/재로드
      스크린샷: screenshots/m6711_serving_no_bottleneck.png
"""
import os, sys, json, threading, http.server, socketserver, functools, time, datetime, hashlib, re, shutil, tempfile
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.insert(0, '/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright

PROJ = Path('/workspace/hotel-architect-project')
ROOT = Path('/workspace/mini-apps/hotel-tycoon')
DATA = PROJ / 'data'
SHOTS = PROJ / 'screenshots'
PARTS = PROJ / 'm2_parts'
TMP = SHOTS / '_m6711_tmp'
TMP.mkdir(parents=True, exist_ok=True)
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.7.13'
SPOILER = ('도시 키우기',)

sys.path.insert(0, str(PROJ / 'tests'))
import m663_store_rc_qa as m663qa


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Qs(socketserver.TCPServer):
    allow_reuse_address = True


def server(directory):
    srv = Qs(('127.0.0.1', 0), functools.partial(H, directory=str(directory)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def assert_true(cond, msg, extra=None):
    if not cond:
        raise AssertionError(json.dumps([msg, extra], ensure_ascii=False, default=str)[:2600])


def fixture_ls():
    return json.loads((DATA / 'm6711_fixture.json').read_text(encoding='utf-8'))['ls']


def before_root():
    """수정 전(v6.7.10) index 를 같은 자산 폴더에서 서빙할 임시 루트 (심볼릭 링크)."""
    d = TMP / 'before_root'
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    for f in ROOT.iterdir():
        if f.name == 'index.html':
            continue
        os.symlink(f, d / f.name)
    shutil.copy(DATA / 'm6711_before_index.html', d / 'index.html')
    return d


CLEAN_JS = ("() => { try { if (window.__HA_M50__) { __HA_M50__.autoCutOff(true); __HA_M50__.skipCut(); } } catch(e){} try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} "
            "try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} "
            "try { __HA_M49__.suppressPending(); } catch(e){} try { __HA_M46__.guide.ok(); } catch(e){} "
            "try { __HA_M674_ATT__.close('qa'); } catch(e){} "
            "for (let i=0;i<4;i++) { const c=document.getElementById('modalClose'); if (c && document.getElementById('modalBg').classList.contains('show')) c.click(); } }")

CARD_JS = "() => __HA_M6710__.cardState()"


def new_page(b, w=384, h=640, ls=None):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    if ls is not None:
        ctx.add_init_script("(() => { try { if (sessionStorage.getItem('__m6711seed')) return; localStorage.clear(); var d = "
                            + json.dumps(ls) + "; for (var k in d) localStorage.setItem(k, d[k]); sessionStorage.setItem('__m6711seed','1'); } catch(e) {} })();")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    return ctx, pg, errs


def boot_game(b, URL, ls, w=384, h=640):
    ctx, pg, errs = new_page(b, w, h, ls)
    pg.goto(URL + '?qa_m6711=' + str(int(time.time() * 1000) % 100000), wait_until='load')
    pg.wait_for_timeout(1900)
    pg.evaluate(CLEAN_JS)
    pg.wait_for_timeout(400)
    try:
        pg.click('.spd-btn[data-spd="0"]', timeout=3000)
    except Exception:
        pass
    pg.wait_for_timeout(200)
    return ctx, pg, errs


def boot_title(b, URL, ls=None, w=384, h=824):
    ctx, pg, errs = new_page(b, w, h, ls)
    pg.goto(URL + '?qa_m6711t=' + str(int(time.time() * 1000) % 100000), wait_until='load')
    pg.wait_for_timeout(1700)
    pg.evaluate("() => { try { __HA_M49__.suppressPending(); } catch(e){} try { __HA_M46__.guide.ok(); } catch(e){} try { __HA_M34__.showIntro(); } catch(e){} }")
    pg.wait_for_timeout(450)
    return ctx, pg, errs


MEASURE_INIT_JS = """() => {
  const G=__HA.G; window.__M={samples:0, wsSum:0, wfSum:0, maxWs:0, maxWf:0, maxCk:0, maxBusySrv:0, maxBusyBar:0, maxServeWorkers:0, blockedSum:0, maxBlocked:0};
  window.__M.ck0=G.stats.checkins; window.__M.rest0=G.stats.restaurantServed; window.__M.bar0=G.stats.barServed;
  window.__M.rev0=Object.values(G.daily.rev||{}).reduce((a,b)=>a+(b||0),0);
}"""

MEASURE_STEP_JS = """() => {
  const G=__HA.G, M=window.__M; let wf=0, ck=0, ws=0, bSrv=0, bBar=0, sWork=0, blk=0;
  for (const g of G.guests) { if (g.state==='waitServe') ws++; else if (g.state==='waitFront') wf++; else if (g.state==='checkin') ck++; }
  for (const s of G.staff) { if (!s.jobId) continue; const j=G.jobs.find(x=>x.id===s.jobId); if(!j) continue;
    if (s.role==='server') bSrv++; if (s.role==='bartender') bBar++; if (j.kind==='serve') sWork++; }
  for (const j of G.jobs) if (j.kind==='serve' && j.state==='blocked') blk++;
  M.maxWs=Math.max(M.maxWs,ws); M.maxWf=Math.max(M.maxWf,wf); M.maxCk=Math.max(M.maxCk,ck);
  M.maxBusySrv=Math.max(M.maxBusySrv,bSrv); M.maxBusyBar=Math.max(M.maxBusyBar,bBar); M.maxServeWorkers=Math.max(M.maxServeWorkers,sWork);
  M.wsSum+=ws; M.wfSum+=wf; M.blockedSum+=blk; M.maxBlocked=Math.max(M.maxBlocked,blk); M.samples++;
}"""

MEASURE_READ_JS = """() => { const G=__HA.G, M=window.__M;
  const rev = Object.values(G.daily.rev||{}).reduce((a,b)=>a+(b||0),0);
  return { samples:M.samples, avgWaitServe:Math.round(M.wsSum/M.samples*100)/100, maxWaitServe:M.maxWs,
    avgWaitFront:Math.round(M.wfSum/M.samples*100)/100, maxWaitFront:M.maxWf, maxCheckinConcurrent:M.maxCk,
    maxBusyServers:M.maxBusySrv, maxBusyBartenders:M.maxBusyBar, maxParallelServeStaff:M.maxServeWorkers,
    avgBlockedServeJobs:Math.round(M.blockedSum/M.samples*100)/100, maxBlockedServeJobs:M.maxBlocked,
    checkinsDone:G.stats.checkins-M.ck0, restaurantServed:G.stats.restaurantServed-M.rest0, barServed:G.stats.barServed-M.bar0,
    revenueDelta:Math.round((rev-M.rev0)*10)/10,
    m6711:(window.__HA_M6711__ && window.__HA_M6711__.statsNow) ? window.__HA_M6711__.statsNow() : null };
}"""


def measure_run(b, URL, ls, secs=60):
    ctx, pg, errs = boot_game(b, URL, ls)
    pg.evaluate(MEASURE_INIT_JS)
    for _ in range(int(secs / 0.5)):
        pg.evaluate("() => __HA.simulateSeconds(0.5)")
        pg.evaluate(MEASURE_STEP_JS)
    out = pg.evaluate(MEASURE_READ_JS)
    out['errs'] = errs[:4]
    ctx.close()
    return out


# =============================================================================
# S0 — 정적
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    ui = (PARTS / 'm3_ui_extra.js').read_text(encoding='utf-8')
    view = (PARTS / 'm3_view.js').read_text(encoding='utf-8')
    m6711 = (PARTS / 'm6711_fixes.js').read_text(encoding='utf-8')
    m6710 = (PARTS / 'm6710_fixes.js').read_text(encoding='utf-8')
    m66 = (PARTS / 'm66_retention_coaching.js').read_text(encoding='utf-8')
    m673 = (PARTS / 'm673_patch_notes.js').read_text(encoding='utf-8')
    m664 = (PARTS / 'm664_preview_gallery.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_7_11_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    idx_bytes = (ROOT / 'index.html').stat().st_size
    v6711 = m673[m673.index("v: 'v6.7.11'"): m673.index("v: 'v6.7.10'")] if "v: 'v6.7.11'" in m673 else ''
    promo = DATA / 'm677_store_promo_screens.json'
    fixture = DATA / 'm6711_fixture.json'
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html and f'BUILD={BUILD}' in bld,
        'm3_boot_build': f"h3DiagSet('build', '{BUILD}')" in ui and f"build: '{BUILD}'" in ui and f"build: '{BUILD}'" in view,
        'm6711_injected': ('m6711fixes' in bld) and ('m6711_fixes.js' in bld) and ('window.__HA_M6711__' in html) and ('m6711CheckinCap' in html) and ('m6711AssignStaff' in html) and ('m6711RescueTick' in html),
        'm6711_tokens': all(t in m6711 for t in ['m6711CheckinCap', 'm6711CheckinTick', 'm6711AssignStaff', 'm6711RescueTick', 'requiredRole !== \'bartender\'', 'm6711Stand', 'm6711Fail']),
        'm6711_no_storage': all(t not in m6711 for t in ['localStorage', 'sessionStorage']),
        'no_new_save_key': ('ha_m6711' not in html) and ('ha_m6711' not in m6711),
        'm66_accurate': all(t in m66 for t in ['서빙 동선이 막혀 주문이 못 나가고 있어요', '체크인을 여러 팀이 함께 받고 있어요', 'idleServers', 'blockedServe', 'frontCap', 'waitServe > serveCap']),
        'm6710_p2_money': ('기타 시설/보너스' in m6710) and ('pEtc' in m6710),
        'm6710_p2_att': ('내일 열려요' in m6710) and ('daysLeft = d - st.day - 1' in m6710),
        'notes_v6711': all(t in v6711 for t in ["v: 'v6.7.11', latest: false", '입구 체크인 병목 수리', '서빙 병렬 응대', '복도로 자동 복구', '평판 알림이 실제 원인', '기타 시설/보너스', '내일 열려요']),
        'notes_old_latest_false': ("v: 'v6.7.10', latest: false" in m673) and ("v: 'v6.7.9', latest: false" in m673),
        'notes_order': m673.index("v: 'v6.7.11'") < m673.index("v: 'v6.7.10'") < m673.index("v: 'v6.7.9'") < m673.index("v: 'v6.7.8'"),
        'notes_no_spoiler': all(s not in v6711 for s in SPOILER),
        'm664_capture_kept': all(t in m664 for t in ['var M664_CAPTURE_BTN_ENABLED = true;', 'm664-capture-btn', "btn.setAttribute('tabindex', '-1')", "btn.setAttribute('aria-hidden', 'true')"]) and 'm664PreviewBtn' in html,
        'promo_untouched': promo.exists() and promo.read_bytes() == (DATA / 'store_promo_screens.json').read_bytes(),
        'flag_false': 'CITY_PUBLIC_ENABLED = false' in html,
        'index_under_3_8m': idx_bytes < 3_800_000,
        'fixture_exists': fixture.exists() and len(json.loads(fixture.read_text(encoding='utf-8'))['ls']) >= 9,
        'before_index_exists': (DATA / 'm6711_before_index.html').exists() and 'data-build-end="M6.7.10"' in (DATA / 'm6711_before_index.html').read_text(encoding='utf-8'),
        'notes_file': notes_p.exists(),
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/qa_m6711.py' in readme and 'M6.7.11' in readme and 'm6711_checkin_parallel.png' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/qa_m6711.py' in roadmap and 'M6.7.11' in roadmap and 'm6711_serving_no_bottleneck.png' in roadmap,
    }
    scan = m663qa.clean_scan()
    (DATA / 'm6711_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 23
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count'], 'index_bytes': idx_bytes}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'index_bytes': idx_bytes, 'clean_scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']}}


# =============================================================================
# S1 — 수정 전 vs 수정 후 정량 비교
# =============================================================================
def scenario_s1_before_after(b, URL_NEW, report):
    ls = fixture_ls()
    br = before_root()
    srv_b, port_b = server(br)
    URL_OLD = f'http://127.0.0.1:{port_b}/index.html'
    try:
        before = measure_run(b, URL_OLD, ls, 60)
        after = measure_run(b, URL_NEW, ls, 60)
    finally:
        srv_b.shutdown()
    keys = ['avgWaitServe', 'maxWaitServe', 'avgWaitFront', 'maxWaitFront', 'maxCheckinConcurrent', 'maxBusyServers', 'maxBusyBartenders',
            'maxParallelServeStaff', 'avgBlockedServeJobs', 'maxBlockedServeJobs', 'checkinsDone', 'restaurantServed', 'barServed', 'revenueDelta']
    table = {k: {'before': before.get(k), 'after': after.get(k)} for k in keys}
    print('[S1 before]', json.dumps(before, ensure_ascii=False)[:800])
    print('[S1 after ]', json.dumps(after, ensure_ascii=False)[:800])
    print('[S1 table ]', json.dumps(table, ensure_ascii=False))
    assert_true(before['avgBlockedServeJobs'] >= 2.0, ('S1: 수정 전 막힌 서빙 작업 재현(>=2)', before))
    assert_true(after['avgBlockedServeJobs'] <= 0.5, ('S1: 수정 후 막힌 서빙 작업 해소(<=0.5)', after))
    assert_true(after['maxBlockedServeJobs'] <= max(4, before['maxBlockedServeJobs'] - 4), ('S1: 막힘 최대치 감소', before, after))
    assert_true(after['barServed'] >= 4 and after['barServed'] > before['barServed'], ('S1: 바 서빙 완료 증가', before.get('barServed'), after.get('barServed')))
    assert_true(after['restaurantServed'] > before['restaurantServed'], ('S1: 식당 서빙 완료 증가', before.get('restaurantServed'), after.get('restaurantServed')))
    assert_true(after['maxParallelServeStaff'] >= before['maxParallelServeStaff'] and after['maxBusyBartenders'] >= 1, ('S1: 병렬 서빙 가동', before.get('maxParallelServeStaff'), after.get('maxParallelServeStaff'), after.get('maxBusyBartenders')))
    assert_true(after['avgWaitServe'] < before['avgWaitServe'], ('S1: 서빙 대기 감소', before.get('avgWaitServe'), after.get('avgWaitServe')))
    m = after.get('m6711') or {}
    assert_true(m.get('assist', 0) >= 1, ('S1: 서버(콩이)의 바 서빙 보조', m))
    assert_true(m.get('rescued', 0) >= 1, ('S1: 고립 직원 구출', m))
    assert_true(len(before.get('errs') or []) == 0 and len(after.get('errs') or []) == 0, ('S1: 콘솔 오류 0', before.get('errs'), after.get('errs')))
    (DATA / 'm6711_before_metrics.json').write_text(json.dumps(before, ensure_ascii=False, indent=1), encoding='utf-8')
    (DATA / 'm6711_after_metrics.json').write_text(json.dumps(after, ensure_ascii=False, indent=1), encoding='utf-8')
    report['S1'] = {'table': table, 'before': before, 'after': after}


# =============================================================================
# S2 — 체크인 폭주(6팀 동시) 전/후 비교 + 스크린샷
# =============================================================================
BURST_JS = """(n) => {
  const G=__HA.G; G.spawnT=999999;
  /* 체크인 응대만 보기 위해 기존 대기/체크인 손님은 정리하고 빈 침대를 준비 */
  G.guests = G.guests.filter(g => g.state !== 'waitFront' && g.state !== 'checkin' && g.state !== 'toFront');
  for (const it of G.instances) if (__HA.ITEM_BY_ID[it.itemId].zoneTags.indexOf('bed') !== -1) { if (it.state !== 'ready') { it.state='ready'; it.reserved=[]; } }
  const k = (__HA.GUEST_ROSTER||[])[0];
  for (let i=0;i<n;i++) {
    G.guests.push({ id:'g_qburst_'+i, kindId:k.id, kind:k, x:G.entry.x, y:G.entry.y, path:[], state:'enter', timer:0, waitSec:0, patience:12, satisfaction:60, paid:0,
      roomUid:null, zoneId:null, stayZoneId:null, roomTier:1, comfort:0, cleanAtCheckout:100, serviceUid:null, serviceZoneId:null, serviceType:null,
      triedZones:[], servicesCount:0, svcOk:[], svcLate:0, hadRoom:false, svcPaid:false, bubble:'', bubbleT:0, isGuest:true, floor:0 });
  }
  window.__B = { maxCk:0, maxReserved:0, stands:{}, maxQueue:0 };
}"""

BURST_STEP_JS = """() => {
  const G=__HA.G, B=window.__B; let ck=0, wf=0; const stands={};
  for (const g of G.guests) { if (g.state==='checkin') ck++; else if (g.state==='waitFront') wf++; if (g.state==='checkin'||g.state==='waitFront') { if (g.m6711Stand) stands[g.m6711Stand]=1; } }
  let res=0; for (const it of G.instances) if (it.itemId==='LOB01') res=Math.max(res, (it.reserved||[]).length);
  B.maxCk=Math.max(B.maxCk,ck); B.maxQueue=Math.max(B.maxQueue,wf+ck); B.maxReserved=Math.max(B.maxReserved,res);
  for (const k in stands) B.stands[k]=1;
}"""


def burst_run(b, URL, ls, shots=None, tag='after'):
    ctx, pg, errs = boot_game(b, URL, ls)
    pg.evaluate(BURST_JS, 6)
    peak = 0
    for i in range(420):
        pg.evaluate("() => __HA.simulateSeconds(0.05)")
        pg.evaluate(BURST_STEP_JS)
        cur = pg.evaluate("() => { const G=__HA.G; let ck=0; for (const g of G.guests) if (g.state==='checkin') ck++; return ck; }")
        if cur > peak:
            peak = cur
    out = pg.evaluate("() => ({ maxCheckinConcurrent: window.__B.maxCk, maxDeskReserved: window.__B.maxReserved, maxQueue: window.__B.maxQueue, standCells: Object.keys(window.__B.stands).length, stands: Object.keys(window.__B.stands), cap: (window.__HA_M6711__ && window.__HA_M6711__.checkinCap) ? window.__HA_M6711__.checkinCap() : null, m6711: (window.__HA_M6711__ && window.__HA_M6711__.statsNow) ? window.__HA_M6711__.statsNow() : null })")
    out['errs'] = errs[:4]
    if shots:
        # 다시 폭주를 만들어 '여러 팀 동시 체크인' 순간을 캡처
        pg.evaluate(BURST_JS, 6)
        for i in range(420):
            pg.evaluate("() => __HA.simulateSeconds(0.05)")
            ck = pg.evaluate("() => { const G=__HA.G; let c=0; for (const g of G.guests) if (g.state==='checkin') c++; return c; }")
            if ck >= 2:
                break
        try:
            pg.evaluate("() => { try { const bx=document.querySelector('#m66Coach .m66-coach-x'); if (bx) bx.click(); } catch(e){} const v=__HA_VIEW3D__; if (v && v.setCam) { const c=v.camState(); v.setCam({gx:7.5, gz:11.2, ppuT: Math.max(c.ppuT, 46), snap:true}); } }")
            pg.wait_for_timeout(250)
            pg.evaluate("() => { try { const bx=document.querySelector('#m66Coach .m66-coach-x'); if (bx) bx.click(); } catch(e){} }")
            pg.wait_for_timeout(120)
        except Exception:
            pass
        pg.screenshot(path=str(shots))
        out['shot_state'] = pg.evaluate("() => (window.__HA_M6711__ && window.__HA_M6711__.checkinNow) ? window.__HA_M6711__.checkinNow() : null")
    ctx.close()
    return out


def scenario_s2_checkin_burst(b, URL_NEW, report):
    ls = fixture_ls()
    br = before_root()
    srv_b, port_b = server(br)
    try:
        before = burst_run(b, f'http://127.0.0.1:{port_b}/index.html', ls, shots=str(SHOTS / '_m6711_tmp' / 'before_checkin_burst.png'), tag='before')
    finally:
        srv_b.shutdown()
    after = burst_run(b, URL_NEW, ls, shots=str(SHOTS / 'm6711_checkin_parallel.png'), tag='after')
    print('[S2 burst before]', json.dumps(before, ensure_ascii=False)[:600])
    print('[S2 burst after ]', json.dumps(after, ensure_ascii=False)[:600])
    assert_true(before['maxCheckinConcurrent'] == 1, ('S2: 수정 전 체크인 동시 1팀 고정', before))
    assert_true(after['maxCheckinConcurrent'] >= 2, ('S2: 수정 후 체크인 동시 2팀 이상', after))
    assert_true(after['maxDeskReserved'] >= 2 and after['standCells'] >= 2, ('S2: 프런트 예약 슬롯·응대 칸 분산', after))
    assert_true(after.get('cap', 0) >= 2, ('S2: 리셉션 수 비례 체크인 슬롯', after.get('cap')))
    assert_true(len(after.get('errs') or []) == 0, ('S2: 콘솔 오류 0', after.get('errs')))
    report['S2'] = {'before': before, 'after': after, 'shot': str(SHOTS / 'm6711_checkin_parallel.png')}


# =============================================================================
# S3 — 서빙 현장 스크린샷 + 평판 알림 정확성 + P2 + 저장/재로드
# =============================================================================
def scenario_s3_serving_coach_p2(b, URL_NEW, report):
    ls = fixture_ls()
    ctx, pg, errs = boot_game(b, URL_NEW, ls)
    out = {}
    # --- 평판 알림(수정 후, 직원 충분): 고용 CTA가 뜨지 않는다 ---
    diag0 = pg.evaluate("""() => { __HA_M66__.resetRun(); __HA_M66__.tick(); return { d: __HA_M66__.diagnose().map(x=>({key:x.key, msg:x.msg, sub:x.sub, acts:x.actions.map(a=>a.label)})), coach: __HA_M66__.coachState() }; }""")
    print('[S3 diag0]', json.dumps(diag0, ensure_ascii=False)[:700])
    hire_sfx = [x for x in diag0['d'] if ('서빙 직원 고용' in x['acts'] or '리셉션 고용' in x['acts'])]
    assert_true(len(hire_sfx) == 0, ('S3: 직원 충분한데 고용 CTA 없음', diag0))
    out['diag_after'] = diag0
    # --- 서빙 병렬 현장 캡처 준비: 20초 진행 후 3F 바에서 일하는 서빙/바텐더가 보일 때 ---
    pg.evaluate("""() => { const M=window.__S3={served:0, workingBar:0, waits:0};
      const G=__HA.G; M.served0=G.stats.barServed; }""")
    captured = False
    for i in range(240):
        pg.evaluate("() => __HA.simulateSeconds(0.25)")
        if i >= 24:
            st = pg.evaluate("""() => { const G=__HA.G; let work=0, ws=0;
              for (const s of G.staff) { if (s.role!=='server' && s.role!=='bartender') continue; if (!s.jobId) continue; const j=G.jobs.find(x=>x.id===s.jobId); if (!j) continue; if (j.kind==='serve' && j.state==='working' && (s.floor|0)===2) work++; else if (j.kind==='serve' && j.requiredRole==='bartender' && s.role==='server' && j.state==='working') work++; }
              for (const g of G.guests) if (g.state==='waitServe') ws++;
              let show=false; try { show = !!(window.__HA_M51__ && __HA_M51__.isShowcasing && __HA_M51__.isShowcasing()); } catch(e){}
              let mod=false; try { mod = document.getElementById('modalBg').classList.contains('show'); } catch(e){}
              let cut=false; try { const ce=document.getElementById('m50Cut'); cut = !!(ce && !ce.hidden); } catch(e){}
              let fx=0; try { fx = (window.__HA_M51__ && __HA_M51__.fxActive) ? __HA_M51__.fxActive() : 0; } catch(e){}
              return { work, ws, barServed:G.stats.barServed, show, mod, cut, fx, m: window.__HA_M6711__?window.__HA_M6711__.statsNow():null }; }""")
            if st['work'] >= 1 and st['ws'] <= 2 and st['barServed'] >= 6 and not st['show'] and not st['mod'] and not st['cut'] and st.get('fx', 0) == 0:
                try:
                    pg.evaluate("() => { try { const bx=document.querySelector('#m66Coach .m66-coach-x'); if (bx) bx.click(); } catch(e){} try { __HA_M61__.switchFloor(2, {force:true}); } catch(e){} const v=__HA_VIEW3D__; if (v && v.setCam) { v.setCam({gx:17.4, gz:10.2, ppuT: 34, snap:true}); } }")
                    for _k in range(4):
                        cutv = pg.evaluate("() => { const el=document.getElementById('m50Cut'); const sk=document.getElementById('m50CutSkip'); if (el && !el.hidden && sk) { sk.click(); return true; } return false; }")
                        if not cutv:
                            break
                        pg.wait_for_timeout(150)
                    pg.wait_for_timeout(750)
                    chk = pg.evaluate("() => { const el=document.getElementById('m50Cut'); const bx=document.querySelector('#m66Coach .m66-coach-x'); if (bx) bx.click(); let fx=0; try { fx=(window.__HA_M51__&&__HA_M51__.fxActive)?__HA_M51__.fxActive():0; } catch(e){} return { cut: !!(el && !el.hidden), fx }; }")
                    if chk['cut'] or chk['fx'] > 0:
                        continue
                except Exception:
                    pass
                pg.evaluate("() => { try { const el=document.getElementById('m50Cut'); if (el) el.style.display='none'; const bx=document.querySelector('#m66Coach .m66-coach-x'); if (bx) bx.click(); } catch(e){} }")
                pg.wait_for_timeout(150)
                pg.screenshot(path=str(SHOTS / 'm6711_serving_no_bottleneck.png'))
                captured = True
                out['serving_shot_state'] = st
                break
    assert_true(captured, ('S3: 서빙 병렬 현장 캡처', out.get('serving_shot_state')))
    out['serving_after'] = pg.evaluate("() => ({ barServed:__HA.G.stats.barServed, m: window.__HA_M6711__?__HA_M6711__.statsNow():null })")
    # --- P2 돈 카드: 오늘 매출 합계 = 세부 합 (기타 시설/보너스 포함) ---
    try:
        pg.evaluate("() => { try { __HA_M6710__.closeInfo('x'); } catch(e){} }")
        pg.click('#moneyPill')
        pg.wait_for_timeout(320)
        c = pg.evaluate(CARD_JS)
        line = c['lines'][0] if c.get('lines') else ''
        m = re.search(r'오늘 매출 <b>([\d,]+)원</b> \(([^)]*)\)', line)
        assert_true(bool(m) and '기타 시설/보너스' in line, ('S3: 돈 카드 기타 시설/보너스 표기', line))
        total = int(m.group(1).replace(',', ''))
        parts = re.findall(r'([가-힣 ]+) ([\d,]+)', m.group(2))
        psum = sum(int(v.replace(',', '')) for _, v in parts)
        print('[S3 money]', json.dumps({'line': line, 'total': total, 'sum': psum, 'parts': parts}, ensure_ascii=False))
        assert_true(total == psum, ('S3: 돈 카드 합계 = 항목 합', total, psum, line))
        pg.evaluate("() => { try { __HA_M6710__.closeInfo('x'); } catch(e){} }")
        out['money_card'] = {'line': line, 'total': total, 'sum': psum}
    except AssertionError:
        raise
    except Exception as e:
        raise AssertionError('S3: 돈 카드 확인 실패 ' + str(e))
    # --- 평판 알림(직원 부족)은 여전히 고용 CTA를 보여준다 ---
    short = pg.evaluate("""() => {
      const G=__HA.G; G.guests = G.guests.filter(g => g.state !== 'waitServe');
      for (const s of G.staff.filter(x => x.role === 'server')) __HA.fireStaff(s.id);
      const k = __HA.GUEST_ROSTER[0];
      G.guests.push({ id:'g_q_s', kindId:k.id, kind:k, x:8, y:9, path:[], floor:0, state:'waitServe', paid:0, satisfaction:60, triedZones:[], servicesCount:0, svcOk:[], svcLate:0 });
      __HA_M66__.resetRun(); __HA_M66__.tick();
      return __HA_M66__.diagnose().map(x=>({key:x.key, msg:x.msg, sub:x.sub, acts:x.actions.map(a=>a.label)}));
    }""")
    print('[S3 short]', json.dumps(short, ensure_ascii=False)[:500])
    sv = [x for x in short if x['key'] == 'serve']
    assert_true(bool(sv) and any('서빙 직원 고용' in a for a in sv[0]['acts']), ('S3: 직원 부족 시 고용 CTA 유지', short))
    out['diag_short'] = short
    # --- 저장 → 재로드: 구출/체크인 상태 저장·복원 무손상 ---
    save = pg.evaluate("""() => { const G=__HA.G; G.cash=5000; const n0=G.staff.length; const ok=__HA.saveState(true); return { ok, day:G.day, staff:n0, m: window.__HA_M6711__?window.__HA_M6711__.statsNow():null }; }""")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1900)
    pg.evaluate(CLEAN_JS)
    pg.wait_for_timeout(300)
    rel = pg.evaluate("""() => { const G=__HA.G; let audit=null; try { audit=__HA_M61__.audit ? __HA_M61__.audit() : null; } catch(e){} return { day:G.day, guests:G.guests.length, staff:G.staff.length, audit: audit? {corrupt: audit.corrupt} : null }; }""")
    print('[S3 reload]', json.dumps({'save': save, 'reload': rel}, ensure_ascii=False)[:400])
    assert_true(rel['day'] >= 20 and rel['staff'] == save['staff'] and save['staff'] >= 30 and (rel['audit'] is None or rel['audit'].get('corrupt') is False), ('S3: 저장/재로드 무손상', save, rel))
    assert_true(len(errs) == 0, ('S3: 콘솔 오류 0', errs[:4]))
    out['reload'] = rel
    out['shot'] = str(SHOTS / 'm6711_serving_no_bottleneck.png')
    ctx.close()

    # --- P2 출석 2일차 문구(0/7 상태) — 타이틀 화면 카드 ---
    att = {'v': 1, 'week': 1, 'day': 0, 'dates': [], 'lastStampDate': '', 'drawReady': False, 'totals': {'stamps': 0, 'weeks': 0, 'draws': 0}, 'lastDraw': None}
    ctx2, pg2, errs2 = boot_title(b, URL_NEW, ls={'ha_m674_att': json.dumps(att)}, w=384, h=824)
    cell = pg2.evaluate("""() => { const c = [...document.querySelectorAll('#m674AttInline .m674a-cell')].find(x => (x.getAttribute('data-m674day')||'') === '2'); if (!c) return null; c.click(); return { tag: c.tagName, day: c.getAttribute('data-m674day') }; }""")
    pg2.wait_for_timeout(350)
    c2 = pg2.evaluate(CARD_JS)
    print('[S3 att2]', json.dumps({'cell': cell, 'card': {k: c2.get(k) for k in ('open', 'id', 'title', 'lines')}}, ensure_ascii=False)[:500])
    assert_true(cell is not None and c2.get('open') is True and c2.get('id') == 'att2', ('S3: 출석 2일차 칸 카드', cell, c2))
    assert_true('내일 열려요' in c2.get('title', '') and not any('2일 뒤' in l for l in c2.get('lines', [])), ('S3: 출석 2일차 내일 열려요(off-by-one 수정)', c2))
    out['att2'] = {'title': c2.get('title'), 'lines': c2.get('lines')}
    assert_true(len(errs2) == 0, ('S3: 타이틀 콘솔 오류 0', errs2[:4]))
    ctx2.close()
    report['S3'] = out


def main():
    report = {'build': BUILD, 'at': datetime.datetime.now().isoformat(timespec='seconds')}
    scenario_s0_static(report)
    srv, port = server(ROOT)
    URL = f'http://127.0.0.1:{port}/index.html'
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(headless=True, args=WEBGL_OFF)
            scenario_s1_before_after(b, URL, report)
            scenario_s2_checkin_burst(b, URL, report)
            scenario_s3_serving_coach_p2(b, URL, report)
            b.close()
    finally:
        srv.shutdown()
    (DATA / 'm6711_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('[ALL PASS] M6.7.11 QA S0~S3')


if __name__ == '__main__':
    main()
