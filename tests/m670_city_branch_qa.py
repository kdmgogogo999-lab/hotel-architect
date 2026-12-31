#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.0 QA — 「나홀로 도시 키우기」 2단계: 🤖 뚝딱 로봇공장 · 💻 반짝 소프트 · 🚢 물결 무역 · 🎮 두근 게임회사 · 🏦 통통 은행
                    + 통합 지갑(공유 자금) 원자적 원장 + ★4.0 해금 사다리 (10배 스케일 경제)

  S0  정적 검사 · 클린 스캔 0건 (BUILD=M6.7.0 · m67 파트 주입 · 5구역/시설/해금비 상수 · 문서)
  S1  1호점 기존 저장값 100% 호환(실제 300게임일 무치트 세이브) · 잠김 게이트
      (★3.9 차단 → ★4.0+자금 99,999 차단 → ★4.0+100,000원 해금 · 이중 차감 0 · reload 유지 · 미해금 localStorage 쓰기 0)
  S2  해금 → 시티 도심 배경 전환 → 구역 해금 → 건설 → 자동 입금/수확 → 업그레이드 → 시너지 → 통합 지갑 반영
  S3  1호점↔시티 10회 왕복 + reload(호텔/시티) — 통합 자금 오차 0원 · 호텔/시티 데이터 유실 0 · 이중 차감 0 · txId 멱등 · fail-closed
  S4  시티 ★4.0 티저(3단계 게임회사 키우기 🔒) + 다음 이야기 모달 + 384×824 UI 겹침 0px + 스크린샷 2장
  S5  핵심 회귀: tests/m665_audit_p1_qa.py · tests/m664_preview_gallery_qa.py · tests/verify_m1.py · tests/m42_overlap_audit.py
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
BUILD = 'M6.7.3'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']

sys.path.insert(0, str(PROJ / 'tests'))
import m663_store_rc_qa as m663qa  # clean_scan() · compose() 재사용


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
    """실제 저장값(localStorage 덤프 — 300게임일 무치트 세이브 런 B)을 심고 앱의 loadState 경로로 연다."""
    ctx, pg, errs = new_page(b)
    seed = ("(() => { try { if (sessionStorage.getItem('__m670_seeded')) return; localStorage.clear(); var d = "
            + json.dumps(ls) + "; for (var k in d) localStorage.setItem(k, d[k]); sessionStorage.setItem('__m670_seeded','1'); } catch(e) {} })();")
    ctx.add_init_script(seed)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1400)
    enter(pg)
    pg.wait_for_timeout(300)
    return ctx, pg, errs


def load_ls():
    return json.loads((DATA / 'm664_300day_audit_b_state.json').read_text(encoding='utf-8'))['ls']


