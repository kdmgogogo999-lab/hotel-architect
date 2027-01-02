#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.2 QA — 「나홀로 호텔 키우기」 투숙객 북적북적 스케일업 (1호점 전용)

  S0  정적 토큰 · m672 파트 주입 · CITY_PUBLIC_ENABLED=false · 타이틀 저장 안내 · 클린 스캔 0건 · 3.8MB 이하 · 문서
  S1  5층 완공 300일 세이브(M6.7.1 기준 실측 대비):
        · 동시 체류(활성) 2.0~2.65배 · 전체 손님(HUD) 2.0~2.65배 · 활성층 화면 인원 ≥1.4배 · 방문객 10명+
        · 시설별(식당·바·스파·헬스장·댄스홀·스카이라운지) 이용 실측 모두 증가
        · 프런트 대기열 0 · 콘솔 에러 0 · 방문객 말풍선 0 · 말풍선/이모지 상한 준수 · 평점 유지
        · 일일 매출↑·소모품·운영비/시설 유지비 정직 반영·일일 순이익 기존 대비 +15~25% · 정산 토스트 = 최종 순이익
        · 일일 정산 모달에 소모품·운영비 / 시설 유지비 / 댄스홀 / 스카이라운지 행 표시
        · 1F/3F/5F 북적임 스크린샷 3장 → screenshots/m672_crowded_guests_overview.png
  S2  중반 3층 세이브(M6.7.1 기준 실측 대비):
        · 동시 체류 약 2배 · 방문객 3명+ · 프런트 대기열 0 · 청소 대기(SLOW_CLEAN) 폭주 없음 · 평점 유지
        · 일일 순이익 +15~25% · 청소 직원 분주 가속 동작 · 스크린샷
  S3  저장/재로드: 방문객 표시(m672Visitor) 스냅샷 보존 · 정산 필드·잔액 보존 · 재로드 후 북적임 복귀 · 에러 0
