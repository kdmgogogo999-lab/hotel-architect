#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.6.5 QA — 300게임일 무치트 건강검진 감사(data/m664_300day_audit.md) P1 2건 + P2 1건

  S0  정적 (BUILD=M6.6.5 · m665 파트 주입 · m64 선건설 보상 훅 · m62 goalChip 훅 · 문서 · 클린 스캔 0건)
  S1  [P1-1] 간단 모드에서 목표 5단계 「도시의 랜드마크」 실제 달성 가능 확인
      · 실제 300게임일 무치트 플레이 세이브(런 B, M6.6.4 실플레이 산출물)를 M6.6.5 로 이어 열어
        '전 시설 운영' 8/8(기존 ZONE_ORDER 7종은 backoffice 없음 → 6/7 막힘) 확인
      · 간단 모드 [시설] 목록이 요구 시설 6종을 모두 제공하는지 확인
      · 같은 세이브로 정상 정책(__AUDIT__ 만 사용, 수치 직접 조작 0)으로 시간을 진행해 5단계 달성 확인
  S2  [P1-2] 4F·5F 퀘스트 오픈 전 시설 선건설 → 퀘스트 도달 시 DJ·라운지 매니저 무료 1회 지급
      + 저장·reload 후 중복 지급 0건 · 구 세이브(legacy)는 기존처럼 보상 없이 legacyDone/skippedAll 유지
  S3  [P2] 5F 완공 후 goalChip 이 실제 남은 조건(평판 4.5★·누적 투숙객·고유 손님·전 시설 수·스파 짓기)을
      결론형 한 줄로 가리키는지 확인
