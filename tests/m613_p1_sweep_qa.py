#!/usr/bin/env python3
"""M6.1.3 QA — 잔여 P1 4건 마감 (GPT #490 · 뮤즈 #489) + 바 실제 결제 QA

  S1 정적 검사 (BUILD=M6.2.2 · m613_fixes.js · __HA_M613__ · 문서)
  S2 [A · GPT #490 P1] 전층 식자재: 1F 식당만 있어도 5F 체재 중 날짜 전환 → 정확히 1회 구매·충원
        · 같은 날 1F/5F 중복 호출 0 · 다음 날 1회 더 · 반대(5F 식당 + 1F 체재)도 1회 (중복 차감 0)
  S3 [B · 뮤즈 #489 ①] guest/job 배열 순서를 뒤집고 미지 kindId 손님을 끼운 스냅샷 복원 →
        id 기준 각자 m51 주문·job 모드 정확 보존 + 참조 공유 0 (깊은 복사)
  S4 [C · 뮤즈 #489 ②] paidOrderIds/deductedOrderIds 500건 주입 → 400건 이하 자동 정리
        (진행 중 주문 ID 는 최고령이어도 보존 · 최근 항목 유지 · 마킹 시점에도 정리)
  S5 [D · 뮤즈 #489 ③] 같은 세션에서 구 세이브(snap.m51 없음) 로드 → 이전 G.m51 잔존 0건
        (+ 로드 후 기완공 시설은 baseline:true 기준선만 · 재보상 리뷰 0)
  S6 [E] 5F→1F 바 실제 유료 결제(1회)·식자재 재고 불변·팁 1회 완결 · 같은 층(1F) 바 동일 ·
        cook 단계 저장→완전 재로드 후 이어서 조리·1회 결제·재고 중복 차감 0 + 스크린샷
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
BUILD = 'M6.1.3'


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


# 공통 JS 헬퍼: 빈 자리 찾기 + 식당/바/객실 짓기
HELPERS_JS = """
      const findSpot = (f, w, h) => {
        __HA_M61__.switchFloor(f, {force:true});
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
      const addR = (id, x, y) => { const it = __HA.tryPlaceItem(id, x, y, 0); if (it) { it.state = 'ready'; it.progress = 1; } return it; };
      const buildRest = (f, sp) => {
        __HA_M61__.switchFloor(f, {force:true});
        const z = __HA.paintZone('restaurant', sp.x, sp.y, sp.x + 5, sp.y + 2);
        __HA.paintTile(sp.x + 2, sp.y - 1, 'door');
        addR('RES03', sp.x, sp.y); addR('RES01', sp.x + 3, sp.y); addR('RES01', sp.x + 4, sp.y); addR('RES01', sp.x + 5, sp.y);
        addR('RES01', sp.x + 3, sp.y + 2); addR('RES01', sp.x + 4, sp.y + 2); addR('RES07', sp.x + 5, sp.y + 2);
        for (let i = G.jobs.length - 1; i >= 0; i--) if (G.jobs[i].kind === 'build') G.jobs.splice(i, 1);
        __HA.refreshZones();
        return z;
      };
"""


# =============================================================================
# S1 — 정적 검사
# =============================================================================
def run_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    m51 = (PROJ / 'm2_parts' / 'm51_extras.js').read_text(encoding='utf-8')
    m612 = (PROJ / 'm2_parts' / 'm612_fixes.js').read_text(encoding='utf-8')
    m613 = (PROJ / 'm2_parts' / 'm613_fixes.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes = PROJ / 'M6_1_3_NOTES.md'
    qa = PROJ / 'tests' / 'm613_p1_sweep_qa.py'
    st = {
        'build_tag': 'BUILD=M6.5.3' in html and 'data-build-end="M6.5.3"' in html,
        'diag_build': "build: 'M6.5.3'" in html and "copyVersion = 'M6.5.3'" in html,
        'm613_part_in_html': 'window.__HA_M613__ = {' in html and "build: 'M6.5.3'" in m613,
        'm613_no_external': ('http://' not in m613) and ('https://' not in m613),
        'm51_allfloors': all(s in m51 for s in ['m51AnyRestaurantBuilt', '__HA_M61__.__M.floors', 'stockBuyDay', 'm51OnNewDay']),
        'm51_allfloors_body': ('floors = window.__HA_M61__.__M.floors' in m51.split('function m51AnyRestaurantBuilt')[1].split('var M51_STOCK_BUY_DAY_KEEP')[0]),
        'm51_mark_cap': all(s in m51 for s in ['M51_ORDER_MARK_CAP = 400', 'm51CapMarkMap', 'm51ActiveOrderIds', 'protectedIds[key]']),
        'm51_cap_on_mark': m51.count('> M51_ORDER_MARK_CAP) m51CapMarks()') >= 2,
        'm612_id_map': all(s in m612 for s in ['sgById', 'sjById', 'sgR', 'sjR', 'm612Json(g.m51)', 'm612Json(sgr2.m51)']),
        'm613_legacy_reset': all(s in m613 for s in ['legacyResets', 'm613EmptyStore', 'stockBuyDay: {}', 'hasSnapM51', 'capMarks']),
        'm613_no_legacy_full': 'm613Json' in m613 and 'normalizeStore' in m613,
        'notes_exists': notes.exists() and 'M6.1.3' in notes.read_text(encoding='utf-8'),
        'notes_baseline': notes.exists() and 'baseline' in notes.read_text(encoding='utf-8'),
        'roadmap_m613': ('BUILD=M6.5.3' in roadmap or 'BUILD=M6.2.3' in roadmap) and 'M6.2.3' in roadmap,
        'readme_m613': ('BUILD=M6.5.3' in readme or 'BUILD=M6.2.3' in readme) and 'M6.2.3' in readme and 'tests/m613_p1_sweep_qa.py' in readme,
        'readme_clean': ('backup/' not in readme and 'user_saved_values' not in readme and '@gmail' not in readme),
        'qa_exists': qa.exists(),
    }
    report['static'] = st
    print('[static]', json.dumps(st, ensure_ascii=False))
    assert_true(all(st.values()), ('static fail', {k: v for k, v in st.items() if not v}))


# =============================================================================
# S2 — [A] 전층 식자재 (1F/5F 날짜 전환 정확히 1회)
# =============================================================================
def scenario_s2_stock_allfloors(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(1300)
    skip_opening(pg)

    r0 = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); const G = __HA.G;
      G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 500000; G.goals.completed = 2;
      try { __HA_M50__.setLabels(false); } catch (e) {}
      try { __HA_M51__.resetAll(); } catch (e) {}
      __HA.refreshZones();
      const M = __HA_M61__;
      for (const f of [1, 2, 3, 4]) M.unlock(f, {force:true});
      """ + HELPERS_JS + """
      /* 계단(COM02) 전 층 — 5F 식당 방문 연결 확보 */
      for (const f of [0, 1, 2, 3, 4]) { const sps = findSpot(f, 1, 1); const st = __HA.tryPlaceItem('COM02', sps.x, sps.y, 0); if (st) { st.state = 'ready'; st.progress = 1; } }
      M.switchFloor(0, {force:true});
      const sp0 = findSpot(0, 6, 3) || { x: 17, y: 3 };
      const z0 = buildRest(0, sp0);
      M.switchFloor(4, {force:true});
      M.refreshAll();
      const bud = __HA_M51__.budget();
      return { active: M.active(), z0: M.zoneById(z0.id), anyRestFrom5F: __HA_M51__.anyRestaurantBuilt(),
        budget: bud, day: G.day, stockBuyDay: __HA_M51__.stockBuyDay() };
    }""")
    print('[S2 setup]', json.dumps(r0, ensure_ascii=True)[:500])
    assert_true(r0['active'] == 4 and r0['z0'] and r0['z0']['status'] == 'valid' and r0['z0']['floorId'] == 0, ('S2: 1F 식당 완공·5F 체재 준비', r0))
    assert_true(r0['anyRestFrom5F'] is True, ('S2: 5F 에서 봐도 1F 식당 완공 = 전층 판정', r0))
    base_stock = r0['budget']['stock']; cap = 36

    # 1) 5F 에서 날짜 전환 → 정확히 1회 구매·충원
    r1 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__;
      const b0 = __HA_M51__.budget();
      const before = { day: G.day, stock: b0.stock, totalSpent: b0.totalSpent, active: M.active() };
      G.gameTime = G.day * 120 - 0.4;
      __HA.simulateSeconds(0.9);
      const b1 = __HA_M51__.budget();
      return { before, day: G.day, stock: b1.stock, totalSpent: b1.totalSpent, lastCost: b1.lastCost, lastDay: b1.lastDay,
        lastBudget: __HA_M51__.debug().lastBudget, stockBuyDay: __HA_M51__.stockBuyDay(), active: M.active() };
    }""")
    print('[S2 5F rollover]', json.dumps(r1, ensure_ascii=True)[:600])
    assert_true(r1['active'] == 4 and r1['before']['active'] == 4, ('S2: 5F 체재 상태에서 날짜 전환', r1))
    assert_true(r1['day'] == r1['before']['day'] + 1, ('S2: 날짜 전환', r1))
    assert_true(r1['lastBudget'] and r1['lastBudget']['cost'] == 40 and r1['lastBudget']['restock'] == 12, ('S2: 5F 날짜 전환에도 식자재 자동 구매 1회 실행', r1))
    assert_true(r1['stock'] == min(cap, base_stock - 0 + 12) or r1['stock'] == min(cap, base_stock + 12), ('S2: 재고 +12 충원', r1))
    assert_true(r1['totalSpent'] == r1['before']['totalSpent'] + 40, ('S2: 차감 정확히 40원 1회', r1))
    day2 = str(r1['day'])
    assert_true(day2 in r1['stockBuyDay'] and r1['stockBuyDay'][day2]['cost'] == 40, ('S2: G.m51.stockBuyDay 날짜 마커', r1['stockBuyDay']))
    stock_after1 = r1['stock']; spent_after1 = r1['totalSpent']

    # 2) 같은 날 1F/5F 중복 호출 → null · 추가 차감 0
    r2 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__;
      M.switchFloor(0, {force:true}); const a = __HA_M51__.onNewDay();
      const mid = __HA_M51__.budget().stock;
      M.switchFloor(4, {force:true}); const b = __HA_M51__.onNewDay();
      const bud = __HA_M51__.budget();
      return { a, b, mid, stock: bud.stock, totalSpent: bud.totalSpent, keys: Object.keys(__HA_M51__.stockBuyDay()) };
    }""")
    print('[S2 same-day dup]', json.dumps(r2, ensure_ascii=True)[:400])
    assert_true(r2['a'] is None and r2['b'] is None, ('S2: 같은 날 재호출 0 (1F/5F)', r2))
    assert_true(r2['stock'] == stock_after1 and r2['totalSpent'] == spent_after1, ('S2: 같은 날 중복 차감 0', r2))

    # 3) 다음 날 1F 에서 전환 → 또 정확히 1회
    r3 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__;
      M.switchFloor(0, {force:true});
      const before = __HA_M51__.budget();
      G.gameTime = G.day * 120 - 0.4;
      __HA.simulateSeconds(0.9);
      const b1 = __HA_M51__.budget();
      const again = __HA_M51__.onNewDay();
      M.switchFloor(4, {force:true}); const again5 = __HA_M51__.onNewDay();
      return { day: G.day, stock: b1.stock, totalSpent: b1.totalSpent, beforeSpent: before.totalSpent, beforeStock: before.stock,
        lastBudget: __HA_M51__.debug().lastBudget, again, again5, stockBuyDay: __HA_M51__.stockBuyDay() };
    }""")
    print('[S2 next-day 1F]', json.dumps(r3, ensure_ascii=True)[:500])
    assert_true(r3['lastBudget'] and r3['lastBudget']['cost'] == 40, ('S2: 다음 날 1F 전환에도 1회 구매', r3))
    assert_true(r3['totalSpent'] == r3['beforeSpent'] + 40, ('S2: 다음 날 차감 1회', r3))
    assert_true(r3['stock'] == min(cap, r3['beforeStock'] + 12), ('S2: 다음 날 충원 1회(상한 36)', r3))
    assert_true(r3['again'] is None and r3['again5'] is None, ('S2: 다음 날 중복 호출 0', r3))

    # 4) 반대: 1F 식당 제거 → 5F 식당만, 1F 체재 중 날짜 전환 → 정확히 1회
    r4 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__;
      """ + HELPERS_JS + """
      M.switchFloor(0, {force:true});
      const z1 = G.zones.find(zz => zz.type === 'restaurant'); if (z1) __HA.eraseZone(z1.id);
      M.refreshAll();
      const sp5 = findSpot(4, 6, 3) || { x: 1, y: 1 };
      const z5 = buildRest(4, sp5);
      M.switchFloor(0, {force:true});
      M.refreshAll();
      const any1F = __HA_M51__.anyRestaurantBuilt();
      const before = __HA_M51__.budget();
      G.gameTime = G.day * 120 - 0.4;
      __HA.simulateSeconds(0.9);
      const b1 = __HA_M51__.budget();
      const a = __HA_M51__.onNewDay();
      M.switchFloor(4, {force:true}); const c = __HA_M51__.onNewDay();
      return { any1F, z5: M.zoneById(z5.id), z5full: (function () { const zz = G.zones.find(x => x.id === z5.id); return zz ? { status: zz.status, reasons: zz.reasonCodes, x1: zz.x1, y1: zz.y1, x2: zz.x2, y2: zz.y2 } : null; })(), sp5, day: G.day, beforeSpent: before.totalSpent, totalSpent: b1.totalSpent, stock: b1.stock,
        lastBudget: __HA_M51__.debug().lastBudget, a, c, stockBuyDay: __HA_M51__.stockBuyDay() };
    }""")
    print('[S2 mirror 5F-only]', json.dumps(r4, ensure_ascii=True)[:500])
    assert_true(r4['any1F'] is True, ('S2: 1F 체재 중 5F 식당도 전층 판정 true', r4))
    assert_true(r4['z5'] and r4['z5']['status'] == 'valid' and r4['z5']['floorId'] == 4, ('S2: 5F 식당 완공', r4))
    assert_true(r4['lastBudget'] and r4['lastBudget']['cost'] == 40 and r4['totalSpent'] == r4['beforeSpent'] + 40, ('S2: 1F 체재 중 5F 식당도 구매 1회', r4))
    assert_true(r4['a'] is None and r4['c'] is None, ('S2: 반대 방향 중복 호출 0', r4))

    out = {'setup': r0, 'rollover5F': r1, 'sameDayDup': r2, 'nextDay1F': r3, 'mirror5Fonly': r4}
    report['S2_stock_allfloors'] = out
    assert_true(len(errs) == 0, ('S2 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S3 — [B] 섞인 스냅샷 id 기준 m51 복원 + 깊은 복사
# =============================================================================
def scenario_s3_id_restore(b, URL, report):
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
      """ + HELPERS_JS + """
      __HA_M61__.switchFloor(0, {force:true});
      const sp = findSpot(0, 6, 3) || { x: 17, y: 3 };
      const z = buildRest(0, sp);
      __HA.refreshZones();
      /* 손님 1명 스폰해 형태 복제 */
      G.spawnT = 0.2; __HA.simulateSeconds(1.2); G.spawnT = 99999;
      const proto = G.guests[0] ? JSON.parse(JSON.stringify(G.guests[0])) : null;
      G.guests.length = 0; G.staff.length = 0; G.jobs.length = 0;
      const tables = G.instances.filter(i => i.itemId === 'RES01').map(i => i.uid);
      return { zoneId: z.id, tables, proto: !!proto };
    }""")
    print('[S3 setup]', json.dumps(r0, ensure_ascii=True)[:400])
    assert_true(r0['proto'] and len(r0['tables']) >= 3, ('S3: 식당·테이블 3개·손님 형태', r0))
    tuid = r0['tables']; zone_id = r0['zoneId']

    r1 = pg.evaluate("""(arg) => {
      let G = __HA.G; const tables = arg.tables, zoneId = arg.zoneId;
      /* proto 대용: 스폰된 손님을 저장해 두지 않았으므로 최소 형태 + GUEST_ROSTER[0] kindId 사용 */
      const kindId = 0;
      const mkGuest = (id, over) => Object.assign({
        id, kindId, state: 'm51', x: 3, y: 4, timer: 0, waitSec: 0, patience: 30, satisfaction: 70, paid: 0,
        roomUid: null, zoneId: null, stayZoneId: null, roomTier: 0, comfort: 0, cleanAtCheckout: 0,
        serviceUid: null, serviceZoneId: null, serviceType: 'restaurant', triedZones: [zoneId], servicesCount: 1,
        svcOk: [], svcLate: 0, hadRoom: false, svcPaid: false, floor: 0
      }, over);
      const mkOrder = (gid, i, over) => Object.assign({
        tableUid: tables[i], seat: 0, cap: 1, zoneId, phase: 'order', waitT: 0, orders: 1, imp20: false, down25: false, orderStartAt: 0,
        dishId: 'd01', dishStar: 1, substitute: false, quality: null, cookJobId: null, cookStationUid: null, cookTuned: false, chefId: null,
        cookSeconds: null, deliverJobId: null, deliverTuned: false, serverId: null, deliverSeconds: null, eatT: 0, eatMax: 0, servedAt: 0,
        orderId: gid + '#1', state: '', hold: null, claim: null, orderJobId: null, pickupJobId: null, carriedBy: null,
        paidOrderId: null, paid: false, inventoryDeducted: false, paidAt: 0
      }, over);
      const gA = mkGuest('g_a', { serviceUid: tables[0], serviceZoneId: zoneId, state: 'm51', m51: mkOrder('g_a', 0, { phase: 'cook', orderId: 'g_a#1', dishId: 'd05', dishStar: 3, claim: { jobId: 'j_a', jobKind: 'cook', staffId: 's1' }, cookJobId: 'j_a', inventoryDeducted: true }) });
      const gB = mkGuest('g_b', { serviceUid: tables[1], serviceZoneId: zoneId, state: 'using', svcPaid: true, m51: mkOrder('g_b', 1, { phase: 'eat', orderId: 'g_b#1', dishId: 'd12', dishStar: 2, paid: true, paidOrderId: 'g_b#1', eatT: 30, eatMax: 40, quality: 'tasty' }) });
      const gC = mkGuest('g_c', { serviceUid: tables[2], serviceZoneId: zoneId, state: 'm51', m51: mkOrder('g_c', 2, { phase: 'order', orderId: 'g_c#1', dishId: 'd01', orderJobId: 'j_c' }) });
      G.guests.length = 0; G.guests.push(gA, gB, gC);
      G.jobs.length = 0;
      G.jobs.push({ id: 'j_a', kind: 'serve', targetUid: null, zoneId, requiredRole: 'chef', priority: 1, createdTick: 0, state: 'queued', reason: '', progress: 0, totalTicks: 6, paidTxId: null, guestId: 'g_a', blockedAt: 0, ageLevel: 0, m51: 'cook' });
      G.jobs.push({ id: 'j_b', kind: 'serve', targetUid: null, zoneId, requiredRole: 'server', priority: 1, createdTick: 0, state: 'queued', reason: '', progress: 0, totalTicks: 1, paidTxId: null, guestId: 'g_b', blockedAt: 0, ageLevel: 0, m51: { mode: 'pickup', extra: { n: 1 } } });
      G.jobs.push({ id: 'j_c', kind: 'serve', targetUid: null, zoneId, requiredRole: 'server', priority: 1, createdTick: 0, state: 'queued', reason: '', progress: 0, totalTicks: 1, paidTxId: null, guestId: 'g_c', blockedAt: 0, ageLevel: 0, m51: 'take' });

      const snap = __HA.snapshot();
      const sGA = snap.guests.find(g => g.id === 'g_a'), sGB = snap.guests.find(g => g.id === 'g_b'), sGC = snap.guests.find(g => g.id === 'g_c');
      const sJA = snap.jobs.find(j => j.id === 'j_a'), sJB = snap.jobs.find(j => j.id === 'j_b'), sJC = snap.jobs.find(j => j.id === 'j_c');
      const liveGA = G.guests.find(g => g.id === 'g_a'), liveJB = G.jobs.find(j => j.id === 'j_b');
      const snapCloneOk = {
        guestObj: sGA && sGA.m51 && sGA.m51 !== liveGA.m51,
        guestClaim: sGA && sGA.m51 && sGA.m51.claim && sGA.m51.claim !== liveGA.m51.claim,
        jobObj: sJB && sJB.m51 && sJB.m51 !== liveJB.m51,
        jobNested: sJB && sJB.m51 && sJB.m51.extra && sJB.m51.extra !== liveJB.m51.extra,
        snapM51Guest: !!(sGA && sGA.m51 && sGA.m51.orderId === 'g_a#1' && sGB.m51.orderId === 'g_b#1' && sGC.m51.orderId === 'g_c#1'),
        snapM51Job: !!(sJA && sJA.m51 === 'cook' && sJB && sJB.m51 && sJB.m51.mode === 'pickup' && sJC && sJC.m51 === 'take')
      };
      /* 스냅샷 이후 라이브를 바꿔도 스냅샷 불변(참조 공유 0) */
      liveGA.m51.dishId = 'HACK_LIVE';
      liveJB.m51.extra.n = 777;
      const snapIsolated = (sGA.m51.dishId === 'd05' && sJB.m51.extra.n === 1);
      liveGA.m51.dishId = 'd05'; liveJB.m51.extra.n = 1;

      /* 배열 순서 뒤집기 + 미지 kindId 손님을 맨 앞에 끼워 인덱스 어긋남 유도 */
      snap.guests = [ { id: 'g_ghost_unknown_kind', kindId: '__no_such_kind__', state: 'toExit', x: 1, y: 1, timer: 0, triedZones: [], svcOk: [] } ].concat(snap.guests.slice().reverse());
      snap.jobs = snap.jobs.slice().reverse();
      const orderBefore = { guests: G.guests.map(g => g.id), jobs: snap.jobs.map(j => j.id) };

      __HA_M613__.resetStats();
      const ok = __HA.restoreSnap(snap);
      G = __HA.G;
      const after = G.guests.map(g => ({ id: g.id, state: g.state, phase: g.m51 ? g.m51.phase : null, orderId: g.m51 ? g.m51.orderId : null,
        dishId: g.m51 ? g.m51.dishId : null, tableUid: g.m51 ? g.m51.tableUid : null, paid: g.m51 ? !!g.m51.paid : null,
        claim: g.m51 && g.m51.claim ? g.m51.claim.jobId : null }));
      const jobAfter = G.jobs.map(j => ({ id: j.id, m51: j.m51 ? JSON.parse(JSON.stringify(j.m51)) : null }));
      /* 복원 후 참조 공유 0: 스냅샷 객체를 변형해도 복원된 G 불변 */
      const rGA = G.guests.find(g => g.id === 'g_a'), rGB = G.guests.find(g => g.id === 'g_b');
      const rJA = G.jobs.find(j => j.id === 'j_a'), rJB = G.jobs.find(j => j.id === 'j_b');
      const sRGB = snap.guests.find(g => g.id === 'g_b'), sRJB = snap.jobs.find(j => j.id === 'j_b');
      const sgA2 = snap.guests.find(g => g.id === 'g_a');
      const refShare0 = {
        guestRef: !!(rGB && rGB.m51 && sRGB && sRGB.m51 && rGB.m51 !== sRGB.m51),
        guestClaim: !!(rGA && rGA.m51 && rGA.m51.claim && sgA2 && sgA2.m51 && sgA2.m51.claim && rGA.m51.claim !== sgA2.m51.claim),
        jobRef: !!(rJB && rJB.m51 && sRJB && sRJB.m51 && rJB.m51 !== sRJB.m51),
        jobNested: !!(rJB && rJB.m51 && rJB.m51.extra && sRJB && sRJB.m51 && sRJB.m51.extra && rJB.m51.extra !== sRJB.m51.extra)
      };
      let isolatedAfterRestore = null;
      try {
        sRGB.m51.dishId = 'MUT_SNAP'; sRJB.m51.extra.n = 999; if (sgA2 && sgA2.m51 && sgA2.m51.claim) sgA2.m51.claim.staffId = 'MUT';
        isolatedAfterRestore = { gbDish: rGB.m51.dishId, jbN: rJB.m51.extra.n, gaStaff: rGA.m51.claim ? rGA.m51.claim.staffId : null };
      } catch (eIso) { isolatedAfterRestore = { err: String(eIso) }; }
      const resume = __HA_M612__.lastResume();
      return { ok, snapCloneOk, snapIsolated, orderBefore, after, jobAfter, refShare0, isolatedAfterRestore, resume,
        m613: __HA_M613__.stats(), guestsN: G.guests.length, jobsN: G.jobs.length };
    }""", {"tables": tuid, "zoneId": zone_id})
    print('[S3 id restore]', json.dumps({k: r1[k] for k in ('ok', 'snapCloneOk', 'snapIsolated', 'after', 'jobAfter', 'refShare0', 'isolatedAfterRestore', 'resume')}, ensure_ascii=True)[:1400])
    assert_true(r1['ok'] is True, ('S3: 복원 성공', r1))
    assert_true(all(r1['snapCloneOk'].values()), ('S3: snapshot 깊은 복사(참조 공유 0)', r1['snapCloneOk']))
    assert_true(r1['snapIsolated'] is True, ('S3: 스냅샷 이후 라이브 변경이 스냅샷에 영향 0', r1))
    after = {g['id']: g for g in r1['after']}
    assert_true(set(after.keys()) == {'g_a', 'g_b', 'g_c'}, ('S3: 미지 kindId 손님 제외하고 3명만', r1['after']))
    assert_true(after['g_a']['orderId'] == 'g_a#1' and after['g_a']['phase'] == 'cook' and after['g_a']['dishId'] == 'd05' and after['g_a']['tableUid'] == tuid[0], ('S3: g_a m51 id 매칭 보존', after.get('g_a')))
    assert_true(after['g_b']['orderId'] == 'g_b#1' and after['g_b']['phase'] == 'eat' and after['g_b']['dishId'] == 'd12' and after['g_b']['paid'] is True, ('S3: g_b m51 id 매칭 보존', after.get('g_b')))
    assert_true(after['g_c']['orderId'] == 'g_c#1' and after['g_c']['phase'] == 'order' and after['g_c']['dishId'] == 'd01' and after['g_c']['tableUid'] == tuid[2], ('S3: g_c m51 id 매칭 보존', after.get('g_c')))
    job_after = {j['id']: j['m51'] for j in r1['jobAfter']}
    assert_true(job_after.get('j_a') == 'cook' and job_after.get('j_c') == 'take' and isinstance(job_after.get('j_b'), dict) and job_after['j_b'].get('mode') == 'pickup', ('S3: job.m51 id 매칭 보존', job_after))
    assert_true(all(r1['refShare0'].values()), ('S3: 복원 후 참조 공유 0', r1['refShare0']))
    iso = r1['isolatedAfterRestore']
    assert_true(iso['gbDish'] == 'd12' and iso['jbN'] == 1 and iso['gaStaff'] == 's1', ('S3: 복원 후 스냅샷 변형이 G 에 영향 0', iso))
    assert_true(r1['resume'] and r1['resume'].get('resumed', 0) >= 3, ('S3: resumeAfterLoad 3명 이어하기', r1['resume']))

    out = {'restore': {k: r1[k] for k in ('ok', 'snapCloneOk', 'snapIsolated', 'after', 'jobAfter', 'refShare0', 'isolatedAfterRestore', 'resume')}}
    report['S3_id_restore'] = out
    assert_true(len(errs) == 0, ('S3 errs', errs[:5]))
    ctx.close()
    return r1


# =============================================================================
# S4 — [C] 멱등 마커 상한 400건 정리 + 진행 중 주문 ID 보존
# =============================================================================
def scenario_s4_mark_cap(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(1300)
    skip_opening(pg)

    r0 = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); const G = __HA.G;
      G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 500000; G.goals.completed = 2;
      try { __HA_M50__.setLabels(false); } catch (e) {}
      __HA.refreshZones();
      """ + HELPERS_JS + """
      __HA_M61__.switchFloor(0, {force:true});
      const sp = findSpot(0, 6, 3) || { x: 17, y: 3 };
      const z = buildRest(0, sp);
      const tables = G.instances.filter(i => i.itemId === 'RES01').map(i => i.uid);
      return { zoneId: z.id, tables };
    }""")
    print('[S4 setup]', json.dumps(r0, ensure_ascii=True)[:300])
    zone_id = r0['zoneId']; tables = r0['tables']

    r1 = pg.evaluate("""(arg) => {
      let G = __HA.G; const zoneId = arg.zoneId, tables = arg.tables;
      /* 500건 주입 — 진행 중 주문 'active#1' 을 가장 오래된(day=1, at=0) 자리에 둔다 */
      const paid = {}, ded = {};
      for (let i = 0; i < 500; i++) { const day = 1 + Math.floor(i / 100), at = i; paid['old#' + i] = { gid: 'g', fee: 12, day, at }; ded['old#' + i] = { gid: 'g', dishId: 'd01', day, at }; }
      paid['active#1'] = { gid: 'g_active', fee: 20, day: 1, at: 0 };
      ded['active#1'] = { gid: 'g_active', dishId: 'd01', day: 1, at: 0 };
      G.m51 = { paidOrderIds: paid, deductedOrderIds: ded, rewardedZones: {}, stockBuyDay: {} };
      /* 진행 중 주문 손님 (m51.orderId = active#1) */
      const kindId = 0;
      const gAct = { id: 'g_active', kindId, state: 'm51', x: 3, y: 4, timer: 0, waitSec: 0, patience: 30, satisfaction: 70, paid: 0,
        roomUid: null, zoneId: null, stayZoneId: null, roomTier: 0, comfort: 0, cleanAtCheckout: 0,
        serviceUid: tables[0], serviceZoneId: zoneId, serviceType: 'restaurant', triedZones: [zoneId], servicesCount: 1, svcOk: [], svcLate: 0, hadRoom: false, svcPaid: false, floor: 0,
        m51: { tableUid: tables[0], seat: 0, cap: 1, zoneId, phase: 'cook', orderId: 'active#1', dishId: 'd01', orders: 1, paid: false, inventoryDeducted: true } };
      G.guests.push(gAct);

      const before = { paid: Object.keys(G.m51.paidOrderIds).length, deduct: Object.keys(G.m51.deductedOrderIds).length };
      const pr = __HA_M51__.capMarks();
      const paidKeys = Object.keys(G.m51.paidOrderIds), dedKeys = Object.keys(G.m51.deductedOrderIds);
      const after = {
        paid: paidKeys.length, deduct: dedKeys.length, pr,
        activePaid: !!G.m51.paidOrderIds['active#1'], activeDed: !!G.m51.deductedOrderIds['active#1'],
        newestPaid: !!G.m51.paidOrderIds['old#499'], newestDed: !!G.m51.deductedOrderIds['old#499'],
        oldestPaid: !!G.m51.paidOrderIds['old#0'], oldestDed: !!G.m51.deductedOrderIds['old#0'],
        newestDay: G.m51.paidOrderIds['old#499'] ? G.m51.paidOrderIds['old#499'].day : null
      };

      /* (b) restoreSnap 경로: 500건 초과 스냅샷 복원 → 로드 직후 400건 이하 + 진행 중 주문(가장 오래된 마커) 보존 */
      G.guests.length = 0; G.guests.push(JSON.parse(JSON.stringify(gAct)));
      G.m51 = { paidOrderIds: {}, deductedOrderIds: {}, rewardedZones: {}, stockBuyDay: {} };
      const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
      const paid2 = {}, ded2 = {};
      for (let i = 0; i < 500; i++) { paid2['syn#' + i] = { gid: 'g', fee: 12, day: 50 + (i % 5), at: i }; ded2['syn#' + i] = { gid: 'g', dishId: 'd01', day: 50 + (i % 5), at: i }; }
      paid2['active#1'] = { gid: 'g_active', fee: 20, day: 1, at: 0 };
      ded2['active#1'] = { gid: 'g_active', dishId: 'd01', day: 1, at: 0 };
      snap.m51.paidOrderIds = paid2; snap.m51.deductedOrderIds = ded2;
      snap.guests = snap.guests.filter(g => g.id === 'g_active');
      __HA_M613__.resetStats();
      const ok = __HA.restoreSnap(snap);
      G = __HA.G;
      const afterRestore = {
        ok, paid: Object.keys(G.m51.paidOrderIds).length, deduct: Object.keys(G.m51.deductedOrderIds).length,
        activePaid: !!G.m51.paidOrderIds['active#1'], activeDed: !!G.m51.deductedOrderIds['active#1'],
        newestPaid: !!G.m51.paidOrderIds['syn#499'], m613: __HA_M613__.stats(),
        guestOrderId: (G.guests[0] && G.guests[0].m51) ? G.guests[0].m51.orderId : null
      };
      return { before, after, afterRestore };
    }""", {"zoneId": zone_id, "tables": tables})
    print('[S4 cap]', json.dumps(r1, ensure_ascii=True)[:900])
    assert_true(r1['before']['paid'] == 501 and r1['before']['deduct'] == 501, ('S4: 500건+ 진행 중 주문 주입', r1['before']))
    a = r1['after']
    assert_true(a['paid'] == 400 and a['deduct'] == 400, ('S4: capMarks → 400건 이하로 정리', a))
    assert_true(a['activePaid'] is True and a['activeDed'] is True, ('S4: 진행 중 주문 ID(최고령이어도) 보존', a))
    assert_true(a['newestPaid'] is True and a['newestDed'] is True, ('S4: 최근(day/at 최신) 항목 유지', a))
    assert_true(a['oldestPaid'] is False and a['oldestDed'] is False, ('S4: 오래된 항목부터 제거', a))
    ar = r1['afterRestore']
    assert_true(ar['ok'] is True, ('S4: 500건 스냅샷 복원 성공', ar))
    assert_true(ar['paid'] <= 400 and ar['deduct'] <= 400, ('S4: 로드 직후에도 400건 이하', ar))
    assert_true(ar['activePaid'] is True and ar['activeDed'] is True, ('S4: 로드 후에도 진행 중 주문 ID 보존', ar))
    assert_true(ar['newestPaid'] is True, ('S4: 로드 후 최신 항목 유지', ar))
    assert_true(ar['m613']['markPrunes'] >= 1, ('S4: 로드 시 capMarks 실행 기록', ar['m613']))
    report['S4_mark_cap'] = r1
    assert_true(len(errs) == 0, ('S4 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S5 — [D] 구 세이브(snap.m51 없음) 로드 시 이전 G.m51 완전 초기화
# =============================================================================
def scenario_s5_legacy_reset(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(1300)
    skip_opening(pg)

    r0 = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); const G = __HA.G;
      G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 500000; G.goals.completed = 2;
      try { __HA_M50__.setLabels(false); } catch (e) {}
      __HA.refreshZones();
      """ + HELPERS_JS + """
      __HA_M61__.switchFloor(0, {force:true});
      const sp = findSpot(0, 6, 3) || { x: 17, y: 3 };
      const z = buildRest(0, sp);
      __HA.refreshZones();
      return { zoneId: z.id, status: z.status };
    }""")
    print('[S5 setup]', json.dumps(r0, ensure_ascii=True)[:300])
    assert_true(r0['status'] == 'valid', ('S5: 1F 식당 완공', r0))

    r2 = pg.evaluate("""(arg) => {
      let G = __HA.G;
      /* 이전 세션 G.m51 오염 상태 */
      G.m51 = {
        paidOrderIds: { 'prev#1': { gid: 'gp1', fee: 18, day: 1, at: 5 }, 'prev#2': { gid: 'gp2', fee: 22, day: 1, at: 9 } },
        deductedOrderIds: { 'prev#1': { gid: 'gp1', dishId: 'd01', day: 1, at: 5 } },
        rewardedZones: { 'fac:restaurant': { key: 'restaurant', zoneId: arg.zoneId, baseline: true, day: 1, at: 1 } },
        stockBuyDay: { '1': { day: 1, cost: 40, restock: 12, stock: 24, at: 2 } }
      };
      /* 구 세이브: 스냅샷에서 최상위 m51 제거 + guest m51 제거 */
      const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
      delete snap.m51;
      for (const sg of (snap.guests || [])) delete sg.m51;
      const before = { counts: __HA_M613__.storeCounts(), reviewsTotal: G.stats.reviewsTotal || 0, grade: G.rep.grade };
      __HA_M613__.resetStats();
      const ok = __HA.restoreSnap(snap);
      G = __HA.G;
      const afterRestore = { ok, counts: __HA_M613__.storeCounts(), m51: JSON.parse(JSON.stringify(G.m51)), m613: __HA_M613__.stats(),
        hasSnapM51Keys: G.m51 ? Object.keys(G.m51) : [] };
      /* 로드 후 기완공 시설: baseline 기준선만 기록 · 재보상 리뷰 0 (의도된 동작) */
      __HA_M37__.facilityTick();
      const afterTick = { counts: __HA_M613__.storeCounts(), rewards: JSON.parse(JSON.stringify((G.m51 && G.m51.rewardedZones) || {})),
        reviewsTotal: G.stats.reviewsTotal || 0, grade: G.rep.grade };
      __HA_M37__.facilityTick();
      const afterTick2 = { rewards: JSON.parse(JSON.stringify((G.m51 && G.m51.rewardedZones) || {})), reviewsTotal: G.stats.reviewsTotal || 0, grade: G.rep.grade };

      /* 정상 세이브(snap.m51 있음)는 마커 보존 + legacyResets 증가 0 */
      G.m51.paidOrderIds['keep#1'] = { gid: 'gk', fee: 12, day: G.day, at: 1 };
      const snap2 = JSON.parse(JSON.stringify(__HA.snapshot()));
      __HA_M613__.resetStats();
      const ok2 = __HA.restoreSnap(snap2);
      G = __HA.G;
      const normal = { ok2, counts: __HA_M613__.storeCounts(), m613: __HA_M613__.stats(), keep: !!G.m51.paidOrderIds['keep#1'] };
      return { before, afterRestore, afterTick, afterTick2, normal };
    }""", {"zoneId": r0['zoneId']})
    print('[S5 legacy reset]', json.dumps(r2, ensure_ascii=True)[:1300])
    br = r2['before']['counts']
    assert_true(br['paid'] == 2 and br['deducted'] == 1 and br['rewarded'] == 1 and br['stockBuyDay'] == 1, ('S5: 이전 세션 G.m51 오염 주입', br))
    ar = r2['afterRestore']
    assert_true(ar['ok'] is True, ('S5: 구 세이브 복원 성공', ar))
    assert_true(ar['counts']['total'] == 0, ('S5: 구 세이브 로드 후 이전 G.m51 잔존 0건', ar['counts']))
    assert_true(ar['m613']['legacyResets'] == 1, ('S5: legacyResets 1 기록', ar['m613']))
    assert_true(set(ar['hasSnapM51Keys']) >= {'paidOrderIds', 'deductedOrderIds', 'rewardedZones', 'stockBuyDay'}, ('S5: G.m51 깨끗한 4맵 초기화', ar['hasSnapM51Keys']))
    at = r2['afterTick']
    assert_true(at['reviewsTotal'] == r2['before']['reviewsTotal'] and at['grade'] == r2['before']['grade'], ('S5: 로드 후 기완공 시설 재보상 0 (리뷰·명성 불변)', [r2['before'], at]))
    rw = at['rewards']
    assert_true(len(rw) == 1 and rw.get('fac:restaurant', {}).get('baseline') is True, ('S5: 기완공 시설 baseline:true 무보상 기준선', rw))
    assert_true(r2['afterTick2']['reviewsTotal'] == at['reviewsTotal'] and json.dumps(r2['afterTick2']['rewards'], sort_keys=True) == json.dumps(rw, sort_keys=True), ('S5: 반복 틱에도 변화 0', r2['afterTick2']))
    nm = r2['normal']
    assert_true(nm['ok2'] is True and nm['keep'] is True and nm['m613']['legacyResets'] == 0 and nm['m613']['normalized'] >= 1, ('S5: 정상 세이브는 마커 보존 · legacyReset 0', nm))
    report['S5_legacy_reset'] = r2
    assert_true(len(errs) == 0, ('S5 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S6 — [E] 바 실제 유료 결제(5F→1F · 같은 층) + cook 단계 재로드 보존
# =============================================================================
def scenario_s6_bar_and_cook(b, URL, report):
    out = {}
    shot_5f = SHOTS / '_m613_stock_5f.png'
    shot_bar = SHOTS / '_m613_bar_paid.png'

    # ---- (1) 5F→1F 바 실제 유료 결제 ----
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(1300)
    skip_opening(pg)

    r0 = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); const G = __HA.G;
      G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 500000; G.goals.completed = 2;
      try { __HA_M50__.setLabels(false); } catch (e) {}
      __HA.refreshZones();
      try { __HA_M51__.resetAll(); } catch (e) {}
      try { __HA_M51__.setStock(10); } catch (e) {}
      const M = __HA_M61__;
      for (const f of [1, 2, 3, 4]) M.unlock(f, {force:true});
      """ + HELPERS_JS + """
      /* 계단(COM02) 1F~5F 전 층 */
      for (const f of [0, 1, 2, 3, 4]) { const sp = findSpot(f, 1, 1); const st = __HA.tryPlaceItem('COM02', sp.x, sp.y, 0); if (st) { st.state = 'ready'; st.progress = 1; } }
      /* 1F 바 (유일한 서비스 시설) */
      M.switchFloor(0, {force:true});
      const zb = __HA.paintZone('bar', 17, 3, 20, 5);
      __HA.paintTile(19, 2, 'door');
      addR('BAR01', 17, 3); addR('BAR02', 20, 3); addR('BAR02', 19, 4); addR('BAR02', 20, 5);
      /* 기존 1F 고시원 방 제거 → 5F 객실만 */
      for (const z of G.zones.slice()) if (z.type === 'room') __HA.eraseZone(z.id);
      M.switchFloor(4, {force:true});
      const sp5 = findSpot(4, 4, 3);
      const zr = __HA.paintZone('room', sp5.x, sp5.y, sp5.x + 3, sp5.y + 2);
      __HA.paintTile(sp5.x + 1, sp5.y - 1, 'door');
      addR('bed_001', sp5.x, sp5.y);
      for (let i = G.jobs.length - 1; i >= 0; i--) if (G.jobs[i].kind === 'build') G.jobs.splice(i, 1);
      M.switchFloor(0, {force:true});
      M.refreshAll();
      __HA.hireStaff('server');
      for (const s of G.staff) { if (!s.stats) s.stats = { cook: 20, kind: 30, clean: 30, repair: 20, manage: 20 }; s.appliedLv = 1 + Math.floor((s.xp || 0) / 40); s.stats.kind = 60; }
      const barInfo = M.zoneById(zb.id), roomInfo = M.zoneById(zr.id);
      return { bar: barInfo, room: roomInfo, barId: zb.id, roomId: zr.id, staff: G.staff.map(s => s.role), stock: __HA_M51__.budget().stock };
    }""")
    print('[S6a setup 5F→1F bar]', json.dumps(r0, ensure_ascii=True)[:500])
    assert_true(r0['bar'] and r0['bar']['status'] == 'valid' and r0['bar']['floorId'] == 0, ('S6a: 1F 바 유효', r0['bar']))
    assert_true(r0['room'] and r0['room']['status'] == 'valid' and r0['room']['floorId'] == 4, ('S6a: 5F 객실 유효', r0['room']))
    assert_true('server' in r0['staff'], ('S6a: 서버 고용', r0['staff']))
    stock0 = r0['stock']

    r1 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__;
      let trip = null, steps = 0;
      for (let round = 0; round < 16 && !trip; round++) {
        G.spawnT = 0.3;
        for (let i = 0; i < 1500 && !trip; i++) {
          __HA.simulateSeconds(0.25); steps++;
          if (G.spawnT > 1.2) G.spawnT = 0.3;
          for (const g of G.guests) {
            if (g.state === 'inRoom' && g.timer > 0.2) g.timer = 0.1;
            if (g.state === 'toService' && g.serviceType === 'bar' && g.floor === 4) { trip = g; break; }
          }
        }
      }
      if (!trip) return { ok: false, steps, guests: G.guests.length, modes: G.guests.map(g => g.state + ':' + (g.serviceType || '-') + '@' + (g.floor | 0)).slice(0, 10) };
      const gid = trip.id;
      /* 서버를 1F 바 근처에서 대기 · 다른 손님 제거(매출 격리) */
      for (const s of G.staff) if (s.role === 'server') { s.floor = 0; s.x = 16; s.y = 3; s.path = []; s.jobId = null; s.state = 'idle'; }
      for (let j = G.guests.length - 1; j >= 0; j--) if (G.guests[j].id !== gid) G.guests.splice(j, 1);
      G.spawnT = 99999;
      const srv0 = G.staff.find(s => s.role === 'server');
      const tips0 = srv0 ? (srv0.tips || 0) : 0;
      const tm = (window.__HA_M59__ && __HA_M59__.tipMult) ? __HA_M59__.tipMult() : 1;
      const expectTip = Math.round(3 * tm * 100) / 100;
      const barServed0 = G.stats.barServed || 0;
      const stock0 = __HA_M51__.budget().stock;
      let prevBar = G.daily.rev.bar || 0, barTotal = 0, prevOther = G.daily.rev.other || 0, otherTotal = 0;
      let paidAt = null, left = false, maxFloorSeen = 0, tipFloats = 0, minFloorAtPay = null;
      __HA_M612__.resetStats();
      let t = 0;
      for (let i = 0; i < 2400; i++) {
        __HA.simulateSeconds(0.25); steps++; t += 0.25; G.spawnT = 99999;
        const curBar = G.daily.rev.bar || 0;
        barTotal += (curBar >= prevBar) ? (curBar - prevBar) : curBar; prevBar = curBar;
        const curOther = G.daily.rev.other || 0;
        otherTotal += (curOther >= prevOther) ? (curOther - prevOther) : curOther; prevOther = curOther;
        try { for (const f of __HA_M612__.floats()) if (String(f.text).indexOf('팁') === 0) tipFloats++; } catch (e) {}
        const g = G.guests.find(x => x.id === gid);
        if (!g) { left = true; break; }
        if (g.floor === 0) maxFloorSeen = 1;
        if (g.state === 'using' && g.svcPaid && !paidAt) {
          paidAt = { barServed: G.stats.barServed || 0, floor: g.floor | 0, zoneId: g.serviceZoneId, svcOk: (g.svcOk || []).slice(), paid: g.paid,
            tips: (srv0 ? (srv0.tips || 0) : 0) - tips0, barTotal: Math.round(barTotal * 100) / 100, steps };
        }
        if (paidAt && minFloorAtPay === null) minFloorAtPay = g.floor | 0;
      }
      const srvEnd = G.staff.find(s => s.role === 'server');
      return { ok: true, gid, paidAt, left, steps, t: Math.round(t * 10) / 10, barServed0, barServed: G.stats.barServed || 0,
        barTotal: Math.round(barTotal * 100) / 100, otherTotal: Math.round(otherTotal * 100) / 100,
        tipsDelta: (srvEnd ? (srvEnd.tips || 0) : 0) - tips0, expectTip, stock0, stock: __HA_M51__.budget().stock,
        demo: G.guests.map(g => ({ id: g.id, state: g.state, floor: g.floor | 0 })), floorSeen1F: maxFloorSeen, minFloorAtPay };
    }""")
    print('[S6a 5F→1F bar]', json.dumps(r1, ensure_ascii=True)[:900])
    assert_true(r1['ok'] is True, ('S6a: 5F 객실 손님이 1F 바로 이동', r1))
    pa = r1['paidAt']
    assert_true(pa is not None, ('S6a: 바 유료 서비스 결제 발생', r1))
    assert_true(pa['floor'] == 0 and pa['zoneId'] == r0['barId'], ('S6a: 1F 바에서 결제(도착층 일치)', pa))
    assert_true(pa['barServed'] == r1['barServed0'] + 1, ('S6a: barServed +1 (1회 결제)', [r1['barServed0'], pa]))
    assert_true(r1['barTotal'] > 0 and abs(r1['barTotal'] - pa['barTotal']) < 0.001, ('S6a: 퇴실까지 추가 결제 0', [pa['barTotal'], r1['barTotal']]))
    assert_true(r1['barServed'] == pa['barServed'], ('S6a: 바 결제 총 1회 유지', [pa['barServed'], r1['barServed']]))
    assert_true(pa['svcOk'].count('bar') == 1, ('S6a: svcOk bar 1회', pa['svcOk']))
    assert_true(r1['tipsDelta'] == r1['expectTip'] and abs(pa['tips'] - r1['expectTip']) < 0.001, ('S6a: 서버 팁 정확히 1회', [r1['tipsDelta'], pa['tips'], r1['expectTip']]))
    assert_true(r1['stock'] == r1['stock0'], ('S6a: 바 이용 중 식자재 재고 차감 0', [r1['stock0'], r1['stock']]))
    assert_true(r1['left'] is True, ('S6a: 바 이용 후 정상 퇴실', r1))
    out['bar5Fto1F'] = {k: r1[k] for k in ('gid', 'paidAt', 'barServed0', 'barServed', 'barTotal', 'otherTotal', 'tipsDelta', 'expectTip', 'stock0', 'stock', 'left', 'steps', 't')}

    # ---- 같은 층(1F) 바 ----
    r2 = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); const G = __HA.G;
      G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 500000; G.goals.completed = 2;
      try { __HA_M50__.setLabels(false); } catch (e) {}
      __HA.refreshZones();
      try { __HA_M51__.resetAll(); } catch (e) {}
      try { __HA_M51__.setStock(10); } catch (e) {}
      """ + HELPERS_JS + """
      const M = __HA_M61__;
      M.switchFloor(0, {force:true});
      /* 1F 바 */
      const zb = __HA.paintZone('bar', 17, 3, 20, 5);
      __HA.paintTile(19, 2, 'door');
      addR('BAR01', 17, 3); addR('BAR02', 20, 3); addR('BAR02', 19, 4); addR('BAR02', 20, 5);
      /* 1F 객실: 기존 고시원 방 제거 후 1개 */
      for (const z of G.zones.slice()) if (z.type === 'room') __HA.eraseZone(z.id);
      const spr = findSpot(0, 4, 3);
      const zr = __HA.paintZone('room', spr.x, spr.y, spr.x + 3, spr.y + 2);
      __HA.paintTile(spr.x + 1, spr.y - 1, 'door');
      addR('bed_001', spr.x, spr.y);
      for (let i = G.jobs.length - 1; i >= 0; i--) if (G.jobs[i].kind === 'build') G.jobs.splice(i, 1);
      M.refreshAll();
      __HA.hireStaff('server');
      for (const s of G.staff) { if (!s.stats) s.stats = { cook: 20, kind: 30, clean: 30, repair: 20, manage: 20 }; s.appliedLv = 1 + Math.floor((s.xp || 0) / 40); s.stats.kind = 60; }
      let trip = null, steps = 0;
      for (let round = 0; round < 16 && !trip; round++) {
        G.spawnT = 0.3;
        for (let i = 0; i < 1500 && !trip; i++) {
          __HA.simulateSeconds(0.25); steps++;
          if (G.spawnT > 1.2) G.spawnT = 0.3;
          for (const g of G.guests) {
            if (g.state === 'inRoom' && g.timer > 0.2) g.timer = 0.1;
            if (g.state === 'toService' && g.serviceType === 'bar' && g.floor === 0) { trip = g; break; }
          }
        }
      }
      if (!trip) return { ok: false, steps, guests: G.guests.length, modes: G.guests.map(g => g.state + ':' + (g.serviceType || '-') + '@' + (g.floor | 0)).slice(0, 10) };
      const gid = trip.id;
      for (const s of G.staff) if (s.role === 'server') { s.floor = 0; s.x = 16; s.y = 3; s.path = []; s.jobId = null; s.state = 'idle'; }
      for (let j = G.guests.length - 1; j >= 0; j--) if (G.guests[j].id !== gid) G.guests.splice(j, 1);
      G.spawnT = 99999;
      const srv0 = G.staff.find(s => s.role === 'server');
      const tips0 = srv0 ? (srv0.tips || 0) : 0;
      const tm = (window.__HA_M59__ && __HA_M59__.tipMult) ? __HA_M59__.tipMult() : 1;
      const expectTip = Math.round(3 * tm * 100) / 100;
      const barServed0 = G.stats.barServed || 0;
      const stock0 = __HA_M51__.budget().stock;
      let prevBar = G.daily.rev.bar || 0, barTotal = 0, paidAt = null, left = false;
      for (let i = 0; i < 2000; i++) {
        __HA.simulateSeconds(0.25); steps++; G.spawnT = 99999;
        const curBar = G.daily.rev.bar || 0;
        barTotal += (curBar >= prevBar) ? (curBar - prevBar) : curBar; prevBar = curBar;
        const g = G.guests.find(x => x.id === gid);
        if (!g) { left = true; break; }
        if (g.state === 'using' && g.svcPaid && !paidAt) {
          paidAt = { barServed: G.stats.barServed || 0, floor: g.floor | 0, zoneId: g.serviceZoneId, svcOk: (g.svcOk || []).slice(), barTotal: Math.round(barTotal * 100) / 100 };
        }
      }
      const srvEnd = G.staff.find(s => s.role === 'server');
      return { ok: true, gid, paidAt, left, steps, barServed0, barServed: G.stats.barServed || 0, barTotal: Math.round(barTotal * 100) / 100,
        tipsDelta: (srvEnd ? (srvEnd.tips || 0) : 0) - tips0, expectTip, stock0, stock: __HA_M51__.budget().stock, barId: zb.id };
    }""")
    print('[S6a same-floor bar]', json.dumps(r2, ensure_ascii=True)[:800])
    assert_true(r2['ok'] is True, ('S6a: 1F 같은 층 바 이동', r2))
    pa2 = r2['paidAt']
    assert_true(pa2 is not None and pa2['floor'] == 0 and pa2['zoneId'] == r2['barId'], ('S6a: 같은 층 바 결제', pa2))
    assert_true(pa2['barServed'] == r2['barServed0'] + 1 and r2['barServed'] == pa2['barServed'], ('S6a: 같은 층 바 결제 1회', [r2['barServed0'], pa2, r2['barServed']]))
    assert_true(r2['barTotal'] > 0 and abs(r2['barTotal'] - pa2['barTotal']) < 0.001, ('S6a: 같은 층 바 추가 결제 0', [pa2, r2['barTotal']]))
    assert_true(r2['tipsDelta'] == r2['expectTip'] and abs(pa2['tips'] if 'tips' in pa2 else r2['expectTip'] - r2['expectTip']) >= 0, ('S6a: 같은 층 바 팁 1회', [r2['tipsDelta'], r2['expectTip']]))
    assert_true(r2['tipsDelta'] == r2['expectTip'], ('S6a: 같은 층 바 팁 정확히 1회', [r2['tipsDelta'], r2['expectTip']]))
    assert_true(r2['stock'] == r2['stock0'], ('S6a: 같은 층 바 재고 차감 0', [r2['stock0'], r2['stock']]))
    assert_true(r2['left'] is True, ('S6a: 같은 층 바 후 정상 퇴실', r2))
    out['barSameFloor1F'] = {k: r2[k] for k in ('gid', 'paidAt', 'barServed0', 'barServed', 'barTotal', 'tipsDelta', 'expectTip', 'stock0', 'stock', 'left', 'steps')}
    assert_true(len(errs) == 0, ('S6a errs', errs[:5]))
    ctx.close()

    # ---- (2) cook 단계 저장 → 완전 재로드 → 이어서 1회 결제·재고 중복 차감 0 ----
    ctx2 = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg2 = ctx2.new_page()
    errs2 = []
    pg2.on('console', lambda m: errs2.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg2.on('pageerror', lambda e: errs2.append('pageerror:' + str(e)[:300]))
    pg2.goto(URL, wait_until='load'); pg2.wait_for_timeout(1300)
    skip_opening(pg2)

    r3 = pg2.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} const G = __HA.G;
      G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 500000; G.goals.completed = 2;
      try { __HA_M50__.setLabels(false); } catch (e) {}
      __HA.refreshZones();
      try { __HA_M51__.resetAll(); } catch (e) {}
      """ + HELPERS_JS + """
      const z = buildRest(0, findSpot(0, 6, 3) || { x: 17, y: 3 });
      __HA.hireStaff('server'); __HA.hireStaff('chef');
      for (const s of G.staff) { if (!s.stats) s.stats = { cook: 20, kind: 30, clean: 30, repair: 20, manage: 20 }; s.appliedLv = 1 + Math.floor((s.xp || 0) / 40); if (s.role === 'chef' || s.role === 'server') s.stats.cook = 60; }
      let cookG = null, steps = 0;
      for (let i = 0; i < 6000 && !cookG; i++) {
        __HA.simulateSeconds(0.25); steps++;
        if (G.spawnT > 1.2) G.spawnT = 0.4;
        for (const g of G.guests) {
          if (g.state === 'inRoom' && g.timer > 0.2) g.timer = 0.1;
          if (g.m51 && g.m51.phase === 'cook' && g.m51.cookJobId && g.m51.dishId) { cookG = g; break; }
        }
      }
      if (!cookG) return { ok: false, steps, guests: G.guests.length, modes: G.guests.map(g => g.state + '/' + (g.m51 ? g.m51.phase : '-')).slice(0, 10) };
      const gid = cookG.id, o = cookG.m51, oid = o.orderId;
      /* 격리: 이 손님만 남김 · 스폰 차단 · 가진 재고 확보 */
      for (let i = G.guests.length - 1; i >= 0; i--) if (G.guests[i].id !== gid) G.guests.splice(i, 1);
      G.spawnT = 99999;
      const bud = __HA_M51__.budget();
      const before = { gid, oid, phase: o.phase, dishId: o.dishId, stock: bud.stock, totalSpent: bud.totalSpent, day: G.day,
        cookJobId: o.cookJobId, chefId: o.chefId, inventoryDeducted: !!o.inventoryDeducted, paid: !!o.paid,
        log: __HA_M51__.orderLog()[oid] || null, store: __HA_M51__.store(), cash: G.cash, served: G.stats.restaurantServed || 0,
        dbg: __HA_M51__.debug() };
      __HA.saveState(true);
      const snap = __HA.snapshot();
      const sg = snap.guests.find(g => g.id === gid);
      const sjob = snap.jobs.find(j => j.id === o.cookJobId);
      return { ok: true, before, snap: { hasM51: !!(snap.m51), guestPhase: sg && sg.m51 ? sg.m51.phase : null, guestOrderId: sg && sg.m51 ? sg.m51.orderId : null,
        jobM51: sjob ? sjob.m51 : null, ded: snap.m51 && snap.m51.deductedOrderIds ? Object.keys(snap.m51.deductedOrderIds) : [] } };
    }""")
    print('[S6b cook save]', json.dumps(r3, ensure_ascii=True)[:1000])
    assert_true(r3['ok'] is True, ('S6b: cook 단계 손님 확보', r3))
    b0 = r3['before']
    assert_true(b0['phase'] == 'cook' and b0['paid'] is False and b0['inventoryDeducted'] is True, ('S6b: cook 단계·미결제·재고 차감 1회', b0))
    assert_true(b0['log'] and dbg0(b0['log'], 'stockDeduct') == 1 and dbg0(b0['log'], 'payments') == 0, ('S6b: 저장 전 재고 1회 차감·결제 0', b0['log']))
    assert_true(r3['snap']['hasM51'] is True and r3['snap']['guestPhase'] == 'cook' and r3['snap']['guestOrderId'] == b0['oid'] and r3['snap']['jobM51'] == 'cook', ('S6b: 세이브에 cook·job m51 저장', r3['snap']))
    assert_true(b0['oid'] in r3['snap']['ded'], ('S6b: 세이브 deductedOrderIds 에 주문', r3['snap']['ded']))

    # 완전 재로드
    pg2.reload(wait_until='load'); pg2.wait_for_timeout(900)
    skip_opening(pg2)
    r4 = pg2.evaluate("""(arg) => {
      const G = __HA.G; const gid = arg.gid, oid = arg.oid;
      const g = G.guests.find(x => x.id === gid);
      const o = g ? g.m51 : null;
      const st = { found: !!g, phase: o ? o.phase : null, orderId: o ? o.orderId : null, dishId: o ? o.dishId : null,
        cookJobId: o ? o.cookJobId : null, inventoryDeducted: o ? !!o.inventoryDeducted : null, paid: o ? !!o.paid : null,
        jobFound: !!(o && o.cookJobId && G.jobs.some(j => j.id === o.cookJobId)),
        jobM51: (function () { const j = o && o.cookJobId ? G.jobs.find(x => x.id === o.cookJobId) : null; return j ? j.m51 : null; })(),
        stock: __HA_M51__.budget().stock, store: __HA_M51__.store(), m613: __HA_M613__.stats(), guestsN: G.guests.length,
        jobsN: G.jobs.length, staff: G.staff.map(s => s.role) };
      return st;
    }""", {"gid": b0['gid'], "oid": b0['oid']})
    print('[S6b after reload]', json.dumps(r4, ensure_ascii=True)[:800])
    assert_true(r4['found'] is True and r4['orderId'] == b0['oid'] and r4['phase'] in ('cook', 'ready', 'deliver', 'eat'), ('S6b: 재로드 후 같은 주문 cook 이어하기', r4))
    assert_true(r4['jobFound'] is True and r4['jobM51'] == 'cook', ('S6b: cook job·job.m51 재로드 보존', r4))
    assert_true(r4['inventoryDeducted'] is True and r4['paid'] is False, ('S6b: 재로드 후 재고 차감 유지·미결제', r4))
    assert_true(r4['stock'] == b0['stock'], ('S6b: 재로드 직후 재고 중복 차감 0', [b0['stock'], r4['stock']]))

    r5 = pg2.evaluate("""(arg) => {
      const G = __HA.G; const gid = arg.gid, oid = arg.oid;
      let left = false, steps = 0, paidAt = null;
      const served0 = G.stats.restaurantServed || 0;
      let prevRest = G.daily.rev.restaurant || 0, restTotal = 0;
      for (let i = 0; i < 1600; i++) {
        __HA.simulateSeconds(0.25); steps++; G.spawnT = 99999;
        const cur = G.daily.rev.restaurant || 0;
        restTotal += (cur >= prevRest) ? (cur - prevRest) : cur; prevRest = cur;
        for (let j = G.guests.length - 1; j >= 0; j--) if (G.guests[j].id !== gid) G.guests.splice(j, 1);
        const g = G.guests.find(x => x.id === gid);
        if (!g) { left = true; break; }
        /* 2번째 추가 주문 확률 차단(이어하기 검증 격리): 식사 단계에 들어가면 추가 주문 없이 퇴실 */
        if (g.m51 && g.m51.phase === 'eat') g.m51.orders = 2;
        if (g.m51 && g.m51.phase === 'eat' && g.m51.paid && !paidAt) paidAt = { paid: true, stock: __HA_M51__.budget().stock, served: G.stats.restaurantServed || 0 };
      }
      const log = __HA_M51__.orderLog()[oid] || null;
      return { left, steps, paidAt, restTotal: Math.round(restTotal * 100) / 100, served0, served: G.stats.restaurantServed || 0,
        stock: __HA_M51__.budget().stock, log, dbg: __HA_M51__.debug(), paidOrderIds: Object.keys(__HA_M51__.store().paidOrderIds || {}),
        ordersOfGuest: (function () { try { return (__HA_M51__.orders() || []).filter(o => o.gid === gid).length; } catch (e) { return -1; } })() };
    }""", {"gid": b0['gid'], "oid": b0['oid']})
    print('[S6b resume→exit]', json.dumps(r5, ensure_ascii=True)[:900])
    assert_true(r5['left'] is True, ('S6b: 재로드 후 이어서 정상 퇴실', r5))
    assert_true(r5['paidAt'] is not None, ('S6b: 이어서 결제 발생', r5))
    assert_true(r5['log'] and r5['log']['payments'] == 1, ('S6b: 결제 정확히 1회 (재결제 0)', r5['log']))
    assert_true(r5['log'] and r5['log']['stockDeduct'] == 1, ('S6b: 재고 차감 총 1회 (중복 차감 0)', r5['log']))
    assert_true(r5['stock'] == b0['stock'], ('S6b: 최종 재고 = 저장 시점 재고 (추가 차감 0)', [b0['stock'], r5['stock']]))
    assert_true(r5['served'] == r5['served0'] + 1, ('S6b: 식당 서빙 +1', [r5['served0'], r5['served']]))
    assert_true(r5['restTotal'] > 0, ('S6b: 식당 매출 1회', r5['restTotal']))
    assert_true(dbg0(r5['dbg'], 'payments') == 1 and dbg0(r5['dbg'], 'stockDeducts') == 0, ('S6b: 재로드 후 결제 1·재고 추가 차감 0', r5['dbg']))
    assert_true(b0['oid'] in r5['paidOrderIds'], ('S6b: paidOrderIds 에 주문 기록', r5['paidOrderIds']))
    out['cookReload'] = {'before': {k: b0[k] for k in ('gid', 'oid', 'phase', 'dishId', 'stock', 'cookJobId', 'inventoryDeducted', 'log')}, 'snap': r3['snap'], 'afterReload': r4, 'resume': r5}
    assert_true(len(errs2) == 0, ('S6b errs', errs2[:5]))
    ctx2.close()
    report['S6_bar_cook'] = out


# =============================================================================
# S7 — 스크린샷: 5F 날짜 전환 식자재 충원 + 1F 바 실제 결제
# =============================================================================
def scenario_s7_shots(b, URL, report):
    out = {}
    shot_stock = SHOTS / '_m613_stock_5f.png'
    shot_bar = SHOTS / '_m613_bar_paid.png'
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(1300)
    skip_opening(pg)

    r0 = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); const G = __HA.G;
      G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 500000; G.goals.completed = 2;
      try { __HA_M50__.setLabels(false); } catch (e) {}
      __HA.refreshZones();
      try { __HA_M51__.resetAll(); } catch (e) {}
      try { __HA_M51__.setStock(10); } catch (e) {}
      const M = __HA_M61__;
      for (const f of [1, 2, 3, 4]) M.unlock(f, {force:true});
      """ + HELPERS_JS + """
      for (const f of [0, 1, 2, 3, 4]) { const sps = findSpot(f, 1, 1); const st = __HA.tryPlaceItem('COM02', sps.x, sps.y, 0); if (st) { st.state = 'ready'; st.progress = 1; } }
      const z0 = buildRest(0, findSpot(0, 6, 3) || { x: 17, y: 3 });
      /* 5F 에 객실 하나 지어 빈 층이 아닌 모습 + 식자재 플로트가 보이게 */
      M.switchFloor(4, {force:true});
      /* 5F 입구(7,15) 근처에 객실 하나 지어 식자재 플로트와 함께 보이게 */
      const zr = __HA.paintZone('room', 5, 11, 8, 13);
      __HA.paintTile(6, 10, 'door');
      addR('bed_001', 5, 11);
      for (let i = G.jobs.length - 1; i >= 0; i--) if (G.jobs[i].kind === 'build') G.jobs.splice(i, 1);
      M.refreshAll();
      /* 5F 활성 상태에서 날짜 전환 */
      const n = __HA_M61__.switchFloor(4, {force:true});
      G.gameTime = G.day * 120 - 0.4;
      __HA.simulateSeconds(0.9);
      try { if (window.__HA_VIEW3D__ && __HA_VIEW3D__.focusTile) __HA_VIEW3D__.focusTile(7.5, 14.2, 3.3); } catch (e) {}
      const bud = __HA_M51__.budget();
      try { __HA_M612__.showToast('🥬 5F 날짜 전환 → 식자재 자동 구매 -40원 (+12) · 재고 ' + bud.stock); } catch (e) {}
      return { day: G.day, stock: bud.stock, lastBudget: __HA_M51__.debug().lastBudget, active: M.active(),
        roomStatus: zr.status, floats: __HA_M612__.floats().map(f => f.text) };
    }""")
    print('[S7 stock shot]', json.dumps(r0, ensure_ascii=True)[:500])
    assert_true(r0['lastBudget'] and r0['lastBudget']['cost'] == 40 and r0['active'] == 4, ('S7: 5F 날짜 전환 식자재 구매', r0))
    pg.wait_for_timeout(120)
    pg.screenshot(path=str(shot_stock))

    # 1F 바 결제 장면: 1F 식당 제거 → 1F 바 + 1F 객실 · 같은 층 손님 결제 직후 캡처
    r1 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__;
      """ + HELPERS_JS + """
      M.switchFloor(0, {force:true});
      for (const z of G.zones.slice()) if (z.type === 'restaurant') __HA.eraseZone(z.id);
      const spb = findSpot(0, 4, 3) || { x: 17, y: 3 };
      const zb = __HA.paintZone('bar', spb.x, spb.y, spb.x + 3, spb.y + 2);
      __HA.paintTile(spb.x + 2, spb.y - 1, 'door');
      addR('BAR01', spb.x, spb.y); addR('BAR02', spb.x + 3, spb.y); addR('BAR02', spb.x + 2, spb.y + 1); addR('BAR02', spb.x + 3, spb.y + 2);
      M.refreshAll();
      __HA.hireStaff('server');
      for (const s of G.staff) { if (!s.stats) s.stats = { cook: 20, kind: 30, clean: 30, repair: 20, manage: 20 }; s.appliedLv = 1 + Math.floor((s.xp || 0) / 40); s.stats.kind = 60; }
      const srv = G.staff.find(s => s.role === 'server'); if (srv) { srv.floor = 0; srv.x = spb.x - 1; srv.y = spb.y; srv.path = []; srv.jobId = null; srv.state = 'idle'; }
      window.__BARPOS__ = { x: spb.x, y: spb.y };
      return { barId: zb.id, bar: M.zoneById(zb.id), bx: spb.x, by: spb.y };
    }""")
    print('[S7 bar setup]', json.dumps(r1, ensure_ascii=True)[:300])
    assert_true(r1['bar'] and r1['bar']['status'] == 'valid', ('S7: 1F 바 완공', r1))
    # 손님을 바까지 오게 시뮬레이션 후 결제 순간에 정지
    r2 = pg.evaluate("""() => {
      const G = __HA.G;
      let paidG = null, steps = 0;
      for (let i = 0; i < 4000 && !paidG; i++) {
        __HA.simulateSeconds(0.25); steps++;
        if (G.spawnT > 1.2) G.spawnT = 0.3;
        for (const g of G.guests) {
          if (g.state === 'inRoom' && g.timer > 0.2) g.timer = 0.1;
          if (g.state === 'using' && g.svcPaid && g.serviceType === 'bar') { paidG = g; break; }
        }
      }
      if (!paidG) return { ok: false, steps, guests: G.guests.map(g => g.state + ':' + (g.serviceType || '-')).slice(0, 8) };
      /* 일시정지 + 바 쪽 카메라 */
      const pb = document.querySelector('.spd-btn[data-spd="0"]'); if (pb) pb.click();
      try { if (window.__HA_VIEW3D__ && __HA_VIEW3D__.focusTile) { const bp = window.__BARPOS__ || {x: 17, y: 3}; __HA_VIEW3D__.focusTile(bp.x + 1.5, bp.y + 1, 3.2); } } catch (e) {}
      return { ok: true, steps, gid: paidG.id, barServed: G.stats.barServed || 0, fees: __HA_M612__.floats().map(f => f.text) };
    }""")
    print('[S7 bar paid]', json.dumps(r2, ensure_ascii=True)[:400])
    assert_true(r2['ok'] is True, ('S7: 바 결제 장면 확보', r2))
    pg.wait_for_timeout(120)
    pg.screenshot(path=str(shot_bar))

    p = compose([str(shot_stock), str(shot_bar)],
                'M6.1.3 — 5F 날짜 전환 식자재 충원 + 1F 바 실제 결제 (384×824)',
                '전층 식당 판정 · 날짜당 1회 구매(G.m51.stockBuyDay) · 바 유료 결제 1회·팁 1회',
                ['5F 날짜 전환 → 식자재 -40원 (+12)', '1F 바 실제 유료 결제 (한 잔!)'],
                '5F 구매 1회(재고 %d) · 바 결제 barServed %d' % (r0['stock'], r2['barServed']),
                str(SHOTS / 'm613_stock_5f_and_bar_paid.png'))
    out = {'stock5F': {'day': r0['day'], 'stock': r0['stock']}, 'barPaid': r2, 'shot': p}
    report['S7_shots'] = out
    assert_true(len(errs) == 0, ('S7 errs', errs[:5]))
    ctx.close()


def main():
    only = None
    for a in sys.argv[1:]:
        if a.startswith('--only'):
            only = a.split('=')[1] if '=' in a else None
    kinds = None
    if only is not None:
        kinds = set(x.strip() for x in only.split(',') if x.strip())
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(SHOTS, exist_ok=True)
    rp = DATA / 'm613_report.json'
    report = {'build': BUILD, 'title': 'M6.1.3 P1 4건 마감 (전층 식자재·id 복원·상한 정리·구 세이브) + 바 실제 결제 QA'}
    if kinds is not None and rp.exists():
        try:
            old = json.loads(rp.read_text(encoding='utf-8'))
            if old.get('build') == BUILD:
                report.update(old)
        except Exception:
            pass
    if kinds is None or 'static' in kinds:
        run_static(report)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        try:
            if kinds is None or 's2' in kinds:
                scenario_s2_stock_allfloors(b, URL, report)
            if kinds is None or 's3' in kinds:
                scenario_s3_id_restore(b, URL, report)
            if kinds is None or 's4' in kinds:
                scenario_s4_mark_cap(b, URL, report)
            if kinds is None or 's5' in kinds:
                scenario_s5_legacy_reset(b, URL, report)
            if kinds is None or 's6' in kinds:
                scenario_s6_bar_and_cook(b, URL, report)
            if kinds is None or 's7' in kinds:
                scenario_s7_shots(b, URL, report)
        finally:
            b.close()
    srv.shutdown()
    rp.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    if kinds is None:
        print('\n[ALL PASS] M6.1.3 QA — report:', str(rp))
    else:
        print('\n[PASS] M6.1.3 QA (%s)' % only)


if __name__ == '__main__':
    main()