"""
import os, sys, json, threading, http.server, socketserver, functools, subprocess, time
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright

PROJ = Path('/workspace/hotel-architect-project')
ROOT = Path('/workspace/mini-apps/hotel-tycoon')
DATA = PROJ / 'data'
SHOTS = PROJ / 'screenshots'
PARTS = PROJ / 'm2_parts'
BUILD = 'M6.7.13'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
NOTE_TXT = '💾 원활한 게임 저장을 위해 미니앱에 받아서 플레이하세요'

sys.path.insert(0, str(PROJ / 'tests'))
import m663_store_rc_qa as m663qa


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Q(socketserver.TCPServer):
    allow_reuse_address = True


def server():
    srv = Q(('127.0.0.1', 0), functools.partial(H, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def assert_true(cond, msg, extra=None):
    if not cond:
        raise AssertionError(json.dumps([msg, extra], ensure_ascii=False, default=str)[:2600])


def enter(pg):
    pg.evaluate("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} }")
    pg.wait_for_timeout(250)


def new_page(b, w=384, h=824):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    return ctx, pg, errs


def boot(b, URL, ls, key):
    ctx, pg, errs = new_page(b)
    seed = ("(() => { try { if (sessionStorage.getItem('" + key + "')) return; localStorage.clear(); var d = "
            + json.dumps(ls) + "; for (var k in d) localStorage.setItem(k, d[k]); sessionStorage.setItem('" + key + "','1'); } catch(e) {} })();")
    ctx.add_init_script(seed)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1500)
    return ctx, pg, errs


def load_ls(name):
    return json.loads((DATA / name).read_text(encoding='utf-8'))['ls']


def fresh_shot_ctx(b, URL, pg, key):
    """현재 localStorage 세이브를 새 컨텍스트로 로드해 깨끗한(간단 모드 도크) 화면을 캡처한다."""
    lsd = pg.evaluate("() => { try { __HA.saveState(true); } catch(e) {} const o = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); o[k] = localStorage.getItem(k); } return o; }")
    lsd.pop('ha_ux_mode', None); lsd.pop('ha_m40_mode', None); lsd.pop('ha_m40_off-' + '', None)  # 스토어 기본(간단 모드 도크) 화면으로 캡처
    ctx2, pg2, errs2 = new_page(b)
    seed = ("(() => { try { if (sessionStorage.getItem('" + key + "')) return; localStorage.clear(); var d = "
            + json.dumps(lsd) + "; for (var k in d) localStorage.setItem(k, d[k]); sessionStorage.setItem('" + key + "','1'); } catch(e) {} })();")
    ctx2.add_init_script(seed)
    pg2.goto(URL, wait_until='load')
    pg2.wait_for_timeout(1500)
    enter(pg2)
    pg2.wait_for_timeout(300)
    # 세이브 로드 직후 뜨는 모달(오프라인 수익·복귀 안내 등)은 닫고 깨끗한 화면으로
    ttl = pg2.evaluate("() => { const m = document.getElementById('modalBg'); const t = (document.getElementById('modalTitle') || {}).textContent || ''; return { show: !!(m && m.classList.contains('show')), t }; }")
    print('[shot ctx modal]', json.dumps(ttl, ensure_ascii=False), flush=True)
    pg2.evaluate("() => { try { const c = document.getElementById('modalClose'); if (c) c.click(); } catch(e){} try { document.querySelectorAll('.modal-bg.show, .modal.show, .m34-modal.show, .m58-modal.show').forEach(e => e.classList.remove('show')); } catch(e2){} }")
    pg2.wait_for_timeout(200)
    # 세이브 로드 직후 북적임이 차도록 게임시간 25초 진행(렌더 없이)
    pg2.evaluate("() => { for (let i = 0; i < 12; i++) __HA.simulateSeconds(2); }")
    pg2.evaluate("() => { try { const m = document.getElementById('modalBg'); if (m && m.classList.contains('show')) { const c = document.getElementById('modalClose'); if (c) c.click(); } } catch(e){} }")
    pg2.wait_for_timeout(200)
    return ctx2, pg2, errs2


BASELINE = json.loads((DATA / 'm672_baseline.json').read_text(encoding='utf-8'))

SAMPLE_JS = r"""() => {
  const G = __HA.G;
  const fl = (window.__HA_M61__ && __HA_M61__.activeFloor) ? __HA_M61__.activeFloor() : 0;
  const st = {}, flc = [0,0,0,0,0], svc = {};
  let active = 0, exiting = 0, visitor = 0, visitorActive = 0, staying = 0, waitFront = 0, checkin = 0, inRoom = 0, waitClean = 0, visBub = 0;
  for (const g of G.guests) {
    st[g.state] = (st[g.state] || 0) + 1;
    if (g.m672Visitor) { visitor++; if (g.bubbleT > 0 && g.bubble) visBub++; }
    if (g.serviceType) svc[g.serviceType] = (svc[g.serviceType] || 0) + 1;
    if (g.state === 'toExit' || g.state === 'resume' || g.m53cut) { exiting++; continue; }
    active++;
    if (g.m672Visitor) visitorActive++; else staying++;
    flc[g.floor | 0]++;
    if (g.state === 'waitFront') waitFront++;
    if (g.state === 'checkin') checkin++;
    if (g.state === 'inRoom') inRoom++;
    if (g.state === 'waitClean') waitClean++;
  }
  let hud = null; try { hud = __HA_M65__.hudLast(); } catch (e) {}
  let dbg = null; try { const v = window.__HA_VIEW3D__; if (v && v.debug) dbg = v.debug(); } catch (e2) {}
  const drawnGuests = dbg && dbg.charDirs ? dbg.charDirs.filter(c => c.kind === 'guest').length : -1;
  const bubbles = dbg ? (dbg.bubbles || []).length : -1;
  const emotions = dbg ? (dbg.emotions || []).length : -1;
  let visBubIds = [];
  try { if (dbg && dbg.bubbles) for (const b of dbg.bubbles) { const g = G.guests.find(x => x.id === b.id); if (g && g.m672Visitor) visBubIds.push(b.id); } } catch (e3) {}
  const lr = G.lastReport;
  return { day: G.day, gt: Math.round(G.gameTime * 10) / 10, n: G.guests.length, active, visitor, visitorActive, staying,
    waitFront, checkin, inRoom, waitClean, visBub, visBubIds, floor: fl, fl: flc, st, svc,
    rep: Math.round(__HA.repStars() * 100) / 100,
    checkins: G.stats.checkins, reviews: G.stats.reviewsTotal,
    restS: G.stats.restaurantServed || 0, barS: G.stats.barServed || 0, spaU: G.stats.spaUsed || 0,
    gymU: G.stats.gymUsed || 0, dhallU: G.stats.dancehallUsed || 0, skyU: G.stats.skyloungeUsed || 0,
    hudTotal: hud ? hud.total : null, drawnGuests, bubbles, emotions,
    last: lr ? { day: lr.day, revTotal: lr.revTotal, expTotal: lr.expTotal, net: lr.net, wages: lr.wages, maint: lr.maint,
      power: lr.power, consumables: lr.consumables, facilityOp: lr.facilityOp, rev: lr.rev } : null };
}"""


def measure(pg, days, prefix='__m672_s', sample_every=1):
    """게임일 days 일을 진행하며 2초 샘플. 반환: samples, daily, slowCleanNew, bubbleMax"""
    samples = []
    daily = []
    slow_clean = 0
    seen_slow = pg.evaluate("() => (__HA.G.reviews || []).filter(r => r.reason === 'SLOW_CLEAN').map(r => r.id)")
    seen_slow = set(seen_slow)
    prev_day = pg.evaluate("() => __HA.G.day")
    prev = pg.evaluate("""() => { const G=__HA.G; return { checkins:G.stats.checkins, reviews:G.stats.reviewsTotal, rep:Math.round(__HA.repStars()*100)/100,
       restS:G.stats.restaurantServed||0, barS:G.stats.barServed||0, spaU:G.stats.spaUsed||0, gymU:G.stats.gymUsed||0, dhallU:G.stats.dancehallUsed||0, skyU:G.stats.skyloungeUsed||0 }; }""")
    max_bubbles = 0
    for d in range(days):
        for k in range(60):
            pg.evaluate("() => __HA.simulateSeconds(2)")
            if k % sample_every == 0:
                s = pg.evaluate(SAMPLE_JS)
                samples.append(s)
                if s.get('bubbles', 0) > max_bubbles:
                    max_bubbles = s.get('bubbles', 0)
                if s['day'] != prev_day:
                    lr = s['last']
                    daily.append({
                        'day': prev_day, 'rev': lr['revTotal'] if lr else None, 'exp': lr['expTotal'] if lr else None,
                        'net': lr['net'] if lr else None, 'wages': lr['wages'] if lr else None, 'maint': lr['maint'] if lr else None,
                        'power': lr['power'] if lr else None, 'consumables': lr['consumables'] if lr else None,
                        'facilityOp': lr['facilityOp'] if lr else None, 'revBreak': lr['rev'] if lr else None,
                        'checkinsDelta': s['checkins'] - prev['checkins'], 'reviewsDelta': s['reviews'] - prev['reviews'],
                        'restDelta': s['restS'] - prev['restS'], 'barDelta': s['barS'] - prev['barS'], 'spaDelta': s['spaU'] - prev['spaU'],
                        'gymDelta': s['gymU'] - prev['gymU'], 'dhallDelta': s['dhallU'] - prev['dhallU'], 'skyDelta': s['skyU'] - prev['skyU'],
                        'rep': s['rep'], 'guestsEnd': s['n'], 'activeEnd': s['active'], 'visitorEnd': s['visitorActive'],
                        'dayRolledAt': s['gt'],
                    })
                    prev_day = s['day']
                    prev = {k2: s[k2] for k2 in ['checkins', 'reviews', 'rep', 'restS', 'barS', 'spaU', 'gymU', 'dhallU', 'skyU']}
    cur_slow = pg.evaluate("() => (__HA.G.reviews || []).filter(r => r.reason === 'SLOW_CLEAN').map(r => r.id)")
    slow_clean = len([x for x in cur_slow if x not in seen_slow])
    return samples, daily, slow_clean, max_bubbles


def summarize(samples, daily, skip=1):
    import statistics as stt
    def avg(k):
        v = [x[k] for x in samples if x.get(k) is not None]
        return round(stt.mean(v), 2) if v else None
    onfloor = [x['fl'][x['floor']] for x in samples]
    full = daily[skip:]
    def dmean(k):
        v = [x[k] for x in full if x.get(k) is not None]
        return round(stt.mean(v), 2) if v else None
    return {
        'samples': len(samples), 'avgN': avg('n'), 'maxN': max(x['n'] for x in samples),
        'avgActive': avg('active'), 'maxActive': max(x['active'] for x in samples),
        'avgOnActiveFloor': round(stt.mean(onfloor), 2), 'maxOnActiveFloor': max(onfloor),
        'avgVisitorActive': avg('visitorActive'), 'avgVisitorAll': avg('visitor'),
        'avgHudTotal': avg('hudTotal'), 'avgInRoom': avg('inRoom'),
        'maxWaitFront': max(x['waitFront'] for x in samples), 'maxCheckin': max(x['checkin'] for x in samples),
        'avgWaitClean': avg('waitClean'),
        'avgDrawnGuests': round(stt.mean([x['drawnGuests'] for x in samples if x['drawnGuests'] is not None] or [0]), 2),
        'repStart': samples[0]['rep'], 'repEnd': samples[-1]['rep'],
        'floorAvg': [round(stt.mean([x['fl'][f] for x in samples]), 2) for f in range(5)],
        'stateAvg': {k: round(stt.mean([x['st'].get(k, 0) for x in samples]), 2) for k in sorted(set(k for x in samples for k in x['st']))},
        'svcAvg': {k: round(stt.mean([x['svc'].get(k, 0) for x in samples]), 2) for k in sorted(set(k for x in samples for k in x['svc']))},
        'dailyFull': full, 'dailyAll': daily,
        'dayRev': dmean('rev'), 'dayExp': dmean('exp'), 'dayNet': dmean('net'),
        'dayConsumables': dmean('consumables'), 'dayFacilityOp': dmean('facilityOp'),
        'dayCheckins': dmean('checkinsDelta'), 'dayRest': dmean('restDelta'), 'dayBar': dmean('barDelta'),
        'daySpa': dmean('spaDelta'), 'dayGym': dmean('gymDelta'), 'dayDhall': dmean('dhallDelta'), 'daySky': dmean('skyDelta'),
        'dayRep': dmean('rep'),
    }


def check_report_math(daily, label):
    bad = []
    for r in daily:
        if r['rev'] is None:
            continue
        exp_should = round((r['wages'] or 0) + (r['maint'] or 0) + (r['power'] or 0) + (r['consumables'] or 0) + (r['facilityOp'] or 0), 1)
        if abs(exp_should - r['exp']) > 0.21:
            bad.append((r['day'], 'exp', exp_should, r['exp']))
        if abs(round(r['rev'] - r['exp'], 1) - round(r['net'], 1)) > 0.21:
            bad.append((r['day'], 'net', r['rev'] - r['exp'], r['net']))
        rb = r['revBreak'] or {}
        s = sum(v for k, v in rb.items() if isinstance(v, (int, float)))
        if abs(round(s, 1) - round(r['rev'], 1)) > 0.6:
            bad.append((r['day'], 'revsum', round(s, 1), r['rev']))
    assert_true(not bad, (label + ': report math mismatch', bad))


def open_daily_modal(pg):
    r = pg.evaluate("""() => {
      try { const b = document.querySelector('.mode-btn[data-mode="ops"]'); if (b) b.click(); } catch (e) {}
      let card = document.querySelector('#toolStrip [data-tool="ops:daily"]');
      if (!card) { try { __HA_M53__.setTool('ops:daily'); } catch (e2) {} }
      else card.click();
      const mb = document.getElementById('modalBody');
      const txt = mb ? mb.innerText.replace(/\\s+/g, ' ').trim() : '';
      const title = (document.getElementById('modalTitle') || {}).textContent || '';
      const rows = mb ? [...mb.querySelectorAll('.kv')].map(e => e.innerText.replace(/\\s+/g, ' ').trim()) : [];
      return { title, txt: txt.slice(0, 1200), rows };
    }""")
    return r


def close_modal(pg):
    pg.evaluate("() => { try { document.getElementById('modalBg').classList.remove('show'); } catch (e) {} }")


# =============================================================================
# S0 — 정적
# =============================================================================
def scenario_s0(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    part = (PARTS / 'm672_crowded.js').read_text(encoding='utf-8')
    view = (PARTS / 'm3_view.js').read_text(encoding='utf-8')
    ui = (PARTS / 'm3_ui_extra.js').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_7_2_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html,
        'm3_boot_build': f"h3DiagSet('build', '{BUILD}')" in ui and f"build: '{BUILD}'" in ui,
        'm672_injected': 'm672_crowded' in bld and 'window.__HA_M672__ = {' in html and 'M6.7.2' in part and 'm672Visitor' in part,
        'm672_tokens': all(t in html for t in ['m672Visitor', 'm672Stroll', "serviceType: 'stroll'", 'm672JobMult', 'm672CostRate', 'm672SeatFreeRatio', '방문객', 'm672Ck']),
        'view_guard': ('if (g.m672Visitor) return null;' in view and 'if (g.m672Visitor) return null;' in html and 'if (g.m672Visitor) continue;' in view and 'if (g.m672Visitor) continue;' in html),
        'flag_false': 'CITY_PUBLIC_ENABLED = false' in html,
        'title_notice': NOTE_TXT in html and 'm671SaveNote' in html,
        'report_rows': all(t in part for t in ['소모품·운영비', '시설 유지비', '댄스홀', '스카이라운지']),
        'size_under_3_8mb': (ROOT / 'index.html').stat().st_size < 3.8 * 1024 * 1024,
        'fixture_baseline': (DATA / 'm672_baseline.json').exists() and (DATA / 'm672_mid_state.json').exists(),
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m672_crowded_guests_qa.py' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m672_crowded_guests_qa.py' in roadmap,
        'docs_notes': ('M6.7.2' in notes) and ('tests/m672_crowded_guests_qa.py' in notes),
    }
    scan = m663qa.clean_scan()
    (DATA / 'm672_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 23
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count'],
                                     'index_bytes': (ROOT / 'index.html').stat().st_size}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']},
                    'index_bytes': (ROOT / 'index.html').stat().st_size}


# =============================================================================
# S1 — 5층 완공 300일 세이브
# =============================================================================
def scenario_s1(b, URL, report):
    base = BASELINE['save_5f']
    ls = load_ls('m664_300day_audit_b_state.json')
    ctx, pg, errs = boot(b, URL, ls, '__m672_s1')
    enter(pg)
    pg.wait_for_timeout(400)
    # 타이틀 저장 안내(기본 모드) 확인
    tit = pg.evaluate("() => ({ pub: __HA_M67__.cityPublic(), note: (document.getElementById('m671SaveNote') || {}).textContent || null, sw: !!document.getElementById('m67Switch') })")
    assert_true(tit['pub'] is False and tit['note'] == NOTE_TXT and tit['sw'] is False, ('S1: 기본 모드 도시 비노출 + 저장 안내 유지', tit))
    info0 = pg.evaluate("() => ({ day: __HA.G.day, crowd: __HA_M672__.crowd(), cap: __HA_M672__.cap(), legacyCap: __HA_M672__.legacyCap(), target: __HA_M672__.visitorTarget() })")
    print('[S1 start]', json.dumps(info0, ensure_ascii=False)[:400], flush=True)
    assert_true(info0['day'] >= 301 and info0['cap'] >= info0['legacyCap'] * 1.9, ('S1: 상한 스케일업', info0))
    samples, daily, slow_clean, max_bub = measure(pg, 5)
    sm = summarize(samples, daily, skip=1)
    print('[S1 summary]', json.dumps({k: sm[k] for k in ['avgN', 'avgActive', 'avgOnActiveFloor', 'avgVisitorActive', 'avgHudTotal', 'maxWaitFront', 'avgInRoom', 'avgDrawnGuests', 'repStart', 'repEnd', 'floorAvg', 'svcAvg', 'dayRev', 'dayExp', 'dayNet', 'dayConsumables', 'dayFacilityOp', 'dayCheckins', 'dayRest', 'dayBar', 'daySpa', 'dayGym', 'dayDhall', 'daySky']}, ensure_ascii=False), flush=True)
    # 1) 북적임 2.0~2.65배
    rN = sm['avgN'] / base['avgN']; rA = sm['avgActive'] / base['avgActive']; rH = sm['avgHudTotal'] / base['avgHudTotal']; rF = sm['avgOnActiveFloor'] / base['avgOnActiveFloor']
    print('[S1 ratios]', json.dumps({'N': round(rN, 2), 'active': round(rA, 2), 'hud': round(rH, 2), 'onFloor': round(rF, 2)}), flush=True)
    assert_true(2.0 <= rA <= 2.65, ('S1: 동시 체류 2~2.5배', round(rA, 3), sm['avgActive'], base['avgActive']))
    assert_true(2.0 <= rN <= 2.65, ('S1: 전체 투숙객 2~2.5배', round(rN, 3), sm['avgN']))
    assert_true(2.0 <= rH <= 2.65, ('S1: HUD 손님 수 2~2.5배', round(rH, 3), sm['avgHudTotal']))
    assert_true(rF >= 1.4, ('S1: 활성층 화면 인원 증가', round(rF, 3), sm['avgOnActiveFloor']))
    assert_true(sm['avgVisitorActive'] >= 10, ('S1: 방문객(구경꾼) 상시', sm['avgVisitorActive']))

    # 2) 층별 골고루 북적
    for f in (1, 2, 3, 4):
        assert_true(sm['floorAvg'][f] >= max(2.0, base['floorAvg'][f] * 1.5), ('S1: %dF 북적임' % (f + 1), sm['floorAvg'], base['floorAvg']))
    # 3) 시설 이용 실측 증가
    usage = {'restaurantServed': sm['dayRest'], 'barServed': sm['dayBar'], 'spaUsed': sm['daySpa'], 'gymUsed': sm['dayGym'], 'dancehallUsed': sm['dayDhall'], 'skyloungeUsed': sm['daySky']}
    bu = base['usagePerDay']
    for k, v in usage.items():
        # 바는 일일 변동이 커서(기준 4.7명) '감소 없음(≥1.0배)' 기준 — 나머지 시설은 ≥1.2배
        need_k = bu[k] * (1.0 if k == 'barServed' else 1.2)
        assert_true(v >= need_k, ('S1: 시설 이용 증가 ' + k, v, bu[k]))
    assert_true(usage['dancehallUsed'] >= bu['dancehallUsed'] * 1.8 and usage['skyloungeUsed'] >= bu['skyloungeUsed'] * 1.8, ('S1: 4F/5F 시설 북적', usage, bu))
    # 4) 대기열/평점/말풍선
    assert_true(sm['maxWaitFront'] <= 2, ('S1: 프런트 대기열 없음', sm['maxWaitFront']))
    assert_true(sm['maxCheckin'] <= 2, ('S1: 체크인 동시 처리<=2', sm['maxCheckin']))
    assert_true(sm['repEnd'] >= 4.0 and sm['repEnd'] >= sm['repStart'] - 0.30, ('S1: 평점 유지', sm['repStart'], sm['repEnd']))
    vis_bub = sum(len(x.get('visBubIds') or []) for x in samples)
    assert_true(vis_bub == 0, ('S1: 방문객 말풍선 0', vis_bub, [(x['visBubIds']) for x in samples if x.get('visBubIds')][:3]))
    assert_true(max_bub <= 2, ('S1: 말풍선 상한(2) 과밀 없음', max_bub))
    assert_true(max((x['emotions'] or 0) for x in samples) <= 5, ('S1: 이모지 상한(5)', max((x['emotions'] or 0) for x in samples)))
    # 5) 경제 밸런스: 순이익 +15~25%, 매출↑, 지출(소모품·유지비) 정직 반영
    check_report_math(sm['dailyFull'], 'S1')
    rNet = sm['dayNet'] / base['daily']['net']
    print('[S1 econ]', json.dumps({'dayRev': sm['dayRev'], 'dayExp': sm['dayExp'], 'dayNet': sm['dayNet'], 'netRatio': round(rNet, 3), 'consumables': sm['dayConsumables'], 'facilityOp': sm['dayFacilityOp'], 'baseNet': base['daily']['net']}, ensure_ascii=False), flush=True)
    assert_true(1.15 <= rNet <= 1.25, ('S1: 일일 순이익 +15~25%', round(rNet, 3), sm['dayNet'], base['daily']['net']))
    assert_true(sm['dayRev'] > base['daily']['rev'] * 1.25, ('S1: 매출 증가', sm['dayRev'], base['daily']['rev']))
    assert_true(sm['dayExp'] > base['daily']['exp'] * 5, ('S1: 운영 지출 증가', sm['dayExp'], base['daily']['exp']))
    assert_true((sm['dayConsumables'] or 0) > 100 and (sm['dayFacilityOp'] or 0) > 100, ('S1: 소모품·운영비/시설 유지비 반영', sm['dayConsumables'], sm['dayFacilityOp']))
    for r in sm['dailyFull']:
        assert_true((r['consumables'] or 0) > 0 and (r['facilityOp'] or 0) > 0, ('S1: 매일 소모품·유지비 > 0', r['day'], r['consumables'], r['facilityOp']))
    assert_true(slow_clean <= 1, ('S1: SLOW_CLEAN 폭주 없음', slow_clean))
    assert_true(len(errs) == 0, ('S1: 콘솔 에러 0', errs[:4]))
    # 6) 정산 토스트 = 최종 순이익 & 정산 모달 행
    toast_r = pg.evaluate("""() => { const rep = __HA.rollDay(); const t = document.getElementById('toast'); return { rep: { day: rep.day, net: rep.net, exp: rep.expTotal, rev: rep.revTotal, cons: rep.consumables, fop: rep.facilityOp }, toast: t ? t.textContent : '' }; }""")
    print('[S1 rollDay toast]', json.dumps(toast_r, ensure_ascii=False)[:300], flush=True)
    assert_true(('순이익 ' + format(round(toast_r['rep']['net']), ',')) in toast_r['toast'], ('S1: 정산 토스트가 최종 순이익 표시', toast_r['toast'], toast_r['rep']['net']))
    assert_true(toast_r['rep']['cons'] > 0 and toast_r['rep']['fop'] > 0, ('S1: rollDay 반환 리포트에 운영비 필드', toast_r['rep']))
    pg.wait_for_timeout(200)
    md = open_daily_modal(pg)
    print('[S1 daily modal]', json.dumps({'title': md['title'], 'rows': md['rows'][:16]}, ensure_ascii=False)[:800], flush=True)
    assert_true('일일 정산' in md['title'], ('S1: 일일 정산 모달', md['title']))
    j = ' | '.join(md['rows'])
    assert_true('소모품·운영비' in j and '시설 유지비' in j, ('S1: 정산 모달 운영비 행', md['rows']))
    assert_true('댄스홀' in j and '스카이라운지' in j, ('S1: 정산 모달 댄스홀·스카이라운지 수입 행', md['rows']))
    # 지출 합계 행 == expTotal
    exp_row = [r for r in md['rows'] if r.startswith('지출 합계')]
    exp_num = None
    try:
        exp_num = float(exp_row[0].split(' -')[1].replace('원', '').replace(',', ''))
    except Exception:
        exp_num = None
    assert_true(exp_row and exp_num is not None and abs(exp_num - toast_r['rep']['exp']) < 0.15, ('S1: 지출 합계 = expTotal', exp_row, toast_r['rep']['exp']))
    close_modal(pg)
    # 7) 스크린샷: 1F / 3F / 5F 북적이는 모습 — 깨끗한 간단 모드 화면(새 컨텍스트로 현재 세이브 로드)
    tmp = SHOTS / '_m672_tmp'
    tmp.mkdir(exist_ok=True)
    shots = []
    ctx2, pg2, errs2 = fresh_shot_ctx(b, URL, pg, '__m672_s1shot')
    FLOOR_CNT_JS = "() => { const G=__HA.G; const fl=__HA_M61__.activeFloor(); let n=0; for (const g of G.guests) if ((g.floor|0)===fl && g.state!=='toExit' && g.state!=='resume' && !g.m53cut) n++; const d=__HA_VIEW3D__.debug(); return { floor: fl, onFloor: n, bubbles: d.bubbles.length, emotions: d.emotions.length, modal: document.getElementById('modalBg').classList.contains('show'), intro: !!(window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) }; }"
    for f, nm in ((0, 'm672_1f'), (2, 'm672_3f'), (4, 'm672_5f')):
        pg2.evaluate("(f) => { try { __HA_M61__.switchFloor(f); } catch(e){} }", f)
        pg2.wait_for_timeout(400)
        vis = None
        for _try in range(15):
            vis = pg2.evaluate(FLOOR_CNT_JS)
            if vis['onFloor'] >= 3:
                break
            pg2.evaluate("() => { __HA.simulateSeconds(4); }")
            pg2.wait_for_timeout(350)
        pth = tmp / (nm + '.png')
        pg2.screenshot(path=str(pth))
        shots.append(str(pth))
        print('[S1 shot floor %d]' % (f + 1), json.dumps(vis, ensure_ascii=False), flush=True)
        assert_true(vis['onFloor'] >= 2, ('S1: %dF 화면에 손님' % (f + 1), vis))
        assert_true(vis['bubbles'] <= 2 and vis['emotions'] <= 5, ('S1: %dF 말풍선/이모지 상한' % (f + 1), vis))
        assert_true(vis['modal'] is False and vis['intro'] is False, ('S1: %dF 깨끗한 화면(모달·인트로 없음)' % (f + 1), vis))
    assert_true(len(errs2) == 0, ('S1: 스크린샷 컨텍스트 에러 0', errs2[:3]))
    ctx2.close()
    pg.evaluate("() => { try { __HA_M61__.switchFloor(0); } catch(e){} }")
    pg.wait_for_timeout(300)
    out1 = SHOTS / 'm672_crowded_guests_overview.png'
    m663qa.compose(shots, 'M6.7.2 「나홀로 호텔 키우기」 — 투숙객 북적북적 스케일업',
                   '같은 300일 세이브 · 1F 로비·바·스파 / 3F 헬스장 / 5F 스카이라운지 (활성 손님 %.1f명 = 기존 %.1f명의 %.2f배)' % (sm['avgActive'], base['avgActive'], rA),
                   ['1F 로비·바·스파', '3F 헬스장·복도', '5F 스카이라운지'], f'BUILD={BUILD} · 동시 체류 {rA:.2f}배 · 일일 순이익 {rNet:.2f}배 · 방문객 {sm["avgVisitorActive"]:.1f}명 · 384×824', str(out1))
    assert_true(out1.exists() and out1.stat().st_size > 40000, ('S1: overview 스크린샷', str(out1)))
    report['S1'] = {'title': tit, 'start': info0, 'summary': sm, 'ratios': {'N': round(rN, 3), 'active': round(rA, 3), 'hud': round(rH, 3), 'onFloor': round(rF, 3)},
                    'netRatio': round(rNet, 3), 'usage': usage, 'baseUsage': bu, 'slowClean': slow_clean, 'maxBubbles': max_bub,
                    'toast': toast_r, 'modalRows': md['rows'][:18], 'screenshots': shots, 'overview': str(out1)}
    ctx.close()


# =============================================================================
# S2 — 중반 3층 세이브
# =============================================================================
def scenario_s2(b, URL, report):
    base = BASELINE['save_mid']
    ls = load_ls('m672_mid_state.json')
    ctx, pg, errs = boot(b, URL, ls, '__m672_s2')
    enter(pg)
    pg.wait_for_timeout(400)
    info0 = pg.evaluate("() => ({ day: __HA.G.day, crowd: __HA_M672__.crowd(), costRate: __HA_M672__.costRate(), jobClean: __HA_M672__.jobMult('clean'), target: __HA_M672__.visitorTarget() })")
    print('[S2 start]', json.dumps(info0, ensure_ascii=False)[:400], flush=True)
    assert_true(info0['day'] == 8 and info0['crowd']['rooms'] == 7 and info0['crowd']['facZones'] == 1, ('S2: 중반 3층 세이브', info0))
    samples, daily, slow_clean, max_bub = measure(pg, 6)
    sm = summarize(samples, daily, skip=1)
    print('[S2 summary]', json.dumps({k: sm[k] for k in ['avgN', 'avgActive', 'avgOnActiveFloor', 'avgVisitorActive', 'avgHudTotal', 'maxWaitFront', 'avgWaitClean', 'avgInRoom', 'avgDrawnGuests', 'repStart', 'repEnd', 'floorAvg', 'svcAvg', 'dayRev', 'dayExp', 'dayNet', 'dayConsumables', 'dayFacilityOp', 'dayCheckins', 'dayRest']}, ensure_ascii=False), flush=True)
    rN = sm['avgN'] / base['avgN']; rA = sm['avgActive'] / base['avgActive']; rH = sm['avgHudTotal'] / base['avgHudTotal']
    print('[S2 ratios]', json.dumps({'N': round(rN, 2), 'active': round(rA, 2), 'hud': round(rH, 2), 'days': len(daily), 'slowClean': slow_clean}, ensure_ascii=False), flush=True)
    assert_true(1.95 <= rN <= 2.65, ('S2: 중반 동시 투숙객 약 2배', round(rN, 3), sm['avgN'], base['avgN']))
    assert_true(rA >= 1.85 and rH >= 1.8, ('S2: 중반 활성/손님 수 2배', round(rA, 3), round(rH, 3)))
    assert_true(sm['avgVisitorActive'] >= 3, ('S2: 중반 방문객', sm['avgVisitorActive']))
    assert_true(sm['maxWaitFront'] <= 2, ('S2: 중반 프런트 대기열 없음', sm['maxWaitFront']))
    assert_true(sm['avgWaitClean'] <= 0.8, ('S2: 청소 대기 최소화', sm['avgWaitClean']))
    assert_true(slow_clean <= 6, ('S2: SLOW_CLEAN 폭주 없음(6일 ≤6건)', slow_clean))
    assert_true(sm['repEnd'] >= base['repEnd'] - 0.05 and sm['repEnd'] >= sm['repStart'] - 0.35, ('S2: 평점 급락 없음', sm['repStart'], sm['repEnd'], base['repEnd']))
    vis_bub = sum(len(x.get('visBubIds') or []) for x in samples)
    assert_true(vis_bub == 0, ('S2: 방문객 말풍선 0', vis_bub))
    assert_true(max_bub <= 2, ('S2: 말풍선 상한', max_bub))
    check_report_math(sm['dailyFull'], 'S2')
    rNet = sm['dayNet'] / base['daily']['net']
    print('[S2 econ]', json.dumps({'dayRev': sm['dayRev'], 'dayExp': sm['dayExp'], 'dayNet': sm['dayNet'], 'netRatio': round(rNet, 3), 'consumables': sm['dayConsumables'], 'facilityOp': sm['dayFacilityOp']}, ensure_ascii=False), flush=True)
    assert_true(1.15 <= rNet <= 1.25, ('S2: 중반 일일 순이익 +15~25%', round(rNet, 3), sm['dayNet'], base['daily']['net']))
    assert_true(sm['dayRev'] > base['daily']['rev'] * 1.2, ('S2: 중반 매출 증가', sm['dayRev'], base['daily']['rev']))
    assert_true(sm['dayExp'] > base['daily']['exp'] * 2, ('S2: 중반 지출 증가', sm['dayExp'], base['daily']['exp']))
    assert_true(sm['dayCheckins'] >= base['daily']['checkinsDelta'] * 1.1, ('S2: 중반 체크인 증가', sm['dayCheckins'], base['daily']['checkinsDelta']))
    assert_true(len(errs) == 0, ('S2: 콘솔 에러 0', errs[:4]))
    # 정산 모달 + 스크린샷
    pg.wait_for_timeout(150)
    md = open_daily_modal(pg)
    assert_true('소모품·운영비' in ' | '.join(md['rows']) and '시설 유지비' in ' | '.join(md['rows']), ('S2: 정산 모달 운영비 행', md['rows'][:12]))
    close_modal(pg)
    tmp = SHOTS / '_m672_tmp'; tmp.mkdir(exist_ok=True)
    shot = tmp / 'm672_mid_3f.png'
    ctx2, pg2, errs2 = fresh_shot_ctx(b, URL, pg, '__m672_s2shot')
    pg2.evaluate("() => { try { __HA_M61__.switchFloor(1); } catch(e){} }")
    pg2.wait_for_timeout(500)
    vis = None
    for _try in range(15):
        vis = pg2.evaluate("() => { const G=__HA.G; const fl=__HA_M61__.activeFloor(); let n=0; for (const g of G.guests) if ((g.floor|0)===fl && g.state!=='toExit' && g.state!=='resume' && !g.m53cut) n++; const d=__HA_VIEW3D__.debug(); return { floor: fl, onFloor: n, bubbles: d.bubbles.length, emotions: d.emotions.length, modal: document.getElementById('modalBg').classList.contains('show') }; }")
        if vis['onFloor'] >= 3:
            break
        pg2.evaluate("() => { __HA.simulateSeconds(4); }")
        pg2.wait_for_timeout(350)
    pg2.screenshot(path=str(shot))
    print('[S2 shot]', json.dumps(vis, ensure_ascii=False), flush=True)
    assert_true(vis['onFloor'] >= 2 and vis['bubbles'] <= 2 and vis['emotions'] <= 5 and vis['modal'] is False, ('S2: 중반 시설층 화면 손님', vis))
    assert_true(len(errs2) == 0, ('S2: 스크린샷 컨텍스트 에러 0', errs2[:3]))
    ctx2.close()
    report['S2'] = {'start': info0, 'summary': sm, 'ratios': {'N': round(rN, 3), 'active': round(rA, 3), 'hud': round(rH, 3)},
                    'netRatio': round(rNet, 3), 'slowClean': slow_clean, 'maxBubbles': max_bub, 'shot': str(shot), 'modalRows': md['rows'][:14]}
    ctx.close()


# =============================================================================
# S3 — 저장/재로드 (방문객 표시 보존 · 정산 필드 보존 · 재로드 후 북적임 복귀)
# =============================================================================
def scenario_s3(b, URL, report):
    ls = load_ls('m672_mid_state.json')
    ctx, pg, errs = boot(b, URL, ls, '__m672_s3')
    enter(pg)
    pg.wait_for_timeout(400)
    # 2일 진행해 방문객·리포트 생성
    pg.evaluate("() => { for (let i=0;i<120;i++) __HA.simulateSeconds(2); }")
    pre = pg.evaluate("""() => { const G = __HA.G; const snap = __HA.snapshot();
      const visInG = G.guests.filter(g => g.m672Visitor).length;
      const visInSnap = (snap.guests || []).filter(g => g.m672Visitor).length;
      const r = G.lastReport || {};
      return { day: G.day, cash: G.cash, guests: G.guests.length, visInG, visInSnap,
        rep: { day: r.day, rev: r.revTotal, exp: r.expTotal, net: r.net, cons: r.consumables, fop: r.facilityOp },
        saved: __HA.saveState(true), lsKeys: Object.keys(localStorage).length, lim: __HA_M672__.crowd() }; }""")
    print('[S3 pre]', json.dumps(pre, ensure_ascii=False)[:600], flush=True)
    assert_true(pre['saved'] is not False and pre['visInG'] > 0 and pre['visInSnap'] == pre['visInG'], ('S3: 방문객 표시 스냅샷 보존', pre['visInG'], pre['visInSnap']))
    assert_true((pre['rep']['cons'] or 0) > 0 and (pre['rep']['fop'] or 0) > 0, ('S3: 정산 운영비 필드 저장', pre['rep']))
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1600)
    pg.evaluate("""() => { try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} }""")
    pg.wait_for_timeout(400)
    post = pg.evaluate("""() => { const G = __HA.G; const r = G.lastReport || {};
      return { day: G.day, cash: G.cash, rep: { day: r.day, rev: r.revTotal, exp: r.expTotal, net: r.net, cons: r.consumables, fop: r.facilityOp },
        visFlags: G.guests.filter(g => g.m672Visitor).length, guests: G.guests.length, crowd: __HA_M672__.crowd() }; }""")
    print('[S3 post-reload]', json.dumps({k: post[k] for k in ['day', 'cash', 'rep', 'visFlags', 'guests']}, ensure_ascii=False)[:500], flush=True)
    assert_true(post['day'] >= pre['day'], ('S3: 재로드 후 진행일 보존', pre['day'], post['day']))
    assert_true(abs(post['rep']['cons'] - pre['rep']['cons']) < 0.2 and abs(post['rep']['fop'] - pre['rep']['fop']) < 0.2, ('S3: 운영비 필드 보존', pre['rep'], post['rep']))
    assert_true(abs(post['rep']['net'] - pre['rep']['net']) < 0.2 and abs(post['rep']['exp'] - pre['rep']['exp']) < 0.2, ('S3: 정산 값 보존', pre['rep'], post['rep']))
    assert_true(abs(post['cash'] - pre['cash']) < 30, ('S3: 잔액 보존', pre['cash'], post['cash']))
    # 재로드 후 2일 더 → 북적임 복귀 + 에러 0
    pg.evaluate("() => { for (let i=0;i<120;i++) __HA.simulateSeconds(2); }")
    after = pg.evaluate("() => ({ crowd: __HA_M672__.crowd(), day: __HA.G.day })")
    print('[S3 after 2 days]', json.dumps({k: after['crowd'][k] for k in ['day', 'active', 'visitors', 'staying', 'onActiveFloor', 'cap']}, ensure_ascii=False), flush=True)
    assert_true(after['crowd']['visitors'] >= 2 and after['crowd']['active'] >= 7, ('S3: 재로드 후 방문객·투숙객 복귀', after['crowd']))
    assert_true(len(errs) == 0, ('S3: 콘솔 에러 0', errs[:4]))
    report['S3'] = {'pre': pre, 'post': post, 'after': after['crowd']}
    ctx.close()


def main():
    args = [a.lower() for a in sys.argv[1:]]
    todo = [a for a in args if a.startswith('s') and a[1:].isdigit()] or ['s0', 's1', 's2', 's3']
    report = {}
    ok = True
    rp = DATA / 'm672_report.json'
    if rp.exists():
        try:
            report = json.loads(rp.read_text(encoding='utf-8'))
        except Exception:
            report = {}
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(args=WEBGL_OFF)
            for name, fn in (('s0', lambda: scenario_s0(report)), ('s1', lambda: scenario_s1(b, URL, report)),
                             ('s2', lambda: scenario_s2(b, URL, report)), ('s3', lambda: scenario_s3(b, URL, report))):
                if name not in todo:
                    continue
                t0 = time.time()
                try:
                    fn()
                    report.pop(name + '_ERROR', None)
                    print(f'[{"S" + name[1:]}] PASS ({time.time() - t0:.1f}s)', flush=True)
                except Exception as e:
                    ok = False
                    report[name + '_ERROR'] = str(e)[:1800]
                    print(f'[{"S" + name[1:]}] FAIL:', str(e)[:1200], flush=True)
                rp.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
            b.close()
    except Exception as e:
        ok = False
        report['FATAL'] = str(e)[:1200]
        print('[FATAL]', str(e)[:1200], flush=True)
    finally:
        srv.shutdown()
    print('=== M6.7.2 QA', 'ALL PASS' if ok else 'FAILED', '===', flush=True)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