"""
import os, sys, json, threading, http.server, socketserver, functools, time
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
HELP = PROJ / 'tests' / 'm664_300day_audit_helpers.js'
BUILD = 'M6.6.5'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']

sys.path.insert(0, str(PROJ / 'tests'))
import m663_store_rc_qa as m663qa  # clean_scan() 재사용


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


def boot(b, URL):
    ctx, pg, errs = new_page(b)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter(pg)
    return ctx, pg, errs


def boot_with_save(b, URL, ls):
    """실제 저장값(localStorage 덤프)을 심고 앱의 loadState 경로로 이어서 연다 (감사 런 B 세이브)."""
    ctx, pg, errs = new_page(b)
    seed = ("(() => { try { if (sessionStorage.getItem('__m665_seeded')) return; localStorage.clear(); var d = "
            + json.dumps(ls) + "; for (var k in d) localStorage.setItem(k, d[k]); sessionStorage.setItem('__m665_seeded','1'); } catch(e) {} })();")
    ctx.add_init_script(seed)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1400)
    enter(pg)
    pg.wait_for_timeout(300)
    return ctx, pg, errs


# =============================================================================
# S0 — 정적 + 클린 스캔
# =============================================================================
def scenario_s0(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    part665 = (PARTS / 'm665_fixes.js').read_text(encoding='utf-8')
    part64 = (PARTS / 'm64_quests_and_topfloors.js').read_text(encoding='utf-8')
    part62 = (PARTS / 'm62_simplify_dopamine.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes = (PROJ / 'M6_6_NOTES.md').read_text(encoding='utf-8')
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html,
        'm665_part': 'm665_fixes' in bld and 'window.__HA_M665__ = {' in html,
        'm665_tokens': all(t in html for t in ['M665_ZONE_REQ', 'm665GoalChipHint', '전 시설 운영 (', 'm665GoalChipHint()']),
        'm665_zoneReq': "['room', 'lobby', 'restaurant', 'bar', 'spa', 'gym', 'dancehall', 'skylounge']" in part665,
        'm64_legacy_save': 'legacySave' in part64 and 'isLegacySave' in part64,
        'm64_prebuilt': 'prebuiltRewards' in part64 and "st.prebuilt = true" in part64,
        'm64_grant_block': 'M6.6.5 [P1-2]' in part64,
        'm62_hint_hook': 'm665GoalChipHint' in part62,
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m665_audit_p1_qa.py' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m665_audit_p1_qa.py' in roadmap,
        'docs_notes': 'M6.6.5' in notes and 'tests/m665_audit_p1_qa.py' in notes and 'M6.6.4' in notes,
    }
    scan = m663qa.clean_scan()
    (DATA / 'm665_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 22
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count']}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']}}


# =============================================================================
# S1 — 간단 모드 목표 5단계 실제 달성 가능
# =============================================================================
def scenario_s1(b, URL, report):
    stt = json.loads((DATA / 'm664_300day_audit_b_state.json').read_text(encoding='utf-8'))
    ls = stt['ls']
    ctx, pg, errs = boot_with_save(b, URL, ls)

    # 1) 실제 플레이 세이브(런 B) 로드 상태 + 새 조건 8/8
    r = pg.evaluate("""() => {
      const G = __HA.G;
      const gp = __HA_M665__.goalProgress(4);
      const fls = __HA_M61__.__M.floors;
      const zones = {};
      for (let f = 0; f < fls.length; f++) for (const z of (fls[f].zones || [])) { if (z.status === 'valid' && (z.type === 'room' || z.type === 'lobby' || z.type === 'restaurant' || z.type === 'bar' || z.type === 'spa' || z.type === 'gym' || z.type === 'dancehall' || z.type === 'skylounge')) zones[z.type] = (zones[z.type] || 0) + 1; }
      let oldOk = 0; const oldList = ['room','lobby','restaurant','bar','spa','gym','backoffice'];
      for (const t of oldList) { let n = 0; for (let f = 0; f < fls.length; f++) for (const z of (fls[f].zones || [])) if (z.type === t && z.status === 'valid') n++; if (n > 0) oldOk++; }
      return { day: G.day, goals: G.goals.completed, rep: Math.round(__HA.repStars() * 100) / 100,
        bodyCls: document.body.className, build: (window.__HA_DIAG__ || {}).build,
        gp4: gp, zoneReq: __HA_M665__.zoneReq, zonesValid: zones, oldZoneOrderOk: oldOk, oldZoneOrderNeed: oldList.length,
        chip: (document.getElementById('m62GoalChip') || {}).textContent || '' };
    }""")
    print('[S1 save]', json.dumps({k: r[k] for k in ('day', 'goals', 'rep', 'bodyCls', 'build', 'zonesValid', 'oldZoneOrderOk', 'chip')}, ensure_ascii=False)[:700])
    assert_true(r['day'] >= 301 and r['goals'] == 4, ('S1: 런 B 실플레이 세이브 로드(day>=301·목표 4/5)', r['day'], r['goals']))
    assert_true('m63-simple' in r['bodyCls'], ('S1: 간단 모드 상태', r['bodyCls']))
    assert_true(r['zoneReq'] == ['room', 'lobby', 'restaurant', 'bar', 'spa', 'gym', 'dancehall', 'skylounge'], ('S1: 요구 8종', r['zoneReq']))
    zi = r['gp4']['items'][0]
    assert_true(zi['label'].startswith('전 시설 운영') and zi['need'] == 8 and zi['cur'] == 8 and zi['ok'] is True, ('S1: 전 시설 운영 8/8 충족', zi))
    assert_true(r['oldZoneOrderOk'] == 6 and r['oldZoneOrderNeed'] == 7, ('S1: 기존 ZONE_ORDER 7종(backoffice 포함)은 6/7 막힘 재현', r['oldZoneOrderOk']))
    assert_true('손님 만족 리뷰' not in r['chip'], ('S1: goalChip 이 더 이상 리뷰 모으기 고정 문구가 아님', r['chip']))

    # 2) 간단 모드 [시설] 목록이 요구 시설 6종을 모두 제공하는지 UI 로 확인
    pg.evaluate("""() => { try { closeModal(); } catch(e){} const b = document.querySelector('#m40Easy [data-m40="fac"]'); if (b) b.click(); }""")
    pg.wait_for_timeout(350)
    fac = pg.evaluate("""() => {
      const rows = [...document.querySelectorAll('#modalBody .m40-fac-row')];
      return rows.map(r => ({ name: (r.querySelector('.m40-fac-main b') || {}).textContent || '', txt: r.textContent.replace(/\\s+/g, ' ').trim().slice(0, 60),
        btn: !!r.querySelector('[data-m40zone]') }));
    }""")
    print('[S1 [시설] UI]', json.dumps(fac, ensure_ascii=False)[:600])
    names = ' | '.join(x['name'] for x in fac)
    for need_nm in ['레스토랑', '바', '스파', '헬스장', '댄스홀', '스카이라운지']:
        assert_true(need_nm in names, ('S1: 간단 모드 [시설] 목록에 노출', need_nm, names))
    assert_true(len([x for x in fac if x['btn']]) == 6, ('S1: [시설] 6종 모두 짓기 버튼 활성', fac))
    pg.evaluate("() => { try { closeModal(); } catch(e){} }")

    # 3) 실제 정책(__AUDIT__ 정상 액션만)으로 시간 진행 → 목표 5단계 달성
    pg.add_script_tag(content=HELP.read_text(encoding='utf-8'))
    assert_true(pg.evaluate("() => !!window.__AUDIT__"), 'S1: audit helpers')
    pg.evaluate("() => { __AUDIT__.setVariant('B'); __AUDIT__.accInit(); }")
    t0 = time.time()
    achieved = None
    for step in range(60):
        pg.evaluate("() => __AUDIT__.step(60)")
        cur = pg.evaluate("""() => ({ day: __HA.G.day, goals: __HA.G.goals.completed,
          achieved: __HA.G.goals.achieved, rep: Math.round(__HA.repStars() * 100) / 100,
          chip: (document.getElementById('m62GoalChip') || {}).textContent || '' })""")
        if step % 5 == 0:
            print(f'  .. step {step} day {cur["day"]} goals {cur["goals"]} rep {cur["rep"]} chip {cur["chip"]} wall {time.time()-t0:.1f}s', flush=True)
        if cur['goals'] >= 5:
            achieved = cur
            break
        if time.time() - t0 > 50:
            break
    assert_true(achieved is not None, ('S1: 실제 진행으로 목표 5단계(도시의 랜드마크) 달성', step, time.time() - t0))
    stage5 = [a for a in achieved['achieved'] if a.get('stage') == 5]
    assert_true(len(stage5) == 1, ('S1: goals.achieved 에 5단계 기록', achieved['achieved']))
    assert_true('모든 목표 달성' in achieved['chip'], ('S1: 달성 후 goalChip', achieved['chip']))
    print('[S1 achieved]', json.dumps(achieved, ensure_ascii=False)[:500])
    pg.wait_for_timeout(300)
    shot = SHOTS / 'm665_goal5_achieved.png'
    pg.screenshot(path=str(shot))
    assert_true(len(errs) == 0, ('S1 errs', errs[:4]))
    report['S1'] = {'save': {k: r[k] for k in ('day', 'goals', 'rep', 'zonesValid', 'oldZoneOrderOk', 'chip')},
                    'facilitiesUI': [x['name'] for x in fac],
                    'achieved': achieved, 'stage5': stage5[0], 'wallSec': round(time.time() - t0, 1), 'shot': str(shot)}
    ctx.close()


# =============================================================================
# S2 — 시설 선건설 → 퀘스트 도달 시 무료 직원 1회 지급 + reload 중복 0 + legacy 유지
# =============================================================================
BASE_PREBUILD_JS = r"""
() => {
  __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch(e){}
  const G=__HA.G; G.cash=200000; G.tutDone=true; G.goals.completed=4; G.goals.achieved=[0,1,2,3];
  try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch(e){}
  __HA_M63__.buildCorridorAt({x1:4,y1:7,x2:19,y2:8});
  for (const rc of [[4,2,7,5],[9,2,12,5],[14,2,17,5],[19,2,22,5]]) __HA_M63__.buildKindAt('room',{x1:rc[0],y1:rc[1],x2:rc[2],y2:rc[3]});
  __HA_M64__.tick();                       /* 실제 프레임처럼 퀘스트 엔진이 먼저 상태를 남김 */
  for (let k=1;k<=4;k++) __HA_M61__.unlock(k,{force:true});
  __HA_M64__.tick();
  /* 퀘스트 오픈 전 선건설: 4F 댄스홀 · 5F 스카이라운지 */
  __HA_M61__.switchFloor(3,{force:true});
  const dh=__HA_M63__.buildKindAt('dancehall',{x1:5,y1:10,x2:10,y2:12});
  __HA_M61__.switchFloor(4,{force:true});
  const sk=__HA_M63__.buildKindAt('skylounge',{x1:5,y1:10,x2:10,y2:12});
  __HA_M61__.switchFloor(0,{force:true});
  __HA_M64__.tick();
  const q = __HA_M64__.quests();
  return { dh: !!(dh&&dh.zone&&dh.zone.status==='valid'), sk: !!(sk&&sk.zone&&sk.zone.status==='valid'),
    q: q.quests, ledger: q.ledger, legacySave: !!q.legacySave, staff: G.staff.map(s=>s.role+':'+(s.m64Reward||'')) };
}
"""


def popup_build(pg, qid):
    pg.evaluate("(qid) => { try { closeModal(); } catch(e){} __HA.G.cash = 200000; __HA_M64__.openQuestPopup(qid); }", qid)
    pg.wait_for_timeout(200)
    pg.evaluate("() => { const b = document.querySelector('[data-m64qgo]'); if (b) b.click(); }")
    pg.wait_for_timeout(350)
    conf = pg.evaluate("() => ({shown: document.getElementById('modalBg').classList.contains('show'), hasOk: !!document.querySelector('[data-m63facok]'), ok:(document.querySelector('[data-m63facok]')||{}).textContent||''})")
    assert_true(conf['shown'] and conf['hasOk'], ('S2: 확정 모달', qid, conf))
    pg.evaluate("() => { document.querySelector('[data-m63facok]').click(); }")
    pg.wait_for_timeout(400)
    return conf


def scenario_s2(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate(BASE_PREBUILD_JS)
    print('[S2 base]', json.dumps({k: base[k] for k in ('dh', 'sk', 'legacySave', 'staff')}, ensure_ascii=False), 'q', json.dumps(base['q'], ensure_ascii=False)[:200])
    assert_true(base['dh'] and base['sk'], ('S2: 4F 댄스홀·5F 스카이라운지 선건설 valid', base))
    assert_true(not base['legacySave'] and base['q'].get('q_restaurant', {}).get('state') == 'open', ('S2: 신규 게임 — legacy 아님, 레스토랑 퀘스트 open', base['q'], base['legacySave']))
    assert_true((base['q'].get('q_dancehall') or {}).get('state') in (None, 'locked') and (base['q'].get('q_skylounge') or {}).get('state') in (None, 'locked'), ('S2: 댄스홀·스카이라운지 퀘스트는 아직 미도달', base['q']))
    assert_true('dj' not in base['staff'] and 'loungemgr' not in base['staff'], ('S2: 선건설만으로는 아직 보상 0', base['staff']))

    # q_restaurant → 요리사·서빙
    popup_build(pg, 'q_restaurant')
    a1 = pg.evaluate("() => ({ q: __HA_M64__.quests().quests, staff: __HA.G.staff.map(s=>s.role+':'+(s.m64Reward||'')) })")
    assert_true(a1['staff'].count('chef:q_restaurant') == 1 and a1['staff'].count('server:q_restaurant') == 1, ('S2: 레스토랑 보상 직원', a1['staff']))
    assert_true(a1['q']['q_restaurant']['state'] == 'built', ('S2: q_restaurant built', a1['q']))

    pg.evaluate("() => { try { __HA_M51__.resetAll(); __HA_M51__.setBudgetLevel('basic'); __HA_M51__.setStock(40); __HA_M51__.setFame(50); } catch(e){} __HA.G.hetero = true; }")
    u1 = pg.evaluate(r"""() => {
      const G = __HA.G; G.spawnT = 999999; __HA_M61__.switchFloor(1,{force:true});
      const z = G.zones.find(z => z.type === 'restaurant');
      const tbl = G.instances.find(it => it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2 && it.itemId === 'RES01');
      const roster = __HA.GUEST_ROSTER || []; const k = roster[0];
      const g = { id: 'g_p1', kindId: k && k.id, kind: k, x: 10, y: 10, path: [], floor: 1, paid: 0, satisfaction: 70, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0 };
      G.guests.push(g);
      g.state = 'toService'; g.serviceType = 'restaurant'; g.serviceUid = tbl.uid; g.serviceZoneId = z.id; g.path = []; g.timer = 0;
      const before = G.stats.restaurantServed || 0;
      for (let i = 0; i < 2400; i++) { __HA.simulate(0.05); if ((G.stats.restaurantServed || 0) > before) break; }
      __HA_M64__.tick();
      const q = __HA_M64__.quests();
      return { served: (G.stats.restaurantServed||0)-before, qr: q.quests.q_restaurant, qb: q.quests.q_bar };
    }""")
    assert_true(u1['served'] >= 1 and u1['qr']['state'] == 'done' and u1['qb']['state'] == 'open', ('S2: 레스토랑 첫 손님 → 바 퀘스트 open', u1))
    pg.wait_for_timeout(250)

    # q_bar → 바텐더
    popup_build(pg, 'q_bar')
    a2 = pg.evaluate("() => ({ q: __HA_M64__.quests().quests, staff: __HA.G.staff.map(s=>s.role+':'+(s.m64Reward||'')) })")
    assert_true(a2['staff'].count('bartender:q_bar') == 1 and a2['q']['q_bar']['state'] == 'built', ('S2: 바 보상', a2))
    u2 = pg.evaluate(r"""() => {
      const G = __HA.G; G.spawnT = 999999; __HA_M61__.switchFloor(0,{force:true});
      const z = G.zones.find(z => z.type === 'bar');
      const seat = G.instances.find(it => it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2 && (it.itemId === 'BAR02' || it.itemId === 'BAR01'));
      const roster = __HA.GUEST_ROSTER || []; const k = roster[0];
      const g = { id: 'g_p2', kindId: k && k.id, kind: k, x: z.x1, y: z.y1, path: [], floor: (z.floorId|0), paid: 0, satisfaction: 70, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0 };
      G.guests.push(g);
      g.state = 'toService'; g.serviceType = 'bar'; g.serviceUid = seat.uid; g.serviceZoneId = z.id; g.path = [];
      const before = G.stats.barServed || 0;
      for (let i = 0; i < 3000; i++) { __HA.simulate(0.05); if ((G.stats.barServed || 0) > before) break; }
      __HA_M64__.tick();
      const q = __HA_M64__.quests();
      return { used: (G.stats.barServed||0)-before, qb: q.quests.q_bar, qg: q.quests.q_gym };
    }""")
    assert_true(u2['used'] >= 1 and u2['qb']['state'] == 'done' and u2['qg']['state'] == 'open', ('S2: 바 첫 손님 → 헬스장 퀘스트 open', u2))
    pg.wait_for_timeout(250)

    # q_gym → 헬스장 관리 → gym 첫 이용 → q_gym done → (같은 tick) q_dancehall 선건설 reward
    popup_build(pg, 'q_gym')
    u3 = pg.evaluate(r"""() => {
      const G = __HA.G; G.spawnT = 999999; __HA_M61__.switchFloor(2,{force:true});
      const z = G.zones.find(z => z.type === 'gym' && z.status === 'valid');
      if (!z) return {err:'no gym'};
      const inst = G.instances.find(it => it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2 && __HA.itemAt(it.x, it.y));
      const roster = __HA.GUEST_ROSTER || []; const k = roster[0];
      const g = { id: 'g_p3', kindId: k && k.id, kind: k, x: z.x1, y: z.y1, path: [], floor: 2, paid: 0, satisfaction: 70, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0 };
      G.guests.push(g);
      g.state = 'toService'; g.serviceType = 'gym'; g.serviceUid = inst.uid; g.serviceZoneId = z.id; g.path = [];
      const before = G.stats.gymUsed || 0;
      for (let i = 0; i < 1200; i++) { __HA.simulate(0.05); if ((G.stats.gymUsed || 0) > before) break; }
      __HA_M64__.tick();
      const q = __HA_M64__.quests();
      return { used: (G.stats.gymUsed||0)-before, qg: q.quests.q_gym, qd: q.quests.q_dancehall, qs: q.quests.q_skylounge,
        staff: G.staff.map(s=>s.role+':'+(s.m64Reward||'')), led: q.ledger, stats: __HA_M64__.stats() };
    }""")
    print('[S2 after gym]', json.dumps({k: u3[k] for k in ('used', 'qg', 'qd', 'qs', 'staff')}, ensure_ascii=False)[:700])
    assert_true(u3['qg']['state'] == 'done', ('S2: 헬스장 퀘스트 done', u3['qg']))
    assert_true(u3['qd'] and u3['qd']['state'] == 'built' and u3['qd'].get('prebuilt') is True, ('S2: 선건설 댄스홀 → 퀘스트 도달 시 built/prebuilt', u3['qd']))
    assert_true(u3['staff'].count('dj:q_dancehall') == 1, ('S2: DJ 호스트 무료 1회 지급', u3['staff']))
    assert_true(u3['led'].get('q_dancehall', {}).get('roles') == ['dj'] and u3['led']['q_dancehall'].get('legacy') is False, ('S2: DJ 원장 1회 기록', u3['led'].get('q_dancehall')))
    assert_true((u3['qs'] or {}).get('state') in (None, 'locked') and 'loungemgr' not in ' '.join(u3['staff']), ('S2: 스카이라운지 보상은 네트워크 완료 후', u3['qs']))
    assert_true(u3['stats']['legacySkip'] == 0 and u3['stats']['prebuiltRewards'] == 1, ('S2: legacySkip 0 · prebuiltRewards 1', u3['stats']))

    # dancehall 첫 이용 → q_dancehall done → q_skylounge 선건설 reward
    u4 = pg.evaluate(r"""() => {
      const G = __HA.G; G.spawnT = 999999; __HA_M61__.switchFloor(3,{force:true});
      const z = G.zones.find(z => z.type === 'dancehall' && z.status === 'valid');
      const inst = G.instances.find(it => it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2 && __HA.itemAt(it.x, it.y));
      const roster = __HA.GUEST_ROSTER || []; const k = roster[0];
      const g = { id: 'g_p4', kindId: k && k.id, kind: k, x: z.x1, y: z.y1, path: [], floor: 3, paid: 0, satisfaction: 70, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0 };
      G.guests.push(g);
      g.state = 'toService'; g.serviceType = 'dancehall'; g.serviceUid = inst.uid; g.serviceZoneId = z.id; g.path = [];
      const before = G.stats.dancehallUsed || 0;
      for (let i = 0; i < 1200; i++) { __HA.simulate(0.05); if ((G.stats.dancehallUsed || 0) > before) break; }
      __HA_M64__.tick();
      const q = __HA_M64__.quests();
      return { used: (G.stats.dancehallUsed||0)-before, qd: q.quests.q_dancehall, qs: q.quests.q_skylounge,
        staff: G.staff.map(s=>s.role+':'+(s.m64Reward||'')), led: q.ledger, stats: __HA_M64__.stats() };
    }""")
    print('[S2 after dancehall]', json.dumps({k: u4[k] for k in ('used', 'qd', 'qs', 'staff')}, ensure_ascii=False)[:700])
    assert_true(u4['qd']['state'] == 'done', ('S2: 댄스홀 퀘스트 done', u4['qd']))
    assert_true(u4['qs'] and u4['qs']['state'] == 'built' and u4['qs'].get('prebuilt') is True, ('S2: 선건설 스카이라운지 → 퀘스트 도달 시 built/prebuilt', u4['qs']))
    assert_true(u4['staff'].count('loungemgr:q_skylounge') == 1, ('S2: 라운지 매니저 무료 1회 지급', u4['staff']))
    assert_true(u4['led'].get('q_skylounge', {}).get('roles') == ['loungemgr'] and u4['led']['q_skylounge'].get('bonus') == 300, ('S2: 라운지 매니저 원장 + 5F 보너스 300', u4['led'].get('q_skylounge')))
    assert_true(u4['stats']['legacySkip'] == 0 and u4['stats']['prebuiltRewards'] == 2, ('S2: legacySkip 0 · prebuiltRewards 2', u4['stats']))
    pg.screenshot(path=str(SHOTS / 'm665_prebuilt_rewards.png'))

    # 저장 → reload → 반복 tick 중복 0
    pg.evaluate("() => { try { closeModal(); } catch(e){} __HA.saveState(true); }")
    pg.wait_for_timeout(150)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1300)
    enter(pg)
    pg.wait_for_timeout(400)
    re = pg.evaluate("""() => { for (let i=0;i<5;i++) __HA_M64__.tick(); const G=__HA.G; const q=__HA_M64__.quests();
      return { dj: G.staff.filter(s=>s.role==='dj').length, lm: G.staff.filter(s=>s.role==='loungemgr').length,
        q: q.quests, led: q.ledger, stats: __HA_M64__.stats(), legacySave: !!q.legacySave }; }""")
    print('[S2 reload]', json.dumps({k: re[k] for k in ('dj', 'lm', 'stats', 'legacySave')}, ensure_ascii=False)[:400])
    assert_true(re['dj'] == 1 and re['lm'] == 1, ('S2: reload 후에도 DJ·라운지 매니저 각 1명(중복 0)', re['dj'], re['lm']))
    assert_true(re['led'].get('q_dancehall', {}).get('roles') == ['dj'] and re['led'].get('q_skylounge', {}).get('roles') == ['loungemgr'], ('S2: reload 후 원장 유지', re['led']))
    assert_true(re['stats']['prebuiltRewards'] == 0 and re['stats']['rewards'] == 0 and re['stats']['legacySkip'] == 0, ('S2: reload 후 추가 지급 0 (세션 통계 0 유지)', re['stats']))
    assert_true(len(errs) == 0, ('S2 errs', errs[:4]))
    ctx.close()

    # 구 세이브(legacy) 분리 확인 — 퀘스트 엔진 상태가 없는 옛 세이브에 이미 시설이 있으면 기존처럼 보상 없이 legacyDone
    ctx2, pg2, errs2 = boot(b, URL)
    leg = pg2.evaluate(r"""() => {
      __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch(e){}
      const G=__HA.G; G.cash=200000; G.tutDone=true; G.goals.completed=4; G.goals.achieved=[0,1,2,3]; G.day=50;
      try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch(e){}
      __HA_M63__.buildCorridorAt({x1:4,y1:7,x2:19,y2:8});
      __HA_M61__.unlock(1,{force:true}); __HA_M61__.switchFloor(1,{force:true});
      const sl=__HA_M63__.slots(true).find(s=>s.kind==='restaurant');
      const r=sl ? __HA_M63__.buildKindAt('restaurant', sl.rect) : null;
      /* 구 세이브: m64 상태 자체가 없던 세이브를 복원한 것과 동일하게 비운다 */
      G.m64 = { v:1, quests:{}, ledger:{}, pendingPopup:null, legacySave:false };
      __HA_M64__.tick();
      const q=__HA_M64__.quests();
      return { built: !!(r&&r.zone&&r.zone.status==='valid'), q:q.quests, led:q.ledger, legacySave: !!q.legacySave,
        rewardStaff: G.staff.filter(s=>s.m64Reward==='q_restaurant').map(s=>s.role), stats: __HA_M64__.stats() };
    }""")
    print('[S2 legacy]', json.dumps({k: leg[k] for k in ('built', 'legacySave', 'q', 'rewardStaff', 'stats')}, ensure_ascii=False)[:700])
    assert_true(leg['built'], ('S2 legacy: 기존 세이브 레스토랑 valid', leg))
    assert_true(leg['legacySave'] is True, ('S2 legacy: legacySave 표시', leg))
    assert_true(leg['q']['q_restaurant']['state'] == 'done' and leg['q']['q_restaurant'].get('legacyDone') is True, ('S2 legacy: 보상 없이 legacyDone', leg['q']))
    assert_true(leg['led'].get('q_restaurant', {}).get('legacy') is True and leg['led'].get('q_restaurant', {}).get('skippedAll') is True, ('S2 legacy: 원장 legacy skippedAll', leg['led']))
    assert_true(len(leg['rewardStaff']) == 0 and leg['stats']['prebuiltRewards'] == 0 and leg['stats']['legacySkip'] == 1, ('S2 legacy: 신규 보상 0 · legacySkip 1', leg['rewardStaff'], leg['stats']))
    assert_true(leg['q'].get('q_bar', {}).get('state') == 'open', ('S2 legacy: 다음 퀘스트로 자연 연계', leg['q']))
    assert_true(len(errs2) == 0, ('S2 legacy errs', errs2[:4]))
    ctx2.close()
    report['S2'] = {'basePrebuilt': {'dh': base['dh'], 'sk': base['sk']}, 'gymDone': u3['qd'], 'dancehallDone': u4['qs'],
                    'staffAfter': u4['staff'], 'reload': {'dj': re['dj'], 'lm': re['lm'], 'stats': re['stats']},
                    'legacy': {'legacySave': leg['legacySave'], 'q_restaurant': leg['q']['q_restaurant'], 'ledger': leg['led'].get('q_restaurant'), 'rewardStaff': leg['rewardStaff']}}


# =============================================================================
# S3 — 5F 완공 후 goalChip 남은 실제 조건 안내
# =============================================================================
def scenario_s3(b, URL, report):
    stt = json.loads((DATA / 'm664_300day_audit_b_state.json').read_text(encoding='utf-8'))
    ctx, pg, errs = boot_with_save(b, URL, stt['ls'])
    r = pg.evaluate("""() => {
      const G = __HA.G;
      const chip = (document.getElementById('m62GoalChip') || {}).textContent || '';
      const ng = __HA_M62__.nextGoal();
      const gp = __HA_M665__.goalProgress(4);
      return { day: G.day, goals: G.goals.completed, rep: Math.round(__HA.repStars()*100)/100, chip: chip, nextGoal: ng, gp: gp };
    }""")
    print('[S3 base]', json.dumps({k: r[k] for k in ('day', 'goals', 'rep', 'chip', 'nextGoal')}, ensure_ascii=False)[:500])
    assert_true(r['day'] >= 301 and r['goals'] == 4, ('S3: 5F 완공 후 세이브(목표 4/5)', r['day'], r['goals']))
    assert_true('평판 4.5★' in r['nextGoal'] and '4.4' in r['nextGoal'], ('S3: 5F 후 goalChip 이 실제 남은 조건(평판 4.5★)을 가리킴', r['nextGoal']))
    assert_true('손님 만족 리뷰' not in r['nextGoal'] and '손님 만족 리뷰' not in r['chip'], ('S3: 리뷰 모으기 고정 문구 제거', r['chip'], r['nextGoal']))
    assert_true('🎯 ' + r['nextGoal'] in r['chip'], ('S3: DOM goalChip 에 같은 문구 표시', r['chip'], r['nextGoal']))

    # 단계별 남은 조건 분기 검증 (테스트용 상태 조회 — 저장하지 않음)
    br = pg.evaluate("""() => {
      const G = __HA.G; const out = {};
      const fls = __HA_M61__.__M.floors;
      function zOf(f, type) { return (fls[f].zones || []).find(z => z.type === type); }
      function hint() { return __HA_M62__.nextGoal(); }
      // 1) 4단계(쉬어가는 호텔)로 되돌리고 스파를 미보유 처리 → 스파 짓기 · 보유하지만 미이용 → 첫 손님 안내
      const spa = zOf(0, 'spa');
      const oldStatus = spa ? spa.status : null;
      const oldSpaUsed = G.stats.spaUsed || 0;
      G.goals.completed = 3; if (spa) spa.status = 'invalid';
      out.stage4NoSpa = hint();
      if (spa) spa.status = 'valid'; G.stats.spaUsed = 0;
      out.stage4HasSpa = hint();
      if (spa) spa.status = oldStatus; G.stats.spaUsed = oldSpaUsed;
      G.goals.completed = 4;
      /* 평판을 충족 상태로 둔 뒤 다음 우선순위 조건(투숙객·고유 손님·전 시설) 분기 확인 */
      const rep0 = Object.assign({}, G.rep);
      for (const k in G.rep) G.rep[k] = 95;
      // 2) 누적 투숙객 부족
      const c0 = G.stats.checkins; G.stats.checkins = 120; out.checkins = hint(); G.stats.checkins = c0;
      // 3) 고유 손님 부족
      const u0 = G.stats.uniqueKinds; const u12 = {}; for (let i = 0; i < 12; i++) u12['k' + i] = 1;
      G.stats.uniqueKinds = u12; out.kinds = hint(); G.stats.uniqueKinds = u0;
      // 4) 전 시설 미운영(댄스홀 1종 부족) → 전 시설 7/8 · 댄스홀
      const zs = G.stats.dancehallUsed; G.stats.dancehallUsed = 0; out.facGap = hint(); G.stats.dancehallUsed = zs;
      for (const k in rep0) G.rep[k] = rep0[k];
      // 5) 복원 후 원래 상태
      out.restored = hint();
      out.gpItems = __HA_M665__.goalProgress(4).items;
      return out;
    }""")
    print('[S3 branches]', json.dumps(br, ensure_ascii=False)[:800])
    assert_true('스파' in br['stage4NoSpa'] and '짓기' in br['stage4NoSpa'], ('S3: 4단계 · 스파 미보유 → 스파 짓기 안내', br['stage4NoSpa']))
    assert_true('스파' in br['stage4HasSpa'] and '첫 손님' in br['stage4HasSpa'], ('S3: 4단계 · 스파 보유(미이용) → 첫 손님 안내', br['stage4HasSpa']))
    assert_true('누적 투숙객 120/300' in br['checkins'], ('S3: 누적 투숙객 부족 안내', br['checkins']))
    assert_true('고유 손님 12/20' in br['kinds'], ('S3: 고유 손님 부족 안내', br['kinds']))
    assert_true('전 시설 7/8' in br['facGap'] and '댄스홀' in br['facGap'], ('S3: 전 시설 7/8 · 댄스홀 안내', br['facGap']))
    assert_true('평판 4.5★' in br['restored'], ('S3: 원상 복구 후 평판 안내', br['restored']))
    assert_true(len(errs) == 0, ('S3 errs', errs[:4]))
    report['S3'] = {'base': {k: r[k] for k in ('goals', 'rep', 'chip', 'nextGoal')}, 'branches': br}
    ctx.close()


def main():
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {'build': BUILD}
    ok = False
    try:
        scenario_s0(report)
        with sync_playwright() as p:
            b = p.chromium.launch(args=WEBGL_OFF)
            scenario_s1(b, URL, report)
            scenario_s2(b, URL, report)
            scenario_s3(b, URL, report)
            b.close()
        ok = True
    finally:
        srv.shutdown()
        report['ok'] = ok
        (DATA / 'm665_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('=== M6.6.5 QA', 'ALL PASS' if ok else 'FAILED', '===')


if __name__ == '__main__':
    main()
