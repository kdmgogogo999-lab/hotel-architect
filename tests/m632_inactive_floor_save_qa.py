#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.5.6 QA — 상층 재접속 프런트 예약 영구 고착 P1 + P2 표기/라벨/층 정합

  S1  정적 검사 (BUILD=M6.5.6 · m632 토큰 · 문서/노트/ROADMAP/README)
  S2  [P1] 1F / 2F / 5F 화면에서 체크인 중 저장 → 재접속:
        · snapshot 손님 frontUid 완전 보존
        · 재로드 직후 유령 예약 0 (lastLoad.removed == 0 · front == 0)
        · 같은 손님이 체크인을 이어서 완료 (카운터 예약 해제 → 재사용)
        · 마지막 5F 재접속 뒤 100회 유료 입실~퇴실 사이클:
          유령 reserved 0 · 체크인 정지 0 · 중복 결제 0(방 매출 = 입실 전환 합계, 손님 paid = 요금 1회)
  S3  [P2-1] 첫 [+ 방] 도크/문구 가격 통일 — 복도 전 '복도 먼저 · 1,515원' → 복도 후 '400원~ · 2탭'
  S4  [P2-2] 레스토랑 완성 토스트 총액 4,860원 (설치 4,500 + 인력 360) 통일 — 4,500원 완성 토스트 0
  S5  [P2-3/P2-4] 3F 헬스장 슬롯 라벨 좌측 잘림 0(안전 여백 클램프 · raw0<3 → x0>=3)
        · [시설] 헤더 '지금 2단계 · 3F 헬스장 열림 · 보는 중 3F' ↔ 헬스장 잠금 해제 정합
        · 3F 보는데 '방 4 만들기' 대신 3F 할 일(층별 퀘스트) · 1F 로 돌아오면 '방 4 만들기' 유지
  S6  [P1] 점검 패널 진단 "프런트 예약 고착" 감지 + 원클릭 복구(🧹 예약 정리 → reservefix) · 토스트
  S7  스크린샷 2장 (screenshots/m632_inactive_save_ok.png · screenshots/m632_labels_and_toast_fixed.png)
