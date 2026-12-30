#!/usr/bin/env python3
"""M6.1.2 QA — GPT #487 P0 2건 + P1③ · 뮤즈 #486 팁 합산/토스트 정리

  S1 정적 검사 (BUILD=M6.1.2 · m612_fixes.js · __HA_M612__ · 문서)
  S2 P0① 식사 중(PAID) 저장 → 완전 재로드 10회 → 이어하기: 추가 결제 0 · 재조리 0 · 재고 이중 차감 0
        · 잔액 오차 0원 · 정상 퇴실 · (+ 레거시 M6.1.1 paid-using 저장도 재주문 0 정리)
  S3 P0② 유령 m51 상태 강제 주입 → 로드 정리(잔존 유령 0 · 결제 0)
  S4 P0② 일시정지 1F↔5F 왕복 20회: 신규 리뷰 0 · 명성 변화 0.00 · 보상 중복 0원
        (+ 신규 완공 보상은 1회만, 철거 후 재건도 재보상 0)
  S5 P1③ 층간 바 유료 서비스 1회 결제 · toService 경로 매 틱 재계산 억제(pathReused)
  S6 컴팩트 층 레일 1버튼 탭 → 층 목록 팝오버 열림 · 전환 성공 (+ "2층 여는 비용" 캡처)
  S7 뮤즈 #486 팁 플로팅 동시 <=3 + 합산("팁 +...") + 토스트 최대 2줄
"""
import os, sys, json, threading, http.server, socketserver, functools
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
BUILD = 'M6.1.2'


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Q(socketserver.TCPServer):
    allow_reuse_address = True