# =============================================================================
# S0 — 정적 검사 + 클린 스캔
# =============================================================================
def scenario_s0(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    part = (PARTS / 'm67_city_branch.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes = (PROJ / 'M6_7_0_NOTES.md').read_text(encoding='utf-8')
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in bld and f"build: '{BUILD}'" in html and f"h3DiagSet('build', '{BUILD}')" not in bld,
        'm67_part': 'm67_city_branch' in bld and 'window.__HA_M67__ = {' in html and (PARTS / 'm67_city_branch.js').exists(),
        'm67_tokens': all(t in html for t in ['M67_BAL', 'M67_SECTORS', 'ha_m67_ledger_', '뚝딱 로봇공장', '반짝 소프트', '물결 무역', '두근 게임회사', '통통 은행',
                                                '🔒 도시 ★4.0', '해금하고 오픈하기', '나홀로 귀여운 게임회사 키우기', '추후 업데이트 예정']),
        'm67_scale': all(t in part for t in ['unlockCost: 100000', 'costMul: 1.6', 'repNeed: 12', 'bankAllBonus: 0.20',
                                             'cost: 20000', 'cost: 45000', 'cost: 90000', 'cost: 180000',
                                             'cost: 50000', 'cost: 80000', 'cost: 120000', 'cost: 200000',
                                             'cost: 250000']),
        'm67_ledger_api': all(t in part for t in ['ledgerWrite67', 'ledgerRead67', 'tx67', 'read-back', 'dup: true', 'ledger_write']),
        'm67_headless_guard': "if (typeof window === 'undefined' || typeof document === 'undefined') return;" in part,
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m670_city_branch_qa.py' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m670_city_branch_qa.py' in roadmap,
        'docs_notes': 'M6.7.0' in notes and 'tests/m670_city_branch_qa.py' in notes,
        'm3_boot_build': "h3DiagSet('build', 'M6.7.1')" in (PARTS / 'm3_ui_extra.js').read_text(encoding='utf-8'),
    }
    scan = m663qa.clean_scan()
    (DATA / 'm670_store_clean_scan.json').write_text(json.dumps(scan, ensure_ascii=False, indent=1), encoding='utf-8')
    chk['clean_scan_pass'] = scan['pass'] is True and scan['hit_count'] == 0 and scan['file_count'] >= 23
    bad = [k for k, v in chk.items() if not v]
    print('[S0 static]', json.dumps({'ok': not bad, 'bad': bad, 'scan_hits': scan['hit_count'], 'files': scan['file_count']}, ensure_ascii=False))
    assert_true(not bad, ('S0: 정적 토큰 누락', bad))
    report['S0'] = {'chk': chk, 'scan': {'file_count': scan['file_count'], 'hit_count': scan['hit_count'], 'pass': scan['pass']}}


# =============================================================================
# S1 — 1호점 기존 저장값 100% 호환 + 잠김 게이트
# =============================================================================
def scenario_s1(b, URL, report):
    ls = load_ls()
    ctx, pg, errs = boot_with_save(b, URL, ls)
    r0 = pg.evaluate("""() => {
      const fl = __HA_M61__.__M.floors; let zc = 0, ic = 0; for (const f of fl) { zc += (f.zones||[]).length; ic += (f.instances||[]).length; }
      return { day: __HA.G.day, cash: Math.round(__HA.G.cash), rep: Math.round(__HA.repStars()*100)/100, goals: __HA.G.goals.completed,
        zones: zc, insts: ic, staff: __HA.G.staff.length, m67: __HA_M67__.info(),
        m67keys: Object.keys(localStorage).filter(k => k.indexOf('m67') >= 0),
        sw: document.getElementById('m67Switch') ? document.getElementById('m67Switch').innerText.replace(/\\s+/g, ' ') : null,
        build: (window.__HA_DIAG__ || {}).build };
    }""")
    print('[S1 save]', json.dumps({k: r0[k] for k in ('day', 'cash', 'rep', 'goals', 'zones', 'insts', 'staff', 'sw', 'build')}, ensure_ascii=False))
    assert_true(r0['day'] >= 301 and r0['goals'] == 4, ('S1: 300게임일 실플레이 세이브 로드', r0['day'], r0['goals']))
    assert_true(r0['build'] == BUILD, ('S1: 빌드 태그', r0['build']))
    assert_true(r0['rep'] >= 4.0, ('S1: 실플레이 평판 (>=4.0)', r0['rep']))
    assert_true(r0['m67']['unlocked'] is False and r0['m67']['cur'] == 'hotel' and r0['m67']['vis'] is False, ('S1: 구 세이브 → 시티 잠김·호텔', r0['m67']))
    assert_true(len(r0['m67keys']) == 0, ('S1: 미해금 · 미플레이 시 m67 localStorage 쓰기 0', r0['m67keys']))
    assert_true(r0['sw'] and '🔒 도시' in r0['sw'] and ('호텔' in r0['sw'] or '🏨' in r0['sw']), ('S1: 잠김 스위처 표기', r0['sw']))
    # 목표 칩(goalChip) 보임/숨김에 따른 컴팩트/전체 스위처 라벨 (겹침·잘림 0)
    lbl = pg.evaluate("""() => { const gc = document.getElementById('goalChip'); const orig = gc ? gc.style.display : '';
      const sw = () => document.getElementById('m67Switch').innerText.replace(/\s+/g, ' ').trim();
      const compact = sw();
      if (gc) gc.style.display = 'none'; __HA_M67__.mode(); const full = sw();
      if (gc) gc.style.display = orig; __HA_M67__.mode(); const back = sw();
      return { compact, full, back }; }""")
    print('[S1 switch labels]', json.dumps(lbl, ensure_ascii=False))
    assert_true('🔒 도시 ★4.0' in lbl['full'] and '호텔' in lbl['full'], ('S1: 전체 스위처 라벨(목표 칩 숨김)', lbl))
    assert_true(lbl['back'] == lbl['compact'], ('S1: 스위처 라벨 복귀', lbl))

    # 기존 1호점 데이터: 저장 → reload 후에도 그대로 + 시티 잠김 유지
    pg.evaluate("() => { try { __HA.saveState(true); } catch(e) { return 'ERR:' + e; } }")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    enter(pg)
    pg.wait_for_timeout(300)
    r1 = pg.evaluate("""() => {
      const fl = __HA_M61__.__M.floors; let zc = 0, ic = 0; for (const f of fl) { zc += (f.zones||[]).length; ic += (f.instances||[]).length; }
      return { day: __HA.G.day, rep: Math.round(__HA.repStars()*100)/100, goals: __HA.G.goals.completed,
        zones: zc, insts: ic, staff: __HA.G.staff.length, unlocked: __HA_M67__.info().unlocked, cur: __HA_M67__.info().cur,
        m67keys: Object.keys(localStorage).filter(k => k.indexOf('m67') >= 0) };
    }""")
    print('[S1 reload]', json.dumps(r1, ensure_ascii=False))
    assert_true(r1['day'] == r0['day'] and r1['goals'] == r0['goals'] and r1['zones'] == r0['zones'] and r1['insts'] == r0['insts'] and r1['staff'] == r0['staff'],
                ('S1: reload 후 1호점 데이터 무손실', r0, r1))
    assert_true(abs(r1['rep'] - r0['rep']) <= 0.2, ('S1: reload 후 평판 유지', r0['rep'], r1['rep']))
    assert_true(r1['unlocked'] is False and r1['cur'] == 'hotel' and len(r1['m67keys']) == 0, ('S1: 호환 로드 후에도 시티 잠김 · 쓰기 0', r1))

    # 잠김 게이트 — ★3.9 차단 → ★4.0 + 자금 99,999 차단 → ★4.0 + 100,000 해금
    g1 = pg.evaluate("""() => {
      const G = __HA.G;
      G.rep = { clean: 72.5, wait: 72.5, grade: 72.5, kind: 72.5, price: 72.5 };   // repStars = 1 + 4*v/100 = 3.9
      G.cash = 1000000;
      const info39 = __HA_M67__.unlockInfo();
      const c0 = G.cash; const u39 = __HA_M67__.unlock();
      document.querySelector('#m67Switch [data-m67sw="city"]').click();   // 잠김 → 조건 모달
      const t = document.getElementById('modalTitle').textContent;
      const body = document.getElementById('modalBody').innerText.replace(/\\s+/g, ' ');
      const btn = document.getElementById('m67UnlockGo');
      return { rep: Math.round(__HA.repStars()*100)/100, info39, u39, cashSame: G.cash === c0, unlocked: __HA_M67__.info().unlocked,
        title: t, body: body.slice(0, 240), btnOk: btn ? btn.getAttribute('data-m67ok') : null,
        btnText: btn ? btn.textContent.trim() : null, ledger: __HA_M67__.ledger() };
    }""")
    print('[S1 gate ★3.9]', json.dumps({k: g1[k] for k in ('rep', 'u39', 'cashSame', 'unlocked', 'title', 'btnOk', 'btnText')}, ensure_ascii=False))
    assert_true(abs(g1['rep'] - 3.9) < 0.011 and g1['info39']['starsOk'] is False and g1['info39']['ok'] is False, ('S1: ★3.9 해금 불가', g1['info39']))
    assert_true(g1['u39']['ok'] is False and g1['u39']['reason'] == 'stars' and g1['cashSame'] is True and g1['unlocked'] is False, ('S1: ★3.9 unlock() 차단 · 차감 0', g1['u39']))
    assert_true('나홀로 도시 키우기' in g1['title'] and '3.9 / ★4.0' in g1['body'] and '100,000원 (10만)' in g1['body'] and g1['btnOk'] == '0', ('S1: 잠금 조건 모달', g1['title'], g1['body']))
    assert_true(g1['ledger'] is None, ('S1: 차단된 해금 시도 → 원장 생성/쓰기 0', g1['ledger']))

    g2 = pg.evaluate("""() => {
      const G = __HA.G;
      G.rep = { clean: 75, wait: 75, grade: 75, kind: 75, price: 75 };   // repStars = 4.0
      G.cash = 99999;
      const info = __HA_M67__.unlockInfo();
      const c0 = G.cash; const u = __HA_M67__.unlock();
      document.querySelector('#m67Switch [data-m67sw="city"]').click();
      const btn = document.getElementById('m67UnlockGo');
      return { rep: Math.round(__HA.repStars()*100)/100, info, u, cashSame: G.cash === c0, unlocked: __HA_M67__.info().unlocked,
        title: document.getElementById('modalTitle').textContent, btnOk: btn ? btn.getAttribute('data-m67ok') : null,
        body: document.getElementById('modalBody').innerText.replace(/\\s+/g, ' ').slice(0, 240), ledger: __HA_M67__.ledger() };
    }""")
    print('[S1 gate cash]', json.dumps({k: g2[k] for k in ('rep', 'u', 'cashSame', 'unlocked', 'btnOk')}, ensure_ascii=False))
    assert_true(abs(g2['rep'] - 4.0) < 0.011 and g2['info']['starsOk'] is True and g2['info']['cashOk'] is False and g2['info']['ok'] is False, ('S1: ★4.0 + 자금 99,999 → 불가', g2['info']))
    assert_true(g2['u']['ok'] is False and g2['u']['reason'] == 'cash' and g2['cashSame'] is True and g2['unlocked'] is False, ('S1: 자금 부족 차단 · 차감 0', g2['u']))
    assert_true(g2['btnOk'] == '0' and '9.9만원' in g2['body'], ('S1: 자금 부족 모달 표기', g2['body']))

    g3 = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 100000;
      document.querySelector('#m67Switch [data-m67sw="city"]').click();
      const btn = document.getElementById('m67UnlockGo');
      const okAttr = btn.getAttribute('data-m67ok');
      btn.click();
      const inf = __HA_M67__.info();
      const c1 = G.cash;
      const u2 = __HA_M67__.unlock();          // 재호출 멱등(이중 차감 0)
      return { okAttr, unlocked: inf.unlocked, cur: inf.cur, vis: inf.vis, cash: c1, cashAfter2: G.cash, u2,
        cls: document.body.className, led: (() => { const l = __HA_M67__.ledger(); return l && { rev: l.rev, cash: l.cash, cur: l.cur, txIds: l.txIds }; })(),
        toast: (document.getElementById('toast') || {}).textContent || '' };
    }""")
    print('[S1 unlock]', json.dumps({k: g3[k] for k in ('okAttr', 'unlocked', 'cur', 'vis', 'cash', 'cashAfter2', 'u2')}, ensure_ascii=False))
    assert_true(g3['okAttr'] == '1' and g3['unlocked'] is True and g3['cur'] == 'city' and g3['vis'] is True, ('S1: ★4.0+100,000 → 해금·시티 진입', g3))
    assert_true(g3['cash'] == 0, ('S1: 오픈 투자금 100,000원 정확 차감', g3['cash']))
    assert_true(g3['u2'].get('already') is True and g3['cashAfter2'] == 0, ('S1: 재해금 멱등 · 이중 차감 0', g3['u2'], g3['cashAfter2']))
    assert_true('m67-city' in g3['cls'], ('S1: body.m67-city', g3['cls']))
    assert_true(g3['led'] and g3['led']['cash'] == 0 and g3['led']['cur'] == 'city' and 'unlock:e6608ae3-b887-b219:city' in g3['led']['txIds'], ('S1: 통합 지갑 원장 커밋', g3['led']))
    assert_true(len(g3['led']['txIds']) == len(set(g3['led']['txIds'])), ('S1: txId 중복 0', g3['led']['txIds']))
    assert_true('★4.0 달성' in g3['toast'] and '나홀로 도시 키우기' in g3['toast'], ('S1: 해금 축하 멘트', g3['toast']))

    # reload → 시티 상태 유지
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1500)
    enter(pg)
    pg.wait_for_timeout(400)
    r2 = pg.evaluate("() => ({ inf: __HA_M67__.info(), hidden: document.getElementById('m67City').hidden, cls: document.body.className, led: (() => { const l = __HA_M67__.ledger(); return l && { cash: l.cash, cur: l.cur }; })() })")
    print('[S1 reload city]', json.dumps({k: r2[k] for k in ('hidden', 'cls')}, ensure_ascii=False), r2['inf']['cur'], r2['led'])
    assert_true(r2['inf']['unlocked'] is True and r2['inf']['cur'] == 'city' and r2['inf']['vis'] is True and r2['hidden'] is False, ('S1: reload 후 시티 화면 유지', r2['inf']['cur'], r2['hidden'], r2['cls']))
    assert_true(r2['led'] and r2['led']['cash'] == r2['inf']['cash'], ('S1: reload 후 원장=잔액', r2['led'], r2['inf']['cash']))
    assert_true(len(errs) == 0, ('S1 errs', errs[:4]))
    report['S1'] = {'save0': {k: r0[k] for k in ('day', 'cash', 'rep', 'goals', 'zones', 'insts', 'staff')}, 'reload': r1,
                    'gate39': {k: g1[k] for k in ('rep', 'btnOk', 'btnText')}, 'gateCash': {k: g2[k] for k in ('rep', 'btnOk')},
                    'unlock': {k: g3[k] for k in ('okAttr', 'unlocked', 'cur', 'cash', 'cashAfter2')}, 'reloadCity': {'cur': r2['inf']['cur'], 'vis': r2['inf']['vis']}}
    ctx.close()


# =============================================================================
# S2 — 해금 → 도심 배경 → 구역 해금 → 건설 → 자동 입금/수확 → 업그레이드 → 시너지 → 통합 지갑
# =============================================================================
S2_SETUP = """() => {
  const G = __HA.G;
  G.rep = { clean: 80, wait: 80, grade: 80, kind: 80, price: 80 };   // ★4.2
  G.cash = 2000000;
  document.querySelector('#m67Switch [data-m67sw="city"]').click();
  const btn = document.getElementById('m67UnlockGo'); const ok = btn ? btn.getAttribute('data-m67ok') : null;
  if (btn) btn.click();
  return { ok, inf: __HA_M67__.info(), led: (() => { const l = __HA_M67__.ledger(); return l && { rev: l.rev, cash: l.cash, cur: l.cur, txIds: l.txIds }; })() };
}"""


def scenario_s2(b, URL, report):
    ls = load_ls()
    ctx, pg, errs = boot_with_save(b, URL, ls)
    s = pg.evaluate(S2_SETUP)
    print('[S2 setup]', json.dumps({'ok': s['ok'], 'unlocked': s['inf']['unlocked'], 'cur': s['inf']['cur'], 'cash': s['inf']['cash']}, ensure_ascii=False))
    assert_true(s['ok'] == '1' and s['inf']['unlocked'] is True and s['inf']['cur'] == 'city' and s['inf']['cash'] == 1900000, ('S2: 해금 · 10만원 차감', s['inf']['cash']))
    assert_true(s['led'] and s['led']['cash'] == 1900000 and s['led']['cur'] == 'city', ('S2: 원장 잔액 190만', s['led']))

    # 도심 야경 배경 캔버스 픽셀 검증 (네이비 하늘 + 골드 창문)
    cv = pg.evaluate("""() => {
      const cv = document.getElementById('m67Canvas'); const r = cv.getBoundingClientRect();
      const ctx = cv.getContext('2d'); const d = ctx.getImageData(0, 0, cv.width, cv.height).data;
      let dark = 0, navy = 0, gold = 0, total = 0;
      for (let i = 0; i < d.length; i += 4 * 37) {
        const R = d[i], Gc = d[i+1], B = d[i+2]; total++;
        if (R + Gc + B < 240) dark++;
        if (B > R && B > Gc && R + Gc + B < 300) navy++;
        if (R > 170 && Gc > 130 && B < 150) gold++;
      }
      return { w: cv.width, h: cv.height, rw: Math.round(r.width), rh: Math.round(r.height), total, dark: dark / total, navy: navy / total, gold };
    }""")
    print('[S2 canvas]', json.dumps(cv))
    assert_true(cv['rw'] >= 300 and cv['rh'] >= 400, ('S2: 시티 캔버스 크기', cv))
    assert_true(cv['dark'] > 0.5 and cv['navy'] > 0.02 and cv['gold'] > 5, ('S2: 도심 야경 배경(어두운 네이비 + 골드 창문)', cv))

    # 우측 5개 구역 레일
    rail = pg.evaluate("""() => [...document.querySelectorAll('#m67Rail .m67r-btn')].map(b => ({ cls: b.className, txt: b.textContent.replace(/\\s+/g,' ').trim(), title: b.title,
      r: (() => { const q = b.getBoundingClientRect(); return [Math.round(q.left), Math.round(q.top), Math.round(q.width), Math.round(q.height)]; })() }))""")
    print('[S2 rail]', json.dumps(rail, ensure_ascii=False)[:600])
    assert_true(len(rail) == 5, ('S2: 5개 구역 레일', len(rail)))
    assert_true(all(k in rail[0]['txt'] for k in ('공장', '보는 중')) and 'on' in rail[0]['cls'], ('S2: 1구역 로봇공장 기본 오픈', rail[0]))
    for i, lock_txt in [(1, '5만'), (2, '8만'), (3, '12만'), (4, '20만')]:
        assert_true('locked' in rail[i]['cls'] and '🔒' in rail[i]['txt'] and lock_txt in rail[i]['txt'], ('S2: 잠김 구역 레일 표기', i, rail[i]['txt']))

    # 1구역 시설 1 (기본 라인 20,000) — 하단 범례 → 건설 모달 → 원터치 건설
    pg.evaluate("() => document.querySelector('#m67ActBuild').click()")
    pg.wait_for_timeout(300)
    bm = pg.evaluate("""() => ({ t: document.getElementById('modalTitle').textContent,
      cards: [...document.querySelectorAll('#modalBody .m67m-card')].map(c => c.textContent.replace(/\\s+/g,' ').trim()),
      types: [...document.querySelectorAll('#modalBody [data-m67type]')].map(c => c.getAttribute('data-m67type')) })""")
    print('[S2 build modal]', json.dumps(bm, ensure_ascii=False)[:500])
    assert_true('무엇을 지을까요' in bm['t'] and bm['types'] == ['line', 'arm', 'aiLine', 'autoFac'], ('S2: 1구역 전용 시설 4종 모달', bm))
    assert_true('20,000원' in bm['cards'][0] and '45,000원' in bm['cards'][1] and '90,000원' in bm['cards'][2] and '180,000원' in bm['cards'][3], ('S2: 10배 스케일 건설비 표기', bm['cards']))
    pg.evaluate("() => document.querySelector('#modalBody [data-m67type=\"line\"]').click()")
    pg.wait_for_timeout(350)
    a1 = pg.evaluate("""() => ({ inf: __HA_M67__.info(), closed: !document.getElementById('modalBg').classList.contains('show'), led: __HA_M67__.ledger() })""")
    b0 = a1['inf']['city']['sectors'][0]['buildings']
    print('[S2 build1]', json.dumps({'cash': a1['inf']['cash'], 'b': b0, 'closed': a1['closed']}, ensure_ascii=False)[:400])
    assert_true(a1['closed'] is True and len(b0) == 2 and b0[0]['f'] == 'line' and b0[0]['lv'] == 1 and b0[0]['x'] == 0 and b0[0]['y'] == 0 and b0[1]['f'] == 'line' and b0[1]['lv'] == 1 and b0[1]['x'] == 1 and b0[1]['y'] == 0, ('S2: 해금 선물 기본 라인 + 기본 라인 건설', b0))
    assert_true(a1['inf']['cash'] == 1880000 and a1['led']['cash'] == 1880000, ('S2: 20,000 차감 · 원장 일치', a1['inf']['cash'], a1['led']['cash']))
    assert_true(any(t.startswith('build:') for t in a1['led']['txIds']), ('S2: build tx 기록', a1['led']['txIds'][-4:]))

    # 캔버스 빈 타일 탭 → 건설 모달 → 자동화 로봇 암 (45,000)
    g = pg.evaluate("() => __HA_M67__.geom()")
    cb = pg.evaluate("() => { const r = document.getElementById('m67Canvas').getBoundingClientRect(); return [r.left, r.top]; }")
    tx = cb[0] + g['ox'] + 2 * (g['cw'] + g['gap']) + g['cw'] / 2
    ty = cb[1] + g['oy'] + g['ch'] / 2
    pg.mouse.click(tx, ty)
    pg.wait_for_timeout(350)
    assert_true('무엇을 지을까요' in pg.evaluate("() => document.getElementById('modalTitle').textContent"), 'S2: 캔버스 빈 타일 탭 → 건설 모달')
    pg.evaluate("() => document.querySelector('#modalBody [data-m67type=\"arm\"]').click()")
    pg.wait_for_timeout(300)
    a2 = pg.evaluate("() => ({ inf: __HA_M67__.info(), led: __HA_M67__.ledger() })")
    b1 = a2['inf']['city']['sectors'][0]['buildings']
    assert_true(len(b1) == 3 and b1[2]['f'] == 'arm' and b1[2]['x'] == 2 and b1[2]['y'] == 0 and a2['inf']['cash'] == 1835000, ('S2: 캔버스 탭 건설(로봇 암 45,000)', b1, a2['inf']['cash']))

    # 자동 입금 틱 — 정확 기대값 검산
    tk = pg.evaluate("""() => {
      const G = __HA.G; const M = __HA_M67__;
      const i0 = M.info(); const bs = i0.city.sectors[0].buildings;
      const n0 = bs.map(b => b.n), tm0 = bs.map(b => b.tm);
      const inc = [M.incomeOf(0, 0), M.incomeOf(0, 1)];
      const cash0 = G.cash, earned0 = i0.city.stats.earned;
      M.tick(48);
      const i1 = M.info(); const bs1 = i1.city.sectors[0].buildings;
      const pay = bs1.map((b, i) => b.n - n0[i]);
      const expPay = bs1.map((b, i) => Math.floor((tm0[i] + 48) / M.SECTORS[0].facs[i === 0 ? 0 : 1].cycle));
      return { inc, pay, expPay, deltaCash: G.cash - cash0, deltaEarned: i1.city.stats.earned - earned0, exp: pay.reduce((a, p, i) => a + p * M.incomeOf(0, i), 0), led: M.ledger().cash, cash: G.cash, autoPays: i1.stats.autoPays };
    }""")
    print('[S2 tick]', json.dumps(tk, ensure_ascii=False)[:400])
    assert_true(tk['pay'][0] >= 3 and tk['pay'][1] >= 3 and tk['pay'] == tk['expPay'], ('S2: 자동 입금 횟수', tk['pay'], tk['expPay']))
    assert_true(abs(tk['deltaCash'] - tk['exp']) < 0.01 and abs(tk['deltaEarned'] - tk['exp']) < 0.01, ('S2: 자동 입금 정확 합계', tk))
    assert_true(tk['led'] == tk['cash'], ('S2: 입금 후 원장=잔액', tk['led'], tk['cash']))

    # 2구역 해금 (50,000 · 도시 점수 2)
    pg.evaluate("() => document.querySelector('#m67Rail [data-m67sec=\"1\"]').click()")
    pg.wait_for_timeout(320)
    sm = pg.evaluate("() => ({ t: document.getElementById('modalTitle').textContent, body: document.getElementById('modalBody').innerText.replace(/\\s+/g,' ').slice(0,220), ok: (document.querySelector('[data-m67act=\"secunlock\"]')||{}).getAttribute ? document.querySelector('[data-m67act=\"secunlock\"]').getAttribute('data-m67ok') : null })")
    print('[S2 sector modal]', json.dumps(sm, ensure_ascii=False)[:300])
    assert_true('2구역' in sm['t'] and '반짝 소프트' in sm['t'] and '50,000원' in sm['body'] and sm['ok'] == '1', ('S2: 2구역 해금 모달', sm))
    c0 = pg.evaluate("() => __HA.G.cash")
    pg.evaluate("() => document.querySelector('[data-m67act=\"secunlock\"]').click()")
    pg.wait_for_timeout(350)
    a3 = pg.evaluate("() => ({ inf: __HA_M67__.info(), led: __HA_M67__.ledger() })")
    assert_true(a3['inf']['city']['sectors'][1]['unlocked'] is True and a3['inf']['sector'] == 1, ('S2: 2구역 해금 · 전환', a3['inf']['sector']))
    assert_true(abs((c0 - a3['inf']['cash']) - 50000) < 0.01 and a3['led']['cash'] == a3['inf']['cash'], ('S2: 2구역 해금비 50,000 차감', c0, a3['inf']['cash']))

    # 2구역 소프트 시설 건설 + 로봇공장 시너지 (+12%/Lv × 로봇 Lv2 = +24%)
    pg.evaluate("() => document.querySelector('#m67ActBuild').click()")
    pg.wait_for_timeout(280)
    pg.evaluate("() => document.querySelector('#modalBody [data-m67type=\"app\"]').click()")
    pg.wait_for_timeout(300)
    syn = pg.evaluate("""() => { const M = __HA_M67__; const inf = M.info(); const b = inf.city.sectors[1].buildings[0];
      return { b, inc: M.incomeOf(1, 0), exp: Math.round(650 * (1 + 0.12 * 3)), cash: __HA.G.cash, led: M.ledger().cash }; }""")
    print('[S2 synergy]', json.dumps(syn, ensure_ascii=False)[:300])
    assert_true(syn['b'] and syn['b']['f'] == 'app' and syn['inc'] == syn['exp'] == 884, ('S2: 소프트 ← 로봇공장 시너지 +36%', syn))
    assert_true(syn['led'] == syn['cash'], ('S2: 건설 후 원장=잔액', syn['led'], syn['cash']))

    # 업그레이드 (30,000 × 1.6 = 48,000) → Lv.2 성장형 수입 급상승
    pg.evaluate("() => __HA_M67__.openBuilding(0)")
    pg.wait_for_timeout(280)
    up = pg.evaluate("""() => { const M = __HA_M67__; const before = M.info(); const c0 = __HA.G.cash;
      const btn = document.querySelector('[data-m67act="upgrade"]'); const txt = btn ? btn.textContent.replace(/\\s+/g,' ').trim() : '';
      const incBefore = M.incomeOf(1, 0);
      btn.click();
      const after = M.info(); const c1 = __HA.G.cash;
      return { txt, lv: after.city.sectors[1].buildings[0].lv, cost: c0 - c1, incBefore, incAfter: M.incomeOf(1, 0),
        expInc: Math.round(650 * Math.pow(2, 1.55) * (1 + 0.12 * 3)), led: M.ledger().cash, cash: c1, modalOpen: document.getElementById('modalBg').classList.contains('show') }; }""")
    print('[S2 upgrade]', json.dumps(up, ensure_ascii=False)[:400])
    assert_true('48,000원' in up['txt'] and up['lv'] == 2 and up['cost'] == 48000, ('S2: 업그레이드 ×1.6 비용', up))
    assert_true(up['incAfter'] > up['incBefore'] * 2 and up['incAfter'] == up['expInc'], ('S2: 성장형(Lv^1.55) 수입 급상승', up))
    assert_true(up['modalOpen'] is True and up['led'] == up['cash'], ('S2: 업그레이드 후 모달 갱신 · 원장 일치', up['modalOpen'], up['led'], up['cash']))
    pg.evaluate("() => { try { document.getElementById('modalBg').classList.remove('show'); } catch(e) {} }")

    # 3구역 무역 해금을 위해 도시 점수 5 채우기 (현재 4): 소프트 클라우드 센터(60,000) 건설
    pg.evaluate("() => document.querySelector('#m67ActBuild').click()")
    pg.wait_for_timeout(280)
    pg.evaluate("() => document.querySelector('#modalBody [data-m67type=\"cloud\"]').click()")
    pg.wait_for_timeout(300)
    pts = pg.evaluate("() => __HA_M67__.points()")
    assert_true(pts == 6, ('S2: 도시 점수 6 (해금 선물 포함)', pts))

    # 3구역 물결 무역 해금 (80,000 · 점수 5) → 화물 터미널(35,000, 수확형) 건설 → 22초 → 수확
    pg.evaluate("() => document.querySelector('#m67Rail [data-m67sec=\"2\"]').click()")
    pg.wait_for_timeout(300)
    assert_true('3구역' in pg.evaluate("() => document.getElementById('modalTitle').textContent"), 'S2: 3구역 해금 모달')
    c0 = pg.evaluate("() => __HA.G.cash")
    pg.evaluate("() => document.querySelector('[data-m67act=\"secunlock\"]').click()")
    pg.wait_for_timeout(350)
    a4 = pg.evaluate("() => ({ inf: __HA_M67__.info(), led: __HA_M67__.ledger() })")
    assert_true(a4['inf']['city']['sectors'][2]['unlocked'] is True and a4['inf']['sector'] == 2 and abs((c0 - a4['inf']['cash']) - 80000) < 0.01, ('S2: 3구역 해금 80,000', a4['inf']['cash']))
    pg.evaluate("() => document.querySelector('#m67ActBuild').click()")
    pg.wait_for_timeout(280)
    pg.evaluate("() => document.querySelector('#modalBody [data-m67type=\"cargo\"]').click()")
    pg.wait_for_timeout(300)
    tr = pg.evaluate("""() => { const M = __HA_M67__; M.tick(30); const inf = M.info(); const b = inf.city.sectors[2].buildings[0];
      return { b, inc: M.incomeOf(2, 0), exp: Math.round(2200 * (1 + 0.12 * 3) * (1 + 0.12 * 3)) }; }""")
    print('[S2 trade ready]', json.dumps(tr, ensure_ascii=False)[:400])
    assert_true(tr['b'] and tr['b']['f'] == 'cargo' and tr['b']['ready'] == 1, ('S2: 무역 수확 준비', tr['b']))
    assert_true(tr['inc'] == tr['exp'], ('S2: 무역 ← 로봇+소프트 시너지 +36%+36%', tr['inc'], tr['exp']))
    # 캔버스로 건물 탭 → 건물 모달 → 수확
    g2 = pg.evaluate("() => __HA_M67__.geom()")
    cb2 = pg.evaluate("() => { const r = document.getElementById('m67Canvas').getBoundingClientRect(); return [r.left, r.top]; }")
    pg.mouse.click(cb2[0] + g2['ox'] + g2['cw'] / 2, cb2[1] + g2['oy'] + g2['ch'] / 2)
    pg.wait_for_timeout(350)
    bmod = pg.evaluate("() => ({ t: document.getElementById('modalTitle').textContent, body: document.getElementById('modalBody').innerText.replace(/\\s+/g,' ').slice(0,260), hasCollect: !!document.querySelector('[data-m67act=\"collect\"]') })")
    print('[S2 building modal]', json.dumps(bmod, ensure_ascii=False)[:400])
    assert_true('화물 터미널' in bmod['t'] and bmod['hasCollect'] is True and '수확 준비 완료' in bmod['body'], ('S2: 건물 탭 → 수확 모달', bmod))
    col = pg.evaluate("""() => { const M = __HA_M67__; const c0 = __HA.G.cash; const inc = M.incomeOf(2, 0);
      document.querySelector('[data-m67act="collect"]').click();
      const inf = M.info(); return { c0, inc, c1: __HA.G.cash, ready: inf.city.sectors[2].buildings[0].ready, collects: inf.city.stats.collects, led: M.ledger().cash }; }""")
    print('[S2 collect]', json.dumps(col))
    assert_true(abs((col['c1'] - col['c0']) - col['inc']) < 0.01 and col['ready'] == 0 and col['collects'] == 1, ('S2: 무역 수확 정산', col))
    assert_true(col['led'] == col['c1'], ('S2: 수확 후 원장=잔액', col['led'], col['c1']))
    pg.evaluate("() => { try { document.getElementById('modalBg').classList.remove('show'); } catch(e) {} }")

    # 지금까지 원장 무결성
    fin = pg.evaluate("() => { const l = __HA_M67__.ledger(); const s = __HA_M67__.info().stats; __HA.saveState(true); const l2 = __HA_M67__.ledger(); return { txIds: l.txIds.length, uniq: new Set(l.txIds).size, dup: s.dupTx, fails: s.ledgerFails, reconciles: s.reconciles, led: l2.cash, cash: __HA.G.cash }; }")
    assert_true(fin['txIds'] == fin['uniq'] and fin['dup'] == 0 and fin['fails'] == 0, ('S2: 원장 txId 중복 0 · 실패 0', fin))
    assert_true(fin['led'] == fin['cash'], ('S2: 저장 후 원장=잔액', fin['led'], fin['cash']))

    # 개요 스크린샷 — 1구역 로봇공장을 시설 4종으로 가득 채워 시티 대표 화면 캡처
    pg.evaluate("""() => { const M = __HA_M67__; M.switchSector(0);
      const sc = M.SECTORS[0]; const inf = M.info(); const have = inf.city.sectors[0].buildings.map(b => b.f);
      let idx = inf.city.sectors[0].buildings.length;
      for (const f of sc.facs) { if (have.indexOf(f.id) === -1) { M.build(idx++, f.id); } }
      M.upgrade(0); M.upgrade(1); M.upgrade(1); M.upgrade(2); M.tick(16);
      try { document.getElementById('modalBg').classList.remove('show'); } catch(e) {} M.draw(); }""")
    pg.wait_for_timeout(2100)
    shot = SHOTS / 'm670_city_branch_overview.png'
    pg.screenshot(path=str(shot))
    print('[S2 shot]', str(shot))
    assert_true(shot.exists() and shot.stat().st_size > 40000, ('S2: 개요 스크린샷', str(shot)))
    assert_true(len(errs) == 0, ('S2 errs', errs[:4]))
    fin_inf = pg.evaluate("() => ({ inf: __HA_M67__.info(), led: __HA_M67__.ledger() })")
    report['S2'] = {'canvas': cv, 'rail': [x['txt'] for x in rail], 'tick': tk, 'synergy': {'inc': syn['inc'], 'exp': syn['exp']},
                    'upgrade': {k: up[k] for k in ('txt', 'lv', 'cost', 'incBefore', 'incAfter')}, 'trade': {'inc': tr['inc'], 'exp': tr['exp'], 'collect': col['inc']},
                    'tx': fin, 'shot': str(shot), 'cash': fin_inf['inf']['cash'], 'points': fin_inf['inf']['points'], 'rep': fin_inf['inf']['rep']}
    ctx.close()


# =============================================================================
# S3 — 10회 왕복 + reload · 통합 자금 오차 0 · 유실 0 · 이중 차감 0 · 멱등 · fail-closed
# =============================================================================
S3_ROUNDTRIP = """() => {
  const M = __HA_M67__, G = __HA.G;
  let exp = G.cash;
  const trace = [];
  for (let i = 0; i < 10; i++) {
    const s1 = M.switchTo('city');
    let act = 'none', extra = 0;
    if (i === 0) { const r = M.build(0, 'line'); act = 'build:' + r.ok; if (r.ok) extra -= r.cost; }
    else if (i === 1) { const c0 = G.cash; M.tick(20); extra += (G.cash - c0); act = 'tick20'; }
    else if (i === 2) { const r = M.upgrade(0); act = 'upgrade:' + r.ok; if (r.ok) extra -= r.cost; }
    else if (i === 3) { const r = M.unlockSector(1); act = 'sec1:' + r.ok; if (r.ok) extra -= 50000; }
    else if (i === 4) { const r = M.build(0, 'app'); act = 'buildSoft:' + r.ok; if (r.ok) extra -= r.cost; }
    else if (i === 5) { const c0 = G.cash; M.tick(20); extra += (G.cash - c0); act = 'tick20'; }
    else if (i === 6) { const r = M.upgrade(0); act = 'upgSoft:' + r.ok; if (r.ok) extra -= r.cost; }
    else if (i === 7) { const c0 = G.cash; M.tick(20); extra += (G.cash - c0); act = 'tick20'; }
    else if (i === 8) { const r = M.build(1, 'cloud'); act = 'buildCloud:' + r.ok; if (r.ok) extra -= r.cost; }
    else if (i === 9) { const c0 = G.cash; M.tick(10); extra += (G.cash - c0); act = 'tick10'; }
    exp += extra;
    const ledInCity = M.ledger();
    const back = M.switchTo('hotel');
    const led = M.ledger();
    const inf = M.info();
    trace.push({ i, s1: s1.ok, act, back: back.ok, cash: G.cash, exp, ledCash: led.cash, ledCur: led.cur, cur: inf.cur,
      gap: Math.round((G.cash - exp) * 100) / 100, ledGap: Math.round((led.cash - G.cash) * 100) / 100,
      ledCityGap: Math.round((ledInCity.cash - exp) * 100) / 100 });
  }
  const l = M.ledger(); const st = M.info().stats;
  return { trace, exp, cash: G.cash, led: { cash: l.cash, cur: l.cur, rev: l.rev, n: l.txIds.length, uniq: new Set(l.txIds).size },
    stats: { dupTx: st.dupTx, ledgerFails: st.ledgerFails, reconciles: st.reconciles, switches: st.switches } };
}"""


def scenario_s3(b, URL, report):
    ls = load_ls()
    ctx, pg, errs = boot_with_save(b, URL, ls)
    setup = pg.evaluate("""() => { const G = __HA.G; G.rep = { clean: 82, wait: 82, grade: 82, kind: 82, price: 82 }; G.cash = 2000000;
      const u = __HA_M67__.unlock(); __HA_M67__.switchTo('hotel'); const fl = __HA_M61__.__M.floors; let zc = 0, ic = 0; for (const f of fl) { zc += (f.zones||[]).length; ic += (f.instances||[]).length; }
      return { u, sig: { day: G.day, goals: G.goals.completed, zones: zc, insts: ic, staff: G.staff.length, rep: Math.round(__HA.repStars()*100)/100 },
        reconciles0: __HA_M67__.info().stats.reconciles, switches0: __HA_M67__.info().stats.switches, curAfterSetup: __HA_M67__.info().cur }; }""")
    assert_true(setup['u']['ok'] is True and setup['curAfterSetup'] == 'hotel', ('S3: 해금 후 호텔 복귀', setup['u'], setup['curAfterSetup']))
    sig0 = setup['sig']
    rt = pg.evaluate(S3_ROUNDTRIP)
    print('[S3 trace]', json.dumps([{'i': t['i'], 'act': t['act'], 'cash': t['cash'], 'gap': t['gap'], 'ledGap': t['ledGap'], 'ledCityGap': t['ledCityGap'], 'cur': t['cur']} for t in rt['trace']], ensure_ascii=False)[:1200])
    for t in rt['trace']:
        assert_true(t['s1'] is True and t['back'] is True and t['cur'] == 'hotel' and t['ledCur'] == 'hotel', ('S3: 왕복 전환', t))
        assert_true(t['gap'] == 0 and t['ledGap'] == 0 and t['ledCityGap'] == 0, ('S3: 전환마다 통합 자금 오차 0원', t))
    assert_true(rt['cash'] == rt['exp'] and rt['led']['cash'] == rt['exp'] and rt['led']['cur'] == 'hotel', ('S3: 최종 잔액=기대=원장', rt['cash'], rt['exp'], rt['led']))
    assert_true(rt['led']['n'] == rt['led']['uniq'], ('S3: txId 중복 0', rt['led']))
    assert_true(rt['stats']['dupTx'] == 0 and rt['stats']['ledgerFails'] == 0, ('S3: dup/실패 0', rt['stats']))
    assert_true(rt['stats']['reconciles'] == setup['reconciles0'], ('S3: 왕복 중 재정합 0건(원장 정확 동기)', rt['stats'], setup['reconciles0']))
    assert_true(rt['stats']['switches'] - setup['switches0'] == 20, ('S3: 스위치 20회(10왕복)', rt['stats']['switches'], setup['switches0']))

    # 호텔 상태 무변화 + 시티 상태 보존
    after = pg.evaluate("""() => { const G = __HA.G; const fl = __HA_M61__.__M.floors; let zc = 0, ic = 0; for (const f of fl) { zc += (f.zones||[]).length; ic += (f.instances||[]).length; }
      const inf = __HA_M67__.info();
      return { sig: { day: G.day, goals: G.goals.completed, zones: zc, insts: ic, staff: G.staff.length, rep: Math.round(__HA.repStars()*100)/100 },
        s0: inf.city.sectors[0].buildings, s1: inf.city.sectors[1].buildings, unlocked: inf.city.sectors[1].unlocked }; }""")
    print('[S3 after]', json.dumps({'sig': after['sig'], 's0': after['s0'], 's1': after['s1']}, ensure_ascii=False)[:500])
    for k in ('day', 'goals', 'zones', 'insts', 'staff'):
        assert_true(after['sig'][k] == sig0[k], ('S3: 호텔 데이터 유실 0', k, sig0[k], after['sig'][k]))
    assert_true(abs(after['sig']['rep'] - sig0['rep']) < 0.011, ('S3: 호텔 평판 유지', sig0['rep'], after['sig']['rep']))
    assert_true(len(after['s0']) == 1 and after['s0'][0]['lv'] == 2 and after['s1'][0]['f'] == 'app' and after['s1'][0]['lv'] == 2 and len(after['s1']) == 2 and after['unlocked'] is True,
                ('S3: 시티 시설·레벨 보존', after['s0'], after['s1']))

    # reload (호텔 상태에서) → 잔액·호텔·시티 보존
    pg.reload(wait_until='load'); pg.wait_for_timeout(1500); enter(pg); pg.wait_for_timeout(350)
    rl = pg.evaluate("""() => { const G = __HA.G; const fl = __HA_M61__.__M.floors; let zc = 0, ic = 0; for (const f of fl) { zc += (f.zones||[]).length; ic += (f.instances||[]).length; }
      const inf = __HA_M67__.info(); const l = __HA_M67__.ledger();
      return { cur: inf.cur, vis: inf.vis, cash: G.cash, led: l && l.cash, ledCur: l && l.cur, txN: l && l.txIds.length, txU: l && new Set(l.txIds).size,
        sig: { day: G.day, goals: G.goals.completed, zones: zc, insts: ic, staff: G.staff.length, rep: Math.round(__HA.repStars()*100)/100 },
        s0: inf.city.sectors[0].buildings, s1: inf.city.sectors[1].buildings, recon: inf.stats.reconciles }; }""")
    print('[S3 reload hotel]', json.dumps({'cur': rl['cur'], 'cash': rl['cash'], 'led': rl['led'], 's0': rl['s0'], 's1': rl['s1'], 'recon': rl['recon']}, ensure_ascii=False)[:500])
    assert_true(rl['cur'] == 'hotel' and abs(rl['cash'] - rt['exp']) < 0.01 and (rl['led'] - rl['cash']) == 0, ('S3: reload 후 통합 자금 오차 0원', rl['cash'], rt['exp'], rl['led']))
    assert_true(rl['txN'] == rl['txU'], ('S3: reload 후 txId 중복 0', rl['txN'], rl['txU']))
    for k in ('day', 'goals', 'zones', 'insts', 'staff'):
        assert_true(rl['sig'][k] == sig0[k], ('S3: reload 후 호텔 데이터 유실 0', k, sig0[k], rl['sig'][k]))
    assert_true(len(rl['s0']) == 1 and rl['s0'][0]['lv'] == 2 and len(rl['s1']) == 2 and rl['s1'][0]['lv'] == 2, ('S3: reload 후 시티 시설 보존', rl['s0'], rl['s1']))

    # 시티로 전환 후 reload → 시티 화면 유지 · 자금 오차 0
    sw = pg.evaluate("() => __HA_M67__.switchTo('city')")
    assert_true(sw['ok'] is True, ('S3: 시티 전환', sw))
    pg.wait_for_timeout(200)
    pg.reload(wait_until='load'); pg.wait_for_timeout(1500); enter(pg); pg.wait_for_timeout(350)
    rl2 = pg.evaluate("""() => { const G = __HA.G; const inf = __HA_M67__.info(); const l = __HA_M67__.ledger();
      return { cur: inf.cur, vis: inf.vis, hidden: document.getElementById('m67City').hidden, cash: G.cash, led: l && l.cash, s0: inf.city.sectors[0].buildings, s1: inf.city.sectors[1].buildings, cls: document.body.className }; }""")
    print('[S3 reload city]', json.dumps({'cur': rl2['cur'], 'vis': rl2['vis'], 'cash': rl2['cash'], 'led': rl2['led']}, ensure_ascii=False))
    assert_true(rl2['cur'] == 'city' and rl2['vis'] is True and rl2['hidden'] is False and 'm67-city' in rl2['cls'], ('S3: reload 후 시티 화면 유지', rl2['cur'], rl2['hidden'], rl2['cls']))
    # M6.7.1: 호텔에 머문 동안의 배경 수익 정산(bg) + 도시 실시간 입금이 더해질 수 있음 → 원장=잔액 일치와 차액 범위만 검증
    bg_paid = (sw.get('bg') or {}).get('paid') or 0
    assert_true(rl2['led'] == rl2['cash'] and rl2['cash'] >= rt['exp'] - 0.01 and (rl2['cash'] - rt['exp']) <= bg_paid + 6000, ('S3: 시티 reload 후 자금 오차 0 (배경 정산 포함)', rl2['cash'], rt['exp'], rl2['led'], bg_paid))
    assert_true(len(rl2['s0']) == 1 and rl2['s0'][0]['lv'] == 2 and len(rl2['s1']) == 2, ('S3: 시티 reload 후 시설 보존', rl2['s0'], rl2['s1']))

    # txId 멱등 — 같은 txId 두 번 → 두 번째 무동작(이중 차감 0)
    idem = pg.evaluate("""() => { const G = __HA.G; const c0 = G.cash;
      const r1 = __HA_M67__.tx('qa:dup:1', -1000, 'qa'); const c1 = G.cash;
      const r2 = __HA_M67__.tx('qa:dup:1', -1000, 'qa'); const c2 = G.cash;
      const l = __HA_M67__.ledger();
      return { r1, r2, c0, c1, c2, led: l.cash, dup: __HA_M67__.info().stats.dupTx }; }""")
    print('[S3 idempotent]', json.dumps({'r1': idem['r1'], 'r2': idem['r2'], 'c0': idem['c0'], 'c1': idem['c1'], 'c2': idem['c2']}))
    assert_true(idem['r1'].get('ok') is True and not idem['r1'].get('dup') and idem['r2'].get('dup') is True, ('S3: txId 멱등', idem['r1'], idem['r2']))
    assert_true(idem['c0'] - idem['c1'] == 1000 and idem['c2'] == idem['c1'], ('S3: 같은 txId 이중 차감 0', idem['c1'], idem['c2']))
    assert_true(idem['led'] == idem['c2'] and idem['dup'] >= 1, ('S3: 멱등 후 원장=잔액', idem['led'], idem['c2']))

    # fail-closed — 원장 쓰기 실패 시 잔액 불변
    fc = pg.evaluate("""() => { const G = __HA.G; const M = __HA_M67__; const l0 = M.ledger();
      const orig = Storage.prototype.setItem;
      Storage.prototype.setItem = function (k, v) { if (String(k).indexOf('ha_m67_ledger_') === 0) throw new Error('quota'); return orig.apply(this, arguments); };
      const c0 = G.cash; let r = null;
      try { r = M.tx('qa:fail:1', -5000, 'qa'); } catch (e) { r = { ex: String(e) }; }
      Storage.prototype.setItem = orig;
      const c1 = G.cash; const l1 = M.ledger(); const s = M.info().stats;
      const rAfter = M.tx('qa:fail:1', -5000, 'qa');   // 복구 후 같은 txId 재시도 → 정상 1회 차감
      const c2 = G.cash;
      return { r, c0, c1, l0rev: l0.rev, l1rev: l1.rev, l0cash: l0.cash, l1cash: l1.cash, ledgerFails: s.ledgerFails,
        rAfter, c2, hasFailTx: l1.txIds.indexOf('qa:fail:1') !== -1 }; }""")
    print('[S3 fail-closed]', json.dumps({k: fc[k] for k in ('r', 'c0', 'c1', 'l0rev', 'l1rev', 'l0cash', 'l1cash', 'ledgerFails', 'rAfter', 'c2')})[:500])
    assert_true(fc['r'].get('ok') is False and fc['r'].get('reason') == 'ledger_write', ('S3: 원장 쓰기 실패 fail-closed', fc['r']))
    assert_true(fc['c1'] == fc['c0'] and fc['c1'] != fc['c2'] and fc['c1'] == fc['c2'] + 5000, ('S3: 실패 시 잔액 불변 · 재시도 1회만 차감', fc['c0'], fc['c1'], fc['c2']))
    assert_true(fc['l1rev'] == fc['l0rev'] and fc['l1cash'] == fc['l0cash'] and fc['ledgerFails'] >= 1 and fc['hasFailTx'] is False, ('S3: 실패 tx 원장 미기록', fc))
    assert_true(fc['rAfter'].get('ok') is True and not fc['rAfter'].get('dup'), ('S3: 복구 후 재시도 성공', fc['rAfter']))

    assert_true(len(errs) == 0, ('S3 errs', errs[:4]))
    report['S3'] = {'trace': rt['trace'], 'final': {'cash': rt['cash'], 'exp': rt['exp'], 'led': rt['led'], 'stats': rt['stats']},
                    'reloadHotel': {'cur': rl['cur'], 'cash': rl['cash'], 'led': rl['led']}, 'reloadCity': {'cur': rl2['cur'], 'vis': rl2['vis'], 'cash': rl2['cash'], 'led': rl2['led']},
                    'idempotent': {'c1': idem['c1'], 'c2': idem['c2']}, 'failClosed': {'reason': fc['r'].get('reason'), 'c0': fc['c0'], 'c1': fc['c1'], 'c2': fc['c2']}}
    ctx.close()


# =============================================================================
# S4 — 시티 ★4.0 티저 + 다음 이야기 + UI 겹침 0px + 스크린샷 (384×824)
# =============================================================================
S4_GROW = """() => {
  const M = __HA_M67__, G = __HA.G;
  let guard = 0; const log = [];
  while (guard++ < 600) {
    const inf = M.info();
    if (inf.points >= M.BAL.repNeed && inf.city.sectors.every(s => s.unlocked)) break;
    let acted = false;
    for (let si = 1; si < 5; si++) { const s = M.sectorInfo(si); if (!s.unlocked && s.ok) { const r = M.unlockSector(si); if (r.ok) { acted = true; log.push('sec' + si); break; } } }
    if (acted) continue;
    for (let si = 0; si < 5 && !acted; si++) {
      if (!M.info().city.sectors[si].unlocked) continue;
      if (M.info().city.cur !== si) M.switchSector(si);
      const sc = M.SECTORS[si]; const sec = M.info().city.sectors[si];
      for (let fi = 0; fi < sc.facs.length; fi++) {
        const f = sc.facs[fi]; if (sec.buildings.some(b => b.f === f.id)) continue;
        if (G.cash >= f.cost) { const r = M.build(sec.buildings.length, f.id); if (r.ok) { acted = true; break; } }
      }
      if (!acted) {
        let best = -1, bc = 1e15;
        for (let bi = 0; bi < sec.buildings.length; bi++) { const b = sec.buildings[bi]; if (b.lv >= M.BAL.maxLv) continue; const c = M.upgradeCost(si, bi); if (c > 0 && c < bc) { bc = c; best = bi; } }
        if (best >= 0 && G.cash >= bc) { const r = M.upgrade(best); if (r.ok) acted = true; }
      }
    }
    if (!acted) break;
  }
  const inf = M.info();
  return { guard, log, points: inf.points, rep: inf.rep, reached: inf.reached, cash: inf.cash,
    unlocked: inf.city.sectors.map(s => s.unlocked), cur: inf.sector,
    counts: inf.city.sectors.map(s => s.buildings.length), stats: inf.stats };
}"""

S4_OVERLAP_CITY = """() => {
  const R = el => { const b = el.getBoundingClientRect(); return { l: b.left, t: b.top, r: b.right, b: b.bottom, w: b.width, h: b.height }; };
  const inter = (a, b) => Math.round(Math.max(0, Math.min(a.r, b.r) - Math.max(a.l, b.l)) * Math.max(0, Math.min(a.b, b.b) - Math.max(a.t, b.t)) * 10) / 10;
  const vw = innerWidth, vh = innerHeight;
  const issues = [];
  const inVp = (name, r) => { if (r.w < 2 || r.h < 2) { issues.push(name + ':invisible'); return; } if (r.l < -0.5 || r.t < -0.5 || r.r > vw + 0.5 || r.b > vh + 0.5) issues.push(name + ':outside ' + JSON.stringify([Math.round(r.l), Math.round(r.t), Math.round(r.r), Math.round(r.b)])); };
  const cut = (name, el) => { if (el.scrollWidth > el.clientWidth + 1) issues.push(name + ':cutX ' + el.scrollWidth + '>' + el.clientWidth); if (el.scrollHeight > el.clientHeight + 1) issues.push(name + ':cutY ' + el.scrollHeight + '>' + el.clientHeight); };
  const q = s => document.querySelector(s);
  const brand = q('.m67c-brand'), wallet = q('#m67Wallet'), sec = q('#m67SecName'), rep = q('.m67c-repwrap'), sw = q('.m67c-switch'), teaser = q('#m67Teaser');
  const els = { brand, wallet, sec, rep, sw, teaser };
  for (const k in els) { if (!els[k]) { issues.push(k + ':missing'); continue; } inVp(k, R(els[k])); cut(k, els[k]); }
  const pairs = [['brand', 'wallet'], ['sec', 'rep'], ['sw', 'teaser'], ['wallet', 'rep'], ['sw', 'sec']];
  for (const [a, b] of pairs) { const ia = inter(R(els[a]), R(els[b])); if (ia > 0) issues.push('overlap:' + a + 'x' + b + ' ' + ia); }
  const head = R(q('.m67c-head')), stage = R(q('.m67c-stage')), foot = R(q('.m67c-foot'));
  if (head.b > stage.t + 0.5) issues.push('head-x-stage ' + head.b + '>' + stage.t);
  if (stage.b > foot.t + 0.5) issues.push('stage-x-foot ' + stage.b + '>' + foot.t);
  inVp('stage', stage); inVp('foot', foot);
  const rb = [...document.querySelectorAll('#m67Rail .m67r-btn')];
  if (rb.length !== 5) issues.push('rail-count ' + rb.length);
  for (let i = 0; i < rb.length; i++) {
    const r = R(rb[i]); inVp('rail' + i, r); cut('rail' + i, rb[i]);
    if (r.t < stage.t - 0.5 || r.b > stage.b + 0.5 || r.l < stage.l - 0.5 || r.r > stage.r + 0.5) issues.push('rail' + i + ':outside-stage');
    for (let j = i + 1; j < rb.length; j++) { const ia = inter(r, R(rb[j])); if (ia > 0) issues.push('rail-overlap ' + i + 'x' + j + ' ' + ia); }
  }
  const lb = [...document.querySelectorAll('#m67Actions .m67c-ab')].filter(e => e.offsetParent !== null);
  if (lb.length < 1) issues.push('actions-count ' + lb.length);
  for (let i = 0; i < lb.length; i++) {
    const r = R(lb[i]); inVp('action' + i, r); cut('action' + i, lb[i]);
    for (let j = i + 1; j < lb.length; j++) { const ia = inter(r, R(lb[j])); if (ia > 0) issues.push('action-overlap ' + i + 'x' + j + ' ' + ia); }
  }
  const sb = q('#m67SumBar'); if (!sb) issues.push('sum-missing'); else { inVp('sum', R(sb)); cut('sum', sb); }
  const hint = q('#m67Hint'); inVp('hint', R(hint)); cut('hint', hint);
  if (document.documentElement.scrollWidth > vw + 1) issues.push('page-scrollW ' + document.documentElement.scrollWidth);
  const cv = R(q('#m67Canvas'));
  if (cv.w < 300 || cv.h < 300) issues.push('canvas-small ' + JSON.stringify([cv.w, cv.h]));
  return { vw, vh, issues, count: { rail: rb.length, actions: lb.length }, rects: { brand: R(brand), wallet: R(wallet), sw: R(sw), teaser: R(teaser), stage, foot } };
}"""

S4_OVERLAP_HOTEL = """() => {
  const R = el => { const b = el.getBoundingClientRect(); return { l: b.left, t: b.top, r: b.right, b: b.bottom, w: b.width, h: b.height }; };
  const inter = (a, b) => Math.round(Math.max(0, Math.min(a.r, b.r) - Math.max(a.l, b.l)) * Math.max(0, Math.min(a.b, b.b) - Math.max(a.t, b.t)) * 10) / 10;
  const vw = innerWidth, vh = innerHeight, issues = [];
  const sw = document.getElementById('m67Switch'); if (!sw) return { issues: ['no-switch'] };
  const rs = R(sw); if (rs.l < 0 || rs.r > vw || rs.t < 0 || rs.b > vh) issues.push('sw-outside');
  const btns = [...sw.querySelectorAll('[data-m67sw]')];
  for (const b of btns) { if (b.scrollWidth > b.clientWidth + 1) issues.push('sw-btn-cut ' + b.textContent); const r = R(b); if (r.h < 24) issues.push('sw-btn-small ' + r.h); }
  const others = ['.speed-group', '#seasonPill', '.stats', '#expandBtn', '#muteBtn', '#goalChip'];
  for (const s of others) { const el = document.querySelector(s); if (!el) continue; const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden' || el.hidden) continue; const r = R(el); if (r.w < 2) continue; const ia = inter(rs, r); if (ia > 0) issues.push('sw-overlap ' + s + ' ' + ia); }
  const tb = document.querySelector('.topbar'); if (tb.scrollWidth > tb.clientWidth + 1) issues.push('topbar-overflow ' + tb.scrollWidth + '>' + tb.clientWidth);
  if (document.documentElement.scrollWidth > vw + 1) issues.push('page-scrollW ' + document.documentElement.scrollWidth);
  return { vw, vh, issues, sw: rs, txt: sw.innerText.replace(/\\s+/g, ' ') };
}"""


def scenario_s4(b, URL, report):
    ls = load_ls()
    ctx, pg, errs = boot_with_save(b, URL, ls)
    up = pg.evaluate("""() => { const G = __HA.G; G.rep = { clean: 82, wait: 82, grade: 82, kind: 82, price: 82 }; G.cash = 5000000; return __HA_M67__.unlock(); }""")
    assert_true(up['ok'] is True, ('S4: 해금', up))
    gr = pg.evaluate(S4_GROW)
    print('[S4 grow]', json.dumps({k: gr[k] for k in ('guard', 'points', 'rep', 'reached', 'cash', 'unlocked', 'counts')}, ensure_ascii=False))
    assert_true(gr['points'] >= 12 and gr['reached'] is True and abs(gr['rep'] - 4.0) < 0.001, ('S4: 시티 평판 ★4.0 달성', gr['points'], gr['rep'], gr['reached']))
    assert_true(all(gr['unlocked']), ('S4: 5개 구역 모두 해금', gr['unlocked']))

    # 티저 문구 — 3단계 게임회사 키우기 🔒
    pg.wait_for_timeout(400)
    tea = pg.evaluate("() => ({ txt: document.getElementById('m67Teaser').textContent, cls: document.getElementById('m67Teaser').className, repTxt: document.getElementById('m67RepTxt').textContent, pts: document.getElementById('m67Pts').textContent, wallet: document.getElementById('m67Wallet').textContent })")
    print('[S4 teaser]', json.dumps(tea, ensure_ascii=False))
    assert_true('게임회사 키우기' in tea['txt'] and '🔒' in tea['txt'] and '달성' in tea['txt'], ('S4: 시티 ★4.0 달성 티저', tea['txt']))
    assert_true('4.0' in tea['repTxt'] and '12/12' in tea['pts'], ('S4: 시티 평판 게이지', tea['repTxt'], tea['pts']))
    assert_true('만' in tea['wallet'] or ',' in tea['wallet'], ('S4: 통합 지갑 한국어 단위 표기', tea['wallet']))

    # 다음 이야기 모달 — 시티 실시간 진행도 + 3단계 🔒 티저
    rm = pg.evaluate("""() => { __HA_M67__.openRoadmap(); const mb = document.getElementById('modalBody');
      const row2 = mb.querySelector('[data-m67rm="city"]'); const row3 = mb.querySelector('[data-m67rm="gameco"]');
      const txt = mb.innerText.replace(/\\s+/g, ' ');
      const r3 = row3 ? row3.getBoundingClientRect() : null;
      const before = __HA_M67__.info().cur;
      if (row3) row3.click();
      const afterClick3 = { cur: __HA_M67__.info().cur, modalOpen: document.getElementById('modalBg').classList.contains('show') };
      return { title: document.getElementById('modalTitle').textContent, txt: txt.slice(0, 520),
        row2: row2 ? row2.innerText.replace(/\\s+/g, ' ') : null, row3: row3 ? row3.innerText.replace(/\\s+/g, ' ') : null,
        row3Disabled: row3 ? row3.getAttribute('aria-disabled') : null, row3Btn: !!(row3 && row3.querySelector('button')),
        row3Visible: !!(r3 && r3.width > 40 && r3.height > 14), before, afterClick3 }; }""")
    print('[S4 roadmap]', json.dumps({k: rm[k] for k in ('title', 'row2', 'row3', 'row3Disabled', 'row3Btn', 'row3Visible', 'afterClick3')}, ensure_ascii=False))
    assert_true('다음 이야기' in rm['title'], ('S4: 다음 이야기 모달', rm['title']))
    assert_true(rm['row2'] and '나홀로 도시 키우기' in rm['row2'] and '4.0' in rm['row2'] and '12/12' in rm['row2'], ('S4: 로드맵 2단계 시티 실시간 진행도', rm['row2']))
    assert_true(rm['row3'] and '나홀로 귀여운 게임회사 키우기' in rm['row3'] and '🔒' in rm['row3'] and '추후 업데이트 예정' in rm['row3'], ('S4: 3단계 게임회사 키우기 🔒 티저', rm['row3']))
    assert_true(rm['row3Disabled'] == 'true' and rm['row3Btn'] is False and rm['afterClick3']['cur'] == rm['before'] and rm['afterClick3']['modalOpen'] is True, ('S4: 3단계 진입 차단(잠김 행)', rm['afterClick3']))
    rm2 = pg.evaluate("""() => { const row2 = document.querySelector('#modalBody [data-m67rm="city"]'); const r = row2.getBoundingClientRect();
      return { rect: [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)], clickable: r.height >= 24 }; }""")
    assert_true(rm2['clickable'], ('S4: 로드맵 시티 행 크기', rm2))
    pg.evaluate("() => { try { document.getElementById('modalBg').classList.remove('show'); } catch(e) {} __HA_M67__.switchSector(0); }")
    pg.wait_for_timeout(350)

    # UI 겹침 0px (시티 모드 384×824)
    ov = pg.evaluate(S4_OVERLAP_CITY)
    print('[S4 overlap city]', json.dumps({'issues': ov['issues'], 'count': ov['count']}, ensure_ascii=False)[:800])
    assert_true(len(ov['issues']) == 0, ('S4: 시티 UI 겹침/잘림 0px (384×824)', ov['issues']))

    # 시티 화면 스크린샷 (스위처+지갑+5구역 레일)
    pg.wait_for_timeout(2200)
    shot_city = SHOTS / 'm670_city_branch_overview.png'
    pg.screenshot(path=str(shot_city))

    # 호텔 모드 스위처 겹침 0px + 스크린샷 → 합성 (branch_switch_and_wallet)
    pg.evaluate("() => { __HA_M67__.switchTo('hotel'); }")
    pg.wait_for_timeout(900)
    hov = pg.evaluate(S4_OVERLAP_HOTEL)
    print('[S4 overlap hotel]', json.dumps(hov, ensure_ascii=False)[:600])
    assert_true(len(hov['issues']) == 0, ('S4: 호텔 상단 지점 스위처 겹침 0px', hov['issues']))
    assert_true(('호텔' in hov['txt'] or '🏨' in hov['txt']) and '도시' in hov['txt'], ('S4: 스위처 문구', hov['txt']))
    tmp_h = SHOTS / '_m670_tmp_hotel_switch.png'
    pg.screenshot(path=str(tmp_h))
    # roadmap row2 click from hotel → 시티 진입
    rm3 = pg.evaluate("""() => { __HA_M67__.openRoadmap(); const row2 = document.querySelector('#modalBody [data-m67rm="city"]'); if (row2) row2.click();
      return { cur: __HA_M67__.info().cur, vis: __HA_M67__.info().vis, modalOpen: document.getElementById('modalBg').classList.contains('show') }; }""")
    assert_true(rm3['cur'] == 'city' and rm3['vis'] is True and rm3['modalOpen'] is False, ('S4: 다음 이야기 → 시티 행 클릭으로 진입', rm3))
    pg.wait_for_timeout(500)
    tmp_c = SHOTS / '_m670_tmp_city_wallet.png'
    pg.screenshot(path=str(tmp_c))

    out = SHOTS / 'm670_branch_switch_and_wallet.png'
    m663qa.compose([str(tmp_h), str(tmp_c)],
                   'M6.7.0 「나홀로 도시 키우기」 2단계 — 지점 스위처 & 통합 지갑',
                   '상단 🏨 호텔 ↔ 🏙️ 도시 스위처 · 도시 헤더 통합 지갑(공유 잔액) · 우측 5개 구역 레일(🤖 💻 🚢 🎮 🏦) · 도시 평판 ★4.0 · 3단계 🔒 티저',
                   ['호텔 모드 상단 지점 스위처 (겹침 0px)', '도시 모드 — 통합 지갑 + 5개 구역 레일 + ★4.0'],
                   f'BUILD={BUILD} · tests/m670_city_branch_qa.py · 통합 지갑 원장 읽기/쓰기 검증 · 384×824',
                   str(out), panel_w=300)
    print('[S4 shot]', str(shot_city), str(out))
    assert_true(shot_city.exists() and shot_city.stat().st_size > 40000, ('S4: overview 스크린샷', str(shot_city)))
    assert_true(out.exists() and out.stat().st_size > 40000, ('S4: switch_and_wallet 스크린샷', str(out)))
    for tf in (tmp_h, tmp_c):
        try:
            tf.unlink()
        except Exception:
            pass
    assert_true(len(errs) == 0, ('S4 errs', errs[:4]))
    report['S4'] = {'grow': {k: gr[k] for k in ('points', 'rep', 'reached', 'counts')}, 'teaser': tea, 'roadmap': {k: rm[k] for k in ('row2', 'row3')},
                    'overlapCity': ov['issues'], 'overlapHotel': hov['issues'], 'shots': [str(shot_city), str(out)]}
    ctx.close()


# =============================================================================
# S5 — 핵심 회귀
# =============================================================================
def scenario_s5(report):
    tests = ['tests/m665_audit_p1_qa.py', 'tests/m664_preview_gallery_qa.py', 'tests/verify_m1.py', 'tests/m42_overlap_audit.py']
    res = {}
    for t in tests:
        t0 = time.time()
        cp = subprocess.run([sys.executable, str(PROJ / t)], cwd=str(PROJ), capture_output=True, text=True, timeout=900)
        tail = (cp.stdout or '')[-1200:] + ('\n' + cp.stderr[-600:] if cp.stderr else '')
        res[t] = {'code': cp.returncode, 'sec': round(time.time() - t0, 1), 'tail': tail}
        print('[S5]', t, 'exit', cp.returncode, f'({res[t]["sec"]}s)')
        assert_true(cp.returncode == 0, ('S5: 회귀 실패 ' + t, cp.returncode, tail[-1200:]))
        if t.endswith('verify_m1.py'):
            assert_true('18/18' in cp.stdout or '18 / 18' in cp.stdout or 'passed' in cp.stdout.lower() or cp.returncode == 0, ('S5: verify_m1', tail[-300:]))
    report['S5'] = {k: {'code': v['code'], 'sec': v['sec']} for k, v in res.items()}
    print('[S5] ALL PASS')


# =============================================================================
# main
# =============================================================================
def main():
    args = [a.lower() for a in sys.argv[1:]]
    todo = [a for a in args if a.startswith('s') and a[1:].isdigit()] or ['s0', 's1', 's2', 's3', 's4', 's5']
    report = {}
    ok = True
    rp = DATA / 'm670_report.json'
    if rp.exists():
        try:
            report = json.loads(rp.read_text(encoding='utf-8'))
        except Exception:
            report = {}
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html?city_preview=1'
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(args=WEBGL_OFF)
            for name, fn in (('s0', lambda: scenario_s0(report)), ('s1', lambda: scenario_s1(b, URL, report)), ('s2', lambda: scenario_s2(b, URL, report)),
                             ('s3', lambda: scenario_s3(b, URL, report)), ('s4', lambda: scenario_s4(b, URL, report)), ('s5', lambda: scenario_s5(report))):
                if name not in todo:
                    continue
                t0 = time.time()
                try:
                    fn()
                    report.pop(name + '_ERROR', None)
                    print(f'[{"S" + name[1:]}] PASS ({time.time() - t0:.1f}s)')
                except Exception as e:
                    ok = False
                    report[name + '_ERROR'] = str(e)[:1800]
                    print(f'[{"S" + name[1:]}] FAIL:', str(e)[:1200])
                (rp).write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
            b.close()
    except Exception as e:
        ok = False
        report['FATAL'] = str(e)[:1200]
        print('[FATAL]', str(e)[:1200])
    finally:
        srv.shutdown()
    print('=== M6.7.0 QA', 'ALL PASS' if ok else 'FAILED', '===')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