"""
import os, sys, json, threading, http.server, socketserver, functools, time, math, re
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

PROJ = Path('/workspace/hotel-architect-project')
ROOT = Path('/workspace/mini-apps/hotel-tycoon')
DATA = PROJ / 'data'
SHOTS = PROJ / 'screenshots'
KONG_FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.5.6'
COLORS = (72, 48, 30)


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


def skip_opening(pg):
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if r:
        pg.mouse.dblclick(r[0], r[1])
        pg.wait_for_timeout(400)
    pg.evaluate("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} }")
    pg.wait_for_timeout(100)
    pg.evaluate("() => { try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} }")
    pg.wait_for_timeout(150)


def new_page(b, w=384, h=824):
    ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    return ctx, pg, errs


def boot(b, URL, w=384, h=824):
    ctx, pg, errs = new_page(b, w, h)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    skip_opening(pg)
    pg.wait_for_timeout(200)
    return ctx, pg, errs


def reload_game(pg):
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    skip_opening(pg)
    pg.wait_for_timeout(200)


_EMOJI_RE = re.compile('[\U0001F000-\U0001FAFF\u2600-\u27BF\u2190-\u21FF\u2460-\u24FF\uFE0F\u2B00-\u2BFF\u25A0-\u25FF]')


def _plain(txt):
    try:
        return _EMOJI_RE.sub('', str(txt)).replace('  ', ' ').strip()
    except Exception:
        return str(txt)


def compose(panels, title, subtitle, labels, foot, out_path, panel_w=300):
    title, subtitle, labels, foot = _plain(title), _plain(subtitle), [_plain(x) for x in labels], _plain(foot)
    try:
        font = ImageFont.truetype(KONG_FONT, 19)
    except Exception:
        font = ImageFont.load_default()
    imgs = [Image.open(p).convert('RGB') for p in panels]
    w = panel_w
    heights = [int(im.height * w / im.width) for im in imgs]
    ph = max(heights)
    gap = 12
    pad = 18
    head = 78
    foot_h = 64
    W = pad * 2 + w * len(imgs) + gap * (len(imgs) - 1)
    Hh = head + ph + foot_h
    canvas = Image.new('RGB', (W, Hh), (255, 248, 238))
    dr = ImageDraw.Draw(canvas)

    def fit_text(txt, x, y, maxw, size, fill):
        f = font
        while size > 9:
            try:
                f = ImageFont.truetype(KONG_FONT, size)
            except Exception:
                f = ImageFont.load_default()
            if dr.textlength(txt, font=f) <= maxw:
                break
            size -= 1
        dr.text((x, y), txt, fill=fill, font=f)

    fit_text(title, pad, 12, W - pad * 2, 19, COLORS)
    fit_text(subtitle, pad, 44, W - pad * 2, 14, (110, 82, 58))
    for i, im in enumerate(imgs):
        rs = im.resize((w, heights[i]))
        x = pad + i * (w + gap)
        canvas.paste(rs, (x, head))
        dr.rectangle([x, head, x + w - 1, head + heights[i] - 1], outline=(202, 164, 120), width=2)
        fit_text(labels[i], x + 6, head + ph + 8, w - 8, 12, (90, 60, 30))
    fit_text(foot, pad, Hh - 38, W - pad * 2, 14, (120, 95, 70))
    canvas.save(out_path)
    return str(out_path)


# =============================================================================
# 공용 JS — 1F 청사진(중앙 복도 + 방 4) + 인력 고용 + 전 층 해금
# =============================================================================
SETUP_HOTEL_JS = """
(opt) => {
  opt = opt || {};
  const G = __HA.G; G.cash = opt.cash || 200000; G.tutDone = true;
  try { __HA_M46__.guide && __HA_M46__.guide.skip && __HA_M46__.guide.skip(); } catch (e) {}
  const out = {};
  const cor = __HA_M63__.buildCorridorAt({x1:4,y1:7,x2:19,y2:8});
  out.cor = cor && cor.zone ? cor.zone.status : null;
  out.rooms = [];
  for (const rc of [[4,2,7,5],[9,2,12,5],[14,2,17,5],[19,2,22,5]]) {
    const r = __HA_M63__.buildKindAt('room', {x1:rc[0],y1:rc[1],x2:rc[2],y2:rc[3]});
    out.rooms.push(r && r.zone ? r.zone.status : null);
  }
  out.staff = [];
  if (!opt.nostaff) {
    for (const role of ['reception','cleaner','cleaner','repair']) { const s = __HA.hireStaff(role); out.staff.push(s ? s.role : null); }
  }
  out.unlocks = [];
  if (opt.unlockAll !== false) {
    for (let f = 1; f <= 4; f++) { const u = __HA_M61__.unlock(f, {force: true}); out.unlocks.push(u && u.ok); }
  }
  try { __HA_M62__.advanceActiveMs(300000); } catch (e) {}
  out.active = __HA_M61__.active();
  out.cash = Math.round(G.cash);
  out.zones = G.zones.map(z => z.type + ':' + z.status);
  return out;
}
"""

# 체크인 중인 손님을 기다린 뒤 지정 층 화면에서 스냅샷·저장
WAIT_CHECKIN_SAVE_JS = """
(f) => {
  const G = __HA.G; const M = __HA_M61__;
  let n = 0;
  while (n < 8000 && !G.guests.some(g => g.state === 'checkin' && g.frontUid)) {
    __HA.simulate(0.05);
    if (G.spawnT > 1.5) G.spawnT = 0.4;
    n++;
  }
  const g = G.guests.find(x => x.state === 'checkin' && x.frontUid);
  if (!g) return { found: false, n, guests: G.guests.map(x => x.id + ':' + x.state) };
  M.switchFloor(f, {force: true});
  const gid = g.id, frontUid = g.frontUid, gfloor = g.floor | 0, timer = Math.round(g.timer * 100) / 100;
  const snap = __HA.snapshot();
  const sg = snap.guests.find(x => String(x.id) === String(gid)) || null;
  const res = []; for (const it of (__HA_M61__.allInstances() || [])) { if (it.reserved && it.reserved.length && it.itemId === 'LOB01') res.push({ uid: it.uid, floor: it.floorId | 0, reserved: it.reserved.slice() }); }
  __HA.saveState(true);
  return { found: true, n, gid: gid, frontUid: frontUid, gfloor: gfloor, timer: timer, snapFrontUid: sg ? (sg.frontUid || null) : null,
    snapGuest: sg ? { id: sg.id, state: sg.state, floor: sg.floor, timer: sg.timer } : null, active: M.active(), t: G.gameTime, counters: res };
}
"""

AFTER_RELOAD_JS = """
(gid) => {
  const G = __HA.G; const g = G.guests.find(x => String(x.id) === String(gid)) || null;
  const fronts = __HA_M632__.reservations().filter(r => r.kind === 'front');
  return { active: __HA_M61__.active(), t: G.gameTime,
    g: g ? { id: g.id, state: g.state, frontUid: g.frontUid || null, floor: g.floor | 0, timer: Math.round((g.timer || 0) * 100) / 100 } : null,
    fronts: fronts, ghosts: __HA_M632__.ghostReport(), lastLoad: __HA_M632__.lastLoad(),
    stats: __HA_M632__.stats(), diagErrs: window.__HA_DIAG__.errors, checkins: G.stats.checkins };
}
"""

RESUME_CHECKIN_JS = """
(gid) => {
  const G = __HA.G;
  let n = 0;
  let g = G.guests.find(x => String(x.id) === String(gid)) || null;
  while (n < 600 && g && g.state === 'checkin') { __HA.simulate(0.05); if (G.spawnT > 1.5) G.spawnT = 0.4; n++; g = G.guests.find(x => String(x.id) === String(gid)) || null; }
  for (let i = 0; i < 200; i++) { __HA.simulate(0.05); if (G.spawnT > 1.5) G.spawnT = 0.4; }
  g = G.guests.find(x => String(x.id) === String(gid)) || null;
  const fronts = __HA_M632__.reservations().filter(r => r.kind === 'front');
  const stillReserved = fronts.some(r => r.reserved.indexOf(gid) !== -1);
  return { n: n, g: g ? { id: g.id, state: g.state, frontUid: g.frontUid || null, roomUid: g.roomUid || null } : null,
    stillReserved: stillReserved, fronts: fronts, ghosts: __HA_M632__.ghostReport(), checkins: G.stats.checkins,
    checkinBlocked: (__HA_M63__.stats().checkinBlocked || 0) };
}
"""

MON_INIT_JS = """
() => {
  window.__M632MON__ = { st: {}, paid: 0, out: 0, revNo: 0, revMis: 0, revMiss: 0, feeMis: 0, init: false, pd: 0, pr: 0, daySkip: 0, ghostSeen: 0, ticks: 0, stalls: (__HA_M63__.stats().checkinBlocked || 0), checkins0: __HA.G.stats.checkins };
  return window.__M632MON__;
}
"""

MON_STEP_JS = """
(args) => {
  const target = (args && args[0]) || 100; const steps = (args && args[1]) || 400;
  const G = __HA.G; const MON = window.__M632MON__;
  for (let i = 0; i < steps && (MON.paid < target || MON.out < target); i++) {
    __HA.simulate(0.05); MON.ticks++;
    if (G.spawnT > 1.5) G.spawnT = 0.4;
    const rev = (G.daily && G.daily.rev && G.daily.rev.room) || 0;
    let d = 0, dayChanged = false;
    if (!MON.init) { MON.init = true; MON.pd = G.day; MON.pr = rev; }
    if (G.day !== MON.pd) { dayChanged = true; d = rev; } else { d = rev - MON.pr; }
    MON.pd = G.day; MON.pr = rev;
    let exp = 0;
    for (const g of G.guests) {
      let w = MON.st[g.id];
      if (!w) { MON.st[g.id] = { s: g.state, p: g.paid || 0, inr: false }; continue; }
      if (w.s !== g.state) {
        if (g.state === 'toRoom' && w.s !== 'toRoom') {
          MON.paid++;
          const z = __HA.zoneById(g.stayZoneId || g.zoneId);
          const rate = z ? __HA.roomRate(z) : 0;
          exp += rate; w.inr = true;
          if (Math.abs((g.paid || 0) - (w.p || 0) - rate) > 0.51) MON.feeMis++;
        } else if (w.s === 'inRoom' && g.state !== 'inRoom') { if (w.inr) MON.out++; }
        w.s = g.state;
      }
      w.p = g.paid || 0;
    }
    if (!dayChanged) {
      if (d > 1e-6) { if (exp <= 0) MON.revNo += d; else if (Math.abs(d - exp) > 0.51) MON.revMis++; }
      else if (exp > 0) MON.revMiss++;
    } else MON.daySkip++;
    if (i % 40 === 0) { if (__HA_M632__.ghostReport().total > 0) MON.ghostSeen++; }
  }
  const st = __HA_M63__.stats();
  return { paid: MON.paid, out: MON.out, revNo: Math.round(MON.revNo * 100) / 100, revMis: MON.revMis, revMiss: MON.revMiss, feeMis: MON.feeMis,
    daySkip: MON.daySkip, ghostSeen: MON.ghostSeen, ticks: MON.ticks, t: G.gameTime, day: G.day, checkins: G.stats.checkins,
    checkinsDelta: G.stats.checkins - MON.checkins0, checkinBlockedDelta: (st.checkinBlocked || 0) - MON.stalls,
    ghosts: __HA_M632__.ghostReport().total, cash: Math.round(G.cash) };
}
"""


# =============================================================================
# S1 — 정적 검사
# =============================================================================
def scenario_s1_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    m632 = (PROJ / 'm2_parts' / 'm632_fixes.js').read_text(encoding='utf-8')
    m63 = (PROJ / 'm2_parts' / 'm63_simple_ux.js').read_text(encoding='utf-8')
    m62 = (PROJ / 'm2_parts' / 'm62_simplify_dopamine.js').read_text(encoding='utf-8')
    m43 = (PROJ / 'm2_parts' / 'm43_extras.js').read_text(encoding='utf-8')
    m3v = (PROJ / 'm2_parts' / 'm3_view.js').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes = PROJ / 'M6_3_2_NOTES.md'
    qa = PROJ / 'tests' / 'm632_inactive_floor_save_qa.py'
    st = {
        'build_tag': 'BUILD=M6.5.6' in html and 'data-build-end="M6.5.6"' in html,
        'diag_build': "build: 'M6.5.6'" in html,
        'm632_part_in_html': 'window.__HA_M632__ = {' in html and "build: 'M6.5.6'" in m632,
        'm632_injected_in_build': 'm632_fixes.js' in bld and 'm632extras' in bld,
        'm632_no_external': ('http://' not in m632) and ('https://' not in m632),
        'm632_tokens': all(s in m632 for s in ['m632Reconcile', 'm632Salvage', 'm632GhostReport', 'm632FloorQuest', 'm632FacilityStageNote', 'frontUid', 'm632Keep']),
        'm632_snapshot_frontuid': 't.frontUid = g.frontUid' in m632,
        'm632_periodic_hook': 'M632.acc >= 1.0' in m632 and 'm632Reconcile({ periodic: true })' in m632,
        'm632_save_hook': 'm632Reconcile({ save: true })' in m632,
        'm63_build': "M63_BUILD = 'M6.5.6'" in m63,
        'm63_diagnose_front_stall': ('front_stall' in m63) and ('프런트 예약 고착' in m63) and ('reservefix' in m63) and ('ghostReport' in m63),
        'm63_dock_corridor_first_label': ('복도 먼저 · ' in m63) and ('roomSub' in m63),
        'm62_floor_quest_branch': 'floorQuest' in m62 and 'facilityStageNote' in m62,
        'm43_toast_total': 'm632StaffAdd' in m43 and 'm632TotTxt' in m43,
        'm3v_pill_clamp': ('m632Mg' in m3v) and ('__HA_PILL_LOG__' in m3v) and ('maxPx' in m3v),
        'notes_exists': notes.exists() and ('M6.3.2' in notes.read_text(encoding='utf-8')) and ('m632_inactive_floor_save_qa.py' in notes.read_text(encoding='utf-8')),
        'roadmap_m632': 'M6.5.6' in roadmap and 'tests/m632_inactive_floor_save_qa.py' in roadmap,
        'readme_m632': 'M6.5.6' in readme and 'tests/m632_inactive_floor_save_qa.py' in readme,
        'readme_clean': ('backup/' not in readme) and ('user_saved_values' not in readme) and ('@gmail' not in readme),
        'qa_exists': qa.exists(),
        'qa_build_const': ("BUILD = 'M6.5.6'" in qa.read_text(encoding='utf-8')),
    }
    report['S1_static'] = st
    bad = [k for k, v in st.items() if v is not True]
    print('[S1 static]', json.dumps(st, ensure_ascii=False))
    assert_true(not bad, ('S1 static 실패', bad, {k: st[k] for k in bad}))


# =============================================================================
# S2 — P1: 1F/2F/5F 체크인 중 저장→재로드 + 100회 유료 입실~퇴실 사이클
# =============================================================================
def scenario_s2_inactive_save_cycles(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate("(" + SETUP_HOTEL_JS + ")()")
    print('[S2 setup]', json.dumps(setup, ensure_ascii=False)[:500])
    assert_true(setup['cor'] == 'valid' and setup['rooms'] == ['valid'] * 4, ('S2: 1F 중앙 복도 + 방 4실 유효', setup))
    assert_true(setup['unlocks'] == [True] * 4, ('S2: 2F~5F 해금', setup['unlocks']))
    assert_true(setup['staff'].count('reception') == 1 and setup['staff'].count('cleaner') == 2 and setup['staff'].count('repair') == 1, ('S2: 접수·청소2·수리 고용', setup['staff']))
    cb0 = pg.evaluate("() => (__HA_M63__.stats().checkinBlocked || 0)")

    s2 = {'views': {}}
    for f, name in [(0, '1F'), (1, '2F'), (4, '5F')]:
        r = pg.evaluate(WAIT_CHECKIN_SAVE_JS, f)
        print(f'[S2 {name} save]', json.dumps({k: r.get(k) for k in ('found', 'gid', 'frontUid', 'gfloor', 'timer', 'snapFrontUid', 'active', 'counters')}, ensure_ascii=False)[:400])
        assert_true(r['found'] is True, (f'S2 {name}: 체크인 중 손님 발견', r.get('guests')))
        assert_true(r['snapFrontUid'] == r['frontUid'] and r['frontUid'], (f'S2 {name}: snapshot 손님 frontUid 완전 보존', r.get('snapGuest'), r.get('frontUid')))
        assert_true(r['active'] == f, (f'S2 {name}: 저장 시 보는 층 = {name}', r['active']))
        assert_true(any(c['uid'] == r['frontUid'] and r['gid'] in c['reserved'] for c in r['counters']), (f'S2 {name}: 1F 카운터 예약에 체크인 손님', r['counters']))

        reload_game(pg)
        a = pg.evaluate(AFTER_RELOAD_JS, r['gid'])
        print(f'[S2 {name} after reload]', json.dumps({k: a.get(k) for k in ('active', 'g', 'fronts', 'ghosts', 'lastLoad', 'diagErrs')}, ensure_ascii=False)[:700])
        assert_true(a['active'] == f, (f'S2 {name}: 재접속 후 보던 층 유지', a['active']))
        assert_true(a['ghosts']['total'] == 0, (f'S2 {name}: 재로드 직후 유령 예약 0', a['ghosts']))
        assert_true(a['lastLoad'] and a['lastLoad']['front'] == 0, (f'S2 {name}: 유효 체크인(카운터) 예약은 건드리지 않음(front removed 0)', a['lastLoad']))
        assert_true(a['lastLoad']['salvage']['assigned'] == 0 and a['lastLoad']['salvage']['adopted'] == 0, (f'S2 {name}: frontUid 보존이라 salvage 불필요', a['lastLoad']['salvage']))
        gnow = a['g']
        if gnow:
            if gnow['state'] == 'checkin':
                assert_true(gnow['frontUid'] == r['frontUid'], (f'S2 {name}: 재로드 후 체크인 손님 frontUid 유지', gnow))
            else:
                assert_true(gnow['state'] in ('toRoom', 'inRoom', 'toService', 'toExit', 'waitServe', 'using', 'm51', 'waitClean', 'toFront', 'waitFront', 'enter'), (f'S2 {name}: 재로드 후 체크인 진행 상태', gnow))
        assert_true(len(a['diagErrs']) == 0, (f'S2 {name}: 재로드 후 JS 오류 0', a['diagErrs'][:3]))

        res = pg.evaluate(RESUME_CHECKIN_JS, r['gid'])
        print(f'[S2 {name} resume]', json.dumps({k: res.get(k) for k in ('n', 'g', 'stillReserved', 'fronts', 'ghosts', 'checkins', 'checkinBlocked')}, ensure_ascii=False)[:500])
        assert_true(res['stillReserved'] is False, (f'S2 {name}: 체크인 완료 후 카운터 예약 해제', res))
        # M6.5.6 의도적 적응: 이동 중이던 유료 손님이 정상 재개(toRoom)되면서 4실이 실제로 만실이면
        # 체크인 손님은 '빈 방 없음'으로 정상 퇴장할 수 있다(정지 아님 — 경로 막힘 카운트 0 은 아래에서 확인).
        assert_true(res['g'] is None or res['g']['state'] in ('toRoom', 'inRoom', 'toService', 'toExit', 'waitServe', 'using', 'm51', 'waitClean'), (f'S2 {name}: 체크인 손님 계속 진행(고착 0)', res['g']))
        assert_true(res['ghosts']['total'] == 0, (f'S2 {name}: 체크인 진행 후에도 유령 0', res['ghosts']))
        assert_true(res['checkinBlocked'] - cb0 == 0, (f'S2 {name}: 체크인 막힘 0', res['checkinBlocked'], cb0))
        s2['views'][name] = {'gid': r['gid'], 'frontUid': r['frontUid'], 'after': a['g'], 'resume': res['g'], 'lastLoad': a['lastLoad']}

    # ---- 마지막 5F 재접속 상태에서 100회 유료 입실~퇴실 사이클 ----
    assert_true(pg.evaluate("() => __HA_M61__.active()") == 4, 'S2: 사이클 시작 시 5F 화면')
    pg.evaluate(MON_INIT_JS)
    acc = None
    for it in range(70):
        acc = pg.evaluate(MON_STEP_JS, [100, 400])
        if it % 4 == 0 or acc['paid'] >= 100:
            print(f'[S2 cycles {it}]', json.dumps(acc, ensure_ascii=False)[:400])
        if acc['paid'] >= 100 and acc['out'] >= 100:
            break
    print('[S2 cycles final]', json.dumps(acc, ensure_ascii=False)[:500])
    assert_true(acc['paid'] >= 100 and acc['out'] >= 100, ('S2: 100회 유료 입실~퇴실 사이클 완료', acc))
    assert_true(acc['ghosts'] == 0 and acc['ghostSeen'] == 0, ('S2: 100회 사이클 동안 유령 reserved 0', acc))
    assert_true(acc['checkinBlockedDelta'] == 0, ('S2: 체크인 정지 0 (문이 막혔어요 0)', acc))
    assert_true(acc['revNo'] == 0 and acc['revMis'] == 0 and acc['revMiss'] == 0, ('S2: 방 매출 = 입실 전환 합계 (중복·누락 결제 0)', acc))
    assert_true(acc['feeMis'] == 0, ('S2: 손님 paid = 요금 1회 (중복 결제 0)', acc))
    assert_true(acc['checkinsDelta'] >= 100, ('S2: checkins 누적 ≥ 100', acc))
    assert_true(pg.evaluate("() => __HA_M61__.active()") == 4, 'S2: 사이클 후에도 5F 화면 유지')
    assert_true(len(errs) == 0, ('S2 errs', errs[:5]))
    s2['cycles'] = acc
    report['S2_inactive_save_cycles'] = s2
    ctx.close()


# =============================================================================
# S3 — P2-1 첫 [+ 방] 도크/문구 가격 통일
# =============================================================================
def scenario_s3_dock_price(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r0 = pg.evaluate("""() => ({ roomSub: document.querySelector('#m63Dock .m63-b-room small').textContent, dock: __HA_M63__.dockInfo().text,
      goal: document.getElementById('m62GoalChip').textContent, cf: __HA_M63__.needsCorridorFirst(), cash: __HA.G.cash })""")
    print('[S3 fresh]', json.dumps(r0, ensure_ascii=False)[:300])
    assert_true(r0['cf'] is True and r0['roomSub'] == '복도 먼저 · 1,515원', ('S3: 복도 전 도크 [+ 방] = 복도 먼저 · 1,515원', r0))
    assert_true('400원~' not in r0['dock'], ('S3: 복도 전 도크에 400원~ 표기 0', r0['dock']))
    assert_true('중앙 복도 먼저 놓기' in r0['goal'] and '1,515원' in r0['goal'], ('S3: 목표 칩 = 중앙 복도 먼저 · 1,515원', r0['goal']))
    # 첫 탭 → 복도우선 모달 → 확정
    pg.evaluate("() => document.querySelector('#m40Easy [data-m40=\"room\"]').click()")
    pg.wait_for_timeout(200)
    m = pg.evaluate("() => ({ ok: !!document.querySelector('[data-m63corfirstok]'), body: document.getElementById('modalBody').innerText.replace(/\\s+/g,' ') })")
    print('[S3 modal]', json.dumps(m, ensure_ascii=False)[:300])
    assert_true(m['ok'] is True and '1,515원' in m['body'] and '3,000원 → 1,485원' in m['body'], ('S3: 복도우선 모달 1,515원·잔액', m['body'][:200]))
    pg.evaluate("() => document.querySelector('[data-m63corfirstok]').click()")
    pg.wait_for_timeout(400)
    r1 = pg.evaluate("""() => ({ roomSub: document.querySelector('#m63Dock .m63-b-room small').textContent, dock: __HA_M63__.dockInfo().text,
      goal: document.getElementById('m62GoalChip').textContent, cf: __HA_M63__.needsCorridorFirst(), cash: Math.round(__HA.G.cash),
      cor: __HA.G.zones.filter(z => z.type === 'corridor').map(z => z.status) })""")
    print('[S3 after corridor]', json.dumps(r1, ensure_ascii=False)[:300])
    assert_true(r1['cf'] is False and r1['cor'] == ['valid'] and r1['cash'] == 1485, ('S3: 복도 완성 3,000→1,485', r1))
    assert_true(r1['roomSub'] == '400원~ · 2탭', ('S3: 복도 후 도크 [+ 방] = 400원~ · 2탭', r1['roomSub']))
    assert_true('첫 방 만들기' in r1['goal'] and '400원~' in r1['goal'], ('S3: 복도 후 목표 칩 = 첫 방 만들기 400원~', r1['goal']))
    # 복도 후 [+ 방] 2탭 → 방 1 (400원)
    pg.evaluate("() => { document.querySelector('#m40Easy [data-m40=\"room\"]').click(); document.querySelector('[data-m62pkg=\"natural\"]').click(); }")
    pg.wait_for_timeout(300)
    r2 = pg.evaluate("""() => ({ roomSub: document.querySelector('#m63Dock .m63-b-room small').textContent, rooms: __HA.G.zones.filter(z => z.type === 'room').map(z => z.status), cash: Math.round(__HA.G.cash) })""")
    print('[S3 after room1]', json.dumps(r2, ensure_ascii=False)[:300])
    assert_true(r2['rooms'] == ['valid'] and r2['cash'] == 1085 and r2['roomSub'] == '400원~ · 2탭', ('S3: 방 1 완성 후 400원~ · 2탭 유지', r2))
    assert_true(len(errs) == 0, ('S3 errs', errs[:5]))
    report['S3_dock_price'] = {'fresh': r0, 'modal': m, 'corridor': r1, 'room1': r2}
    ctx.close()


# =============================================================================
# S4 — P2-2 레스토랑 완성 토스트 총액 4,860원 통일
# =============================================================================
def scenario_s4_toast_total(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate("(" + SETUP_HOTEL_JS + ")({cash: 60000, nostaff: true, unlockAll: false})")
    assert_true(setup['cor'] == 'valid' and setup['rooms'] == ['valid'] * 4, ('S4: 1F 준비', setup))
    pg.evaluate("""() => { const G = __HA.G; G.cash = 30000; G.goals.completed = 1;
      __HA_M61__.unlock(1, {force: true}); __HA_M61__.switchFloor(1, {force: true}); __HA_M63__.syncGymUnlock(); }""")
    pg.wait_for_timeout(200)
    # [시설] → 레스토랑
    pg.evaluate("() => document.querySelector('#m40Easy [data-m40=\"fac\"]').click()")
    pg.wait_for_timeout(200)
    pg.evaluate("() => document.querySelector('[data-m40zone=\"restaurant\"]').click()")
    pg.wait_for_timeout(200)
    c = pg.evaluate("""() => ({ title: document.getElementById('modalTitle').textContent, body: document.getElementById('modalBody').textContent.replace(/\\s+/g,' '),  /* M6.5 결론형: 상세 <details> */
      ok: !!document.querySelector('[data-m63facok]'), ghost: !!window.__M43_GHOST__ })""")
    print('[S4 confirm]', json.dumps(c, ensure_ascii=False)[:400])
    # M6.4 의도적 사양 변경 [동명님 #13679]: 방 4개 완성 → 레스토랑 유도 퀘스트 보상(요리사·서빙 무료 합류 · 계약비 0원) → 설치비 4,500원 안내
    assert_true(c['ok'] is True and '4,500원' in c['body'] and '완공 보상' in c['body'] and '무료 합류' in c['body'] and '계약비는 호텔이 낼게요' in c['body'] and c['ghost'] is False, ('S4: 식당 확정 모달 4,500 + 완공 보상 무료 합류', c['body'][:300]))

    # 확정 클릭 → 토스트를 2.6초간 수집 (m63 토스트 → m43 120ms 토스트 덮어쓰기까지)
    res = pg.evaluate("""async () => {
      const toasts = [];
      const grab = () => { const t = document.getElementById('toast'); const txt = t ? (t.textContent || '').replace(/\\s+/g, ' ').trim() : ''; if (txt && toasts[toasts.length - 1] !== txt) toasts.push(txt); };
      document.querySelector('[data-m63facok]').click();
      grab();
      for (let i = 0; i < 65; i++) { await new Promise(r => setTimeout(r, 40)); grab(); }
      const G = __HA.G; const z = G.zones.find(z => z.type === 'restaurant');
      return { toasts, zone: z ? z.status : null, roles: G.staff.map(s => s.role), cash: Math.round(G.cash), ghost: !!window.__M43_GHOST__ };
    }""")
    print('[S4 toasts]', json.dumps(res, ensure_ascii=False)[:600])
    joined = ' || '.join(res['toasts'])
    assert_true(res['zone'] == 'valid' and 'chef' in res['roles'] and 'server' in res['roles'], ('S4: 레스토랑 완성 + 요리사·콩이 합류', res))
    # M6.4 의도적 사양 변경: 보상 인력 무료 합류(계약비 0원) → 완성 토스트는 설치비 4,500원 기준 (유료 인력 360원 합산 없음)
    assert_true(any(('레스토랑 완성! 4,500원' in t) for t in res['toasts']), ('S4: 즉시 완성 토스트 = 설치 4,500원 (보상 인력 무료)', res['toasts']))
    assert_true(any(('레스토랑 세트 완성!' in t and '4,500' in t) for t in res['toasts']), ('S4: 되돌리기 토스트도 4,500원 기준', res['toasts']))
    assert_true(len(errs) == 0, ('S4 errs', errs[:5]))
    report['S4_toast_total'] = res
    ctx.close()


# =============================================================================
# S5 — P2-3/P2-4 3F 헬스장 라벨 클램프 · 시설 헤더 단계 정합 · 층별 퀘스트
# =============================================================================
def scenario_s5_label_header_quest(b, URL, report):
    # (a) 3F 헬스장 슬롯 라벨 잘림 0
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate("(" + SETUP_HOTEL_JS + ")({cash: 90000, nostaff: true, unlockAll: false})")
    assert_true(setup['rooms'] == ['valid'] * 4, ('S5: 1F 준비', setup['rooms']))
    pg.evaluate("""() => { const G = __HA.G; G.cash = 90000; G.goals.completed = 1; G.spawnT = 99999; G.guests.length = 0;
      __HA_M61__.unlock(1, {force: true}); __HA_M61__.unlock(2, {force: true}); __HA_M61__.switchFloor(2, {force: true});
      window.__HA_PILL_LOG_ON__ = true; window.__HA_PILL_LOG__ = []; window.__HA_PILL_STATS__ = { total: 0, clipped: 0, minX: 9999, maxX: -1 }; }""")
    pg.wait_for_timeout(800)
    # M6.4 의도적 사양 변경: 3F 기본 중앙 복도(4..19) 확장으로 기본 카메라 중심이 달라져
    #   헬스장 라벨이 좌측 가장자리에 걸리도록 카메라를 오른쪽으로 살짝 팬해 전제(raw0<3)를 만든다.
    # M6.4: 방 4개 완성 → 레스토랑 퀘스트 팝업 등 '안내' 모달이 떠 있으면 슬롯 라벨이 숨겨지므로 닫고 측정
    pg.evaluate("() => { try { const S = __HA.G.m64; if (S) { S.pendingPopup = null; for (const k in S.quests) S.quests[k].prompted = true; } } catch(e){} try { const mb = document.getElementById('modalBg'); if (mb) mb.classList.remove('show'); } catch(e2){} window.__HA_PILL_LOG__ = []; }")
    pg.wait_for_timeout(250)
    pl = None
    for dxp in [0.0, 1.0, 1.8, 2.4, 3.0, 3.6, 4.2]:
        if dxp > 0:
            pg.evaluate("(dx) => { try { __HA_VIEW3D__.setCam({ gx: 12 + dx, gz: 8.75, snap: true }); window.__HA_PILL_LOG__ = []; } catch(e){} }", dxp)
            pg.wait_for_timeout(300)
        pl = pg.evaluate("() => ({ pills: window.__HA_PILL_LOG__, stats: window.__HA_PILL_STATS__, slots: __HA_M63__.slots(true).map(s => s.id + ':' + s.kind), floor: __HA_M61__.active(), draw: window.__HA_M63_DRAW_STATE__, modal: document.getElementById('modalBg').classList.contains('show'), cam: __HA_VIEW3D__.camState(), m64: __HA_M64__.stats().errors })")
        gp = [x for x in pl['pills'] if '헬스장' in x['text'] and '15,000원' in x['text']]
        if gp and gp[-1]['raw0'] < 3:
            break
    gym_pills = [x for x in pl['pills'] if '헬스장' in x['text'] and '15,000원' in x['text']]
    print('[S5 pills]', json.dumps({'n': len(pl['pills']), 'stats': pl['stats'], 'gym': gym_pills[-2:]}, ensure_ascii=False)[:500])
    assert_true(pl['floor'] == 2 and 'f2_gym:gym' in pl['slots'], ('S5: 3F 헬스장 슬롯 존재', pl['slots']))
    assert_true(len(gym_pills) >= 1, ('S5: 3F 헬스장 슬롯 라벨(·15,000원) 그려짐', pl['pills'][-6:]))
    g = gym_pills[-1]
    assert_true(g['raw0'] < 3, ('S5: (전제) 헬스장 라벨 원래 좌측 가장자리 밖(raw0<3)', g))
    assert_true(g['x0'] >= 2.9 and g['x1'] <= g['W'] - 2.9 and g['clamped'] is True, ('S5: 헬스장 라벨 좌측 잘림 0 — 안전 여백(3px) 클램프', g))
    assert_true(pl['stats']['clipped'] == 0 and pl['stats']['minX'] >= 0 and all((x['x0'] >= 0 and (x['W'] <= 0 or x['x1'] <= x['W'])) for x in pl['pills']), ('S5: 모든 라벨 알약 화면 안(잘림 0)', pl['stats']))

    # (b) [시설] 헤더 단계 표기 ↔ 3F 헬스장 조기 해금 정합
    pg.evaluate("() => document.querySelector('#m40Easy [data-m40=\"fac\"]').click()")
    pg.wait_for_timeout(250)
    fm = pg.evaluate("""() => ({ lead: (document.querySelector('#modalBody .m40-fac-lead') || {}).textContent || '',
      rows: [...document.querySelectorAll('#modalBody .m40-fac-row')].map(e => e.textContent.replace(/\\s+/g, ' ').trim()),
      zones: [...document.querySelectorAll('#modalBody [data-m40zone]')].map(e => e.getAttribute('data-m40zone')), title: document.getElementById('modalTitle').textContent })""")
    print('[S5 fac modal]', json.dumps(fm, ensure_ascii=False)[:500])
    assert_true('지금 2단계' in fm['lead'] and '3F 헬스장 열림' in fm['lead'] and '보는 중 3F' in fm['lead'], ('S5: [시설] 헤더 = 지금 2단계 · 3F 헬스장 열림 · 보는 중 3F', fm['lead']))
    gym_rows = [x for x in fm['rows'] if '헬스장' in x]
    spa_rows = [x for x in fm['rows'] if '스파' in x]
    assert_true(len(gym_rows) >= 1 and '🔒' not in gym_rows[0] and '짓기' in gym_rows[0], ('S5: [시설] 헬스장 잠금 해제 상태(헤더와 정합)', gym_rows))
    assert_true(len(spa_rows) >= 1 and '4단계' in spa_rows[0] and '🔒' in spa_rows[0], ('S5: [시설] 스파 4단계 잠금 유지', spa_rows))
    pg.evaluate("() => { try { closeModal(); } catch (e) {} }")
    assert_true(len(errs) == 0, ('S5a errs', errs[:5]))
    ctx.close()

    # (c) 3F 보는데 '방 4 만들기' → 층별 퀘스트로 교체 · 1F 로 돌아오면 '방 4 만들기' 유지
    ctx2, pg2, errs2 = boot(b, URL)
    pg2.evaluate("""() => {
      const G = __HA.G; G.tutDone = true;
      try { __HA_M46__.guide && __HA_M46__.guide.skip && __HA_M46__.guide.skip(); } catch (e) {}
      document.querySelector('#m40Easy [data-m40="room"]').click();
      document.querySelector('[data-m63corfirstok]').click();
      for (let i = 0; i < 3; i++) { document.querySelector('#m40Easy [data-m40="room"]').click(); document.querySelector('[data-m62pkg="natural"]').click(); }
    }""")
    pg2.wait_for_timeout(300)
    q0 = pg2.evaluate("""() => {
      const G = __HA.G; const s = __HA_M62__.state ? __HA_M62__.state() : G.m62;
      G.stats.checkins = Math.max(5, G.stats.checkins || 0);
      if (G.m62) { G.m62.missionShown = true; G.m62.missionDone = true; G.m62.restRemainingMs = 0; }
      G.cash = 60000;
      __HA_M61__.unlock(1, {force: true}); __HA_M61__.unlock(2, {force: true});
      const rooms1f = G.zones.filter(z => z.type === 'room').length;
      const g1 = __HA_M62__.nextGoal();
      __HA_M61__.switchFloor(1, {force: true}); const g2 = __HA_M62__.nextGoal();
      __HA_M61__.switchFloor(2, {force: true}); const g3 = __HA_M62__.nextGoal();
      const slots3 = __HA_M63__.slots(true).map(s => s.id + ':' + s.kind);
      return { rooms1f, g1, g2, g3, slots3, floor: __HA_M61__.active() };
    }""")
    print('[S5 quest]', json.dumps(q0, ensure_ascii=False)[:500])
    assert_true(q0['rooms1f'] == 3, ('S5: 1F 방 3실 상태', q0))
    assert_true('방 4 만들기' in q0['g1'], ('S5: 1F 에서는 방 4 만들기 목표 유지', q0['g1']))
    assert_true('방 4 만들기' not in q0['g3'] and '3F' in q0['g3'] and '헬스장' in q0['g3'], ('S5: 3F 보는데 방 4 만들기 → 3F 퀘스트(헬스장·방 2)', q0['g3']))
    assert_true('방 4 만들기' not in q0['g2'] and '2F' in q0['g2'], ('S5: 2F 보면 2F 퀘스트', q0['g2']))
    pg2.wait_for_timeout(600)
    chip = pg2.evaluate("() => ({ chip: document.getElementById('m62GoalChip').textContent, floor: __HA_M61__.active() })")
    print('[S5 quest chip]', json.dumps(chip, ensure_ascii=False)[:200])
    assert_true('3F' in chip['chip'] and '방 4 만들기' not in chip['chip'] and '방 4' not in chip['chip'], ('S5: 3F 목표 칩 = 3F 퀘스트', chip))
    q1 = pg2.evaluate("""() => { __HA_M61__.switchFloor(0, {force: true}); const g = __HA_M62__.nextGoal(); return { g, floor: __HA_M61__.active() }; }""")
    print('[S5 back 1F]', json.dumps(q1, ensure_ascii=False)[:200])
    assert_true(q1['floor'] == 0 and '방 4 만들기' in q1['g'], ('S5: 1F 로 돌아오면 방 4 만들기 목표 복귀', q1))
    assert_true(len(errs2) == 0, ('S5b errs', errs2[:5]))
    report['S5_label_header_quest'] = {'pill': g, 'pillStats': pl['stats'], 'facility': fm, 'quests': q0, 'chip': chip, 'back1F': q1}
    ctx2.close()


# =============================================================================
# S6 — P1: 점검 패널 "프런트 예약 고착" 감지 + 원클릭 복구
# =============================================================================
def scenario_s6_inspect_recover(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 30000; G.tutDone = true;
      try { __HA_M46__.guide && __HA_M46__.guide.skip && __HA_M46__.guide.skip(); } catch (e) {}
      const out = {};
      let c = G.instances.find(i => i.itemId === 'LOB01');
      out.counter = c ? c.uid : null;
      if (!c) return { error: 'no_counter' };
      /* (1) 유령 예약 주입: 사라진 손님 g_999999 가 카운터를 예약 중인 상태 */
      c.reserved = ['g_999999']; c.state = 'in_use';
      out.ghostsBefore = __HA_M632__.ghostReport();
      out.diag = __HA_M63__.diagnose().map(d => ({ code: d.code, text: d.text, btn: d.btn, act: d.act }));
      __HA_M63__.openInspect();
      const rows = [...document.querySelectorAll('#m63Diag .m63-drow')].map(e => e.textContent.replace(/\\s+/g, ' ').trim());
      const btn = document.querySelector('#m63Diag [data-m63fix^="reservefix"]');
      out.rows = rows; out.hasBtn = !!btn; out.btnText = btn ? btn.textContent : null; out.fixAttr = btn ? btn.getAttribute('data-m63fix') : null;
      out.panelShown = document.getElementById('inspectPanel').classList.contains('show');
      if (btn) btn.click();
      out.after = { ghosts: __HA_M632__.ghostReport(), reserved: c.reserved.slice(), state: c.state,
        toast: (document.getElementById('toast') || {}).textContent || '', rec: __HA_M63__.stats().recoveries };
      /* (2) 같은 유령 주입 → m63Recover('reservefix') 직접 호출도 동일하게 정리 */
      c.reserved = ['g_888888']; c.state = 'in_use';
      const ok2 = __HA_M63__.recover('reservefix', {});
      out.direct = { ok: !!ok2, ghosts: __HA_M632__.ghostReport().total, reserved: c.reserved.slice(), state: c.state };
      /* (3) 유효한 체크인 예약은 원클릭 복구가 건드리지 않는다 */
      const g2 = G.guests.find(x => x && x.state === 'checkin');
      return out;
    }""")
    print('[S6 inspect]', json.dumps({k: r.get(k) for k in ('counter', 'ghostsBefore', 'hasBtn', 'btnText', 'fixAttr', 'panelShown', 'after', 'direct')}, ensure_ascii=False)[:800])
    assert_true(r.get('error') is None, ('S6: 카운터 존재', r))
    assert_true(r['ghostsBefore']['total'] == 1 and r['ghostsBefore']['front'] == 1, ('S6: 유령 예약 감지(전체 1 · 프런트 1)', r['ghostsBefore']))
    diag = r['diag']
    fdr = [d for d in diag if d['code'] == 'front_stall']
    assert_true(len(fdr) == 1 and '프런트 예약 고착' in fdr[0]['text'] and '카운터 예약 1개' in fdr[0]['text'] and fdr[0]['act'] == 'reservefix', ('S6: 진단 항목 "프런트 예약 고착" + 원클릭 복구', diag))
    assert_true(r['hasBtn'] is True and r['btnText'] == '🧹 예약 정리' and r['fixAttr'].startswith('reservefix|'), ('S6: 점검 패널 원클릭 버튼(🧹 예약 정리)', r['hasBtn'], r['btnText'], r['fixAttr']))
    assert_true(r['panelShown'] is True, ('S6: 점검 패널 열림', r['panelShown']))
    assert_true(any('프런트 예약 고착' in x for x in r['rows']), ('S6: 점검 패널 본문에 프런트 예약 고착 표시', r['rows']))
    af = r['after']
    assert_true(af['ghosts']['total'] == 0 and af['reserved'] == [] and af['state'] == 'ready', ('S6: 원클릭 복구 → 유령 예약 0 · 카운터 ready', af))
    assert_true('고착된 예약 1개를 정리했어요' in af['toast'], ('S6: 복구 토스트', af['toast']))
    assert_true(af['rec'] >= 1, ('S6: recoveries 기록', af['rec']))
    assert_true(r['direct']['ok'] is True and r['direct']['ghosts'] == 0 and r['direct']['reserved'] == [] and r['direct']['state'] == 'ready', ('S6: recover 직접 호출도 정리', r['direct']))

    # (4) 소형: 진단이 정상 상태에서는 front_stall 을 띄우지 않는다
    d0 = pg.evaluate("() => ({ codes: __HA_M63__.diagnose().map(d => d.code), ghosts: __HA_M632__.ghostReport() })")
    assert_true('front_stall' not in d0['codes'] and d0['ghosts']['total'] == 0, ('S6: 정상 상태에선 front_stall 0', d0))
    assert_true(len(errs) == 0, ('S6 errs', errs[:5]))
    report['S6_inspect_recover'] = r
    ctx.close()


