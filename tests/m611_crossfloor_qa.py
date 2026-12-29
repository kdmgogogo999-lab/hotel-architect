#!/usr/bin/env python3
"""M6.1.1 QA — 층간 식당 유령 서비스 P0 (GPT #484) + GPT P1 5건 + 뮤즈 #483 P1 3건

  S1 정적 검사 (BUILD=M6.1.1 · m611_fixes.js · __HA_M611__ · 문서)
  S2 P0 층간 식당: 2F/4F 객실 손님이 계단/엘리베이터로 1F 식당에 내려와 착석·주문·서빙·결제·식사
     → 왕복 10회 이상 · 손님 floor === 서비스 floorId(유령 서비스 0건) · 눈밭 결제 0건 · 스크린샷
  S3 미완공 엘리베이터 고객 탑승 0건(시공 인력만 임시 허용) → 완공 후 정상 탑승 · elevTrips/trips 정확 계수
     · 4인 정원 만원 FIFO 대기 · 계단 전용 경로
  S4 384×824 레이아웃: 도크/검사창 열림 시 레일 44px 이상(또는 현재 층 1버튼) · 우측 6px 여백
     · 검사창 제목 ↔ 엘리베이터 배지 겹침 0 · 계절 배너 ↔ 알약·토스트 겹침 0
     · 5F 완공 로드맵 문구 · 빈 2F 상층 안내('로비' 0건) · '2층 여는 비용' · 스크린샷
  S5 dirty 청소 중 missing_furniture 잔재 0건 (1F·2F 모두 CLEANING 공통 표시)
"""
import os, sys, json, threading, http.server, socketserver, functools
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = ("/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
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


def assert_true(cond, msg, extra=None):
    if not cond:
        raise AssertionError(json.dumps([msg, extra], ensure_ascii=False, default=str)[:1800])


def skip_opening(pg):
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if r:
        pg.mouse.dblclick(r[0], r[1]); pg.wait_for_timeout(700)
    pg.evaluate("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} }")
    pg.wait_for_timeout(200)
    for _ in range(4):
        rr = pg.evaluate("() => { const e=document.getElementById('m49Opening'); const b=document.getElementById('m49StartBtn'); if(!e||e.hidden||!b) return null; const r=b.getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]; }")
        if not rr:
            break
        pg.mouse.click(rr[0], rr[1]); pg.wait_for_timeout(300)
    pg.evaluate("() => { try { if (window.__HA_M34__ && __HA_M34__.enterGame && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} }")
    pg.wait_for_timeout(260)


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
    m611 = (PROJ / 'm2_parts' / 'm611_fixes.js').read_text(encoding='utf-8')
    m61 = (PROJ / 'm2_parts' / 'm61_floors.js').read_text(encoding='utf-8')
    m51 = (PROJ / 'm2_parts' / 'm51_extras.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes = PROJ / 'M6_1_1_NOTES.md'
    qa = PROJ / 'tests' / 'm611_crossfloor_qa.py'
    st = {
        'build_tag': 'BUILD=M6.3.3' in html and 'data-build-end="M6.3.3"' in html,
        'diag_build': "build: 'M6.3.3'" in html and 'copyVersion = \'M6.3.3\'' in html,
        'm611_part_in_html': 'window.__HA_M611__ = {' in html and "build: 'M6.3.3'" in m611,
        'm611_features': all(s in m611 for s in ['m611SeatPath', 'm611ReachAt', 'm611ValidateServiceStates', 'm611CleanupGhostsOnLoad',
                                                 'm611FixTopOverlays', 'm611AdjustElevBadge', 'm611UpdateRoadmapCopy', 'm611SyncRoomStatusAll',
                                                 'badgeVsInspect', 'overlayState', 'pingElev']),
        'm61_transit_ready': 'ready: inst.state === \'ready\'' in m61 and 'm61CanUseTransit' in m61 and 'm61ElevReadyAt' in m61,
        'm61_elevtrips': 'M61.stats.elevTrips' in m61 and 'E.trips = (E.trips || 0) + 1' in m61,
        'm61_floor_cost_copy': '층 여는 비용' in m61 and '도전 비용' not in m61,
        'm61_samefloor_prefer': "((a.floorId | 0) === gf) ? 0 : 1" in m61,
        'm61_part_min44': ("rail.classList.add('c3')" in m61.split('function m61RailFit')[1].split('function m61RailSync')[0]) and ('classes[i]' not in m61) and ('height: 26px' not in m61),
        'm51_floor_guard': 'm51TargetOk' in m51 and 'm51SeatPath' in m51 and 'm51FloorOf' in m51,
        'm611_no_external': ('http://' not in m611) and ('https://' not in m611),
        'notes_exists': notes.exists() and 'M6.1.1' in notes.read_text(encoding='utf-8'),
        'roadmap_m611': (('BUILD=M6.3.3' in roadmap or 'BUILD=M6.2.3' in roadmap)) and ('M6.2.3' in roadmap),
        'readme_m611': (('BUILD=M6.3.3' in readme or 'BUILD=M6.2.3' in readme)) and 'tests/m611_crossfloor_qa.py' in readme,
        'readme_clean': ('backup/' not in readme and 'user_saved_values' not in readme and '@gmail' not in readme),
        'qa_exists': qa.exists(),
    }
    report['static'] = st
    print('[static]', json.dumps(st, ensure_ascii=False))
    assert_true(all(st.values()), ('static fail', {k: v for k, v in st.items() if not v}))


# =============================================================================
# S2 — P0 층간 식당: 2F/4F → 1F 식당 왕복 10회 + 유령 서비스 0건
# =============================================================================
def scenario_dining(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(1300)
    skip_opening(pg)

    r0 = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} const G = __HA.G; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 200000; G.goals.completed = 2;
      try { __HA_M50__.setLabels(false); } catch(e) {}
      __HA.refreshZones();
      const M = __HA_M61__;
      const out = { unlocks: [] };
      for (const f of [1,2,3]) { const u = M.unlock(f); out.unlocks.push({ f, ok: u.ok, reason: u.reason }); }
      const findSpots = (f, n, w, hh) => {
        M.switchFloor(f, {force:true});
        const spots = [];
        for (let y = 1; y < G.rows - 2 && spots.length < n; y++) for (let x = 1; x < G.cols - 3 && spots.length < n; x++) {
          let ok = true;
          for (let dy = 0; dy < hh && ok; dy++) for (let dx = 0; dx < w; dx++) {
            const t = G.tiles[y+dy] && G.tiles[y+dy][x+dx];
            if (!t || t.wall || t.door || t.floor === 'road' || __HA.itemAt(x+dx, y+dy) || __HA.zoneAt(x+dx, y+dy)) { ok = false; break; }
          }
          if (ok) spots.push({x, y});
        }
        return spots;
      };
      out.placed = [];
      for (const f of [0,1,2,3]) {
        const sp = findSpots(f, 1, 1, 1)[0];
        const inst = __HA.tryPlaceItem('COM02', sp.x, sp.y, 0);
        out.placed.push({ f, item: 'COM02', uid: inst && inst.uid, x: sp.x, y: sp.y });
      }
      for (const f of [0,1]) {
        const sp = findSpots(f, 1, 2, 2)[0];
        const inst = __HA.tryPlaceItem('COM01', sp.x, sp.y, 0);
        out.placed.push({ f, item: 'COM01', uid: inst && inst.uid, x: sp.x, y: sp.y });
      }
      M.switchFloor(0, {force:true});
      __HA.hireStaff('builder');
      out.jobs = M.jobs().filter(j => j.kind === 'build').length;
      return out;
    }""")
    print('[S2 place]', json.dumps(r0, ensure_ascii=True)[:500])
    assert_true(all(u['ok'] for u in r0['unlocks']), ('S2: 2~4F 해금', r0['unlocks']))
    assert_true(r0['jobs'] >= 6, ('S2: 계단·엘리베이터 시공 job', r0['jobs']))

    r1 = pg.evaluate("""() => {
      const M = __HA_M61__, G = __HA.G;
      let steps = 0;
      for (let i = 0; i < 900; i++) {
        __HA.simulateSeconds(0.5); steps++;
        const pend = M.allInstances ? M.allInstances().filter(i => i.state !== 'ready').length : 0;
        const jobs = M.jobs().filter(j => j.kind === 'build').length;
        if (i > 5 && pend === 0 && jobs === 0) break;
      }
      return { steps, transit: M.floors().map(f => f.transits), elevTrips: M.stats().elevTrips };
    }""")
    print('[S2 build]', json.dumps(r1, ensure_ascii=True)[:300])
    assert_true(r1['transit'][0] >= 2 and r1['transit'][1] >= 2 and r1['transit'][2] >= 1 and r1['transit'][3] >= 1, ('S2: 전 층 수직 이동 완공', r1['transit']))

    r2 = pg.evaluate("""() => {
      const M = __HA_M61__, G = __HA.G;
      const out = {};
      M.switchFloor(0, {force:true});
      for (const z of G.zones.slice()) if (z.type === 'room') __HA.eraseZone(z.id);
      const rx = 17, ry = 3;
      const z = __HA.paintZone('restaurant', rx, ry, rx + 5, ry + 2);
      __HA.paintTile(rx + 2, ry - 1, 'door');
      const add = (id, x, y) => { const it = __HA.tryPlaceItem(id, x, y, 0); if (it) { it.state = 'ready'; it.progress = 1; } return it; };
      add('RES03', rx, ry); add('RES01', rx + 3, ry); add('RES01', rx + 4, ry); add('RES01', rx + 5, ry);
      add('RES01', rx + 3, ry + 2); add('RES01', rx + 4, ry + 2); add('RES07', rx + 5, ry + 2);
      for (let i = G.jobs.length - 1; i >= 0; i--) if (G.jobs[i].kind === 'build') G.jobs.splice(i, 1);
      __HA.refreshZones();
      out.rest = { id: z.id, status: z.status, reasons: z.reasonCodes, floorId: z.floorId };
      out.rooms = [];
      for (const f of [1, 3]) {
        M.switchFloor(f, {force:true});
        let zx = -1, zy = -1;
        for (let y = 1; y < G.rows - 4 && zx < 0; y++) for (let x = 1; x < G.cols - 5; x++) {
          let ok = true;
          for (let yy = y; yy < y + 3 && ok; yy++) for (let xx = x; xx < x + 4; xx++) {
            const t = G.tiles[yy][xx]; if (!t || t.wall || t.door || t.floor === 'road' || __HA.itemAt(xx, yy) || __HA.zoneAt(xx, yy)) { ok = false; break; }
          }
          if (ok) { zx = x; zy = y; break; }
        }
        const rz = __HA.paintZone('room', zx, zy, zx + 3, zy + 2);
        __HA.paintTile(zx + 1, zy - 1, 'door');
        const bed = __HA.tryPlaceItem('bed_001', zx, zy, 0); if (bed) { bed.state = 'ready'; bed.progress = 1; }
        for (let i = G.jobs.length - 1; i >= 0; i--) if (bed && G.jobs[i].targetUid === bed.uid) G.jobs.splice(i, 1);
        __HA.refreshZones();
        out.rooms.push({ f, zid: rz.id, status: rz.status, reasons: rz.reasonCodes });
      }
      M.switchFloor(0, {force:true});
      __HA.hireStaff('server'); __HA.hireStaff('chef');
      for (const s of G.staff) { if (!s.stats) s.stats = { cook: 20, kind: 30, clean: 30, repair: 20, manage: 20 }; s.appliedLv = 1 + Math.floor((s.xp||0)/40); if (s.role === 'chef' || s.role === 'server') s.stats.cook = 60; }
      out.cash = G.cash;
      return out;
    }""")
    print('[S2 setup]', json.dumps(r2, ensure_ascii=True)[:400])
    assert_true(r2['rest']['status'] == 'valid' and r2['rest']['floorId'] == 0, ('S2: 1F 레스토랑 유효', r2['rest']))
    assert_true(all(r['status'] == 'valid' for r in r2['rooms']), ('S2: 2F·4F 객실 유효', r2['rooms']))

    r3 = pg.evaluate("""() => {
      const M = __HA_M61__, G = __HA.G;
      const events = [];
      const ghosts = [];
      let served = 0, lastServes = 0, lastStair = 0, lastElev = 0;
      let eyePay = 0, bubbleBad = 0, eyeServes = 0, elevArrivals = 0, lastDingAt = null, upServes = 0;
      const upServeSet = {};
      const logged = {};
      const guestStartFloor = {};
      G.spawnT = 0.5;
      let steps = 0;
      for (let i = 0; i < 8000; i++) {
        /* M6.2.2 — 고정 간격 스폰이 RNG 주기와 공명해 특정 층 손님만 serviceChance 롤을 계속 놓치는 현상 방지(미세 지터) */
        if (i % 37 === 0) G.spawnT = 0.2 + (i % 5) * 0.13;
        __HA.simulateSeconds(0.25); steps++;
        const dbg = __HA_M51__.debug();
        if (dbg.serves > lastServes) {
          /* 같은 스텝의 손님 층 확인 — 결제(서빙) 순간 눈밭(다른 층) 0건 */
          const ls = dbg.lastServe; const g = G.guests.find(x => x.id === ls.gid);
          const o = g && g.m51; const tbl = o ? __HA_M61__.instByUid(o.tableUid) : null;
          const gf = g ? (g.floor | 0) : -1; const tf = tbl ? (tbl.floorId | 0) : -1;
          if (gf !== tf) eyeServes++;
          const rz = g && g.stayZoneId ? __HA_M61__.zoneById(g.stayZoneId) : null;
          const roomFloor = rz ? (rz.floorId | 0) : -1;
          if (roomFloor > 0) { upServes++; upServeSet[roomFloor] = (upServeSet[roomFloor] || 0) + 1; }
          events.push({ t: 'serve', gid: ls.gid, fee: ls.fee, gf, tf, roomFloor });
          lastServes = dbg.serves; served = dbg.serves;
        }
        const ms = M.stats();
        for (const g of G.guests) {
          const o = g.m51;
          if (o) {
            if (!guestStartFloor[g.id] && o.phase === 'walk') {
              /* 처음 잡은 순간의 층 = 객실 층(2F/4F) 이면서 목적지(1F)와 다름을 기록 */
              const tbl0 = __HA_M61__.instByUid(o.tableUid);
              guestStartFloor[g.id] = { floor: g.floor | 0, tableFloor: tbl0 ? (tbl0.floorId | 0) : -1 };
            }
            const tbl = __HA_M61__.instByUid(o.tableUid);
            const tf = tbl ? (tbl.floorId | 0) : -1;
            const key = g.id + ':' + o.phase;
            if (!logged[key]) {
              logged[key] = 1;
              events.push({ t: 'phase', gid: g.id, phase: o.phase, floor: g.floor | 0, tf, startFloor: guestStartFloor[g.id] || null });
            }
            if (o.phase !== 'walk' && (g.floor | 0) !== tf) ghosts.push({ kind: 'm51', gid: g.id, phase: o.phase, floor: g.floor | 0, tf, x: Math.round(g.x), y: Math.round(g.y) });
            if (g.bubble && g.bubble.indexOf('주문할게요') !== -1 && (g.floor | 0) !== tf) bubbleBad++;
          } else if ((g.state === 'waitServe' || g.state === 'using') && g.serviceUid) {
            const inst = __HA_M61__.instByUid(g.serviceUid);
            if (inst && (g.floor | 0) !== (inst.floorId | 0)) ghosts.push({ kind: 'svc', gid: g.id, state: g.state, floor: g.floor | 0, tf: inst.floorId | 0 });
          }
        }
        const E = M.elevator();
        if (E.lastDing && E.lastDing.kind === 'arrive' && E.lastDing.at !== lastDingAt) { lastDingAt = E.lastDing.at; elevArrivals++; }
        if (served >= 12 && i > 100) break;
      }
      /* 왕복 확인: 2F/4F 시작 손님이 1F에서 식사 후 1F에서 퇴장(또는 다음 서비스) */
      let back1F = 0;
      for (const g of G.guests) if ((g.floor | 0) === 0 && (g.state === 'toExit' || g.state === 'using' || g.state === 'm51')) back1F++;
      const upDiners = events.filter(e => e.t === 'phase' && e.phase === 'order' && e.startFloor && e.startFloor.floor > 0 && e.startFloor.tableFloor === 0);
      return { served, steps, events, ghosts: ghosts.slice(0, 8), ghostN: ghosts.length, eyeServes, eyePay, bubbleBad,
        elevArrivals, stairs: M.stats().stairRides, elevRides: M.stats().elevRides, elevTrips: M.stats().elevTrips,
        upDiners: upServes, upFloorSet: Object.keys(upServeSet).map(Number).sort(), upServeSet,
        m611: window.__HA_M611__ ? __HA_M611__.stats() : null, back1F,
        m51dbg: __HA_M51__.debug(), guestsN: G.guests.length };
    }""")
    out['run'] = {k: r3[k] for k in ('served', 'steps', 'ghostN', 'eyeServes', 'bubbleBad', 'elevArrivals', 'stairs', 'elevRides', 'elevTrips', 'upDiners', 'upFloorSet', 'upServeSet', 'm611', 'back1F')}
    print('[S2 run]', json.dumps(out['run'], ensure_ascii=True)[:900])
    assert_true(r3['ghostN'] == 0, ('S2: 유령 서비스 0건 (모든 착석·주문·서빙·식사 guest.floor === svc.floorId)', r3['ghosts']))
    assert_true(r3['eyeServes'] == 0, ('S2: 눈밭 결제 0건(서빙 순간 guest.floor === table.floor)', r3['eyeServes']))
    assert_true(r3['bubbleBad'] == 0, ('S2: 다른 층에서 주문 말풍선 0건', r3['bubbleBad']))
    assert_true(r3['served'] >= 10, ('S2: 1F 식당 서빙·결제 ≥10회', r3['served']))
    assert_true(r3['upDiners'] >= 10, ('S2: 2F/4F 객실 손님이 1F 식당에서 식사·결제 ≥10회', r3['upDiners'], r3['upServeSet']))
    assert_true(1 in r3['upFloorSet'] and 3 in r3['upFloorSet'], ('S2: 2F·4F 손님 모두 왕복', r3['upFloorSet'], r3['upServeSet']))
    assert_true(r3['stairs'] > 0 and r3['elevRides'] > 0, ('S2: 계단·엘리베이터 모두 실제 사용', [r3['stairs'], r3['elevRides']]))
    assert_true(r3['elevTrips'] > 0 and r3['elevTrips'] == r3['elevArrivals'] + r1.get('elevTrips', 0) or r3['elevTrips'] >= r3['elevArrivals'], ('S2: elevTrips 계수 누락 0', [r3['elevTrips'], r3['elevArrivals']]))
    assert_true(r3['m611']['ghostBlocked'] == 0 and r3['m611']['ghostServeBlocked'] == 0, ('S2: 유령 차단 카운터 0(정상 경로로만)', r3['m611']))
    out['eventsSample'] = [e for e in r3['events'] if e['t'] == 'phase' and e['phase'] in ('walk', 'order', 'eat')][:6]

    # 스크린샷 컷 A: 2F/4F 손님이 1F 식당에서 식사(eat) 중 · 컷 B: 위층에서 계단/엘리베이터로 내려오는 중
    st = pg.evaluate("""() => {
      const M = __HA_M61__, G = __HA.G;
      const M611 = window.__HA_M611__;
      M.switchFloor(0, {force:true});
      /* 컷 A: 2F/4F 손님이 1F 식당 테이블에서 eat 중 */
      for (let i = 0; i < 2400; i++) {
        __HA.simulateSeconds(0.25);
        const g = G.guests.find(x => x.m51 && x.m51.phase === 'eat' && (x.floor | 0) === 0 && x.m51.zoneId === G.zones.find(z => z.type === 'restaurant').id);
        if (g) {
          M.switchFloor(0, {force:true});
          try { __HA_M59__.dismissBanner(); } catch (eB0) {}
          try { const t = document.getElementById('toast'); if (t) t.classList.remove('show'); } catch (eT0) {}
          try { if (window.__HA_VIEW3D__ && __HA_VIEW3D__.focusTile) __HA_VIEW3D__.focusTile(19.6, 4.2, 5.2); } catch (eC0) {}
          return { ok: true, gid: g.id, phase: g.m51.phase, floor: g.floor | 0, x: Math.round(g.x), y: Math.round(g.y), bubble: g.bubble };
        }
      }
      return { ok: false };
    }""")
    print('[S2 shot A]', json.dumps(st, ensure_ascii=True)[:300])
    pg.wait_for_timeout(450)
    pg.screenshot(path=str(SHOTS / '_m611_dining_a.png'))

    st2 = pg.evaluate("""() => {
      const M = __HA_M61__, G = __HA.G;
      for (let i = 0; i < 2400; i++) {
        __HA.simulateSeconds(0.25);
        /* 위층(2F/4F)에서 1F 식당으로 이동 중(walk) 또는 엘리베이터 탑승/도착 순간 */
        const g = G.guests.find(x => x.m51 && x.m51.phase === 'walk' && (x.floor | 0) > 0);
        if (g) {
          M.switchFloor(g.floor | 0, {force:true});
          try { __HA_M59__.dismissBanner(); } catch (eB1) {}
          try { const t = document.getElementById('toast'); if (t) t.classList.remove('show'); } catch (eT1) {}
          try { if (window.__HA_VIEW3D__ && __HA_VIEW3D__.focusTile) __HA_VIEW3D__.focusTile(g.x, g.y, 3.4); } catch (eC1) {}
          return { ok: true, gid: g.id, floor: g.floor | 0, x: Math.round(g.x), y: Math.round(g.y), bubble: g.bubble, path: (g.path || []).length };
        }
      }
      return { ok: false };
    }""")
    print('[S2 shot B]', json.dumps(st2, ensure_ascii=True)[:300])
    pg.wait_for_timeout(450)
    pg.screenshot(path=str(SHOTS / '_m611_dining_b.png'))
    pg.evaluate("() => { __HA_M61__.switchFloor(0, {force:true}); }")

    p1 = compose([str(SHOTS / '_m611_dining_a.png'), str(SHOTS / '_m611_dining_b.png')],
                 'M6.1.1 — 2F/4F 손님이 1F 식당에 내려와 착석·결제 (384×824)',
                 '층간 식당 floorId+zoneId+instUid 강제 · 위층 손님은 계단/엘리베이터로 내려온 뒤에만 주문·결제',
                 ['1F 식당 착석·식사(floor 0 = 식당 0)', '4F→1F 이동 중(계단·엘리베이터)'],
                 'QA ALL PASS · 서빙 %d(2F/4F %d) · 유령 0 · 눈밭결제 0 · 계단 %d · 엘리베이터 %d' % (r3['served'], r3['upDiners'], r3['stairs'], r3['elevRides']),
                 str(SHOTS / 'm611_crossfloor_dining_ok.png'))
    out['shot_path'] = p1
    report['S2_dining'] = out
    assert_true(len(errs) == 0, ('S2 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S3 — 미완공 엘리베이터 고객 탑승 0 · elevTrips · 4인 FIFO · 계단 전용 경로
# =============================================================================
def scenario_elevator(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(1300)
    skip_opening(pg)

    r0 = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} const G = __HA.G; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 200000; G.goals.completed = 2;
      try { __HA_M50__.setLabels(false); } catch(e) {}
      __HA.refreshZones();
      const M = __HA_M61__;
      M.unlock(1);
      /* M6.2.2 — 해금 시 자동 보장되는 랜딩 계단(ready)은 '미완공 엘리베이터뿐' 전제를 위해 제거한다
       * M6.2.3 — 위층(1) 먼저 제거(아래층 코어가 사라진 순간 m61EnsureTransitPair 가 1F 코어를 다시 붙이지 않도록) */
      for (const f of [1, 0]) {
        M.switchFloor(f, {force:true});
        for (let i = G.instances.length - 1; i >= 0; i--) if (G.instances[i] && G.instances[i].source === 'landing') G.instances.splice(i, 1);
        __HA.refreshZones();
      }
      const findSpots = (f, w, hh) => {
        M.switchFloor(f, {force:true});
        for (let y = 1; y < G.rows - 2; y++) for (let x = 1; x < G.cols - 3; x++) {
          let ok = true;
          for (let dy = 0; dy < hh && ok; dy++) for (let dx = 0; dx < w; dx++) {
            const t = G.tiles[y+dy] && G.tiles[y+dy][x+dx];
            if (!t || t.wall || t.door || t.floor === 'road' || __HA.itemAt(x+dx, y+dy) || __HA.zoneAt(x+dx, y+dy)) { ok = false; break; }
          }
          if (ok) return {x, y};
        }
        return null;
      };
      const out = { placed: [] };
      /* 1F·2F 엘리베이터(COM01)를 시공 대기(pending_build) 그대로 둔다 — builder 미고용 */
      for (const f of [0, 1]) {
        const sp = findSpots(f, 2, 2);
        const inst = __HA.tryPlaceItem('COM01', sp.x, sp.y, 0);
        out.placed.push({ f, uid: inst && inst.uid, x: sp.x, y: sp.y, state: inst && inst.state });
      }
      /* 2F 객실(사다리 없음 — 엘리베이터 미완공) */
      M.switchFloor(1, {force:true});
      const sp2 = findSpots(1, 4, 3);
      const rz = __HA.paintZone('room', sp2.x, sp2.y, sp2.x + 3, sp2.y + 2);
      __HA.paintTile(sp2.x + 1, sp2.y - 1, 'door');
      const bed = __HA.tryPlaceItem('bed_001', sp2.x, sp2.y, 0); if (bed) { bed.state = 'ready'; bed.progress = 1; }
      for (let i = G.jobs.length - 1; i >= 0; i--) if (bed && G.jobs[i].targetUid === bed.uid) G.jobs.splice(i, 1);
      __HA.refreshZones();
      out.room2 = { zid: rz.id, status: rz.status, reasons: rz.reasonCodes, spot: [sp2.x, sp2.y] };
      M.switchFloor(0, {force:true});
      out.freeRooms = __HA_M602__.freeRoomsLen();
      out.transitReady = M.elevatorReadyAt(0) || M.elevatorReadyAt(1);
      /* 시공 인력(actor=staff)은 미완공 엘리베이터 경로 허용, 고객(actor=null/guest)은 불가 */
      const E0 = M.elevByFloor ? null : null;
      const elev1 = M.allInstances().find(i => i.itemId === 'COM01' && (i.floorId|0) === 1);
      const acc = __HA.instAccess(elev1)[0];
      out.pathGuest = M.path(0, G.entry.x, G.entry.y, 1, acc[0], acc[1], null) ? 'found' : null;
      const fakeStaff = { isGuest: false, role: 'builder', floor: 0, x: G.entry.x, y: G.entry.y };
      const ps = M.path(0, G.entry.x, G.entry.y, 1, acc[0], acc[1], fakeStaff);
      out.pathStaff = ps ? ps.map(s => s.link || 'step').filter(x => x === 'elevator' || x === 'stairs') : null;
      return out;
    }""")
    print('[S3 setup]', json.dumps(r0, ensure_ascii=True)[:700])
    assert_true(r0['transitReady'] is False, ('S3: 엘리베이터 미완공 상태', r0))
    assert_true(all(p['state'] == 'pending_build' for p in r0['placed']), ('S3: 엘리베이터 build 대기', r0['placed']))
    assert_true(r0['room2']['status'] != 'valid', ('S3: 미완공 엘리베이터뿐이면 2F 객실은 예약 불가', r0['room2']))
    assert_true(r0['freeRooms'] == 1, ('S3: freeRooms 는 1F 객실만', r0['freeRooms']))
    assert_true(r0['pathGuest'] is None, ('S3: 고객 경로에 미완공 엘리베이터 0', r0['pathGuest']))
    assert_true(r0['pathStaff'] is not None and 'elevator' in r0['pathStaff'], ('S3: 시공 인력은 미완공 엘리베이터 임시 허용', r0['pathStaff']))

    # 고객을 스폰해 60초 — 2F로 올라가거나 엘리베이터를 타는 손님 0건
    r1 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__;
      G.spawnT = 0.2;
      let ridden = 0, on2F = 0, waits = 0, spur = 0;
      for (let i = 0; i < 240; i++) {
        __HA.simulateSeconds(0.25);
        const E = M.elevator();
        ridden = Math.max(ridden, E.riders.length, M.stats().elevRides);
        waits = Math.max(waits, E.wait.length);
        for (const g of G.guests) { if ((g.floor | 0) > 0) on2F++; if (g.m61Elev) waits++; }
      }
      return { guests: G.guests.length, ridden, on2F, waits, elevTrips: M.stats().elevTrips, elevRides: M.stats().elevRides };
    }""")
    print('[S3 blocked]', json.dumps(r1, ensure_ascii=True)[:400])
    assert_true(r1['on2F'] == 0 and r1['ridden'] == 0 and r1['elevRides'] == 0 and r1['waits'] == 0, ('S3: 미완공 엘리베이터 고객 탑승 0건', r1))

    # 시공 인력 고용 → 완공 → 이제 고객 탑승 가능
    r2 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__;
      __HA.hireStaff('builder');
      G.guests.length = 0; G.spawnT = 99999;
      /* M6.2: 손님 직접 비울 때 남은 예약(프런트·침대 in_use) 정리 (r1 도중 체크인 중이던 손님) */
      for (const it of G.instances) { if (it.reserved && it.reserved.length) { it.reserved = []; if (it.state === 'in_use') it.state = 'ready'; } }
      let steps = 0;
      for (let i = 0; i < 1200; i++) {
        __HA.simulateSeconds(0.5); steps++;
        const pend = M.allInstances().filter(i => (i.itemId === 'COM01') && i.state !== 'ready').length;
        const jobs = M.jobs().filter(j => j.kind === 'build').length;
        if (i > 4 && pend === 0 && jobs === 0) break;
      }
      /* 자동 청소 job 등 남은 작업이 끝나 2F 객실이 예약 가능해질 때까지 */
      for (let k = 0; k < 400; k++) {
        __HA.refreshZones();
        if (__HA_M602__.freeRoomsLen() >= 2) break;
        __HA.simulateSeconds(0.5);
      }
      __HA.refreshZones();
      const out = { steps, elevReady: M.elevatorReadyAt(0) && M.elevatorReadyAt(1), room2: (function(){ M.switchFloor(1,{force:true}); const z = G.zones.find(z => z.type === 'room'); const rs = __HA_M602__.roomStatus(z.id); const r = { zid: z.id, status: z.status, reasons: z.reasonCodes, rs: rs.status, open: rs.open, clean: Math.round(z.clean) }; M.switchFloor(0,{force:true}); return r; })(), freeRooms: __HA_M602__.freeRoomsLen(), elevTrips: M.stats().elevTrips, elev: M.elevator() };
      return out;
    }""")
    print('[S3 built]', json.dumps(r2, ensure_ascii=True)[:500])
    assert_true(r2['elevReady'] is True and r2['room2']['status'] == 'valid' and r2['room2']['clean'] >= 70 and r2['room2']['rs'] in ('ready', 'occupied') and r2['room2']['open'] is True, ('S3: 완공 후 2F 객실 예약 가능', r2))

    # 완공 후 정상 탑승 + elevTrips 정확 계수 (도착 1회당 +1, 중복 0)
    r3 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__;
      G.spawnT = 0.2;
      let arrivals = 0, lastAt = (M.elevator().lastDing ? M.elevator().lastDing.at : null), rides = 0, on2F = 0, maxRiders = 0, trips0 = M.elevator().trips, eTrips0 = M.stats().elevTrips;
      for (let i = 0; i < 900; i++) {
        __HA.simulateSeconds(0.25);
        const E = M.elevator();
        if (E.lastDing && E.lastDing.kind === 'arrive' && E.lastDing.at !== lastAt) { lastAt = E.lastDing.at; arrivals++; }
        rides = Math.max(rides, M.stats().elevRides);
        maxRiders = Math.max(maxRiders, E.riders.length);
        for (const g of G.guests) if ((g.floor | 0) === 1) on2F = 1;
        if (arrivals >= 8 && on2F) break;
      }
      const E = M.elevator();
      return { arrivals, rides, on2F, maxRiders, trips: E.trips, tripsDelta: E.trips - trips0, elevTrips: M.stats().elevTrips, eTripsDelta: M.stats().elevTrips - eTrips0 };
    }""")
    print('[S3 ride]', json.dumps(r3, ensure_ascii=True)[:400])
    assert_true(r3['rides'] > 0 and r3['on2F'] == 1, ('S3: 완공 후 고객이 2F로 정상 탑승', r3))
    assert_true(r3['tripsDelta'] == r3['arrivals'] and r3['eTripsDelta'] == r3['arrivals'] and r3['trips'] == r3['elevTrips'], ('S3: elevTrips/trips 도착 1회당 정확히 +1 (중복 0)', r3))
    out['tripCounting'] = r3

    # 4인 정원 만원 FIFO 대기: 엘리베이터 접근칸에 5명 손님을 세워 대기열 FIFO 검증
    r4 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__;
      /* 정리: 기존 손님 비우기 · 엘리베이터를 1F 에 대기시킴 */
      G.guests.length = 0; G.spawnT = 99999;
      /* M6.2: 직원·작업 정리(청소부 등이 엘리베이터 대기열에 끼지 않게) */
      for (const st of G.staff) { st.jobId = null; st.state = 'idle'; st.path = []; st.m61Elev = null; }
      G.jobs.length = 0;
      const E = M.__M.elev; /* 내부 상태(테스트 전용) */
      try { if (E) { E.wait = []; E.riders = []; E.state = 'idle'; E.floor = 0; E.target = 0; } } catch (eEv) {}
      /* 엘리베이터 접근칸(1F) — 2F 엘리베이터 접근칸 좌표와 같은 (x,y) */
      const elevs = M.allInstances().filter(i => i.itemId === 'COM01' && i.state === 'ready');
      const e0 = elevs.find(i => (i.floorId | 0) === 0), e1 = elevs.find(i => (i.floorId | 0) === 1);
      const cw0 = function (c) { return __HA_M61__.canWalkAt(0, c[0], c[1], null); };
      const cw1 = function (c) { return __HA_M61__.canWalkAt(1, c[0], c[1], null); };
      const acc0 = __HA.instAccess(e0).filter(cw0)[0];
      const acc1 = __HA.instAccess(e1).filter(cw1)[0];
      /* base updateGuests 가 G.guests 를 역순 순회 → 배열에 역순으로 넣어 대기열 순서를 1→5 로 만든다 */
      const ids = ['t_fifo_5','t_fifo_4','t_fifo_3','t_fifo_2','t_fifo_1'];
      for (let k = 0; k < 5; k++) {
        G.guests.push({ id: ids[k], kindId: 'x', kind: { tier: 1, ar: { arch: 'x' } }, x: acc0[0], y: acc0[1], floor: 0, isGuest: true,
          state: 'toRoom', timer: 9999, waitSec: 0, patience: 99, satisfaction: 60, paid: 0, roomUid: null, zoneId: null, stayZoneId: null,
          serviceUid: null, serviceZoneId: null, serviceType: null, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0, hadRoom: false, svcPaid: false, bubble: '', bubbleT: 0,
          path: [{ x: acc1[0], y: acc1[1], f: 1, link: 'elevator', fromF: 0 }] });
      }
      const order = [];
      let firstBoard = null, fifthRode = false, arrivals = 0, lastAt = (E.lastDing ? E.lastDing.at : null), trips0 = E.trips;
      let maxR = 0;
      for (let i = 0; i < 600; i++) {
        __HA.simulateSeconds(0.25);
        const E2 = M.elevator();
        if (E2.riders.length && !firstBoard) firstBoard = { riders: E2.riders.slice(), wait: E2.wait.slice(), floor: E2.floor };
        maxR = Math.max(maxR, E2.riders.length);
        if (E2.lastDing && E2.lastDing.kind === 'arrive' && E2.lastDing.at !== lastAt) { lastAt = E2.lastDing.at; arrivals++; }
        const g5 = G.guests.find(g => g.id === 't_fifo_5');
        if (g5 && (g5.floor | 0) === 1) fifthRode = true;
        if (fifthRode && arrivals >= 2) break;
        if (firstBoard && firstBoard.riders.length && E2.riders.length === 0 && g5 && (g5.floor|0) === 1) break;
      }
      const E2 = M.elevator();
      return { firstBoard, maxR, fifthRode, arrivals, tripsDelta: E2.trips - trips0, eTripsEq: E2.trips === M.stats().elevTrips,
        floors: G.guests.map(g => ({ id: g.id, fl: g.floor | 0, elev: g.m61Elev ? g.m61Elev.state : null })) };
    }""")
    print('[S3 fifo]', json.dumps(r4, ensure_ascii=True)[:700])
    fb = r4['firstBoard']
    # M6.3 의도적 적응: 직원이 엘리베이터 대기열에 합류할 수 있어(정상) 손님 대기열만 정확히 확인
    _w_tf = [w for w in fb['wait'] if str(w).startswith('t_fifo')] if fb else []
    assert_true(fb is not None and len(fb['riders']) == 4 and fb['riders'] == ['t_fifo_1', 't_fifo_2', 't_fifo_3', 't_fifo_4'] and _w_tf == ['t_fifo_5'], ('S3: 4인 정원·FIFO — 먼저 온 4명 탑승, 5번째 대기', fb))
    assert_true(r4['maxR'] <= 4 and r4['fifthRode'] is True, ('S3: 5번째는 다음 운행에 탑승', r4))
    assert_true(r4['eTripsEq'] is True and r4['tripsDelta'] == r4['arrivals'] and r4['arrivals'] >= 2, ('S3: FIFO 운행 elevTrips 계수', r4))
    out['fifo'] = r4

    # 계단 전용 경로: 엘리베이터를 고장 처리 → 1F→2F 경로가 계단(COM02)만 사용
    r5 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__;
      G.guests.length = 0; G.spawnT = 99999;
      /* 1F·2F 에 계단 추가(COM02) 후 즉시 완공 */
      const findSpots = (f) => {
        M.switchFloor(f, {force:true});
        for (let y = 1; y < G.rows - 2; y++) for (let x = 1; x < G.cols - 2; x++) {
          const t = G.tiles[y][x];
          if (t && !t.wall && !t.door && t.floor !== 'road' && !__HA.itemAt(x, y) && !__HA.zoneAt(x, y)) return {x, y};
        }
        return null;
      };
      for (const f of [0, 1]) {
        const sp = findSpots(f);
        const st = __HA.tryPlaceItem('COM02', sp.x, sp.y, 0);
        if (st) { st.state = 'ready'; st.progress = 1; }
        for (let i = G.jobs.length - 1; i >= 0; i--) if (G.jobs[i] && G.jobs[i].kind === 'build' && st && G.jobs[i].targetUid === st.uid) G.jobs.splice(i, 1);
      }
      /* 엘리베이터 고장 처리 → 사용 불가 */
      for (const it of M.allInstances()) if (it.itemId === 'COM01') { it.state = 'broken'; }
      M.switchFloor(0, {force:true});
      __HA.refreshZones();
      const z2 = (function(){ M.switchFloor(1,{force:true}); const z = G.zones.find(z => z.type === 'room'); const r = { zid: z.id, status: z.status, reasons: z.reasonCodes }; M.switchFloor(0,{force:true}); return r; })();
      const target = M.path(0, G.entry.x, G.entry.y, 1, 2, 2, null);
      const links = target ? target.filter(s => s.link).map(s => s.link) : null;
      /* 계단 전용 경로로 실제 이동: 합성 손님 1명 */
      let staircase = null;
      if (target) {
        const g = { id: 't_stair_1', kindId: 'x', kind: { tier: 1, ar: { arch: 'x' } }, x: G.entry.x, y: G.entry.y, floor: 0, isGuest: true,
          state: 'toRoom', timer: 9999, waitSec: 0, patience: 99, satisfaction: 60, paid: 0, roomUid: null, zoneId: null, stayZoneId: null,
          serviceUid: null, serviceZoneId: null, serviceType: null, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0, hadRoom: false, svcPaid: false, bubble: '', bubbleT: 0,
          path: JSON.parse(JSON.stringify(target)) };
        G.guests.push(g);
        const stair0 = M.stats().stairRides, elev0 = M.stats().elevRides;
        for (let i = 0; i < 400; i++) {
          __HA.simulateSeconds(0.25);
          if ((g.floor | 0) === 1) break;
        }
        staircase = { floor: g.floor | 0, stairDelta: M.stats().stairRides - stair0, elevDelta: M.stats().elevRides - elev0, w: null };
        G.guests.length = 0;
      }
      return { z2, links, staircase, elevTrips: M.stats().elevTrips };
    }""")
    print('[S3 stairs]', json.dumps(r5, ensure_ascii=True)[:600])
    assert_true(r5['z2']['status'] == 'valid' and r5['links'] is not None and len(r5['links']) >= 1 and all(l == 'stairs' for l in r5['links']), ('S3: 엘리베이터 고장 시 계단 전용 경로', r5['links']))
    assert_true(r5['staircase'] is not None and r5['staircase']['floor'] == 1 and r5['staircase']['stairDelta'] >= 1 and r5['staircase']['elevDelta'] == 0, ('S3: 계단만으로 2F 도착(엘리베이터 0회)', r5['staircase']))
    out['stairsOnly'] = r5
    report['S3_elevator'] = out
    assert_true(len(errs) == 0, ('S3 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S4 — 384×824 레이아웃: 레일 44px·여백·배지/배너 겹침 0·5F 문구·상층 안내 (+스크린샷)
# =============================================================================
def scenario_layout(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(1300)
    skip_opening(pg)

    pg.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} const G = __HA.G; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 200000;
      try { __HA_M50__.setLabels(false); } catch(e) {}
      __HA.refreshZones();
      const M = __HA_M61__;
      for (const f of [1,2,3,4]) M.unlock(f);
      M.switchFloor(0, {force:true});
    }""")
    pg.wait_for_timeout(600)

    def measure():
        return pg.evaluate("""() => {
          const rail = document.getElementById('m61FloorRail');
          const rr = rail.getBoundingClientRect();
          const vp = document.getElementById('viewport').getBoundingClientRect();
          const btns = Array.from(rail.querySelectorAll('[data-m61floor]')).map(b => { const r = b.getBoundingClientRect(); const cs = getComputedStyle(b); return { f: parseInt(b.getAttribute('data-m61floor'), 10), cls: b.className, vis: cs.display !== 'none' && r.width > 1, x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), right: Math.round(r.right), bottom: Math.round(r.bottom) }; });
          const st = document.querySelector('.side-tools').getBoundingClientRect();
          const gp = document.getElementById('guidePill'); const gr = gp.getBoundingClientRect(); const gpOn = !gp.hidden && getComputedStyle(gp).display !== 'none' && gr.height > 1;
          const dock = document.querySelector('.dock').getBoundingClientRect();
          return { cls: rail.className, rail: { x: Math.round(rr.left), y: Math.round(rr.top), w: Math.round(rr.width), h: Math.round(rr.height), right: Math.round(rr.right), bottom: Math.round(rr.bottom) },
            vp: { x: Math.round(vp.left), y: Math.round(vp.top), w: Math.round(vp.width), h: Math.round(vp.height), right: Math.round(vp.right), bottom: Math.round(vp.bottom) },
            gapRight: Math.round(vp.right - rr.right), sideBottom: Math.round(st.bottom), sideLeft: Math.round(st.left),
            guide: gpOn ? { x: Math.round(gr.left), y: Math.round(gr.top), right: Math.round(gr.right), top: Math.round(gr.top), bottom: Math.round(gr.bottom) } : null,
            dock: { top: Math.round(dock.top), h: Math.round(dock.height) }, btns,
            roadmap: (document.getElementById('m601RoadmapText') || {}).textContent || '', roadmapTitle: (document.getElementById('m601RoadmapPill') || {}).title || '',
            hint: window.__HA_M611_HINT__ || null, active: __HA_M61__.active()
          };
        }""")

    def check_layout(m, tag):
        vis = [x for x in m['btns'] if x['vis']]
        assert_true(m['gapRight'] >= 6, ('S4: 레일 우측 끝 여백 >=6px', tag, m['gapRight'], m['rail']))
        assert_true(m['rail']['right'] <= m['vp']['right'] - 6 + 0.5, ('S4: 레일이 화면 밖/끝에 붙지 않음', tag, m['rail']))
        assert_true(all(b['h'] >= 44 and b['w'] >= 44 for b in vis) and len(vis) >= 1, ('S4: 보이는 레일 버튼 전부 44×44 이상(찌그러짐 0)', tag, vis))
        assert_true(m['rail']['y'] >= m['sideBottom'] - 0.5, ('S4: 사이드 툴과 겹침 0px', tag))
        assert_true(m['rail']['bottom'] <= m['vp']['bottom'] + 0.5, ('S4: 뷰포트 안', tag, [m['rail']['bottom'], m['vp']['bottom']]))
        if m['guide'] and m['guide']['right'] > m['rail']['x']:
            assert_true(m['rail']['bottom'] <= m['guide']['top'] - 0.5, ('S4: 가이드 알약과 겹침 0px', tag, [m['rail']['bottom'], m['guide']]))
        if 'c3' in m['cls']:
            assert_true(len(vis) == 1 and 'on' in vis[0]['cls'] and vis[0]['f'] == m['active'], ('S4: 컴팩트 레일은 현재 층 1버튼(44px)', tag, vis))
        else:
            assert_true(len(vis) == 5 and [b['f'] for b in vis] == [4, 3, 2, 1, 0], ('S4: 풀 레일 5버튼', tag, vis))

    # (a) 기본(도크 열림)
    pg.evaluate("() => { try { __HA_M601__.toggleDock(false); } catch(e) {} }")
    pg.wait_for_timeout(500)
    m1 = measure(); check_layout(m1, 'dock-open')
    out['dockOpen'] = {'cls': m1['cls'], 'gapRight': m1['gapRight'], 'vis': [(b['f'], b['w'], b['h']) for b in m1['btns'] if b['vis']]}
    print('[S4 dock open]', json.dumps(out['dockOpen'], ensure_ascii=True))

    # (b) 도크 접힘
    pg.evaluate("() => { try { __HA_M601__.toggleDock(true); } catch(e) {} }")
    pg.wait_for_timeout(500)
    m2 = measure(); check_layout(m2, 'dock-collapsed')
    out['dockCollapsed'] = {'cls': m2['cls'], 'gapRight': m2['gapRight'], 'vis': [(b['f'], b['w'], b['h']) for b in m2['btns'] if b['vis']]}
    print('[S4 dock collapsed]', json.dumps(out['dockCollapsed'], ensure_ascii=True))

    # (c) 5F 완공 로드맵 문구 · 빈 2F 상층 안내
    assert_true('5F 완공' in m2['roadmap'] and '1F→5F 예정' not in m2['roadmap'], ('S4: 5F 해금 후 로드맵 문구 갱신', m2['roadmap']))
    assert_true('1F → 5F 예정' not in m2['roadmapTitle'], ('S4: 로드맵 툴팁도 갱신', m2['roadmapTitle']))
    pg.evaluate("() => { __HA_M61__.switchFloor(1, {force:true}); }")
    pg.wait_for_timeout(650)
    h2 = pg.evaluate("() => window.__HA_M611_HINT__ || null")
    print('[S4 hint 2F]', json.dumps(h2, ensure_ascii=True))
    assert_true(h2 is not None and h2['floor'] == 1 and '2층 객실/복도' in h2['text'] and '로비' not in h2['text'], ('S4: 빈 2F 안내에 "여기에 로비 자리를 그려요" 0건', h2))
    pg.evaluate("() => { __HA_M61__.switchFloor(2, {force:true}); }")
    pg.wait_for_timeout(650)
    h3 = pg.evaluate("() => window.__HA_M611_HINT__ || null")
    assert_true(h3 is not None and h3['floor'] == 2 and '3층 객실/복도' in h3['text'] and '로비' not in h3['text'], ('S4: 빈 3F 안내도 상층 문구', h3))
    out['hints'] = {'2F': h2, '3F': h3}
    pg.evaluate("() => { __HA_M61__.switchFloor(0, {force:true}); }")
    pg.wait_for_timeout(500)

    # (d) 'N층 여는 비용' 문구 + 비용 글자 크기/대비 (잠긴 카드 대신 확인 카드는 2F 해금 전에만 — 지금은 모두 해금 상태라 잠금 문구는 DOM 로직으로 검증)
    cost_copy = pg.evaluate("""() => {
      const M = __HA_M61__;
      M.__M.floors[1].unlocked = false; M.__M.floors[2].unlocked = false; M.__M.floors[3].unlocked = false; M.__M.floors[4].unlocked = false;
      M.__M.floors[0].unlocked = true;
      M.showFloorCard(1);
      const el = document.getElementById('m61FloorModal');
      const cost = el.querySelector('.m61-fm-cost');
      const cs = cost ? getComputedStyle(cost) : null;
      const txt = el.textContent.replace(/\\s+/g, ' ').trim();
      const out = { mode: el.getAttribute('data-mode'), txt, fontSize: cs ? parseFloat(cs.fontSize) : 0, color: cs ? cs.color : '', hasOld: txt.indexOf('도전 비용') !== -1, hasNew: txt.indexOf('2층 여는 비용') !== -1 };
      M.closeModal();
      for (const f of [1,2,3,4]) M.__M.floors[f].unlocked = true;
      M.refreshAll(); M.switchFloor(0, {force:true});
      return out;
    }""")
    print('[S4 cost copy]', json.dumps(cost_copy, ensure_ascii=True)[:400])
    assert_true(cost_copy['hasNew'] and not cost_copy['hasOld'], ('S4: "도전 비용" → "2층 여는 비용" 용어', cost_copy))
    assert_true(cost_copy['fontSize'] >= 12.0, ('S4: 비용 글자 크기 개선(>=12px)', cost_copy['fontSize']))
    out['costCopy'] = cost_copy
    pg.wait_for_timeout(400)

    # (e) 검사창 열림 + 엘리베이터 배지 ▼3F → 배지가 제목을 덮지 않음(모서리 이동·겹침 0)
    pg.evaluate("""() => {
      const G = __HA.G; const z = G.zones.find(z => z.type === 'room');
      try { __HA_M602__.selectZone(z.id); } catch(e) {}
      __HA_M611__.pingElev('▼3F');
    }""")
    pg.wait_for_timeout(450)
    bi = pg.evaluate("() => ({ badge: __HA_M611__.badgeVsInspect(), elev: __HA_M61__.elevBadge() })")
    print('[S4 badge vs inspect]', json.dumps(bi, ensure_ascii=True)[:500])
    assert_true(bi['badge']['badgeHidden'] is False, ('S4: 엘리베이터 배지 표시', bi))
    assert_true(bi['badge']['inspect'] is not None, ('S4: 검사창 열림', bi))
    assert_true(bi['badge']['overlap'] == 0 and bi['badge'].get('overlapPanel', 0) == 0, ('S4: 배지 ↔ 검사창 제목/패널 겹침 0px', bi['badge']))
    assert_true(bi['badge']['corner'] is True, ('S4: 검사창 열림 시 배지 모서리 클래스', bi['badge']))
    out['badgeVsInspect'] = bi
    m3 = measure(); check_layout(m3, 'inspect-open')
    out['inspectOpen'] = {'cls': m3['cls'], 'gapRight': m3['gapRight'], 'vis': [(b['f'], b['w'], b['h']) for b in m3['btns'] if b['vis']]}
    pg.screenshot(path=str(SHOTS / '_m611_rail_a.png'))

    # (f) 계절 배너 + 알약 + 토스트 겹침 0px
    pg.evaluate("""() => {
      __HA_M59__.showBanner(3, 1, true);
      const t = document.getElementById('toast'); if (t) { t.textContent = '🧪 토스트 겹침 테스트'; t.classList.add('show'); }
    }""")
    pg.wait_for_timeout(500)
    ov = pg.evaluate("() => __HA_M611__.overlayState()")
    print('[S4 overlay]', json.dumps(ov, ensure_ascii=True)[:500])
    assert_true(ov['banner'] is not None, ('S4: 계절 배너 표시', ov))
    assert_true(len(ov['overlaps']) == 0, ('S4: 계절 배너·알약·토스트 겹침 0px', ov))
    if ov['alert'] is not None and ov['banner'] is not None:
        assert_true(ov['banner']['y'] >= ov['alert']['bottom'] + 2, ('S4: 배너는 왼쪽 알약 아래', ov))
    out['overlay'] = ov
    pg.screenshot(path=str(SHOTS / '_m611_rail_b.png'))
    pg.evaluate("() => { try { __HA_M59__.dismissBanner(); } catch(e) {} const t = document.getElementById('toast'); if (t) t.classList.remove('show'); }")
    pg.wait_for_timeout(250)

    # (g) 검사창 연 상태에서 배지 겹침 0 + 레일 여백/44px + 5F 문구(도크 라인) — 스크린샷 몽타주
    #     도크 열어 5F 로드맵 문구가 보이게 함
    pg.evaluate("""() => { try { __HA_M601__.toggleDock(false); } catch(e) {} __HA_M611__.pingElev('▼3F'); }""")
    pg.wait_for_timeout(550)
    bi2 = pg.evaluate("() => ({ badge: __HA_M611__.badgeVsInspect(), roadmap: (document.getElementById('m601RoadmapText')||{}).textContent||'' })")
    assert_true(bi2['badge']['overlap'] == 0 and '5F 완공' in bi2['roadmap'], ('S4: 최종 컷 — 배지 겹침 0·5F 완공 문구', bi2))
    pg.screenshot(path=str(SHOTS / '_m611_rail_c.png'))

    p1 = compose([str(SHOTS / '_m611_rail_a.png'), str(SHOTS / '_m611_rail_c.png'), str(SHOTS / '_m611_rail_b.png')],
                 'M6.1.1 — 검사창 열림: 엘리베이터 배지 겹침 0 · 층 레일 44px/우측 6px 여백 · 5F 완공 문구 (384×824)',
                 '배지는 검사창 열리면 왼쪽 모서리(z-index 아래) · 레일은 공간 부족 시 현재 층 1버튼(44px, 탭 시 층 목록) · "2층 여는 비용"',
                 ['검사창+배지 — 제목 겹침 0 · 레일', '도크 열림 — 5F 완공! · 레일 44px 유지', '계절 배너 ↔ 알약·토스트 겹침 0px'],
                 '검증: tests/m611_crossfloor_qa.py · 배지 겹침 %dpx · 배너 겹침 %d건 · 레일 우측 여백 %dpx' % (bi['badge']['overlap'], len(ov['overlaps']), m3['gapRight']),
                 str(SHOTS / 'm611_rail_and_badge_clean.png'))
    out['shot_path'] = p1
    report['S4_layout'] = out
    assert_true(len(errs) == 0, ('S4 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S5 — dirty 청소 중 missing_furniture 잔재 0건 (1F·2F 모두 CLEANING)
# =============================================================================
def scenario_dirty(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(1300)
    skip_opening(pg)

    r = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} const G = __HA.G; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 200000;
      try { __HA_M50__.setLabels(false); } catch(e) {}
      __HA.refreshZones();
      const M = __HA_M61__;
      M.unlock(1);
      const findSpots = (f, w, hh) => {
        M.switchFloor(f, {force:true});
        for (let y = 1; y < G.rows - 2; y++) for (let x = 1; x < G.cols - 3; x++) {
          let ok = true;
          for (let dy = 0; dy < hh && ok; dy++) for (let dx = 0; dx < w; dx++) {
            const t = G.tiles[y+dy] && G.tiles[y+dy][x+dx];
            if (!t || t.wall || t.door || t.floor === 'road' || __HA.itemAt(x+dx, y+dy) || __HA.zoneAt(x+dx, y+dy)) { ok = false; break; }
          }
          if (ok) return {x, y};
        }
        return null;
      };
      /* 1F·2F 계단(COM02) 시공 → 2F 객실도 정상 연결 */
      const tr = [];
      for (const f of [0, 1]) { const sp = findSpots(f, 1, 1); const it = __HA.tryPlaceItem('COM02', sp.x, sp.y, 0); tr.push({ f, uid: it && it.uid }); }
      __HA.hireStaff('builder');
      for (let i = 0; i < 400; i++) {
        __HA.simulateSeconds(0.5);
        const pend = M.allInstances().filter(x => (x.itemId === 'COM02') && x.state !== 'ready').length;
        const jobs = M.jobs().filter(j => j.kind === 'build').length;
        if (i > 4 && pend === 0 && jobs === 0) break;
      }
      /* 2F 객실 생성(연결된 상태) */
      M.switchFloor(1, {force:true});
      const sp2 = findSpots(1, 4, 3);
      const z2 = __HA.paintZone('room', sp2.x, sp2.y, sp2.x + 3, sp2.y + 2);
      __HA.paintTile(sp2.x + 1, sp2.y - 1, 'door');
      const bed2 = __HA.tryPlaceItem('bed_001', sp2.x, sp2.y, 0); if (bed2) { bed2.state = 'ready'; bed2.progress = 1; }
      for (let i = G.jobs.length - 1; i >= 0; i--) if (bed2 && G.jobs[i] && G.jobs[i].targetUid === bed2.uid && G.jobs[i].kind === 'build') G.jobs.splice(i, 1);
      __HA.refreshZones();
      const room2Init = { zid: z2.id, status: z2.status, reasons: (z2.reasonCodes || []).slice() };
      /* 1F 기존 객실: 침대 dirty + 청소 job */
      M.switchFloor(0, {force:true});
      const z1 = G.zones.find(z => z.type === 'room');
      const bed1 = G.instances.find(it => it.itemId.indexOf('bed') === 0 && it.x >= z1.x1 && it.x <= z1.x2 && it.y >= z1.y1 && it.y <= z1.y2);
      bed1.state = 'dirty'; z1.clean = 40;
      __HA.enqueueJob('clean', bed1.uid, z1.id);
      /* 2F 객실도 dirty + 청소 job */
      bed2.state = 'dirty'; z2.clean = 35;
      __HA.enqueueJob('clean', bed2.uid, z2.id);
      __HA.refreshZones();
      __HA.simulateSeconds(0.25);
      /* 두 번 연속 refreshZones — 예전 soft 플래그 토글 깜빡임 회귀 검증 */
      __HA.refreshZones(); __HA.refreshZones();
      try { __HA_M602__.syncRoomStatuses(); } catch (eS) {}   /* 라이브 updateHud 가 매 250ms 하는 동기화 */
      const check = (zid) => { const z = __HA_M61__.__M.zoneAll.get(zid); const rs = __HA_M602__.roomStatus(zid); return { zid, status: z.status, reasons: (z.reasonCodes || []).slice(), m34: z.m34Status, rsStatus: rs.status, rsLabel: rs.statusLabel, rsMissing: rs.missing, jobs: __HA_M602__.zoneCleanJobs(zid).length }; };
      const c1 = check(z1.id), c2 = check(z2.id);
      /* 검사창(1F): 청소 중 문구 · '필수 가구' 0 */
      try { __HA_M602__.selectZone(z1.id); } catch (e) {}
      const insp = (document.getElementById('inspectBody') || {}).textContent || '';
      return { room2Init, c1, c2, inspClean: insp.indexOf('청소 중') !== -1, inspMissing: insp.indexOf('필수 가구') !== -1 || insp.indexOf('missing_furniture') !== -1, m611: window.__HA_M611__.stats() };
    }""")
    print('[S5 dirty]', json.dumps(r, ensure_ascii=True)[:700])
    assert_true(r['room2Init']['status'] == 'valid', ('S5: 2F 객실 유효(계단 연결)', r['room2Init']))
    for c, tag in ((r['c1'], '1F'), (r['c2'], '2F')):
        assert_true('missing_furniture' not in c['reasons'], ('S5: ' + tag + ' dirty 청소 중 missing_furniture 잔재 0', c))
        assert_true(c['rsStatus'] == 'cleaning' and c['rsMissing'] is False and '청소 중' in c['rsLabel'], ('S5: ' + tag + ' m602RoomStatus = CLEANING', c))
        assert_true(c['m34'] == 'CLEANING', ('S5: ' + tag + ' 캔버스 배지 코드 CLEANING', c))
        assert_true(c['jobs'] >= 1, ('S5: ' + tag + ' 청소 job 유지', c))
    assert_true(r['inspClean'] is True and r['inspMissing'] is False, ('S5: 검사창 청소 중 표시 · 필수 가구 누락 오표시 0', r))
    out['zones'] = {'1F': r['c1'], '2F': r['c2']}
    report['S5_dirty'] = out
    assert_true(len(errs) == 0, ('S5 errs', errs[:5]))
    ctx.close()


def main():
    only = None
    for a in sys.argv[1:]:
        if a.startswith('--only'):
            only = a.split('=')[1] if '=' in a else None
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(SHOTS, exist_ok=True)
    rp = DATA / 'm611_report.json'
    report = {'build': BUILD, 'title': 'M6.1.1 층간 식당 유령서비스 P0 + GPT/뮤즈 P1 QA'}
    if only in (None, 'static'):
        run_static(report)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        try:
            if only in (None, 'dining'):
                scenario_dining(b, URL, report)
            if only in (None, 'elevator'):
                scenario_elevator(b, URL, report)
            if only in (None, 'layout'):
                scenario_layout(b, URL, report)
            if only in (None, 'dirty'):
                scenario_dirty(b, URL, report)
        finally:
            b.close()
    srv.shutdown()
    rp.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    if only is None:
        print('\n[ALL PASS] M6.1.1 QA — report:', str(rp))
    else:
        print('\n[PASS] M6.1.1 QA (%s)' % only)


if __name__ == '__main__':
    main()