def server():
    srv = Q(('127.0.0.1', 0), functools.partial(H, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def dbg0(d, k):
    try:
        return d.get(k, 0) or 0
    except Exception:
        return 0


def assert_true(cond, msg, extra=None):
    if not cond:
        raise AssertionError(json.dumps([msg, extra], ensure_ascii=False, default=str)[:2000])


def skip_opening(pg):
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if r:
        pg.mouse.dblclick(r[0], r[1]); pg.wait_for_timeout(600)
    pg.evaluate("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} }")
    pg.wait_for_timeout(150)
    for _ in range(4):
        rr = pg.evaluate("() => { const e=document.getElementById('m49Opening'); const b=document.getElementById('m49StartBtn'); if(!e||e.hidden||!b) return null; const r=b.getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]; }")
        if not rr:
            break
        pg.mouse.click(rr[0], rr[1]); pg.wait_for_timeout(250)
    pg.evaluate("() => { try { if (window.__HA_M34__ && __HA_M34__.enterGame && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} }")
    pg.wait_for_timeout(220)


def compose(panels, title, subtitle, labels, foot, out_path, panel_w=300):
    try:
        font = ImageFont.truetype(KONG_FONT, 19)
        font_s = ImageFont.truetype(KONG_FONT, 14)
    except Exception:
        font = ImageFont.load_default(); font_s = font
    imgs = [Image.open(p).convert('RGB') for p in panels]
    w = panel_w
    heights = [int(im.height * w / im.width) for im in imgs]
    ph = max(heights); gap = 12; pad = 18; head = 78; foot_h = 70
    W = pad * 2 + w * len(imgs) + gap * (len(imgs) - 1)
    Hh = head + ph + foot_h
    canvas = Image.new('RGB', (W, Hh), (255, 248, 238))
    dr = ImageDraw.Draw(canvas)
    dr.text((pad, 12), title, fill=(72, 48, 30), font=font)
    dr.text((pad, 44), subtitle, fill=(110, 82, 58), font=font_s)
    for i, im in enumerate(imgs):
        rs = im.resize((w, heights[i]))
        x = pad + i * (w + gap)
        canvas.paste(rs, (x, head))
        dr.rectangle([x, head, x + w - 1, head + heights[i] - 1], outline=(202, 164, 120), width=2)
        dr.text((x + 6, head + ph + 8), labels[i], fill=(90, 60, 30), font=font_s)
    dr.text((pad, Hh - 40), foot, fill=(120, 95, 70), font=font_s)
    canvas.save(out_path)
    return out_path


# =============================================================================
# S1 — 정적 검사
# =============================================================================
def run_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    m612 = (PROJ / 'm2_parts' / 'm612_fixes.js').read_text(encoding='utf-8')
    m611 = (PROJ / 'm2_parts' / 'm611_fixes.js').read_text(encoding='utf-8')
    m511 = (PROJ / 'm2_parts' / 'm51_extras.js').read_text(encoding='utf-8')
    m34 = (PROJ / 'm2_parts' / 'm34_extras.js').read_text(encoding='utf-8')
    css = (PROJ / 'm2_parts' / 'm3_style_extra.css').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes = PROJ / 'M6_1_2_NOTES.md'
    qa = PROJ / 'tests' / 'm612_integrity_qa.py'
    st = {
        'build_tag': 'BUILD=M6.5.4' in html and 'data-build-end="M6.5.4"' in html,
        'diag_build': "build: 'M6.5.4'" in html and 'copyVersion = \'M6.5.4\'' in html,
        'm612_part_in_html': 'window.__HA_M612__ = {' in html and "build: 'M6.5.4'" in m612,
        'm612_no_external': ('http://' not in m612) and ('https://' not in m612),
        'm612_persist': all(s in m612 for s in ['m612CloneOrder', 'paidOrderIds', 'deductedOrderIds', 'resumeAfterLoad', 'G.m51', 'snap.m51']),
        'm51_idempotent': all(s in m511 for s in ['m51PaidMarked', 'm51DeductMarked', 'm51MarkPaid', 'm51MarkDeducted', 'm51ResumeAfterLoad', 'inventoryDeducted', 'paid: false']),
        'm51_legacy_using_no_reorder': "g.serviceType === 'restaurant' && g.state === 'waitServe'" in m511 and "(g.state === 'waitServe' || g.state === 'using')" not in m511,
        'm34_allfloors': 'm37FacBuiltZones' in m34 and '__HA_M61__.__M.floors' in m34 and 'm37RewardMarker' in m34 and 'rewardedZones' in m34,
        'm611_pathreuse': 'm612PathSig' in m611 and "'pathReused'" in m611 and "'pathRecomputed'" in m611,
        'm612_tips': all(s in m612 for s in ['M612_TIP_CAP = 3', 'M612_TIP_WINDOW_MS = 1200', '팁 +', 'tipMaxSimultaneous']),
        'm612_toast': all(s in m612 for s in ['M612_TOAST_MAX = 2', 'm612-toast-line', 'toastDroppedOldest', 'm612ToastRender']),
        'm612_css': '.toast.m612-stack' in css and '.m612-toast-line' in css and '.m612-toast-old' in css,
        'notes_exists': notes.exists() and 'M6.1.2' in notes.read_text(encoding='utf-8'),
        'roadmap_m612': ('BUILD=M6.5.4' in roadmap or 'BUILD=M6.2.3' in roadmap) and 'M6.2.3' in roadmap,
        'readme_m612': ('BUILD=M6.5.4' in readme or 'BUILD=M6.2.3' in readme) and 'M6.2.3' in readme and 'tests/m612_integrity_qa.py' in readme,
        'readme_clean': ('backup/' not in readme and 'user_saved_values' not in readme and '@gmail' not in readme),
        'qa_exists': qa.exists(),
    }
    report['static'] = st
    print('[static]', json.dumps(st, ensure_ascii=False))
    assert_true(all(st.values()), ('static fail', {k: v for k, v in st.items() if not v}))


SETUP_REST_JS = """
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} const G = __HA.G;
      G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 500000; G.goals.completed = 2;
      try { __HA_M50__.setLabels(false); } catch (e) {}
      __HA.refreshZones();
      const rx = 17, ry = 3;
      const z = __HA.paintZone('restaurant', rx, ry, rx + 5, ry + 2);
      __HA.paintTile(rx + 2, ry - 1, 'door');
      const add = (id, x, y) => { const it = __HA.tryPlaceItem(id, x, y, 0); if (it) { it.state = 'ready'; it.progress = 1; } return it; };
      add('RES03', rx, ry); add('RES01', rx + 3, ry); add('RES01', rx + 4, ry); add('RES01', rx + 5, ry);
      add('RES01', rx + 3, ry + 2); add('RES01', rx + 4, ry + 2); add('RES07', rx + 5, ry + 2);
      for (let i = G.jobs.length - 1; i >= 0; i--) if (G.jobs[i].kind === 'build') G.jobs.splice(i, 1);
      __HA.refreshZones();
      __HA.hireStaff('server'); __HA.hireStaff('chef');
      for (const s of G.staff) { if (!s.stats) s.stats = { cook: 20, kind: 30, clean: 30, repair: 20, manage: 20 }; s.appliedLv = 1 + Math.floor((s.xp || 0) / 40); if (s.role === 'chef' || s.role === 'server') s.stats.cook = 60; }
"""


# =============================================================================
# S2 — P0①: 식사 중(PAID) 저장 → 완전 재로드 10회 → 이어하기 → 정상 퇴실
# =============================================================================
def scenario_s2_paid_reload(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(1300)
    skip_opening(pg)

    r0 = pg.evaluate("() => {" + SETUP_REST_JS + "\n      return { rest: { id: z.id, status: z.status, reasons: z.reasonCodes }, stock0: __HA_M51__.budget().stock, staff: G.staff.map(s => s.role), cash: G.cash }; }")
    print('[S2 setup]', json.dumps(r0, ensure_ascii=True)[:400])
    assert_true(r0['rest']['status'] == 'valid', ('S2: 1F 레스토랑 유효', r0['rest']))
    assert_true('chef' in r0['staff'] and 'server' in r0['staff'], ('S2: chef·server 고용', r0['staff']))

    r1 = pg.evaluate("""() => {
      const G = __HA.G;
      let steps = 0, eatG = null;
      for (let i = 0; i < 6000 && !eatG; i++) {
        __HA.simulateSeconds(0.25); steps++;
        if (G.spawnT > 1.2) G.spawnT = 0.4;
        for (const g of G.guests) {
          if (g.state === 'inRoom' && g.timer > 0.2) g.timer = 0.1;
          if (g.m51 && g.m51.phase === 'eat' && g.m51.paid) { eatG = g; break; }
        }
      }
      if (!eatG) return { ok: false, steps, guests: G.guests.length, modes: G.guests.map(g => g.state + '/' + (g.m51 ? g.m51.phase : '-')).slice(0, 12), dbg: __HA_M51__.debug() };
      const o = eatG.m51; const orderId = o.orderId;
      const dbg = __HA_M51__.debug(); const bud = __HA_M51__.budget();
      const log = __HA_M51__.orderLog()[orderId] || null;
      const base = { gid: eatG.id, orderId, eatT: o.eatT, orders: o.orders, paid: eatG.paid, svcPaid: eatG.svcPaid, cash: G.cash,
        revRest: G.daily.rev.restaurant || 0, served: G.stats.restaurantServed || 0, stock: bud.stock, day: G.day,
        serves: dbg.serves, payments: dbg.payments, stockDeducts: dbg.stockDeducts, log, reviewsTotal: G.stats.reviewsTotal || 0 };
      /* 격리: 추가(2번째) 주문 확률 차단 · 직원/작업/스폰 제거 · 잔여 식사 시간 60초 · 하루 경계 회피(119초 여유) */
      o.orders = 2; o.eatT = 60; o.eatMax = 60; eatG.timer = 60; eatG.timerMax = 60;
      G.staff.length = 0; G.jobs.length = 0; G.spawnT = 99999;
      for (let i = G.guests.length - 1; i >= 0; i--) if (G.guests[i].id !== eatG.id) G.guests.splice(i, 1);
      G.gameTime = (G.day - 1) * 120 + 1;
      __HA.saveState(true);
      const snap = __HA.snapshot();
      return { ok: true, base, snapM51: !!snap.m51, snapGuestM51: !!(snap.guests[0] && snap.guests[0].m51), snapOrderId: snap.guests[0] && snap.guests[0].m51 ? snap.guests[0].m51.orderId : null,
        snapPaid: snap.guests[0] && snap.guests[0].m51 ? !!snap.guests[0].m51.paid : null, snapPaidIds: snap.m51 && snap.m51.paidOrderIds ? Object.keys(snap.m51.paidOrderIds) : [], snapDedIds: snap.m51 && snap.m51.deductedOrderIds ? Object.keys(snap.m51.deductedOrderIds) : [] };
    }""")
    print('[S2 base]', json.dumps(r1, ensure_ascii=True)[:700])
    assert_true(r1['ok'] is True, ('S2: PAYED 식사 중 손님 확보', r1))
    base = r1['base']
    assert_true(base['serves'] >= 1 and base['payments'] >= 1 and base['stockDeducts'] >= 1, ('S2: 첫 주문은 정상 결제·재고차감 1회', base))
    assert_true(base['log'] and base['log']['payments'] == 1 and base['log']['stockDeduct'] == 1, ('S2: orderId 결제 1회 · 재고 차감 1회', base['log']))
    assert_true(r1['snapM51'] and r1['snapGuestM51'] and base['orderId'] in r1['snapPaidIds'] and base['orderId'] in r1['snapDedIds'], ('S2: 세이브에 m51 주문·멱등 마커 영속화', r1))
    assert_true(r1['snapPaid'] is True and r1['snapOrderId'] == base['orderId'], ('S2: 세이브 guest.m51 paid/orderId', r1))
    out['base'] = base

    gid = base['gid']; oid = base['orderId']
    reloads = []
    # ---- 10회: 완전 재로드 + 이어하기 상태 검증 ----
    for k in range(10):
        pg.reload(wait_until='load'); pg.wait_for_timeout(750)
        skip_opening(pg)
        st = pg.evaluate("""(arg) => {
          const gid = arg.gid, oid = arg.oid;
          const G = __HA.G;
          const g = G.guests.find(x => x.id === gid);
          const o = g ? g.m51 : null;
          const res = { found: !!g, state: g ? g.state : null, phase: o ? o.phase : null, paid: o ? !!o.paid : null, svcPaid: g ? !!g.svcPaid : null,
            orderId: o ? o.orderId : null, eatT: o ? Math.round(o.eatT * 100) / 100 : null,
            jobsForGuest: G.jobs.filter(j => j.guestId === gid).length, jobsServe: G.jobs.filter(j => j.guestId === gid && j.kind === 'serve').length,
            cash: G.cash, revRest: G.daily.rev.restaurant || 0, served: G.stats.restaurantServed || 0, stock: __HA_M51__.budget().stock,
            dbg: __HA_M51__.debug(), store: __HA_M51__.store(), resume: __HA_M612__.lastResume(), m612: __HA_M612__.stats(),
            guestsN: G.guests.length, staffN: G.staff.length, jobsN: G.jobs.length };
          /* 격리 유지: 새 손님/직원/작업 제거 + 스폰 차단 (버그가 있으면 위에서 이미 계측) */
          G.spawnT = 99999;
          for (let i = G.guests.length - 1; i >= 0; i--) if (G.guests[i].id !== gid) G.guests.splice(i, 1);
          G.staff.length = 0; G.jobs.length = 0;
          return res;
        }""", {"gid": gid, "oid": oid})
        reloads.append(st)
        ok = (st['found'] and st['phase'] == 'eat' and st['paid'] is True and st['svcPaid'] is True and st['orderId'] == oid
              and st['jobsForGuest'] == 0 and st['revRest'] == base['revRest'] and st['served'] == base['served'] and st['stock'] == base['stock']
              and dbg0(st['dbg'], 'serves') == 0 and dbg0(st['dbg'], 'payments') == 0 and dbg0(st['dbg'], 'stockDeducts') == 0 and st['cash'] == base['cash'])
        if not ok:
            print('[S2 reload FAIL #%d]' % (k + 1), json.dumps(st, ensure_ascii=True)[:900])
        assert_true(ok, ('S2: 재로드 %d회차 — 재주문/재조리/재결제/재고 중복 0 · 잔액 동일' % (k + 1), st))
        assert_true(st['store']['paidOrderIds'].get(oid) is not None and st['store']['deductedOrderIds'].get(oid) is not None, ('S2: 재로드 %d회차 — 멱등 마커 유지' % (k + 1), st['store']))
    out['reloads'] = {'count': len(reloads), 'all_eat_paid': all(x['phase'] == 'eat' and x['paid'] for x in reloads),
                      'reload1_eatT': reloads[0]['eatT'], 'reload10_eatT': reloads[-1]['eatT'],
                      'resume1': reloads[0]['resume']}
    print('[S2 reloads]', json.dumps({'count': len(reloads), 'eatT1': reloads[0]['eatT'], 'eatT10': reloads[-1]['eatT'], 'resume1': reloads[0]['resume']}, ensure_ascii=True)[:500])
    assert_true(reloads[-1]['eatT'] < reloads[0]['eatT'] + 1, ('S2: eatT 잔여 시간 유지', [reloads[0]['eatT'], reloads[-1]['eatT']]))
    assert_true(reloads[0]['resume'] and reloads[0]['resume']['eating'] >= 1, ('S2: 로드 후 EAT 이어하기', reloads[0]['resume']))

    # ---- 이어하기: 남은 식사만 소비 후 정상 퇴실 ----
    legacy_snap = pg.evaluate("""() => JSON.stringify(__HA.snapshot())""")
    r2 = pg.evaluate("""(arg) => {
      const gid = arg.gid; const G = __HA.G;
      const start = { cash: G.cash, revRest: G.daily.rev.restaurant || 0, served: G.stats.restaurantServed || 0, stock: __HA_M51__.budget().stock, reviewsTotal: G.stats.reviewsTotal || 0 };
      G.spawnT = 99999;
      let steps = 0, left = false, maxJobs = 0;
      for (let i = 0; i < 800; i++) {
        __HA.simulateSeconds(0.25); steps++;
        maxJobs = Math.max(maxJobs, G.jobs.filter(j => j.guestId === gid).length);
        G.spawnT = 99999;
        for (let j = G.guests.length - 1; j >= 0; j--) if (G.guests[j].id !== gid) G.guests.splice(j, 1);
        if (!G.guests.some(x => x.id === gid)) { left = true; break; }
      }
      const dbg = __HA_M51__.debug();
      return { start, left, steps, maxJobs, dbg, cash: G.cash, revRest: G.daily.rev.restaurant || 0, served: G.stats.restaurantServed || 0,
        stock: __HA_M51__.budget().stock, reviewsTotal: G.stats.reviewsTotal || 0, m612: __HA_M612__.stats(), guests: G.guests.map(g => ({ id: g.id, state: g.state, m51: !!g.m51 })) };
    }""", {"gid": gid})
    print('[S2 exit]', json.dumps({k: r2[k] for k in ('left', 'steps', 'maxJobs', 'dbg', 'cash', 'revRest', 'served', 'stock', 'reviewsTotal', 'm612')}, ensure_ascii=True)[:800])
    assert_true(r2['left'] is True, ('S2: 정상 퇴실(손님 배열에서 제거)', r2))
    assert_true(r2['maxJobs'] == 0, ('S2: 이어하기 중 재조리/서빙 job 0건', r2['maxJobs']))
    assert_true(dbg0(r2['dbg'], 'serves') == 0 and dbg0(r2['dbg'], 'payments') == 0 and dbg0(r2['dbg'], 'stockDeducts') == 0, ('S2: 재조리 0 · 추가 결제 0 · 재고 이중 차감 0', r2['dbg']))
    assert_true(r2['revRest'] == r2['start']['revRest'] and r2['served'] == r2['start']['served'], ('S2: 식당 매출·서빙 카운트 증가 0', [r2['start'], r2['revRest'], r2['served']]))
    assert_true(r2['cash'] == r2['start']['cash'] and r2['stock'] == r2['start']['stock'], ('S2: 잔액 오차 0원 · 재고 변화 0', [r2['start'], r2['cash'], r2['stock']]))
    assert_true(r2['start']['reviewsTotal'] + 1 <= r2['reviewsTotal'] <= r2['start']['reviewsTotal'] + 3, ('S2: 체크아웃 리뷰 발생(정상 퇴실 확인, 설비 리뷰 ±)', [r2['start']['reviewsTotal'], r2['reviewsTotal']]))
    out['exit'] = {k: r2[k] for k in ('left', 'steps', 'maxJobs', 'dbg', 'cash', 'revRest', 'served', 'stock', 'reviewsTotal')}

    # ---- 레거시(M6.1.1) 저장 호환: m51 없이 state='using' + svcPaid=true → 재주문·재결제 0 ----
    r3 = pg.evaluate("""(arg) => {
      const gid = arg.gid; const snap = JSON.parse(arg.snap);
      for (const sg of (snap.guests || [])) if (sg.id === gid) { delete sg.m51; sg.state = 'using'; sg.serviceType = 'restaurant'; sg.svcPaid = true; }
      delete snap.m51;
      const ok = __HA.restoreSnap(snap);
      const G = __HA.G; G.spawnT = 99999; G.staff.length = 0; G.jobs.length = 0;
      const g0 = G.guests.find(x => x.id === gid);
      const after = { ok, hasM51: !!(g0 && g0.m51), state: g0 ? g0.state : null, svcPaid: g0 ? !!g0.svcPaid : null,
        cash: G.cash, revRest: G.daily.rev.restaurant || 0, served: G.stats.restaurantServed || 0, stock: __HA_M51__.budget().stock, reviewsTotal: G.stats.reviewsTotal || 0 };
      let steps = 0, left = false, maxJobs = 0;
      for (let i = 0; i < 800; i++) {
        __HA.simulateSeconds(0.25); steps++; G.spawnT = 99999;
        maxJobs = Math.max(maxJobs, G.jobs.filter(j => j.guestId === gid).length);
        for (let j = G.guests.length - 1; j >= 0; j--) if (G.guests[j].id !== gid) G.guests.splice(j, 1);
        if (!G.guests.some(x => x.id === gid)) { left = true; break; }
      }
      const dbg = __HA_M51__.debug();
      return { after, left, steps, maxJobs, dbg, cash: G.cash, revRest: G.daily.rev.restaurant || 0, served: G.stats.restaurantServed || 0, stock: __HA_M51__.budget().stock, reviewsTotal: G.stats.reviewsTotal || 0 };
    }""", {"gid": gid, "snap": legacy_snap})
    print('[S2 legacy]', json.dumps(r3, ensure_ascii=True)[:700])
    assert_true(r3['after']['ok'] is True and r3['after']['hasM51'] is False and r3['after']['state'] == 'using', ('S2 legacy: m51 없는 using 유지', r3['after']))
    assert_true(r3['left'] is True and r3['maxJobs'] == 0, ('S2 legacy: 새 주문 없이 정상 퇴실', r3['left']))
    assert_true(dbg0(r3['dbg'], 'serves') == 0 and dbg0(r3['dbg'], 'payments') == 0 and dbg0(r3['dbg'], 'stockDeducts') == 0, ('S2 legacy: 재조리·재결제·재고차감 0', r3['dbg']))
    assert_true(r3['revRest'] == r3['after']['revRest'] and r3['cash'] == r3['after']['cash'] and r3['stock'] == r3['after']['stock'], ('S2 legacy: 매출·잔액·재고 변화 0', r3))
    out['legacy'] = {k: r3[k] for k in ('after', 'left', 'maxJobs', 'dbg', 'cash', 'revRest', 'stock')}
    report['S2_paid_reload'] = out
    assert_true(len(errs) == 0, ('S2 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S3 — P0② 유령 상태 강제 주입 → 로드 정리 (잔존 유령 0 · 결제 0)
# =============================================================================
def scenario_s3_ghost(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(1300)
    skip_opening(pg)

    r0 = pg.evaluate("() => {" + SETUP_REST_JS + """
      /* 2F 해금 + 계단(COM02) 0F·1F 준비 → 유령 guest.floor=1 주입용 */
      const M = __HA_M61__; M.unlock(1);
      const spots = (f) => { M.switchFloor(f, {force:true}); const out = []; for (let y = 1; y < G.rows - 2 && out.length < 1; y++) for (let x = 1; x < G.cols - 3 && out.length < 1; x++) { let ok = true; for (let dy = 0; dy < 1 && ok; dy++) for (let dx = 0; dx < 1; dx++) { const t = G.tiles[y+dy] && G.tiles[y+dy][x+dx]; if (!t || t.wall || t.door || t.floor === 'road' || __HA.itemAt(x+dx, y+dy) || __HA.zoneAt(x+dx, y+dy)) { ok = false; break; } } if (ok) out.push({x, y}); } return out; };
      const s0 = spots(0)[0], s1 = spots(1)[0];
      const st0 = __HA.tryPlaceItem('COM02', s0.x, s0.y, 0); if (st0) { st0.state = 'ready'; st0.progress = 1; }
      M.switchFloor(1, {force:true});
      const st1 = __HA.tryPlaceItem('COM02', s1.x, s1.y, 0); if (st1) { st1.state = 'ready'; st1.progress = 1; }
      for (let i = G.jobs.length - 1; i >= 0; i--) if (G.jobs[i].kind === 'build') G.jobs.splice(i, 1);
      M.switchFloor(0, {force:true});
      __HA.refreshZones();
      /* 손님 1명 스폰해 형태 복제용 */
      G.spawnT = 0.2; __HA.simulateSeconds(1.0); G.spawnT = 99999;
      const proto = G.guests[0] ? JSON.parse(JSON.stringify(G.guests[0])) : null;
      return { rest: { id: z.id, status: z.status }, tableUid: G.instances.find(i => i.itemId === 'RES01') ? G.instances.find(i => i.itemId === 'RES01').uid : null,
        roomZid: G.zones.find(zz => zz.type === 'room') ? G.zones.find(zz => zz.type === 'room').id : null, proto: !!proto, guestsN: G.guests.length };
    }""")
    print('[S3 setup]', json.dumps(r0, ensure_ascii=True)[:400])
    assert_true(r0['rest']['status'] == 'valid' and r0['tableUid'] and r0['roomZid'] and r0['proto'], ('S3: 주입 준비', r0))
    tuid = r0['tableUid']; rzid = r0['roomZid']; restz = r0['rest']['id']

    r1 = pg.evaluate("""(arg) => {
      let G = __HA.G; const tuid = arg.tuid, rzid = arg.rzid, restz = arg.restz;
      G.staff.length = 0; G.jobs.length = 0; G.spawnT = 99999;
      const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
      /* 기존 손님 싹 비우고 유령 4종만 주입 */
      snap.guests = [];
      const proto = JSON.parse(JSON.stringify(__HA.G.guests[0] || {}));
      const mk = (id, over) => { const b = JSON.parse(JSON.stringify(proto)); b.id = id; for (const k in over) b[k] = over[k]; return b; };
      const orderBase = (id, over) => Object.assign({ tableUid: tuid, seat: 0, cap: 1, zoneId: restz, phase: 'order', waitT: 0, orders: 1, imp20: false, down25: false, orderStartAt: 0,
        dishId: 'd01', dishStar: 1, substitute: false, quality: null, cookJobId: null, cookStationUid: null, cookTuned: false, chefId: null, cookSeconds: null,
        deliverJobId: null, deliverTuned: false, serverId: null, deliverSeconds: null, eatT: 0, eatMax: 0, servedAt: 0, orderId: id + '#1', state: 'ORDERED',
        hold: null, claim: null, orderJobId: null, pickupJobId: null, carriedBy: null, paidOrderId: null, paid: false, inventoryDeducted: false, paidAt: 0 }, over);
      const gA = mk('g_ghost_floor', { state: 'm51', floor: 1, x: 3, y: 4, hadRoom: false, zoneId: null, stayZoneId: null, roomUid: null,
        serviceUid: tuid, serviceZoneId: restz, serviceType: 'restaurant', svcPaid: false, servicesCount: 1, triedZones: [restz], svcOk: [], paid: 0,
        m51: orderBase('g_ghost_floor', { zoneId: restz, tableUid: tuid, phase: 'order', orderId: 'g_ghost_floor#1' }) });
      const gB = mk('g_ghost_notable', { state: 'using', floor: 0, x: 20, y: 4, hadRoom: false, zoneId: null, stayZoneId: null, roomUid: null, timer: 2,
        serviceUid: 'i_ghost_missing', serviceZoneId: restz, serviceType: 'restaurant', svcPaid: true, servicesCount: 1, triedZones: [restz], svcOk: ['restaurant'], paid: 0,
        m51: orderBase('g_ghost_notable', { tableUid: 'i_ghost_missing', zoneId: restz, phase: 'eat', paid: true, paidOrderId: 'g_ghost_notable#1', orderId: 'g_ghost_notable#1', eatT: 2, eatMax: 2 }) });
      const gC = mk('g_ghost_badzone', { state: 'm51', floor: 0, x: 20, y: 4, hadRoom: false, zoneId: null, stayZoneId: null, roomUid: null,
        serviceUid: tuid, serviceZoneId: rzid, serviceType: 'restaurant', svcPaid: false, servicesCount: 1, triedZones: [rzid], svcOk: [], paid: 0,
        m51: orderBase('g_ghost_badzone', { zoneId: rzid, tableUid: tuid, phase: 'order', orderId: 'g_ghost_badzone#1' }) });
      const gD = mk('g_ghost_noorder', { state: 'm51', floor: 0, x: 20, y: 4, hadRoom: false, zoneId: null, stayZoneId: null, roomUid: null, timer: 0,
        serviceUid: tuid, serviceZoneId: restz, serviceType: 'restaurant', svcPaid: false, servicesCount: 1, triedZones: [restz], svcOk: [], paid: 0 });
      delete gD.m51;
      snap.guests = [gA, gB, gC, gD];
      snap.m61.guestFloors = { g_ghost_floor: 1, g_ghost_notable: 0, g_ghost_badzone: 0, g_ghost_noorder: 0 };
      const before = { cash: G.cash, revRest: G.daily.rev.restaurant || 0, served: G.stats.restaurantServed || 0, stock: __HA_M51__.budget().stock, reviewsTotal: G.stats.reviewsTotal || 0 };
      __HA_M612__.resetStats();
      const ok = __HA.restoreSnap(snap);
      G = __HA.G;   /* restoreSnap 은 G 를 새 객체로 교체 */
      const res = __HA_M612__.lastResume();
      const afterRestore = G.guests.map(g => ({ id: g.id, state: g.state, hasM51: !!g.m51, phase: g.m51 ? g.m51.phase : null, floor: g.floor | 0 }));
      __HA.simulateSeconds(0.5);
      __HA.simulateSeconds(1.0);
      const afterTick = G.guests.map(g => ({ id: g.id, state: g.state, hasM51: !!g.m51, phase: g.m51 ? g.m51.phase : null }));
      const remainingGhosts = G.guests.filter(g => (g.m51 && (g.m51.phase === 'order' || g.m51.phase === 'cook' || g.m51.phase === 'ready' || g.m51.phase === 'deliver' || g.m51.phase === 'eat')) || (g.state === 'm51' && !g.m51));
      const dbg = __HA_M51__.debug();
      return { ok, res, afterRestore, afterTick, remainingGhosts: remainingGhosts.map(g => ({ id: g.id, state: g.state, phase: g.m51 ? g.m51.phase : null })),
        before, cash: G.cash, revRest: G.daily.rev.restaurant || 0, served: G.stats.restaurantServed || 0, stock: __HA_M51__.budget().stock, reviewsTotal: G.stats.reviewsTotal || 0,
        dbg, m612: __HA_M612__.stats(), store: __HA_M51__.store(), guestsN: G.guests.length };
    }""", {"tuid": tuid, "rzid": rzid, "restz": restz})
    print('[S3 ghost]', json.dumps({k: r1[k] for k in ('ok', 'res', 'afterRestore', 'afterTick', 'remainingGhosts', 'dbg', 'm612', 'guestsN')}, ensure_ascii=True)[:1200])
    assert_true(r1['ok'] is True and r1['res'] and r1['res']['ghostCleaned'] >= 3, ('S3: 로드 시 유령 3종 정리', r1['res']))
    assert_true(len(r1['remainingGhosts']) == 0, ('S3: 잔존 유령 0', r1['remainingGhosts']))
    assert_true(all(not g['hasM51'] for g in r1['afterTick']), ('S3: 유령 m51 상태 제거', r1['afterTick']))
    assert_true(r1['cash'] == r1['before']['cash'] and r1['revRest'] == r1['before']['revRest'] and r1['served'] == r1['before']['served'], ('S3: 유령 정리 중 결제·매출 0', r1))
    assert_true(r1['stock'] == r1['before']['stock'] and r1['reviewsTotal'] == r1['before']['reviewsTotal'], ('S3: 재고·리뷰 변화 0', r1))
    assert_true(dbg0(r1['dbg'], 'serves') == 0 and dbg0(r1['dbg'], 'payments') == 0 and dbg0(r1['dbg'], 'stockDeducts') == 0, ('S3: 재조리·결제·재고차감 0', r1['dbg']))
    out['ghost'] = {k: r1[k] for k in ('res', 'afterRestore', 'afterTick', 'remainingGhosts', 'dbg', 'm612', 'guestsN')}
    report['S3_ghost_cleanup'] = out
    assert_true(len(errs) == 0, ('S3 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S4 — P0②: 일시정지 1F↔5F 왕복 20회 → 리뷰 0 · 명성 변화 0.00 · 보상 중복 0
# =============================================================================
def scenario_s4_floor_reward(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(1300)
    skip_opening(pg)

    r0 = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} const G = __HA.G;
      G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 500000; G.goals.completed = 2;
      try { __HA_M50__.setLabels(false); } catch (e) {}
      __HA.refreshZones();
      const M = __HA_M61__;
      /* 2F~5F 해금 + 전 층 계단(COM02) 준비 */
      for (const f of [1, 2, 3, 4]) M.unlock(f);
      const findSpot = (f, w, h) => {
        M.switchFloor(f, {force:true});
        for (let y = 1; y < G.rows - 2; y++) for (let x = 1; x < G.cols - 3; x++) {
          let ok = true;
          for (let dy = 0; dy < h && ok; dy++) for (let dx = 0; dx < w; dx++) {
            const t = G.tiles[y+dy] && G.tiles[y+dy][x+dx];
            if (!t || t.wall || t.door || t.floor === 'road' || __HA.itemAt(x+dx, y+dy) || __HA.zoneAt(x+dx, y+dy)) { ok = false; break; }
          }
          if (ok) return {x, y};
        }
        return null;
      };
      for (const f of [0, 1, 2, 3, 4]) { const sp = findSpot(f, 1, 1); const st = __HA.tryPlaceItem('COM02', sp.x, sp.y, 0); if (st) { st.state = 'ready'; st.progress = 1; } }
      /* 5F(floor 4) 에만 식당 · 1F(floor 0) 에만 바 (층 전환 시 완공 판정이 뒤집히는지 검증) */
      M.switchFloor(4, {force:true});
      const sp5 = findSpot(4, 6, 3);
      const zr = __HA.paintZone('restaurant', sp5.x, sp5.y, sp5.x + 5, sp5.y + 2);
      __HA.paintTile(sp5.x + 2, sp5.y - 1, 'door');
      const add = (id, x, y) => { const it = __HA.tryPlaceItem(id, x, y, 0); if (it) { it.state = 'ready'; it.progress = 1; } return it; };
      add('RES03', sp5.x, sp5.y); add('RES01', sp5.x + 3, sp5.y); add('RES01', sp5.x + 4, sp5.y); add('RES01', sp5.x + 5, sp5.y);
      add('RES01', sp5.x + 3, sp5.y + 2); add('RES01', sp5.x + 5, sp5.y + 2);
      M.switchFloor(0, {force:true});
      const spb = { x: 17, y: 3 };
      const zb = __HA.paintZone('bar', spb.x, spb.y, spb.x + 3, spb.y + 2);
      __HA.paintTile(spb.x + 2, spb.y - 1, 'door');
      add('BAR01', spb.x, spb.y); add('BAR02', spb.x + 3, spb.y); add('BAR02', spb.x + 2, spb.y + 1); add('BAR02', spb.x + 3, spb.y + 2);
      for (let i = G.jobs.length - 1; i >= 0; i--) if (G.jobs[i].kind === 'build') G.jobs.splice(i, 1);
      M.switchFloor(0, {force:true});
      M.refreshAll();
      /* 일시정지 (⏸ 버튼 클릭) */
      const pb = document.querySelector('.spd-btn[data-spd="0"]'); if (pb) pb.click();
      try { __HA_M37__.facilityTick(); } catch (e) {}
      const built = { from1F: { rest: __HA_M37__.facBuilt('restaurant'), bar: __HA_M37__.facBuilt('bar') } };
      M.switchFloor(4, {force:true});
      built.from5F = { rest: __HA_M37__.facBuilt('restaurant'), bar: __HA_M37__.facBuilt('bar') };
      M.switchFloor(0, {force:true});
      const g41 = __HA_M61__.zoneById(zr.id); const g0b = __HA_M61__.zoneById(zb.id);
      return { built, zones: { rest5F: g41, bar1F: g0b }, restId: zr.id, barId: zb.id,
        hasM61: __HA_M61__.ready() };
    }""")
    print('[S4 setup]', json.dumps(r0, ensure_ascii=True)[:600])
    assert_true(r0['zones']['rest5F'] and r0['zones']['rest5F']['status'] == 'valid' and r0['zones']['rest5F']['floorId'] == 4, ('S4: 5F 식당 유효', r0['zones']))
    assert_true(r0['zones']['bar1F'] and r0['zones']['bar1F']['status'] == 'valid' and r0['zones']['bar1F']['floorId'] == 0, ('S4: 1F 바 유효', r0['zones']))
    assert_true(r0['built']['from1F']['rest'] is True and r0['built']['from1F']['bar'] is True, ('S4: 1F 에서 봐도 5F 식당·1F 바 완공 = 전체 층 기준', r0['built']))
    assert_true(r0['built']['from5F']['rest'] is True and r0['built']['from5F']['bar'] is True, ('S4: 5F 에서 봐도 전체 기준 동일', r0['built']))

    pg.wait_for_timeout(350)
    r1 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__;
      const gt0 = G.gameTime;
      const snap = () => ({ reviews: G.reviews.length, reviewsTotal: G.stats.reviewsTotal || 0, rep: Object.assign({}, G.rep), cash: G.cash,
        rewards: JSON.parse(JSON.stringify((G.m51 && G.m51.rewardedZones) || {})) });
      const before = snap();
      const seq = [];
      for (let i = 0; i < 20; i++) {
        M.switchFloor(4, { force: true });
        seq.push(M.active());
        M.switchFloor(0, { force: true });
        seq.push(M.active());
      }
      const after = snap();
      return { before, after, trips: seq.length, altOk: seq.every((f, i) => f === (i % 2 === 0 ? 4 : 0)),
        paused: (G.gameTime - gt0) < 0.01, gameTimeDelta: Math.round((G.gameTime - gt0) * 100) / 100,
        m37: (function () { try { return window.__HA_M37__.facilities(); } catch (e) { return null; } })() };
    }""")
    print('[S4 roundtrip]', json.dumps({k: r1[k] for k in ('trips', 'altOk', 'paused', 'gameTimeDelta', 'before', 'after')}, ensure_ascii=True)[:900])
    assert_true(r1['paused'] is True, ('S4: 일시정지 상태(게임시간 변화 0)', r1['gameTimeDelta']))
    assert_true(r1['altOk'] is True and r1['trips'] == 40, ('S4: 1F↔5F 20회 왕복', r1['trips']))
    b0, a0 = r1['before'], r1['after']
    assert_true(a0['reviews'] == b0['reviews'] and a0['reviewsTotal'] == b0['reviewsTotal'], ('S4: 신규 리뷰 0건', [b0, a0]))
    assert_true(a0['rep'] == b0['rep'], ('S4: 명성 변화 0.00', [b0['rep'], a0['rep']]))
    assert_true(a0['cash'] == b0['cash'], ('S4: 보상 중복 0원', [b0['cash'], a0['cash']]))
    assert_true(json.dumps(a0['rewards'], sort_keys=True) == json.dumps(b0['rewards'], sort_keys=True), ('S4: 완공 보상 마커 변화 0', [b0['rewards'], a0['rewards']]))
    assert_true(len([k for k in a0['rewards'] if k.startswith('fac:')]) == 2, ('S4: 완공 마커는 식당·바 2개만', a0['rewards']))

    # ---- 신규 완공 보상은 1회만 + 철거 후 재건도 재보상 0 (pool) ----
    r2 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__;
      M.switchFloor(1, { force: true });
      const sp = { x: 17, y: 3 };
      const mkPool = () => {
        const z = __HA.paintZone('pool', sp.x, sp.y, sp.x + 3, sp.y + 2);
        __HA.paintTile(sp.x + 2, sp.y - 1, 'door');
        const it = __HA.tryPlaceItem('POL01', sp.x, sp.y, 0); if (it) { it.state = 'ready'; it.progress = 1; }
        for (let i = G.jobs.length - 1; i >= 0; i--) if (G.jobs[i].kind === 'build') G.jobs.splice(i, 1);
        M.refreshAll();
        return z;
      };
      const base = { reviewsTotal: G.stats.reviewsTotal || 0, grade: G.rep.grade, built: __HA_M37__.facBuilt('pool') };
      const z = mkPool();
      const valid = z.status;
      __HA_M37__.facilityTick();
      const afterBuild = { reviewsTotal: G.stats.reviewsTotal || 0, grade: G.rep.grade, marker: G.m51.rewardedZones['fac:pool'] || null };
      /* 왕복 20회 — 추가 보상 0 */
      for (let i = 0; i < 20; i++) { M.switchFloor(0, { force: true }); M.switchFloor(1, { force: true }); }
      const afterToggle = { reviewsTotal: G.stats.reviewsTotal || 0, grade: G.rep.grade };
      /* 철거 → 재건 → 다시 보상 없음 */
      __HA.eraseZone(z.id);
      M.refreshAll(); __HA_M37__.facilityTick();
      const afterErase = { built: __HA_M37__.facBuilt('pool'), reviewsTotal: G.stats.reviewsTotal || 0 };
      const z2 = mkPool(); __HA_M37__.facilityTick();
      const afterRebuild = { reviewsTotal: G.stats.reviewsTotal || 0, grade: G.rep.grade, marker: G.m51.rewardedZones['fac:pool'] || null };
      return { base, valid, afterBuild, afterToggle, afterErase, afterRebuild };
    }""")
    print('[S4 reward-once]', json.dumps(r2, ensure_ascii=True)[:700])
    assert_true(r2['valid'] == 'valid', ('S4: 2F 수영장 유효', r2['valid']))
    assert_true(r2['afterBuild']['reviewsTotal'] == r2['base']['reviewsTotal'] + 2, ('S4: 최초 완공 보상 리뷰 +2 (1회)', r2))
    assert_true(r2['afterToggle']['reviewsTotal'] == r2['afterBuild']['reviewsTotal'] and r2['afterToggle']['grade'] == r2['afterBuild']['grade'], ('S4: 20회 왕복에도 추가 보상 0', r2))
    assert_true(r2['afterErase']['built'] is False, ('S4: 철거 후 미완공', r2['afterErase']))
    assert_true(r2['afterRebuild']['reviewsTotal'] == r2['afterBuild']['reviewsTotal'] and r2['afterRebuild']['grade'] == r2['afterBuild']['grade'], ('S4: 철거 후 재건에도 재보상 0', r2))
    out.update({'roundtrip': {k: r1[k] for k in ('trips', 'paused', 'gameTimeDelta', 'before', 'after')}, 'rewardOnce': r2})
    report['S4_floor_reward'] = out
    assert_true(len(errs) == 0, ('S4 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S5 — P1③ 층간 바 유료 서비스 1회 결제 · 경로 재계산 억제
# =============================================================================
def scenario_s5_bar_path(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(1300)
    skip_opening(pg)

    r0 = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} const G = __HA.G;
      G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 500000; G.goals.completed = 2;
      try { __HA_M50__.setLabels(false); } catch (e) {}
      __HA.refreshZones();
      const M = __HA_M61__; M.unlock(1);
      const findSpot = (f, w, h) => {
        M.switchFloor(f, {force:true});
        for (let y = 1; y < G.rows - 2; y++) for (let x = 1; x < G.cols - 3; x++) {
          let ok = true;
          for (let dy = 0; dy < h && ok; dy++) for (let dx = 0; dx < w; dx++) {
            const t = G.tiles[y+dy] && G.tiles[y+dy][x+dx];
            if (!t || t.wall || t.door || t.floor === 'road' || __HA.itemAt(x+dx, y+dy) || __HA.zoneAt(x+dx, y+dy)) { ok = false; break; }
          }
          if (ok) return {x, y};
        }
        return null;
      };
      /* 계단(COM02) 1F·2F — 1초에 1칸씩 올라가는 3초/층 계단 */
      for (const f of [0, 1]) { const sp = findSpot(f, 1, 1); const st = __HA.tryPlaceItem('COM02', sp.x, sp.y, 0); if (st) { st.state = 'ready'; st.progress = 1; } }
      const add = (id, x, y) => { const it = __HA.tryPlaceItem(id, x, y, 0); if (it) { it.state = 'ready'; it.progress = 1; } return it; };
      /* 1F 바(유일한 서비스 시설) */
      M.switchFloor(0, {force:true});
      const zb = __HA.paintZone('bar', 17, 3, 20, 5);
      __HA.paintTile(19, 2, 'door');
      add('BAR01', 17, 3); add('BAR02', 20, 3); add('BAR02', 19, 4); add('BAR02', 20, 5);
      /* 2F 객실(2F 로비? 없음 — 객실만) + 기존 1F 고시원 방 제거 → 손님이 2F 방에만 투숙 */
      for (const z of G.zones.slice()) if (z.type === 'room') __HA.eraseZone(z.id);
      M.switchFloor(1, {force:true});
      const sp2 = findSpot(1, 4, 3);
      const zr = __HA.paintZone('room', sp2.x, sp2.y, sp2.x + 3, sp2.y + 2);
      __HA.paintTile(sp2.x + 1, sp2.y - 1, 'door');
      add('bed_001', sp2.x, sp2.y);
      for (let i = G.jobs.length - 1; i >= 0; i--) if (G.jobs[i].kind === 'build') G.jobs.splice(i, 1);
      M.switchFloor(0, {force:true});
      M.refreshAll();
      __HA.hireStaff('server');
      for (const s of G.staff) { if (!s.stats) s.stats = { cook: 20, kind: 30, clean: 30, repair: 20, manage: 20 }; s.appliedLv = 1 + Math.floor((s.xp || 0) / 40); s.stats.kind = 60; }
      const barInfo = M.zoneById(zb.id), roomInfo = M.zoneById(zr.id);
      return { bar: barInfo, room: roomInfo, roomId: zr.id, barId: zb.id, freeRooms: (function () { try { return __HA_M602__.freeRoomsLen(); } catch (e) { return -1; } })(), staff: G.staff.map(s => s.role) };
    }""")
    print('[S5 setup]', json.dumps(r0, ensure_ascii=True)[:500])
    assert_true(r0['bar'] and r0['bar']['status'] == 'valid' and r0['bar']['floorId'] == 0, ('S5: 1F 바 유효', r0['bar']))
    assert_true(r0['room'] and r0['room']['status'] == 'valid' and r0['room']['floorId'] == 1, ('S5: 2F 객실 유효', r0['room']))
    assert_true('server' in r0['staff'], ('S5: 서버 고용', r0['staff']))

    r1 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__;
      let trip = null, steps = 0;
      for (let round = 0; round < 14 && !trip; round++) {
        G.spawnT = 0.3;
        for (let i = 0; i < 1200 && !trip; i++) {
          __HA.simulateSeconds(0.25); steps++;
          if (G.spawnT > 1.2) G.spawnT = 0.3;
          for (const g of G.guests) {
            if (g.kind && g.kind.ar) g.kind.ar.arch = 'music';   /* M6.2: 결정적 바 이용 (바 확률 0.30→0.70) */
            if (g.state === 'inRoom' && g.timer > 0.2) g.timer = 0.1;
            if (g.state === 'toService' && g.serviceType === 'bar' && g.floor === 1) { trip = g; break; }
          }
          if (!trip) {
            /* 서비스 확률 실패로 나가려는 손님 정리 */
            for (let j = G.guests.length - 1; j >= 0; j--) { const gg = G.guests[j]; if (gg.state === 'toExit' && gg.floor === 1 && !gg.serviceUid) { /* keep walking out */ } }
          }
        }
      }
      if (!trip) return { ok: false, steps, guests: G.guests.length, modes: G.guests.map(g => g.state + ':' + (g.serviceType || '-') + '@' + (g.floor | 0)).slice(0, 10) };
      /* 경로 재계산 억제 계수 측정 시작 (2F → 1F 바 이동) — 서버는 바 근처에서 대기(대기시간 9초 내 응대) · 다른 손님 제거(매출 격리) */
      const gid = trip.id;
      for (const s of G.staff) if (s.role === 'server') { s.x = 16; s.y = 3; s.path = []; s.jobId = null; s.state = 'idle'; }
      for (let j = G.guests.length - 1; j >= 0; j--) if (G.guests[j].id !== gid) G.guests.splice(j, 1);
      G.spawnT = 99999;
      window.__HA_M611__.resetStats();
      let t = 0, paidAt = null, maxReuse = 0, maxRecompute = 0, left = false;
      const rev0 = { served: G.stats.barServed || 0, barServed: G.stats.barServed || 0 };
      let prevBar = G.daily.rev.bar || 0, barPaidTotal = 0;
      for (let i = 0; i < 2000; i++) {
        __HA.simulateSeconds(0.25); steps++; t += 0.25; G.spawnT = 99999;
        const curBar = G.daily.rev.bar || 0;
        barPaidTotal += (curBar >= prevBar) ? (curBar - prevBar) : curBar;   /* 일일 정산으로 daily.rev 가 리셋돼도 누적 합산 */
        prevBar = curBar;
        const g = G.guests.find(x => x.id === gid);
        if (!g) { left = true; break; }
        const st = window.__HA_M611__.stats();
        if (st.pathReused > maxReuse) maxReuse = st.pathReused;
        if (st.pathRecomputed > maxRecompute) maxRecompute = st.pathRecomputed;
        if (g.state === 'using' && g.svcPaid && !paidAt) {
          paidAt = { cash: G.cash, barPaidTotal: Math.round(barPaidTotal * 100) / 100, barServed: G.stats.barServed || 0, paid: g.paid, svcOk: (g.svcOk || []).slice(), floor: g.floor | 0,
            statsAtPay: st, timer: g.timer, svcUid: g.serviceUid, zoneId: g.serviceZoneId, svcPaid: g.svcPaid };
        }
      }
      const stEnd = window.__HA_M611__.stats();
      return { ok: true, gid, paidAt, maxReuse, maxRecompute, stEnd, rev0, left,
        barPaidTotal: Math.round(barPaidTotal * 100) / 100, barServed: G.stats.barServed || 0, cash: G.cash, steps, t: Math.round(t * 10) / 10,
        dbg: __HA_M51__.debug(), guests: G.guests.map(g => ({ id: g.id, state: g.state, floor: g.floor | 0, svc: g.serviceType || null })) };
    }""")
    print('[S5 trip]', json.dumps(r1, ensure_ascii=True)[:1000])
    assert_true(r1['ok'] is True, ('S5: 2F 손님이 1F 바로 향함', r1))
    pa = r1['paidAt']
    assert_true(pa is not None, ('S5: 바 유료 서비스 결제 발생', r1))
    assert_true(pa['barPaidTotal'] > 0, ('S5: 바 매출 1회 발생', [r1['rev0'], pa]))
    assert_true(pa['barServed'] == r1['rev0']['served'] + 1, ('S5: barServed +1 (1회 결제)', [r1['rev0'], pa]))
    assert_true(abs(r1['barPaidTotal'] - pa['barPaidTotal']) < 0.001, ('S5: 이용 종료/퇴실까지 추가 결제 0', [pa['barPaidTotal'], r1['barPaidTotal']]))
    assert_true(r1['barServed'] == pa['barServed'], ('S5: 퇴실까지 바 결제 총 1회 유지(이중 결제 0)', [pa['barServed'], r1['barServed']]))
    assert_true(pa['svcOk'].count('bar') == 1, ('S5: svcOk bar 1회', pa['svcOk']))
    assert_true(pa['floor'] == 0 and pa['zoneId'] == r0['barId'], ('S5: 1F 바에서 결제(도착층 일치)', pa))
    assert_true(r1['maxReuse'] >= 10 and r1['maxReuse'] > r1['maxRecompute'] * 5, ('S5: 층간 이동 중 경로 재사용(pathReused >> pathRecomputed)', [r1['maxReuse'], r1['maxRecompute']]))
    assert_true(r1['maxRecompute'] <= 5, ('S5: 매 틱 재계산 억제(재계산 <= 5회)', r1['maxRecompute']))
    out['trip'] = {k: r1[k] for k in ('gid', 'paidAt', 'maxReuse', 'maxRecompute', 'stEnd', 'rev0', 'barPaidTotal', 'barServed', 'steps', 't', 'left')}
    report['S5_bar_path'] = out
    assert_true(len(errs) == 0, ('S5 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S6 — 컴팩트 층 레일 1버튼 탭 → 층 목록 팝오버 · 전환 + "2층 여는 비용" 캡처
# =============================================================================
def scenario_s6_rail(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 369}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(1300)
    skip_opening(pg)

    r0 = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} const G = __HA.G;
      G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 200000; G.goals.completed = 2;
      try { __HA_M50__.setLabels(false); } catch (e) {}
      __HA.refreshZones();
      const M = __HA_M61__;
      M.switchFloor(0, { force: true });
      /* '2층 여는 비용' 잠금 카드 캡처 */
      M.showFloorCard(1);
      const el = document.getElementById('m61FloorModal');
      const cost = el.querySelector('.m61-fm-cost');
      const cs = cost ? getComputedStyle(cost) : null;
      const card = { mode: el.getAttribute('data-mode'), text: el.textContent.replace(/\\s+/g, ' ').trim(), fontSize: cs ? parseFloat(cs.fontSize) : 0, hasNew: (el.textContent || '').indexOf('2층 여는 비용') !== -1, hasOld: (el.textContent || '').indexOf('도전 비용') !== -1 };
      return { card };
    }""")
    print('[S6 cost card]', json.dumps(r0, ensure_ascii=True)[:500])
    assert_true(r0['card']['hasNew'] and not r0['card']['hasOld'], ('S6: "2층 여는 비용" 문구', r0['card']))
    assert_true(r0['card']['fontSize'] >= 12.0, ('S6: 비용 글자 크기 >= 12px', r0['card']))
    pg.wait_for_timeout(250)
    pg.screenshot(path=str(SHOTS / '_m612_cost.png'))

    r1 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__;
      M.closeModal();
      M.unlock(1); M.unlock(2);
      M.switchFloor(0, { force: true });
      return { active: M.active(), unlocked: M.__M.floors.map(f => !!f.unlocked) };
    }""")
    pg.wait_for_timeout(500)

    def rail_state():
        return pg.evaluate("""() => {
          const rail = document.getElementById('m61FloorRail');
          const btns = Array.from(rail.querySelectorAll('[data-m61floor]')).map(b => { const r = b.getBoundingClientRect(); const cs = getComputedStyle(b); return { f: parseInt(b.getAttribute('data-m61floor'), 10), cls: b.className, vis: cs.display !== 'none' && r.width > 1, x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), cx: Math.round(r.left + r.width / 2), cy: Math.round(r.top + r.height / 2) }; });
          const vis = btns.filter(b => b.vis);
          const modal = document.getElementById('m61FloorModal');
          return { cls: rail.className, vis, active: __HA_M61__.active(), modal: { exists: !!modal, hidden: modal ? !!modal.hidden : true, mode: modal ? modal.getAttribute('data-mode') : null,
            rows: modal ? Array.from(modal.querySelectorAll('[data-m61pick]')).map(b => ({ f: parseInt(b.getAttribute('data-m61pick'), 10), text: (b.textContent || '').replace(/\\s+/g, ' ').trim(), rect: (function () { const r = b.getBoundingClientRect(); return { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), cx: Math.round(r.left + r.width / 2), cy: Math.round(r.top + r.height / 2) }; })() })) : [] } };
        }""")

    st = rail_state()
    print('[S6 rail]', json.dumps({'cls': st['cls'], 'vis': st['vis'], 'modal': st['modal']['hidden']}, ensure_ascii=True)[:500])
    assert_true('c3' in st['cls'], ('S6: 384×369 짧은 화면 → 컴팩트 레일(c3)', st['cls']))
    assert_true(len(st['vis']) == 1 and st['vis'][0]['w'] >= 44 and st['vis'][0]['h'] >= 44, ('S6: 현재 층 1버튼 44px 이상', st['vis']))
    btn = st['vis'][0]
    assert_true(btn['f'] == 0, ('S6: 현재 층(1F) 1버튼 표시', btn))

    # 실제 탭: mouse click on the single compact rail button
    pg.mouse.click(btn['cx'], btn['cy'])
    pg.wait_for_timeout(350)
    st2 = rail_state()
    print('[S6 after tap]', json.dumps({'modal': {'hidden': st2['modal']['hidden'], 'mode': st2['modal']['mode'], 'rows': [r['text'] for r in st2['modal']['rows']]}}, ensure_ascii=True)[:500])
    assert_true(st2['modal']['hidden'] is False and st2['modal']['mode'] == 'list', ('S6: 컴팩트 레일 1버튼 탭 → 층 목록 팝오버 열림', st2['modal']))
    assert_true(len(st2['modal']['rows']) == 5, ('S6: 층 목록 5개 행', st2['modal']['rows']))
    pg.screenshot(path=str(SHOTS / '_m612_floorlist.png'))

    # 탭으로 2층 전환
    row2 = next(r for r in st2['modal']['rows'] if r['f'] == 1)
    pg.mouse.click(row2['rect']['cx'], row2['rect']['cy'])
    pg.wait_for_timeout(500)
    st3 = rail_state()
    print('[S6 after pick]', json.dumps({'active': st3['active'], 'modalHidden': st3['modal']['hidden'], 'cls': st3['cls'], 'visF': [b['f'] for b in st3['vis']]}, ensure_ascii=True)[:400])
    assert_true(st3['active'] == 1, ('S6: 층 목록에서 2F 탭 → 전환 성공', st3['active']))
    assert_true(st3['modal']['hidden'] is True, ('S6: 전환 후 팝오버 닫힘', st3['modal']))
    if len(st3['vis']) == 1:
        assert_true(st3['vis'][0]['f'] == 1 and st3['vis'][0]['w'] >= 44 and st3['vis'][0]['h'] >= 44, ('S6: 컴팩트 레일 버튼이 2F 로 갱신', st3['vis']))
    pg.screenshot(path=str(SHOTS / '_m612_floorlist_2f.png'))
    # 1F 로 돌아오면 컴팩트 레일 1버튼이 다시 보이고 현재 층 표시
    pg.evaluate("() => { __HA_M61__.switchFloor(0, { force: true }); }")
    pg.wait_for_timeout(400)
    st4 = rail_state()
    assert_true('c3' in st4['cls'] and len(st4['vis']) == 1 and st4['vis'][0]['f'] == 0 and st4['vis'][0]['w'] >= 44, ('S6: 1F 복귀 시 컴팩트 레일 1버튼(44px)', st4))

    p1 = compose([str(SHOTS / '_m612_cost.png'), str(SHOTS / '_m612_floorlist.png')],
                 'M6.1.2 — "2층 여는 비용" + 컴팩트 레일 층 목록 (384×369)',
                 '잠금 카드 12.5px · 짧은 화면은 현재 층 1버튼(44px) → 탭 시 5층 목록',
                 ['"2층 여는 비용" 잠금 카드', '컴팩트 레일 탭 → 층 목록 열림'],
                 '카드 %.1fpx · 레일 %d×%d · 목록 5행 · 2F 전환 OK' % (r0['card']['fontSize'], btn['w'], btn['h']),
                 str(SHOTS / 'm612_floor_unlock_cost_and_list.png'))
    out = {'card': r0['card'], 'railCls': st['cls'], 'compactBtn': btn, 'listOpened': not st2['modal']['hidden'], 'listRows': len(st2['modal']['rows']),
           'switchedTo': st3['active'], 'shot': p1}
    report['S6_compact_rail'] = out
    assert_true(len(errs) == 0, ('S6 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S7 — 뮤즈 #486: 팁 합산(1.2초/같은 구역) + 동시 <=3 · 토스트 최대 2줄
# =============================================================================
def scenario_s7_tips_toast(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(1300)
    skip_opening(pg)

    pg.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} const G = __HA.G;
      G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 200000; G.goals.completed = 2;
      try { __HA_M50__.setLabels(false); } catch (e) {}
      __HA.refreshZones();
      const pb = document.querySelector('.spd-btn[data-spd="0"]'); if (pb) pb.click();   /* 일시정지 */
      try { __HA_M612__.resetStats(); } catch (e) {}
      try { const t = document.getElementById('toast'); if (t) t.classList.remove('show'); } catch (e) {}
      try { if (window.__HA_VIEW3D__ && __HA_VIEW3D__.focusTile) __HA_VIEW3D__.focusTile(9, 8, 5.0); } catch (e) {}
      window.__T = 48;
    }""")
    pg.wait_for_timeout(300)

    # 1) 같은 구역/1.2초 합산
    r1 = pg.evaluate("""() => {
      const T = window.__T; const x = 9.5 * T, y = 8 * T;
      for (let i = 0; i < 4; i++) __HA_M612__.addFloat(x, y, '팁 +3원', '#2f9e7f');
      return { tip: __HA_M612__.tipState(), floats: __HA_M612__.floats().filter(f => f.text.indexOf('팁') === 0).map(f => f.text) };
    }""")
    print('[S7 group]', json.dumps(r1, ensure_ascii=True)[:500])
    assert_true(r1['tip']['active'] == 1 and r1['tip']['tipFloats'] == 1, ('S7: 같은 구역 1.2초 내 팁 1개로 합산', r1))
    # M6.5.x — 미세 팁 5원 단위 합산으로 표시 그룹핑이 바뀌어 횟수는 2~4 사이(금액 합 12원·merged 표시만 고정 확인)
    assert_true(r1['tip']['last']['text'] == '팁 +12원' and r1['tip']['last']['merged'] is True and r1['tip']['last']['count'] >= 2 and r1['tip']['last']['total'] == 12, ('S7: 합산 텍스트 "팁 +12원"', r1['tip']['last']))
    assert_true(r1['floats'] == ['팁 +12원'], ('S7: floats 텍스트도 합산', r1['floats']))

    # 2) 동시 표시 상한 3 (먼 6곳에 팁 → 최대 3개, 금액 유실 0)
    r2 = pg.evaluate("""() => {
      const T = window.__T;
      const pts = [[3,3],[15,3],[4,6],[15,7],[6,11],[12,11]];
      let sum = 0;
      for (const p of pts) { __HA_M612__.addFloat((p[0] + 0.5) * T, p[1] * T, '팁 +2원', '#2f9e7f'); sum += 2; }
      const ts = __HA_M612__.tipState();
      const entriesTotal = ts.entries.reduce((a, e) => a + e.total, 0);
      return { ts, sum, entriesTotal, floats: __HA_M612__.floats().filter(f => f.text.indexOf('팁') === 0).map(f => f.text), stats: __HA_M612__.stats() };
    }""")
    print('[S7 cap]', json.dumps({'active': r2['ts']['active'], 'tipFloats': r2['ts']['tipFloats'], 'max': r2['ts']['maxSimultaneous'], 'floats': r2['floats'], 'stats': r2['stats']}, ensure_ascii=True)[:600])
    assert_true(r2['ts']['active'] <= 3 and r2['ts']['tipFloats'] <= 3, ('S7: 팁 플로팅 동시 표시 <= 3', r2['ts']))
    assert_true(r2['ts']['maxSimultaneous'] <= 3, ('S7: 최대 동시 표시 계수 <= 3', r2['ts']['maxSimultaneous']))
    assert_true(abs(r2['entriesTotal'] - (12 + r2['sum'])) < 1e-6 and r2['ts']['totalValue'] == 12 + r2['sum'], ('S7: 합산 금액 유실 0', [r2['entriesTotal'], r2['ts']['totalValue'], r2['sum']]))
    out['tips'] = {'grouped': r1['tip'], 'cap': {'active': r2['ts']['active'], 'maxSimultaneous': r2['ts']['maxSimultaneous'], 'floats': r2['floats'], 'totalValue': r2['ts']['totalValue']}}

    # 스크린샷 A: 팁 합산 + 2줄 토스트 (기존 플로팅이 사라진 뒤 새로 합산)
    pg.wait_for_timeout(1750)
    pg.evaluate("""() => {
      const T = window.__T;
      for (let i = 0; i < 4; i++) __HA_M612__.addFloat((9.5) * T, 8 * T, '팁 +3원', '#2f9e7f');
      for (let i = 0; i < 3; i++) __HA_M612__.addFloat((6.5) * T, 10.5 * T, '팁 +3원', '#2f9e7f');
      __HA_M612__.showToast('🍽️ 식당 완성! 불만 리뷰 2건 → 칭찬 전환');
      __HA_M612__.showToast('💰 팁 +12원 합산 · 토스트 최대 2줄');
    }""")
    pg.wait_for_timeout(140)
    pg.screenshot(path=str(SHOTS / '_m612_tip_a.png'))
    pg.wait_for_timeout(1700)

    # 3) 토스트 최대 2줄 · 오래된 것 즉시 제거 · 중복 병합
    r3 = pg.evaluate("""() => {
      const t = document.getElementById('toast'); if (t) { t.classList.remove('show'); t.innerHTML = ''; }
      __HA_M612__.forceToastPrune();
      __HA_M612__.showToast('🥇 첫 번째 토스트');
      __HA_M612__.showToast('🥈 두 번째 토스트');
      __HA_M612__.showToast('🥉 세 번째 토스트');
      const st1 = __HA_M612__.toastState();
      const dom = Array.from(document.querySelectorAll('#toast .m612-toast-line')).map(d => ({ text: d.textContent, ws: getComputedStyle(d).whiteSpace, h: Math.round(d.getBoundingClientRect().height), cut: Math.max(0, d.scrollWidth - d.clientWidth) }));
      __HA_M612__.showToast('🥉 세 번째 토스트');   /* 중복 → 병합 */
      const st2 = __HA_M612__.toastState();
      return { st1, dom, st2, stats: __HA_M612__.stats() };
    }""")
    print('[S7 toast]', json.dumps({'dom': r3['dom'], 'st1_lines': r3['st1']['lines'], 'st1_domLines': r3['st1']['domLines'], 'dropped': r3['st1']['stats'], 'st2_lines': r3['st2']['lines'], 'st2_merged': r3['st2']['stats']['merged']}, ensure_ascii=True)[:800])
    assert_true(r3['st1']['domLines'] == 2 and len(r3['st1']['lines']) == 2, ('S7: 토스트 최대 2줄', r3['st1']))
    assert_true([l['text'] for l in r3['st1']['lines']] == ['🥈 두 번째 토스트', '🥉 세 번째 토스트'], ('S7: 3번째 도착 시 오래된 것 즉시 제거', r3['st1']['lines']))
    assert_true(r3['st1']['stats']['droppedOldest'] >= 1 and r3['st1']['stats']['maxLines'] <= 2, ('S7: droppedOldest >= 1 · 최대 2줄', r3['st1']['stats']))
    assert_true(all(d['ws'] != 'nowrap' and d['cut'] == 0 for d in r3['dom']), ('S7: 토스트 문구 잘림 0 (스택 2줄 유지)', r3['dom']))
    assert_true(r3['st2']['stats']['merged'] >= r3['st1']['stats']['merged'] + 1 and len(r3['st2']['lines']) == 2, ('S7: 중복 토스트 병합', r3['st2']['stats']))
    pg.wait_for_timeout(150)
    pg.screenshot(path=str(SHOTS / '_m612_tip_b.png'))

    # 4) 2초 후 자동 사라짐 (그 사이 다른 내부 토스트가 새로 떠도 테스트 3줄은 모두 사라져야 함)
    pg.wait_for_timeout(2250)
    r4 = pg.evaluate("() => __HA_M612__.toastState()")
    print('[S7 toast after 2.3s]', json.dumps({'showing': r4['showing'], 'count': r4['count'], 'domLines': r4['domLines'], 'text': r4.get('text')}, ensure_ascii=True))
    left_test = [l for l in r4['lines'] if ('첫 번째' in l['text'] or '두 번째' in l['text'] or '세 번째' in l['text'])]
    assert_true(len(left_test) == 0, ('S7: 2초 후 테스트 토스트 자동 사라짐', r4))
    assert_true(r4['domLines'] <= 2 and r4['count'] <= 2, ('S7: 자동 사라짐 후에도 최대 2줄', r4))

    p1 = compose([str(SHOTS / '_m612_tip_a.png'), str(SHOTS / '_m612_tip_b.png')],
                 'M6.1.2 — 팁 합산("팁 +12원") · 토스트 2줄 스택 (384×824)',
                 '같은 구역/1.2초 합산 · 동시 3개 · 오래된 토스트 줄 즉시 제거',
                 ['팁 합산 + 2줄 토스트', '3번째 토스트 → 오래된 줄 제거 · 2줄 유지'],
                 '팁 active %d(<=3) · max %d · "팁 +12원" · 토스트 %d줄(<=2)' % (r2['ts']['active'], r2['ts']['maxSimultaneous'], r3['st1']['domLines']),
                 str(SHOTS / 'm612_tip_grouped_and_clean.png'))
    out['toast'] = {'lines': r3['st1']['lines'], 'domLines': r3['st1']['domLines'], 'droppedOldest': r3['st1']['stats']['droppedOldest'], 'merged': r3['st2']['stats']['merged'], 'autoHide': len(left_test) == 0}
    out['shot'] = p1
    report['S7_tips_toast'] = out
    assert_true(len(errs) == 0, ('S7 errs', errs[:5]))
    ctx.close()


def main():
    only = None
    for a in sys.argv[1:]:
        if a.startswith('--only'):
            only = a.split('=')[1] if '=' in a else None
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(SHOTS, exist_ok=True)
    rp = DATA / 'm612_report.json'
    report = {'build': BUILD, 'title': 'M6.1.2 재결제·리뷰복사 P0 2건 + 팁합산·바 최적화 QA'}
    if only in (None, 'static'):
        run_static(report)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        try:
            if only in (None, 's2'):
                scenario_s2_paid_reload(b, URL, report)
            if only in (None, 's3'):
                scenario_s3_ghost(b, URL, report)
            if only in (None, 's4'):
                scenario_s4_floor_reward(b, URL, report)
            if only in (None, 's5'):
                scenario_s5_bar_path(b, URL, report)
            if only in (None, 's6'):
                scenario_s6_rail(b, URL, report)
            if only in (None, 's7'):
                scenario_s7_tips_toast(b, URL, report)
        finally:
            b.close()
    srv.shutdown()
    rp.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    if only is None:
        print('\n[ALL PASS] M6.1.2 QA — report:', str(rp))
    else:
        print('\n[PASS] M6.1.2 QA (%s)' % only)


if __name__ == '__main__':
    main()