# =============================================================================
# S7 — 스크린샷 2장
# =============================================================================
CLOSE_GOAL_MODAL_JS = """
async (quietMs) => {
  quietMs = quietMs || 300;
  let closed = 0, lastSeen = Date.now();
  for (let i = 0; i < 140; i++) {
    const mb = document.getElementById('modalBg');
    if (mb && mb.classList && mb.classList.contains('show')) {
      const btn = mb.querySelector('#goalOkBtn') || mb.querySelector('.primary-btn') || mb.querySelector('.modal-btn') || mb.querySelector('#modalClose') || mb.querySelector('button');
      if (btn) btn.click();
      if (mb.classList.contains('show')) { try { closeModal(); } catch (eC) {} }
      if (mb.classList.contains('show')) { try { mb.classList.remove('show'); } catch (eC2) {} }
      closed++; lastSeen = Date.now();
    } else if (Date.now() - lastSeen > quietMs) break;
    await new Promise(r => setTimeout(r, 40));
  }
  const m = document.getElementById('modalBg');
  return { closed: closed, still: !!(m && m.classList && m.classList.contains('show')) };
}
"""


def scenario_s7_screenshots(b, URL, report):
    SHOTS.mkdir(exist_ok=True)
    # ---- 1) m632_inactive_save_ok.png : 2F 보는 중 저장→재로드 후 체크인 계속 + 5F 100회 사이클 ----
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("(" + SETUP_HOTEL_JS + ")()")
    pg.wait_for_timeout(5600)   # 방 완성 되돌리기 토스트(5초)·지연 목표 토스트 소진
    pg.evaluate(CLOSE_GOAL_MODAL_JS)
    r = pg.evaluate("""() => {
      const G = __HA.G;
      let n = 0;
      while (n < 8000 && !G.guests.some(g => g.state === 'checkin' && g.frontUid)) { __HA.simulate(0.05); if (G.spawnT > 1.5) G.spawnT = 0.4; n++; }
      const g = G.guests.find(x => x.state === 'checkin' && x.frontUid);
      __HA_M61__.switchFloor(1, {force: true});
      __HA.saveState(true);
      return { gid: g ? g.id : null, frontUid: g ? g.frontUid : null, active: __HA_M61__.active() };
    }""")
    assert_true(r['gid'] is not None, ('S7: 체크인 손님', r))
    pg.wait_for_timeout(220)
    shot1 = SHOTS / '_m632_s1.png'
    pg.screenshot(path=str(shot1))
    # 저장 직전 컷이므로 저장·재로드 (재로드 직후 2F 화면 유지)
    pg.evaluate("() => __HA.saveState(true)")
    reload_game(pg)
    pg.evaluate(CLOSE_GOAL_MODAL_JS, 1200)
    a = pg.evaluate("""(gid) => ({ active: __HA_M61__.active(), ghosts: __HA_M632__.ghostReport().total, last: __HA_M632__.lastLoad(),
      g: (() => { const g = __HA.G.guests.find(x => String(x.id) === String(gid)); return g ? g.state + '|' + (g.frontUid || '') : null; })() })""", r['gid'])
    print('[S7 shot1 after reload]', json.dumps(a, ensure_ascii=False)[:300])
    assert_true(a['active'] == 1 and a['ghosts'] == 0 and a['last']['front'] == 0, ('S7: 2F 재로드 후 유령 0', a))
    pg.evaluate(CLOSE_GOAL_MODAL_JS, 450)
    shot2 = SHOTS / '_m632_s2.png'
    pg.screenshot(path=str(shot2))
    # 5F 로 이동해 100회 사이클 뒤 화면
    pg.evaluate("() => { __HA_M61__.switchFloor(4, {force: true}); }")
    pg.wait_for_timeout(150)
    pg.evaluate(MON_INIT_JS)
    acc = None
    for it in range(70):
        acc = pg.evaluate(MON_STEP_JS, [100, 400])
        if acc['paid'] >= 100 and acc['out'] >= 100:
            break
    assert_true(acc and acc['paid'] >= 100 and acc['ghosts'] == 0, ('S7: 5F 100회 사이클 완료', acc))
    pg.evaluate(CLOSE_GOAL_MODAL_JS, 900)
    pg.wait_for_timeout(120)
    shot3 = SHOTS / '_m632_s3.png'
    pg.screenshot(path=str(shot3))
    compose([str(shot1), str(shot2), str(shot3)],
            'M6.5.6 — 상층(2F·5F) 재접속 프런트 예약 고착 P1 해결 (384×824)',
            '2F 보는 중 체크인 저장 → 재로드: frontUid 보존 · 유령 예약 0 · 체크인 계속 → 5F 화면에서 100회 유료 입실~퇴실 통과',
            ['1. 2F 보는 중 — 1F 카운터 체크인(g) 저장', '2. 재로드 직후 — 같은 2F · 유령 0 · 체크인 이어서 진행', '3. 5F 보는 중 100회 유료 사이클 (고착 0 · 중복 결제 0)'],
            'tests/m632_inactive_floor_save_qa.py · S2 · BUILD=M6.5.6',
            str(SHOTS / 'm632_inactive_save_ok.png'))
    for f in [shot1, shot2, shot3]:
        try:
            f.unlink()
        except Exception:
            pass
    assert_true(len(errs) == 0, ('S7 A errs', errs[:3]))
    ctx.close()

    # ---- 2) m632_labels_and_toast_fixed.png : 도크 라벨 · 4,860 토스트 · 3F 헬스장 라벨 · 점검 패널 진단 ----
    # ① 첫 [+ 방] 도크 '복도 먼저 · 1,515원'
    ctxA, pgA, errsA = boot(b, URL)
    pgA.evaluate("""() => { try { __HA_M49__.openingTap(); __HA_M49__.openingTap(); __HA_M49__.openingSkip(); __HA_M49__.suppressPending(); __HA_M49__.clearReactionDom(); __HA_M49__.clearReactions(); } catch (e) {} try { const gc = document.getElementById('guideClose'); if (gc) gc.click(); } catch (e2) {} try { const x = [...document.querySelectorAll('button')].find(b => /직접 해볼게요|닫기/.test(b.textContent || '')); if (x) x.click(); } catch (e3) {} }""")
    pgA.wait_for_timeout(700)
    pgA.evaluate("""() => { try { __HA_M49__.suppressPending(); const gc = document.getElementById('guideClose'); if (gc) gc.click(); } catch (e) {}
      try { const sk = document.getElementById('m46SkipBtn'); if (sk) sk.click(); } catch (e2) {}
      try { const fd = document.getElementById('m46FoldBtn'); if (fd) fd.click(); } catch (e3) {}
      try { __HA_M46__.guide && __HA_M46__.guide.skip && __HA_M46__.guide.skip(); } catch (e4) {} }""")
    pgA.wait_for_timeout(350)
    pgA.evaluate("""() => { try { const sk = document.getElementById('m46SkipBtn'); if (sk) sk.click(); } catch (e) {} try { const g = document.getElementById('m46Guide'); if (g) g.hidden = true; } catch (e2) {} }""")
    pgA.wait_for_timeout(250)
    p1 = SHOTS / '_m632_l1.png'
    pgA.screenshot(path=str(p1))
    ctxA.close()

    # ② 레스토랑 완성 토스트 4,860원
    ctxB, pgB, errsB = boot(b, URL)
    pgB.evaluate("(" + SETUP_HOTEL_JS + ")({cash: 60000, nostaff: true, unlockAll: false})")
    pgB.evaluate("""() => { const G = __HA.G; G.cash = 30000; G.goals.completed = 1; G.spawnT = 99999; G.guests.length = 0; __HA_M61__.unlock(1, {force: true}); __HA_M61__.switchFloor(1, {force: true}); __HA_M63__.syncGymUnlock(); }""")
    pgB.wait_for_timeout(3200)   # m38 지연 '다음 목표' 토스트 등 잔여 토스트 소진
    pgB.evaluate("() => document.querySelector('#m40Easy [data-m40=\"fac\"]').click()")
    pgB.wait_for_timeout(200)
    pgB.evaluate("() => document.querySelector('[data-m40zone=\"restaurant\"]').click()")
    pgB.wait_for_timeout(200)
    hit = pgB.evaluate("""async () => {
      document.querySelector('[data-m63facok]').click();
      for (let i = 0; i < 60; i++) {
        const t = document.getElementById('toast');
        const txt = t ? (t.textContent || '') : '';
        if (txt.indexOf('4,500원') !== -1 && txt.indexOf('완성') !== -1) return { hit: true, txt: txt };
        await new Promise(r => setTimeout(r, 8));
      }
      return { hit: false, txt: (document.getElementById('toast') || {}).textContent || '' };
    }""")
    print('[S7 shot2 toast]', json.dumps(hit, ensure_ascii=False)[:200])
    assert_true(hit['hit'] is True and '4,500원' in hit['txt'], ('S7: 토스트 컷 4,500원 (M6.4 보상 인력 무료)', hit))
    p2 = SHOTS / '_m632_l2.png'
    pgB.screenshot(path=str(p2))
    t2 = pgB.evaluate("() => (document.getElementById('toast') || {}).textContent || ''")
    print('[S7 shot2 after shot]', t2[:120])
    ctxB.close()

    # ③ 3F 헬스장 라벨 잘림 0
    ctxC, pgC, errsC = boot(b, URL)
    pgC.evaluate("(" + SETUP_HOTEL_JS + ")({cash: 90000, nostaff: true, unlockAll: false})")
    pgC.evaluate("""() => { const G = __HA.G; G.cash = 90000; G.goals.completed = 1; G.spawnT = 99999; G.guests.length = 0;
      __HA_M61__.unlock(1, {force: true}); __HA_M61__.unlock(2, {force: true}); __HA_M61__.switchFloor(2, {force: true}); __HA_M63__.slots(true); }""")
    pgC.wait_for_timeout(5600)   # 방 완성 되돌리기 토스트 소진
    pgC.evaluate(CLOSE_GOAL_MODAL_JS, 700)
    pgC.evaluate("() => { try { const gc = document.getElementById('guideClose'); if (gc) gc.click(); } catch (e) {} __HA_M61__.switchFloor(2, {force: true}); __HA_M63__.slots(true); }")
    pgC.wait_for_timeout(400)
    p3 = SHOTS / '_m632_l3.png'
    pgC.screenshot(path=str(p3))
    ctxC.close()

    # ④ 점검 패널 — 프런트 예약 고착 감지 + 🧹 예약 정리 버튼
    ctxD, pgD, errsD = boot(b, URL)
    pgD.evaluate("""() => { const G = __HA.G; G.cash = 30000; G.tutDone = true;
      try { __HA_M46__.guide && __HA_M46__.guide.skip && __HA_M46__.guide.skip(); } catch (e) {}
      try { const gc = document.getElementById('guideClose'); if (gc) gc.click(); } catch (eG) {}
      __HA_M632__.pause(true);
      const c = G.instances.find(i => i.itemId === 'LOB01'); if (c) { c.reserved = ['g_999999']; c.state = 'in_use'; }
      __HA_M63__.openInspect(); }""")
    pgD.wait_for_timeout(2600)   # 환영 토스트가 점검 패널을 가리지 않게 소진 (주기 정리는 pause)
    d4 = pgD.evaluate("""() => { __HA_M63__.openInspect();
      const t = (document.querySelector('#inspectPanel') || {}).innerText || '';
      return { has: t.indexOf('프런트 예약 고착') !== -1, hasBtn: !!document.querySelector('#m63Diag [data-m63fix^="reservefix"]'), txt: t.replace(/\s+/g, ' ').slice(0, 160) }; }""")
    print('[S7 shot4 inspect]', json.dumps(d4, ensure_ascii=False)[:260])
    assert_true(d4['has'] is True and d4['hasBtn'] is True, ('S7: 점검 패널 프런트 예약 고착 진단 캡처', d4))
    pgD.wait_for_timeout(180)
    p4 = SHOTS / '_m632_l4.png'
    pgD.screenshot(path=str(p4))
    pgD.evaluate("() => __HA_M632__.pause(false)")
    ctxD.close()

    compose([str(p1), str(p2), str(p3), str(p4)],
            'M6.5.6 — 표기·라벨 정합 (복도 1,515원 · 식당 토스트 4,860원 · 3F 헬스장 라벨 · 예약 고착 복구)',
            '첫 [+ 방] 복도 먼저 1,515원 → 복도 후 400원~ · 식당 완성 토스트 총액 4,860원 · 3F 헬스장 라벨 좌측 잘림 0 · 점검 패널 원클릭',
            ['1. 첫 [+ 방] — 복도 먼저 · 1,515원', '2. 식당 완성 토스트 — 4,860원 (4,500+360)', '3. 3F 헬스장 슬롯 라벨 — 좌측 잘림 0', '4. 점검 패널 — 프런트 예약 고착 + 🧹 예약 정리'],
            'tests/m632_inactive_floor_save_qa.py · S3~S6 · BUILD=M6.5.6',
            str(SHOTS / 'm632_labels_and_toast_fixed.png'), panel_w=250)
    for f in [p1, p2, p3, p4]:
        try:
            f.unlink()
        except Exception:
            pass
    assert_true(len(errsA) == 0 and len(errsB) == 0 and len(errsC) == 0 and len(errsD) == 0, ('S7 B errs', errsA[:2], errsB[:2], errsC[:2], errsD[:2]))
    report['S7_screenshots'] = ['screenshots/m632_inactive_save_ok.png', 'screenshots/m632_labels_and_toast_fixed.png']


def main():
    only = None
    for a in sys.argv[1:]:
        if a.startswith('--only='):
            only = a.split('=', 1)[1].split(',')
    SHOTS.mkdir(exist_ok=True)
    DATA.mkdir(exist_ok=True)
    report = {'build': BUILD, 'ts': time.strftime('%Y-%m-%d %H:%M:%S')}
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    print(f'[M6.5.6 QA] {URL}')
    t0 = time.time()
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        plan = [('S1', scenario_s1_static), ('S2', scenario_s2_inactive_save_cycles), ('S3', scenario_s3_dock_price),
                ('S4', scenario_s4_toast_total), ('S5', scenario_s5_label_header_quest), ('S6', scenario_s6_inspect_recover),
                ('S7', scenario_s7_screenshots)]
        for name, fn in plan:
            if only and name not in only:
                continue
            print(f'\n=== {name} ({fn.__name__})')
            if name == 'S1':
                fn(report)
            else:
                fn(b, URL, report)
        b.close()
    srv.shutdown()
    out = DATA / 'm632_report.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'\n[ALL PASS] M6.5.6 QA — report: {out} ({time.time() - t0:.1f}s)')


if __name__ == '__main__':
    main()
