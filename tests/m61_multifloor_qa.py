#!/usr/bin/env python3
"""M6.1 QA — 1~5층 다층 호텔 (GPT #460/#477) + Round 4 P1 (뮤즈 #456/#476)

  S1 정적 검사 (빌드 태그·파트·문서)
  S2 기존 1F 저장값 → floorId=0 무손실 마이그레이션 · 재로드 보존
  S3 2F→3F→4F→5F 실제 해금(레일→확인 카드→축하 카드) → 계단·엘리베이터 시공(인부 층간 이동)
     → 5F 객실 배치 → 손님 1F→엘리베이터→5F 입실→결제(+12%)→퇴실→청소(floorId=4)→1F 복귀
     → 페이지 완전 재로드 보존 · 5층 축하 카드
  S4 전 층 clean<70 자동 청소 job (floorId+zoneId)
  S5 뷰 프리미엄 0/3/6/9/12% 정산
  S6 384×824 레일·HUD 겹침·잘림 0px + 스크린샷
  S7 오프닝 3컷 시계 정지·컴팩트·컷3 건너뛰기 제거
  S8 3★ 교체 슬롯 연동 · Undo(paidCost 정확 복구) · roomStatus 공통 적용
"""
import os, sys, json, threading, http.server, socketserver, functools, hashlib, re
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
        pg.mouse.dblclick(r[0], r[1])
        pg.wait_for_timeout(700)
    pg.evaluate("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} }")
    pg.wait_for_timeout(200)
    for _ in range(4):
        rr = pg.evaluate("() => { const e=document.getElementById('m49Opening'); const b=document.getElementById('m49StartBtn'); if(!e||e.hidden||!b) return null; const r=b.getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]; }")
        if not rr:
            break
        pg.mouse.click(rr[0], rr[1])
        pg.wait_for_timeout(300)
    pg.evaluate("() => { try { if (window.__HA_M34__ && __HA_M34__.enterGame && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} }")
    pg.wait_for_timeout(260)


def center_of(pg, sel):
    return pg.evaluate("""(sel) => { const el = document.querySelector(sel); if (!el) return null; const r = el.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return null; return [r.left + r.width/2, r.top + r.height/2, r.width, r.height]; }""", sel)


def click_sel(pg, sel):
    c = center_of(pg, sel)
    assert_true(c is not None, ('click target missing', sel))
    pg.mouse.click(c[0], c[1])
    return c


def click_rail_floor(pg, f, wait=350):
    """M6.1.1 — 층 레일 버튼 클릭. 컴팩트(c3: 현재 층 1버튼 44px)면 눌러서 층 목록에서 선택."""
    c = center_of(pg, f'[data-m61floor="{f}"]')
    if c is None or c[2] < 44 or c[3] < 44:
        c2 = center_of(pg, '.m61-rail-btn.on')
        assert_true(c2 is not None, ('rail compact button missing', f))
        pg.mouse.click(c2[0], c2[1]); pg.wait_for_timeout(300)
        item = center_of(pg, f'[data-m61pick="{f}"]')
        assert_true(item is not None, ('rail list pick missing', f))
        pg.mouse.click(item[0], item[1]); pg.wait_for_timeout(wait)
        return item
    pg.mouse.click(c[0], c[1]); pg.wait_for_timeout(wait)
    return c


def compose(panels, title, subtitle, labels, foot, out_path, panel_w=300):
    """panels: list of (img_path, crop_rect or None) → 가로 몽타주"""
    try:
        font = ImageFont.truetype(KONG_FONT, 19)
        font_s = ImageFont.truetype(KONG_FONT, 14)
    except Exception:
        font = ImageFont.load_default()
        font_s = font
    imgs = []
    for p in panels:
        im = Image.open(p).convert('RGB')
        imgs.append(im)
    w = panel_w
    heights = [int(im.height * w / im.width) for im in imgs]
    ph = max(heights)
    gap = 12
    pad = 18
    head = 78
    foot_h = 70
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
    m61 = (PROJ / 'm2_parts' / 'm61_floors.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes = PROJ / 'M6_1_NOTES.md'
    qa = (PROJ / 'tests' / 'm61_multifloor_qa.py')
    st = {
        'build_tag': 'BUILD=M6.3.1' in html and 'data-build-end="M6.3.1"' in html,
        'diag_build': "build: 'M6.3.1'" in html and 'copyVersion = \'M6.3.1\'' in html,
        'm61_part_in_html': 'window.__HA_M61__ = {' in html and "build: 'M6.3.1'" in m61,
        'm61_features': all(s in m61 for s in ['m61FromG', 'm61UnlockCost', 'm61ViewPremiumPct', 'm61SwitchFloor', 'm61ShowCelebration',
                                               'm61EnsureRail', 'm61DijkstraMulti', 'm61ElevTick', 'm61UndoSwap', 'm61ShowFloorCard',
                                               'm61UndoBar', 'm61RailFit', 'm61HudFix', 'M61.unlockCost', 'seen5F']),
        'm61_no_external': ('http://' not in m61) and ('https://' not in m61),
        'notes_exists': notes.exists() and 'M6.1' in notes.read_text(encoding='utf-8'),
        'roadmap_m61': ('BUILD=M6.3.1' in roadmap or 'BUILD=M6.2.3' in roadmap) and 'M6.1' in roadmap,
        'readme_m61': ('BUILD=M6.3.1' in readme or 'BUILD=M6.2.3' in readme) and 'M6.1' in readme and 'tests/m61_multifloor_qa.py' in readme,
        'readme_clean': ('backup/' not in readme and 'user_saved_values' not in readme and '@gmail' not in readme),
        'qa_exists': qa.exists(),
    }
    report['static'] = st
    print('[static]', json.dumps(st, ensure_ascii=False))
    assert_true(all(st.values()), ('static fail', {k: v for k, v in st.items() if not v}))


# =============================================================================
# S2 — 기존 1F 저장값 무손실 마이그레이션
# =============================================================================
def scenario_migration(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1300)
    skip_opening(pg)

    r = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {}
      const G = __HA.G; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 12345;
      const z = G.zones.find(z => z.type === 'room'); z.clean = 100; z.grade = 2;
      try { __HA.refreshZones(); } catch (e) {}
      G.day = 7; G.gameTime = 123.5;
      __HA.refreshZones();
      const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
      const legacy = JSON.parse(JSON.stringify(snap)); delete legacy.m61;
      /* 기준(1F) 지문 */
      const fp = (arr) => JSON.stringify(arr.map(x => [x.id || x.uid, x.type || x.itemId, x.x1, x.y1, x.x2, x.y2, x.x, x.y, Math.round(x.clean || 0), Math.round(x.paidCost || 0)]));
      const fpZ0 = fp(snap.zones), fpI0 = fp(snap.instances);
      const tilesJ = JSON.stringify(snap.tiles);
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {}  /* 다른 상태로 덮은 뒤 */
      const ok = __HA.restoreSnap(legacy);
      const G2 = __HA.G; const M = __HA_M61__;
      const f0 = M.floor(0);
      const res = {
        restoreOk: ok,
        hasM61State: !!(G2.m61 && G2.m61.version === 1),
        floorsN: M.floors().length,
        unlocked: M.floors().map(f => f.unlocked),
        active: M.active(),
        fpZ0, fpI0,
        fpZ1: fp(f0.tiles ? (G2.zones) : []), fpI1: fp(G2.instances),
        floorIds: G2.zones.map(z => z.floorId).concat(G2.instances.map(i => i.floorId || 0)),
        allFloor0: G2.zones.every(z => (z.floorId | 0) === 0) && G2.instances.every(i => (i.floorId | 0) === 0),
        cash: G2.cash, day: G2.day, gameTime: G2.gameTime, clean: f0 ? G2.zones.find(z => z.type === 'room').clean : null,
        legacyKeys: Object.keys(legacy).length,
        zonesEqual: fp(G2.zones) === fpZ0, instEqual: fp(G2.instances) === fpI0,
        tilesEqual: JSON.stringify(__HA.snapshot().tiles) === tilesJ,
        tilesW: M.serialize().floors[0].tiles.w, tilesH: M.serialize().floors[0].tiles.h,
      };
      /* 저장 → 다음 단계에서 reload 검증용 */
      __HA.saveState(true);
      res.saved = true;
      return res;
    }""")
    out['legacy'] = r
    print('[S2 legacy]', json.dumps({k: r[k] for k in ('restoreOk', 'hasM61State', 'floorsN', 'unlocked', 'active', 'allFloor0', 'cash', 'day', 'zonesEqual', 'instEqual', 'tilesEqual', 'tilesW', 'tilesH')}, ensure_ascii=False))
    assert_true(r['restoreOk'] is True, ('S2: legacy restore ok', r))
    assert_true(r['hasM61State'] is True and r['floorsN'] == 5, ('S2: floors[0..4] 생성', r))
    assert_true(r['unlocked'] == [True, False, False, False, False] and r['active'] == 0, ('S2: 1F만 해금·floorId=0', r['unlocked']))
    assert_true(r['allFloor0'] is True, ('S2: 기존 1F 값 전부 floorId=0', r['floorIds']))
    assert_true(r['zonesEqual'] and r['instEqual'] and r['tilesEqual'], ('S2: 1F 타일·구역·가구 100% 무손실', [r['zonesEqual'], r['instEqual'], r['tilesEqual']]))
    assert_true(r['cash'] == 12345 and r['day'] == 7 and abs(r['gameTime'] - 123.5) < 1e-6, ('S2: 진행 값 보존', r))

    pg.reload(wait_until='load')
    pg.wait_for_timeout(1300)
    r2 = pg.evaluate("""() => {
      const M = __HA_M61__, G = __HA.G;
      return { ready: M.ready(), floors: M.floors(), active: M.active(), cash: G.cash, day: G.day,
        zones: G.zones.map(z => ({ id: z.id, fid: z.floorId | 0, clean: Math.round(z.clean), grade: z.grade })),
        insts: G.instances.map(i => ({ uid: i.uid, item: i.itemId, fid: i.floorId | 0 })) };
    }""")
    print('[S2 reload]', json.dumps({k: r2[k] for k in ('ready', 'active', 'cash', 'day')}, ensure_ascii=False), [f['unlocked'] for f in r2['floors']])
    assert_true(r2['ready'] is True and r2['cash'] == 12345 and r2['day'] == 7, ('S2: 재로드 보존', r2))
    assert_true([f['unlocked'] for f in r2['floors']] == [True, False, False, False, False], ('S2: 재로드 후 1F만 해금', r2['floors']))
    assert_true(all(z['fid'] == 0 for z in r2['zones']) and len(r2['zones']) == 2, ('S2: 재로드 후 1F 구역 보존', r2['zones']))
    out['reload'] = r2
    report['S2_migration'] = out
    assert_true(len(errs) == 0, ('S2 errs', errs[:4]))
    ctx.close()


# =============================================================================
# S3/S4/S5 — 다층 해금 → 시공 → 5F 손님 사이클 → 재로드 보존 (+스크린샷 2장)
# =============================================================================
def scenario_multifloor(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1300)
    skip_opening(pg)

    pg.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {}
      const G = __HA.G; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 200000;
      try { __HA_M50__.setLabels(false); } catch (e) {}
      __HA.refreshZones();
    }""")
    pg.wait_for_timeout(450)

    # (a) 잠긴 5F 레일 클릭 → 이전 층 먼저 안내 카드
    click_rail_floor(pg, 4, 250)
    pg.wait_for_timeout(250)
    card0 = pg.evaluate("""() => { const el = document.getElementById('m61FloorModal'); return { hidden: el.hidden, mode: el.getAttribute('data-mode'), txt: el.textContent.replace(/\\s+/g,' ').trim(), okBtn: !!el.querySelector('.m61-fm-ok') }; }""")
    print('[S3 deny card]', json.dumps(card0, ensure_ascii=False)[:300])
    assert_true(card0['hidden'] is False and card0['mode'] == 'deny' and '먼저' in card0['txt'] and card0['okBtn'] is False, ('S3: 잠긴 5F 확인 카드 안전 거절', card0))
    click_sel(pg, '[data-m61cancel]')
    pg.wait_for_timeout(200)

    # (b) 2F→5F 실제 해금 (레일 클릭 → 확인 카드 → 문 열기 → 축하 카드 → 이동)
    unlock_log = []
    costs = [3000, 5000, 8000, 12000]
    cash0 = pg.evaluate("() => __HA.G.cash")
    for f in range(1, 5):
        click_rail_floor(pg, f, 260)
        card = pg.evaluate("""() => { const el = document.getElementById('m61FloorModal'); return { hidden: el.hidden, mode: el.getAttribute('data-mode'), floor: el.getAttribute('data-floor'), txt: el.textContent.replace(/\\s+/g,' ').trim() }; }""")
        assert_true(card['hidden'] is False and card['mode'] == 'confirm' and card['floor'] == str(f), ('S3: 해금 확인 카드', f, card))
        assert_true(f"{costs[f-1]:,}원" in card['txt'], ('S3: 해금 비용 표시', f, card['txt']))
        click_sel(pg, '.m61-fm-ok')
        pg.wait_for_timeout(260)
        cel = pg.evaluate("""() => { const el = document.getElementById('m61FloorModal'); return { mode: el.getAttribute('data-mode'), txt: el.textContent.replace(/\\s+/g,' ').trim(), go: el.querySelector('[data-m61go]') ? el.querySelector('[data-m61go]').textContent : null }; }""")
        assert_true(cel['mode'] == 'celebrate' and f"{f+1}층 해금" in cel['txt'], ('S3: 해금 축하 카드', f, cel))
        if f == 4:
            assert_true('🏆 5층 달성' in cel['txt'] and '계속 플레이' in cel['txt'], ('S3: 5층 축하 카드(계속 플레이)', cel))
            pg.screenshot(path=str(SHOTS / '_m61_5f_celebration.png'))
        click_sel(pg, '[data-m61go]')
        pg.wait_for_timeout(320)
        st = pg.evaluate("""() => ({ active: __HA_M61__.active(), cash: __HA.G.cash, modalHidden: document.getElementById('m61FloorModal').hidden, seen5F: __HA_M61__.seen5F(),
          floors: __HA_M61__.floors().map(x => x.unlocked) })""")
        assert_true(st['active'] == f and st['modalHidden'] is True, ('S3: 해금 후 해당 층 이동', f, st))
        unlock_log.append({'f': f, 'cash': st['cash'], 'active': st['active'], 'seen5F': st['seen5F']})
        pg.wait_for_timeout(120)
    cash1 = pg.evaluate("() => __HA.G.cash")
    print('[S3 unlock]', json.dumps(unlock_log, ensure_ascii=False), 'cash', cash0, '->', cash1)
    assert_true(cash1 == cash0 - sum(costs), ('S3: 해금 비용 정확 차감(3,000/5,000/8,000/12,000)', [cash0, cash1]))
    assert_true(unlock_log[-1]['seen5F'] is True, ('S3: seen5F 기록', unlock_log[-1]))
    out['unlocks'] = unlock_log

    # (c) 각 층 계단(COM02) + 3·4·5F 엘리베이터(COM01) 시공 — 인부 고용 후 실제 시공 job
    r = pg.evaluate("""() => {
      const M = __HA_M61__, G = __HA.G;
      const bld = __HA.hireStaff('builder');
      const out = { builder: bld ? (bld.id || (bld.staff && bld.staff.id) || 'ok') : null, placed: [] };
      function findSpots(f, n, w, hh) {
        M.switchFloor(f, {force:true});
        const spots = [];
        for (let y = 2; y < G.rows - 2 && spots.length < n; y++) for (let x = 1; x < G.cols - 2 && spots.length < n; x++) {
          let ok = true;
          for (let dy = 0; dy < hh && ok; dy++) for (let dx = 0; dx < w; dx++) {
            const t = G.tiles[y+dy] && G.tiles[y+dy][x+dx]; if (!t || t.wall || t.door || t.floor === 'road' || __HA.itemAt(x+dx, y+dy) || __HA.zoneAt(x+dx, y+dy)) { ok = false; break; }
          }
          if (ok) spots.push({x, y});
        }
        return spots;
      }
      for (let f = 0; f <= 4; f++) {
        const sp = findSpots(f, 1, 1, 1)[0];
        const inst = __HA.tryPlaceItem('COM02', sp.x, sp.y, 0);
        out.placed.push({ f, kind: 'COM02', uid: inst && inst.uid, x: sp.x, y: sp.y, state: inst && inst.state });
      }
      for (let f of [2, 3, 4]) {
        const sp = findSpots(f, 1, 1, 1)[0];
        const inst = __HA.tryPlaceItem('COM01', sp.x, sp.y, 0);
        out.placed.push({ f, kind: 'COM01', uid: inst && inst.uid, x: sp.x, y: sp.y, state: inst && inst.state });
      }
      M.switchFloor(0, {force:true});
      out.jobs = M.jobs().filter(j => j.kind === 'build').length;
      out.staff = M.staff().map(s => ({ id: s.id, role: s.role, floor: s.floor }));
      return out;
    }""")
    print('[S3 place]', json.dumps(r, ensure_ascii=False)[:700])
    assert_true(all(p['uid'] for p in r['placed']), ('S3: 계단·엘리베이터 설치', r['placed']))
    assert_true(r['jobs'] >= 8, ('S3: 시공 job 생성', r['jobs']))

    # 시뮬레이션: 인부가 층간 이동하며 전부 시공 완료할 때까지
    r2 = pg.evaluate("""() => {
      const M = __HA_M61__, G = __HA.G;
      let steps = 0, builderFloors = {};
      for (let i = 0; i < 900; i++) {
        __HA.simulateSeconds(0.5); steps++;
        for (const s of M.staff()) if (s.role === 'builder') builderFloors[s.floor | 0] = 1;
        let pend = []; M.serialize().floors.forEach(fl => fl.instances.forEach(i => { if (i.state !== 'ready') pend.push(i); }));
        const jobs = M.jobs().filter(j => j.kind === 'build');
        if (i > 4 && !pend.length && !jobs.length) break;
      }
      const allInst = []; M.serialize().floors.forEach(fl => fl.instances.forEach(i => allInst.push(i)));
      return { steps, builderFloors: Object.keys(builderFloors), transit: M.floors().map(f => f.transits), floors: M.floors(), jobs: M.jobs().length,
        pending: allInst.filter(i => i.state !== 'ready').map(i => ({ uid: i.uid, item: i.itemId, fid: i.floorId, st: i.state })),
        states: allInst.filter(i => (i.itemId === 'COM01' || i.itemId === 'COM02') && i.source !== 'landing').map(i => ({ uid: i.uid, item: i.itemId, fid: i.floorId | 0, st: i.state })),
        staff: M.staff().map(s => ({ role: s.role, floor: s.floor })), cash: G.cash };
    }""")
    print('[S3 build]', json.dumps({k: r2[k] for k in ('steps', 'builderFloors', 'transit', 'pending', 'states')}, ensure_ascii=False)[:900])
    assert_true(all(s['st'] == 'ready' for s in r2['states']) and len(r2['states']) == 8, ('S3: 전 층 계단·엘리베이터 시공 완료', r2['states']))
    assert_true(len(r2['builderFloors']) >= 4, ('S3: 인부가 층간 이동하며 시공(≥4개 층 방문)', r2['builderFloors']))
    out['build'] = {k: r2[k] for k in ('steps', 'builderFloors', 'states')}

    # (d) 5F 객실 배치 (기존 1F 객실은 정산 확인을 위해 비활성 — eraseZone)
    r3 = pg.evaluate("""() => {
      const M = __HA_M61__, G = __HA.G;
      const out = {};
      const r0 = G.zones.find(z => z.type === 'room');
      if (r0) { __HA.eraseZone(r0.id); }
      M.switchFloor(4, {force:true});
      let zx = -1, zy = -1;
      for (let y = 1; y < G.rows - 4 && zx < 0; y++) for (let x = 1; x < G.cols - 6; x++) {
        let ok = true;
        for (let yy = y; yy < y + 3 && ok; yy++) for (let xx = x; xx < x + 4; xx++) {
          const t = G.tiles[yy][xx]; if (!t || t.wall || t.door || t.floor === 'road' || __HA.itemAt(xx, yy) || __HA.zoneAt(xx, yy)) { ok = false; break; }
        }
        if (ok) { zx = x; zy = y; break; }
      }
      const z = __HA.paintZone('room', zx, zy, zx + 3, zy + 2);
      out.spot = { zx, zy };
      __HA.paintTile(zx + 1, zy - 1, 'door');
      const bed = __HA.tryPlaceItem('bed_001', zx, zy, 0);
      if (bed) bed.state = 'ready';
      for (let i = G.jobs.length - 1; i >= 0; i--) if (bed && G.jobs[i].targetUid === bed.uid) G.jobs.splice(i, 1);
      __HA.refreshZones();
      out.zone = { id: z.id, fid: z.floorId, status: z.status, res: z.reasonCodes, grade: z.grade };
      out.rate = __HA.roomRate(z);
      out.bed = bed ? { uid: bed.uid, fid: bed.floorId, x: bed.x, y: bed.y } : null;
      out.door = { x: zx + 1, y: zy - 1 };
      return out;
    }""")
    print('[S3 5F room]', json.dumps(r3, ensure_ascii=False)[:500])
    assert_true(r3['zone']['status'] == 'valid' and r3['zone']['fid'] == 4, ('S3: 5F 객실 유효', r3['zone']))
    out['room5f'] = r3

    # (e) 손님 1F→엘리베이터→5F 입실 → 결제(뷰 프리미엄 +12%) → 퇴실 → 청소(floorId=4) → 1F 복귀
    r4 = pg.evaluate("""() => {
      const M = __HA_M61__, G = __HA.G;
      M.switchFloor(0, {force:true});
      const z5 = G.zones.find(z => z.floorId === 4) || (function(){ M.switchFloor(4,{force:true}); const z = G.zones.find(z => z.type === 'room'); M.switchFloor(0,{force:true}); return z; })();
      const rate5 = __HA.roomRate(z5);
      G.spawnT = 0.01; G.guests.length = 0;
      const rev0 = G.daily.rev.room;
      let revPrev = rev0, dayPrev = G.day, revCreditDelta = null;
      const elevQ = { cap: M.elevator().cap, maxRiders: 0, dispMax: 0, dispTexts: [], dings: 0, waitMax: 0 };
      let lastDingAt = null;
      const log = [];
      let seen = { on5F: false, inRoom5F: false, paid: null, elevRide: false, checkout: false, cleanJob: false, cleanDone: false, back1F: false, exited: false };
      let elevAtRide = null, cleanStaffFloors = {};
      let shotGuestInRoom = false, shotElev = false;
      for (let i = 0; i < 700; i++) {
        __HA.simulateSeconds(0.5);
        const gs = M.guests(); const E = M.elevator();
        for (const g of gs) {
          if ((g.floor | 0) === 4) seen.on5F = true;
          if ((g.floor | 0) === 4 && g.state === 'inRoom') { seen.inRoom5F = true; if (seen.paid == null) seen.paid = g.paid; }
          if ((g.floor | 0) === 0 && seen.on5F) seen.back1F = true;   /* M6.2.2: 랜딩 계단이 입구 근처라 1F toExit 관측이 짧을 수 있어 5F 체류 후 1F 복귀 관측으로 판정 */
          if (g.m61Elev && g.m61Elev.state === 'riding') { seen.elevRide = true; }
        }
        if (E.riders && E.riders.length) { seen.elevRide = true; }
        if (M.stats().elevRides > 0) { seen.elevRide = true; }
        if (E.lastDing && E.lastDing.at !== lastDingAt) { lastDingAt = E.lastDing.at; elevQ.dings++; }
        if (E.riders.length > elevQ.maxRiders) elevQ.maxRiders = E.riders.length;
        if (E.wait.length > elevQ.waitMax) elevQ.waitMax = E.wait.length;
        if (E.display) { const dd = Math.round((E.display.until - E.display.at) * 100) / 100; if (dd > elevQ.dispMax) elevQ.dispMax = dd; if (elevQ.dispTexts.indexOf(E.display.text) === -1) elevQ.dispTexts.push(E.display.text); }
        for (const s of M.staff()) { if (s.role === 'cleaner') cleanStaffFloors[s.floor | 0] = 1; }
        const jobs = M.jobs();
        if (jobs.some(j => j.kind === 'clean' && j.floorId === 4)) seen.cleanJob = true;
        if (seen.cleanJob && (!jobs.some(j => j.kind === 'clean' && j.floorId === 4) || jobs.length === 0)) {
          M.switchFloor(4, {force:true}); const zr = G.zones.find(z => z.type === 'room');
          if (zr && zr.clean >= 70) seen.cleanDone = true; M.switchFloor(0, {force:true});
        }
        if (seen.cleanDone && gs.length === 0 && i > 30) { seen.exited = true; if (seen.on5F) seen.back1F = true; break; }
        if (G.day !== dayPrev) { dayPrev = G.day; revPrev = 0; }
        const rvNow = G.daily.rev.room || 0;
        if (rvNow - revPrev > 0.001 && revCreditDelta == null) revCreditDelta = rvNow - revPrev;
        revPrev = rvNow;
        if (i % 40 === 0) log.push({ i, guests: gs.map(g => g.state + '@' + (g.floor | 0)), elev: E.state + '@' + E.floor, jobs: jobs.length, rev: Math.round(G.daily.rev.room) });
      }
      /* 정산 확인 */
      const rev1 = G.daily.rev.room;
      return { seen, rate5, rev0, rev1, revCreditDelta, elevQ, log,
        stats: M.stats(), elev: M.elevator(), cleanStaffFloors: Object.keys(cleanStaffFloors),
        zone5: (function(){ M.switchFloor(4,{force:true}); const z = G.zones.find(z => z.type === 'room'); const r = { clean: Math.round(z.clean), status: z.status }; M.switchFloor(0,{force:true}); return r; })(),
        guests: M.guests() };
    }""")
    print('[S3 guest cycle]', json.dumps({k: r4[k] for k in ('seen', 'rate5', 'rev0', 'rev1', 'cleanStaffFloors', 'elevQ')}, ensure_ascii=False)[:1100])
    assert_true(r4['elevQ']['cap'] == 4 and r4['elevQ']['maxRiders'] <= 4, ('S3: 엘리베이터 정원 4명', r4['elevQ']))
    assert_true(r4['elevQ']['dings'] >= 1 and r4['elevQ']['dispMax'] <= 2.0 and len(r4['elevQ']['dispTexts']) >= 1, ('S3: 딩동♪ + ▲N F 표시 ≤2초', r4['elevQ']))
    assert_true(any(t.endswith('F') for t in r4['elevQ']['dispTexts']), ('S3: 엘리베이터 층 표시 텍스트', r4['elevQ']['dispTexts']))
    assert_true(r4['seen']['inRoom5F'] is True, ('S3: 손님이 5F 객실 입실', r4['seen']))
    assert_true(r4['seen']['elevRide'] is True, ('S3: 엘리베이터 탑승 이동', r4['seen']))
    assert_true(r4['seen']['cleanJob'] is True and r4['seen']['cleanDone'] is True, ('S3: 5F 퇴실 후 청소 job(floorId=4) → 청소 완료', r4['seen']))
    assert_true(r4['seen']['back1F'] is True and r4['seen']['exited'] is True, ('S3: 1F 로비 복귀·퇴장', r4['seen']))
    assert_true('4' in [str(x) for x in r4['cleanStaffFloors']], ('S3: 청소 담당이 5F까지 이동', r4['cleanStaffFloors']))
    # 뷰 프리미엄 정산: 5F 객실 rate5 = base*1.12 → 손님 결제액 == rate5, rev.room 증가 == rate5
    assert_true(r4['seen']['paid'] == r4['rate5'], ('S3: 5F 결제액 == 뷰 프리미엄 적용 요금', [r4['seen']['paid'], r4['rate5']]))
    assert_true(r4['revCreditDelta'] is not None and abs(r4['revCreditDelta'] - r4['rate5']) <= 1e-6, ('S5: 5F 결제(뷰 프리미엄 +12%)가 room 매출에 정확히 계상', [r4['revCreditDelta'], r4['rate5']]))
    out['guestCycle'] = {k: r4[k] for k in ('seen', 'rate5', 'rev0', 'rev1', 'cleanStaffFloors', 'stats')}

    # (f) 뷰 프리미엄 0/3/6/9/12% — 전 층 동일 객실 비교
    r5 = pg.evaluate("""() => {
      const M = __HA_M61__, G = __HA.G;
      const out = { pct: [0,1,2,3,4].map(f => M.viewPremiumPct(f)), rates: [], ok: true };
      M.switchFloor(4, {force:true}); const z5 = G.zones.find(z => z.type === 'room');
      const base = __HA.roomRate(Object.assign({}, z5, { floorId: 0 }));
      out.base = base;
      const expect = [1, 1.03, 1.06, 1.09, 1.12].map((x) => Math.round(base * x));
      out.expect = expect;
      /* 각 층에 같은 조건의 유효 객실을 임시로 만들어 roomRate 측정 */
      M.switchFloor(0, {force:true});
      const rates = [null];
      for (let f = 1; f <= 4; f++) {
        M.switchFloor(f, {force:true});
        let zx = -1, zy = -1;
        for (let y = 1; y < G.rows - 4 && zx < 0; y++) for (let x = 1; x < G.cols - 6; x++) {
          let ok = true;
          for (let yy = y; yy < y + 3 && ok; yy++) for (let xx = x; xx < x + 4; xx++) {
            const t = G.tiles[yy][xx]; if (!t || t.wall || t.door || t.floor === 'road' || __HA.itemAt(xx, yy) || __HA.zoneAt(xx, yy)) { ok = false; break; }
          }
          if (ok) { zx = x; zy = y; break; }
        }
        if (zx < 0) { rates[f] = 'nospot'; continue; }
        const z = __HA.paintZone('room', zx, zy, zx + 3, zy + 2);
        __HA.paintTile(zx + 1, zy - 1, 'door');
        const b = __HA.tryPlaceItem('bed_001', zx, zy, 0); if (b) b.state = 'ready';
        for (let i = G.jobs.length - 1; i >= 0; i--) if (b && G.jobs[i].targetUid === b.uid) G.jobs.splice(i, 1);
        __HA.refreshZones();
        rates[f] = { fid: z.floorId, status: z.status, rate: __HA.roomRate(z) };
      }
      M.switchFloor(0, {force:true});
      /* 1F 기준 객실 재생성(측정용) */
      const z1 = __HA.paintZone('room', 2, 3, 5, 5); __HA.paintTile(3, 2, 'door');
      const b1 = __HA.tryPlaceItem('bed_001', 2, 3, 0); if (b1) b1.state = 'ready';
      for (let i = G.jobs.length - 1; i >= 0; i--) if (b1 && G.jobs[i].targetUid === b1.uid) G.jobs.splice(i, 1);
      __HA.refreshZones();
      rates[0] = { fid: 0, status: z1.status, rate: __HA.roomRate(z1) };
      out.rates = rates;
      return out;
    }""")
    print('[S5 premium]', json.dumps({k: r5[k] for k in ('pct', 'base', 'expect')}, ensure_ascii=False), json.dumps(r5['rates'], ensure_ascii=False)[:400])
    assert_true(r5['pct'] == [0, 3, 6, 9, 12], ('S5: 뷰 프리미엄 % 0/3/6/9/12', r5['pct']))
    okr = True
    for f in range(5):
        rr = r5['rates'][f]
        if not isinstance(rr, dict) or rr['status'] != 'valid' or rr['rate'] != r5['expect'][f]:
            okr = False
    assert_true(okr, ('S5: 층별 요금 = round(기본×(1+3%×층))', r5['rates'], r5['expect']))
    out['premium'] = r5

    # (g) 스크린샷 2: 5F 활성 손님 투숙 + 엘리베이터 이동 + 뷰 프리미엄 +12% (검사창)
    #     새 손님을 5F로 보내며 엘리베이터 표시·손님 투숙 장면을 만든다
    shot_done = pg.evaluate("""() => {
      const M = __HA_M61__, G = __HA.G;
      /* 정리: 측정용 2~5F 임시 객실 제거(5F 원래 객실 유지) — 1F 객실은 임시 제거 */
      for (let f = 0; f <= 3; f++) { M.switchFloor(f, {force:true}); for (const z of G.zones.slice()) if (z.type === 'room') __HA.eraseZone(z.id); }
      M.switchFloor(0, {force:true});
      G.spawnT = 5; if (G.guests.length === 0) G.guests.length = 0;
      return true;
    }""")
    # 새 손님 1명 스폰 후 5F까지 올라가는 중 엘리베이터 배지가 뜰 때를 기다린다
    for attempt in range(60):
        st = pg.evaluate("""() => {
          const M = __HA_M61__, G = __HA.G;
          for (let i = 0; i < 30; i++) {
            __HA.simulateSeconds(0.25);
            const gs = M.guests(); const E = M.elevator();
            const badge = document.getElementById('m61ElevBadge');
            const badgeOn = badge && !badge.hidden && badge.textContent.trim().length > 0;
            if (badgeOn) return { badge: true, txt: badge.textContent, active: M.active(), guests: gs.map(g => g.state + '@' + (g.floor|0)), elev: E.state + '@' + E.floor + ' r' + E.riders.length };
          }
          return { badge: false, guests: M.guests().map(g => g.state + '@' + (g.floor|0)) };
        }""")
        if st.get('badge'):
            break
        pg.wait_for_timeout(40)
    print('[S6 shot elev badge]', json.dumps(st, ensure_ascii=False)[:300])
    # 5F를 보는 상태에서 배지가 뜨도록: active=4, 검사창 5F 객실 선택
    pg.evaluate("""() => { const M = __HA_M61__, G = __HA.G; M.switchFloor(4, {force:true}); const z = G.zones.find(z => z.type === 'room'); __HA_M602__.selectZone(z.id); }""")
    pg.wait_for_timeout(500)
    pg.screenshot(path=str(SHOTS / '_m61_5f_active_a.png'))
    # 두 번째 컷: 손님이 5F 객실에 inRoom인 순간
    st2 = pg.evaluate("""() => {
      const M = __HA_M61__, G = __HA.G;
      for (let i = 0; i < 400; i++) {
        __HA.simulateSeconds(0.25);
        const gs = M.guests();
        if (gs.some(g => (g.floor|0) === 4 && g.state === 'inRoom')) return { ok: true, guests: gs.map(g => g.state + '@' + (g.floor|0)), cash: G.cash, rev: G.daily.rev.room };
      }
      return { ok: false, guests: M.guests().map(g => g.state + '@' + (g.floor|0)) };
    }""")
    print('[S6 shot guest inRoom]', json.dumps(st2, ensure_ascii=False)[:300])
    pg.evaluate("""() => { const z = __HA.G.zones.find(z => z.type === 'room'); if (z) __HA_M602__.selectZone(z.id); }""")
    pg.wait_for_timeout(400)
    pg.screenshot(path=str(SHOTS / '_m61_5f_active_b.png'))
    out['shot5f'] = {'badge': st, 'inRoom': st2}

    # (h) 1F 로비·엘리베이터/계단 + 5층 전환 2컷 → m61_lobby_and_elevator.png
    pg.evaluate("""() => { const M = __HA_M61__; M.switchFloor(0, {force:true}); try { __HA_M50__.setLabels(true); } catch (e) {} }""")
    pg.wait_for_timeout(500)
    pg.screenshot(path=str(SHOTS / '_m61_lobby_a.png'))
    pg.evaluate("""() => { const M = __HA_M61__; M.switchFloor(4, {force:true}); }""")
    pg.wait_for_timeout(450)
    pg.screenshot(path=str(SHOTS / '_m61_lobby_b.png'))
    pg.evaluate("""() => { window.__HA_M50__.setLabels(false); const M = __HA_M61__; M.switchFloor(0, {force:true}); }""")

    # (i) S4 전 층 clean<70 자동 청소 job — 2F·4F 객실 clean 55
    r6 = pg.evaluate("""() => {
      const M = __HA_M61__, G = __HA.G;
      const out = { jobs: [] };
      /* 2F·4F에 유효 객실 임시 생성(청소 job만 검증) */
      for (let f of [1, 3]) {
        M.switchFloor(f, {force:true});
        let zx = -1, zy = -1;
        for (let y = 1; y < G.rows - 4 && zx < 0; y++) for (let x = 1; x < G.cols - 6; x++) {
          let ok = true;
          for (let yy = y; yy < y + 3 && ok; yy++) for (let xx = x; xx < x + 4; xx++) {
            const t = G.tiles[yy][xx]; if (!t || t.wall || t.door || t.floor === 'road' || __HA.itemAt(xx, yy) || __HA.zoneAt(xx, yy)) { ok = false; break; }
          }
          if (ok) { zx = x; zy = y; break; }
        }
        const z = __HA.paintZone('room', zx, zy, zx + 3, zy + 2);
        __HA.paintTile(zx + 1, zy - 1, 'door');
        const b = __HA.tryPlaceItem('bed_001', zx, zy, 0); if (b) b.state = 'ready';
        for (let i = G.jobs.length - 1; i >= 0; i--) if (b && G.jobs[i].targetUid === b.uid) G.jobs.splice(i, 1);
        __HA.refreshZones();
        z.clean = 55; z.grade = 1;
        out['z' + f] = { id: z.id, fid: z.floorId, status: z.status };
      }
      M.switchFloor(0, {force:true});
      G.spawnT = 99999; G.guests.length = 0;
      __HA.simulateSeconds(0.6);
      out.jobs = M.jobs().filter(j => j.kind === 'clean').map(j => ({ kind: j.kind, fid: j.floorId, zid: j.zoneId }));
      out.autoAll = M.stats().autoCleanAll;
      /* 청소 진행 → 완료까지 */
      let done = false;
      for (let i = 0; i < 500; i++) {
        __HA.simulateSeconds(0.5);
        const js = M.jobs().filter(j => j.kind === 'clean' && (j.floorId === 1 || j.floorId === 3));
        if (!js.length && i > 6) { done = true; break; }
      }
      out.cleaned = done;
      out.cleanNow = [];
      for (let f of [1, 3]) { M.switchFloor(f, {force:true}); const z = G.zones.find(z => z.type === 'room'); out.cleanNow.push({ fid: f, clean: Math.round(z.clean), status: z.status }); }
      M.switchFloor(0, {force:true});
      out.cleanerFloors = Array.from(new Set(M.staff().filter(s => s.role === 'cleaner').map(s => s.floor | 0)));
      return out;
    }""")
    print('[S4 clean jobs]', json.dumps(r6, ensure_ascii=False)[:900])
    fj = sorted([j['fid'] for j in r6['jobs']])
    assert_true(fj == [1, 3] and all(j['zid'] for j in r6['jobs']), ('S4: 층별 clean<70 자동 청소 job (floorId 1·3)', r6['jobs']))
    assert_true(r6['cleaned'] is True and all(c['clean'] >= 70 for c in r6['cleanNow']), ('S4: 층별 청소 완료 ≥70', r6['cleanNow']))
    out['cleanJobs'] = r6
    report['S4_clean'] = r6

    # (j) 전체 재로드 보존: 상태 저장 → reload → 확인
    pg.evaluate("""() => {
      const M = __HA_M61__, G = __HA.G;
      for (let f = 0; f <= 4; f++) { M.switchFloor(f, {force:true}); /* floorId 재부여 */ __HA.refreshZones(); }
      M.switchFloor(0, {force:true});
      __HA.saveState(true);
    }""")
    before = pg.evaluate("""() => { const M = __HA_M61__, G = __HA.G; return { cash: Math.round(G.cash), day: G.day, floors: M.floors().map(f => ({ fid: f.floorId, un: f.unlocked, z: f.zones, i: f.instances })), active: M.active() }; }""")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    after = pg.evaluate("""() => { const M = __HA_M61__, G = __HA.G; if (!M || !M.ready()) return { err: 'not ready' };
      const out = { ready: true, cash: Math.round(G.cash), day: G.day, active: M.active(), floors: M.floors(),
        room5: (function(){ M.switchFloor(4,{force:true}); const z = G.zones.find(z => z.type === 'room'); const r = z ? { id: z.id, fid: z.floorId, status: z.status, rate: __HA.roomRate(z), clean: Math.round(z.clean) } : null; M.switchFloor(0,{force:true}); return r; })(),
        transits: M.floors().map(f => f.transits),
        manualTransits: M.serialize().floors.map(f => f.instances.filter(i => (i.itemId === 'COM01' || i.itemId === 'COM02') && i.source !== 'landing').length) };
      return out; }""")
    print('[S3 reload]', json.dumps({k: after.get(k) for k in ('ready', 'cash', 'day', 'active', 'room5')}, ensure_ascii=False)[:500])
    assert_true(after.get('ready') is True and after['cash'] == before['cash'], ('S3: 재로드 후 코인 보존', [before['cash'], after.get('cash')]))
    assert_true([f['unlocked'] for f in after['floors']] == [True] * 5, ('S3: 재로드 후 전 층 해금 보존', after['floors']))
    # M6.2.2 — 빈 층 해금 시 무료 랜딩 계단이 자동 추가되므로, 수동 시공분(source!=='landing')이 [1,1,2,2,2] 로 보존되는지 확인
    assert_true(after.get('manualTransits') == [1, 1, 2, 2, 2], ('S3: 재로드 후 층별 계단·엘리베이터 보존', after.get('manualTransits'), after['transits']))
    assert_true(all(t >= e for t, e in zip(after['transits'], [1, 1, 2, 2, 2])), ('S3: 재로드 후 총 수직 이동 ≥ 수동 시공분', after['transits']))
    assert_true(after['room5'] and after['room5']['fid'] == 4 and after['room5']['status'] == 'valid', ('S3: 재로드 후 5F 객실 유효 보존', after['room5']))
    assert_true(after['room5']['rate'] == r4['rate5'], ('S3: 재로드 후 5F 요금(+12%) 동일', [after['room5']['rate'], r4['rate5']]))
    out['reload'] = {k: after.get(k) for k in ('ready', 'cash', 'day', 'active', 'room5', 'transits')}

    # 몽타주 2: 5F 활성 손님 (a: 엘리베이터 표시 + b: 투숙 + 검사창 +12%)
    p5 = compose([str(SHOTS / '_m61_5f_active_a.png'), str(SHOTS / '_m61_5f_active_b.png')],
                 'M6.1 — 5층 객실 손님 투숙 · 엘리베이터 이동 · 뷰 프리미엄 +12% (384×824)',
                 '우측 레일 5F→1F 활성 · 검사창 뷰 프리미엄 +12% · 엘리베이터 배지 ▲N F',
                 ['5F 활성 — 엘리베이터 이동/배지 · 검사창 +12%', '5F 객실 손님 투숙(inRoom) · 결제 완료'],
                 '검증: tests/m61_multifloor_qa.py · rate %d원(+12%%) · 손님 결제 %s원' % (r4['rate5'], r4['seen']['paid']),
                 str(SHOTS / 'm61_5f_active_guest.png'))
    out['shot5f_path'] = p5
    # 몽타주 3: 1F 로비·계단 + 5F 전환
    p3 = compose([str(SHOTS / '_m61_lobby_a.png'), str(SHOTS / '_m61_lobby_b.png')],
                 'M6.1 — 1층 로비(계단·엘리베이터 연결) ↔ 5층 전환 (384×824)',
                 '1F 로비·수직 이동 시설 이웃 배치 · 우측 레일로 1F↔5F 즉시 전환(0.25s)',
                 ['1F 로비 — 계단(COM02)·엘리베이터(COM01)', '5F — 5층 객실·전망 타일'],
                 '계단·엘리베이터 8기 시공 완료 · 전 층 해금 [true×5] · 재로드 보존 OK',
                 str(SHOTS / 'm61_lobby_and_elevator.png'))
    out['shotLobby_path'] = p3
    report['S3_multifloor'] = out
    assert_true(len(errs) == 0, ('S3 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S6 — 384×824 레일·HUD 겹침·잘림 0px (+스크린샷 1)
# =============================================================================
def scenario_layout(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1300)
    skip_opening(pg)

    pg.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {}
      const G = __HA.G; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 20000;
      try { __HA_M50__.setLabels(false); } catch (e) {}
      __HA.refreshZones();
    }""")
    pg.wait_for_timeout(500)

    m = pg.evaluate("""() => {
      const M = __HA_M61__, G = __HA.G;
      const rail = document.getElementById('m61FloorRail');
      const rr = rail.getBoundingClientRect();
      const btns = Array.from(rail.querySelectorAll('[data-m61floor]')).map(b => { const r = b.getBoundingClientRect(); return { f: parseInt(b.getAttribute('data-m61floor'), 10), cls: b.className, txt: b.textContent.trim(), title: b.title, x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), right: Math.round(r.right), sub: (b.querySelector('.m61-rail-sub') || {}).textContent || '' }; });
      const st = document.querySelector('.side-tools').getBoundingClientRect();
      const vp = document.getElementById('viewport').getBoundingClientRect();
      const gp = document.getElementById('guidePill'); const gr = gp.getBoundingClientRect(); const gpOn = gr.height > 1 && getComputedStyle(gp).display !== 'none';
      return { rail: { cls: rail.className, x: Math.round(rr.left), y: Math.round(rr.top), w: Math.round(rr.width), h: Math.round(rr.height), right: Math.round(rr.right), bottom: Math.round(rr.bottom) },
        btns, sideBottom: Math.round(st.bottom), vpRight: Math.round(vp.right), vpTop: Math.round(vp.top), vpBottom: Math.round(vp.bottom),
        guideTop: gpOn ? Math.round(gr.top) : null, guideRight: gpOn ? Math.round(gr.right) : null };
    }""")
    print('[S6 rail]', json.dumps({'rail': m['rail'], 'sideBottom': m['sideBottom'], 'guideTop': m['guideTop'], 'btns': [(bt['f'], bt['w'], bt['h'], bt['cls'], bt['sub']) for bt in m['btns']]}, ensure_ascii=False)[:600])
    # 레일: 우측 6px 여백 · 터치 44×44 이상(컴팩트 c3 은 현재 층 1버튼 44px) · 5F→1F 순서 · 사이드툴/가이드와 겹침 0
    vis_btns = [b for b in m['btns'] if b['w'] > 0 and b['h'] > 0]
    assert_true(m['rail']['right'] <= 384 - 6 and m['rail']['x'] >= 384 - 48 - 6, ('S6: 레일 우측 6px 여백·밴드', m['rail']))
    assert_true([b['f'] for b in m['btns']] == [4, 3, 2, 1, 0], ('S6: 레일 순서 5F→1F', [b['f'] for b in m['btns']]))
    if 'c3' in m['rail']['cls']:
        assert_true(len(vis_btns) == 1 and vis_btns[0]['h'] >= 44 and vis_btns[0]['w'] >= 44 and vis_btns[0]['f'] == 0, ('S6: 컴팩트 레일 현재 층 1버튼 44px', vis_btns))
    else:
        assert_true(all(b['h'] >= 44 and b['w'] >= 44 for b in m['btns']), ('S6: 터치 영역 44×44 이상', m['btns']))
    assert_true(m['rail']['y'] >= m['sideBottom'] - 0.5, ('S6: 사이드 툴과 겹침 0px', [m['rail']['y'], m['sideBottom']]))
    # 가이드 알약이 레일 x-밴드(우측 50px: x≥332)까지 닿으면 그 위에 있어야 하고, 아니면 뷰포트 안이면 됨
    if m['guideRight'] is not None and m['guideRight'] > 332:
        assert_true(m['rail']['bottom'] <= m['guideTop'] - 0.5, ('S6: 하단 가이드와 겹침 0px', [m['rail']['bottom'], m['guideTop']]))
    else:
        assert_true(m['rail']['bottom'] <= m['vpBottom'] - 0.5, ('S6: 뷰포트 안', [m['rail']['bottom'], m['vpBottom']]))
    assert_true(m['btns'][0]['cls'].find('locked') != -1 and '🔒' in m['btns'][0]['sub'] and '12,000' in m['btns'][0]['title'], ('S6: 잠긴 5F 🔒 + 해금 비용 툴팁', m['btns'][0]))
    bf = {b['f']: b for b in m['btns']}
    assert_true('on' in bf[0]['cls'] and bf[1]['cls'].find('next') != -1 and bf[2]['cls'].find('next') == -1, ('S6: 현재 층 on · 다음 해금(2F) next 표시', [bf[0]['cls'], bf[1]['cls'], bf[2]['cls']]))
    out['rail'] = m

    # HUD 최악 케이스: 🏨1/4·👥1명·⏳1팀 + 큰 금액 + 대기 팀 → 0px 잘림
    hud = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 1234567; G.day = 12;
      const set = (id, t) => { const e = document.getElementById(id); if (e) e.textContent = t; };
      set('dayPill', '📅 12일차 21:45'); set('moneyPill', '💰 1,234,567'); set('guestPill', '🏨1/4·👥1명·⏳1팀');
      const M = __HA_M61__; M.hudFix();
      return M.hud();
    }""")
    print('[S6 hud worst]', json.dumps(hud, ensure_ascii=False))
    assert_true(hud['gapPx'] >= 0 and hud['pillsCut'] == 0 and hud['pillRight'] <= hud['expandLeft'], ('S6: 384px HUD 잘림 0px (⏳ 대기 팀 포함)', hud))
    assert_true('m61-hud1c' in hud['cls'], ('S6: 컴팩트 HUD 클래스 적용', hud['cls']))
    out['hud'] = hud
    pg.wait_for_timeout(300)
    pg.screenshot(path=str(SHOTS / '_m61_rail_hud.png'))

    # 해금 UI 체크: 5F 잠김 카드 + 확인 카드(2F) → 스크린샷 1
    pg.evaluate("""() => { const G = __HA.G; G.cash = 20000; const set = (id, t) => { const e = document.getElementById(id); if (e) e.textContent = t; }; set('moneyPill','💰 20,000'); set('guestPill', '🏨1/4·👥1명·⏳1팀'); __HA_M61__.hudFix(); }""")
    click_rail_floor(pg, 1, 350)
    card = pg.evaluate("""() => { const el = document.getElementById('m61FloorModal'); const r = el.querySelector('.m61-fm-card').getBoundingClientRect(); return { hidden: el.hidden, mode: el.getAttribute('data-mode'), txt: el.textContent.replace(/\\s+/g,' ').trim(), rect: { x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height) } }; }""")
    print('[S6 unlock card]', json.dumps(card, ensure_ascii=False)[:400])
    assert_true(card['hidden'] is False and card['mode'] == 'confirm' and '3,000원' in card['txt'] and '2층 여는 비용' in card['txt'], ('S6: 2F 해금 확인 카드', card))
    assert_true(card['rect']['x'] >= 0 and card['rect']['x'] + card['rect']['w'] <= 384, ('S6: 카드 384px 안', card['rect']))
    pg.screenshot(path=str(SHOTS / '_m61_unlock_card.png'))
    click_sel(pg, '[data-m61cancel]')
    pg.wait_for_timeout(250)

    # 스크린샷 1 몽타주: 레일+해금 카드 · HUD 0잘림 · 해금 축하 카드
    # 축하 카드 컷을 위해 2F 해금
    click_rail_floor(pg, 1, 300)
    click_sel(pg, '.m61-fm-ok'); pg.wait_for_timeout(350)
    pg.screenshot(path=str(SHOTS / '_m61_unlock_cele.png'))
    cel = pg.evaluate("""() => { const el = document.getElementById('m61FloorModal'); return { mode: el.getAttribute('data-mode'), txt: el.textContent.replace(/\\s+/g,' ').trim() }; }""")
    assert_true(cel['mode'] == 'celebrate' and '2층' in cel['txt'], ('S6: 해금 축하 멘트', cel))
    click_sel(pg, '[data-m61go]'); pg.wait_for_timeout(350)
    p1 = compose([str(SHOTS / '_m61_unlock_card.png'), str(SHOTS / '_m61_rail_hud.png'), str(SHOTS / '_m61_unlock_cele.png')],
                 'M6.1 — 우측 5F→1F 층 레일 · 해금 카드 · 384px HUD 잘림 0px',
                 '레일 46×44(우측 48px) · 잠긴 층 🔒+비용 · 확인 카드(되돌리기/취소) · HUD 🏨1/4·👥1명·⏳1팀 컴팩트 1행',
                 ['2F 해금 확인 카드 (3,000원 · 취소)', 'HUD 최악값 🏨1/4·👥1명·⏳1팀 잘림 0px', '2F 해금 축하 카드 (몽실 멘트)'],
                 '검증: tests/m61_multifloor_qa.py · gapPx %dpx · pillsCut %d · 레일 사이드툴 겹침 0px' % (hud['gapPx'], hud['pillsCut']),
                 str(SHOTS / 'm61_floor_rail_and_unlock.png'))
    out['shot_path'] = p1
    report['S6_layout'] = out
    assert_true(len(errs) == 0, ('S6 errs', errs[:4]))
    ctx.close()


# =============================================================================
# S7 — 오프닝 3컷 시계 정지 · 컴팩트 · 컷3 건너뛰기 제거
# =============================================================================
def scenario_opening(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1300)
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    assert_true(r is not None, 'S7: title')
    pg.mouse.dblclick(r[0], r[1])
    pg.wait_for_timeout(900)
    st0 = pg.evaluate("() => ({ vis: !document.getElementById('m49Opening').hidden, gt: __HA.G.gameTime, day: document.getElementById('dayPill').textContent, rev: JSON.parse(JSON.stringify(__HA.G.daily.rev)), guests: __HA.G.guests.length, paused: !!(window.__HA_M58__ && __HA_M58__.simPaused()) })")
    assert_true(st0['vis'] is True and st0['paused'] is True, ('S7: 오프닝 표시 + 시뮬 일시정지', st0))
    pg.wait_for_timeout(1100)
    st1 = pg.evaluate("() => ({ gt: __HA.G.gameTime, day: document.getElementById('dayPill').textContent, rev: __HA.G.daily.rev, guests: __HA.G.guests.length })")
    assert_true(st1['gt'] == st0['gt'] and st1['day'] == st0['day'] and sum(st1['rev'].values()) == 0 and st1['guests'] == 0, ('S7: 컷1 대기 중 시계·매출 정지', [st0, st1]))

    cuts = []
    for i in range(3):
        pg.wait_for_timeout(700)
        info = pg.evaluate("""() => { const card = document.getElementById('m49OpenCard').getBoundingClientRect(); const vh = innerHeight;
          const skip = document.getElementById('m49SkipBtn'); const sr = skip.getBoundingClientRect();
          const hint = document.getElementById('m49TapHint');
          return { cut: document.getElementById('m49Opening').getAttribute('data-m601cut'), gt: __HA.G.gameTime, day: document.getElementById('dayPill').textContent,
            revSum: Object.values(__HA.G.daily.rev).reduce((a,b)=>a+b,0), guests: __HA.G.guests.length,
            card: { t: Math.round(card.top), b: Math.round(card.bottom), h: Math.round(card.height), w: Math.round(card.width) },
            gapRatio: Math.round(((card.top + (vh - card.bottom)) / vh) * 1000) / 1000,
            skipHidden: skip.hidden, skipH: Math.round(sr.height), hintFont: parseFloat(getComputedStyle(hint).fontSize),
            hintColor: getComputedStyle(hint).color, btn: document.getElementById('m49StartBtn').textContent }; }""")
        cuts.append(info)
        if i < 2:
            click_sel(pg, '#m49StartBtn')
            pg.wait_for_timeout(300)
    print('[S7 cuts]', json.dumps(cuts, ensure_ascii=False)[:800])
    assert_true([c['cut'] for c in cuts] == ['1', '2', '3'], ('S7: 컷 1→2→3', [c['cut'] for c in cuts]))
    assert_true(all(c['gt'] == st0['gt'] and c['day'] == st0['day'] and c['revSum'] == 0 and c['guests'] == 0 for c in cuts), ('S7: 3컷 내내 시계·매출·손님 0 (08:32 불변)', cuts))
    assert_true(all(c['gapRatio'] <= 0.47 and c['card']['h'] >= 430 for c in cuts), ('S7: 카드 위아래 빈 공간 추가 축소(gapRatio≤0.47, h≥430)', [(c['gapRatio'], c['card']['h']) for c in cuts]))
    assert_true(cuts[0]['skipHidden'] is False and cuts[1]['skipHidden'] is False and cuts[2]['skipHidden'] is True and cuts[2]['skipH'] == 0, ('S7: 컷3 건너뛰기 제거', [(c['skipHidden'], c['skipH']) for c in cuts]))
    assert_true(all(c['hintFont'] >= 12.0 for c in cuts), ('S7: 하단 안내 글자 크기 상향(≥12px)', [c['hintFont'] for c in cuts]))
    assert_true('시작해요' in cuts[2]['btn'], ('S7: 컷3 시작 버튼', cuts[2]['btn']))
    click_sel(pg, '#m49StartBtn')
    pg.wait_for_timeout(700)
    after = pg.evaluate("() => ({ vis: !document.getElementById('m49Opening').hidden, gt: __HA.G.gameTime, meta: __HA.G.m601 && { opening3Done: __HA.G.m601.opening3Done, firstGuest: __HA.G.m601.firstGuest && __HA.G.m601.firstGuest.name } })")
    print('[S7 after]', json.dumps(after, ensure_ascii=False)[:300])
    assert_true(after['vis'] is False and after['gt'] > st0['gt'], ('S7: 시작 후에만 시계 진행', after))
    out['cuts'] = cuts
    out['after'] = after
    report['S7_opening'] = out
    assert_true(len(errs) == 0, ('S7 errs', errs[:4]))
    ctx.close()


# =============================================================================
# S8 — 3★ 교체 슬롯 연동 · Undo · roomStatus 공통 적용
# =============================================================================
def scenario_swap(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1300)
    skip_opening(pg)

    setup = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} const G = __HA.G; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 20000;
      const z = G.zones.find(z => z.type === 'room'); const old = G.instances.find(i => i.itemId.indexOf('bed') === 0); const x = old.x, y = old.y;
      G.instances.splice(G.instances.indexOf(old), 1);
      G.instances.push({ uid:'bs1', itemId:'bed_014', x:x, y:y, rot:0, state:'ready', paidPrice:1280, paidCost:1280, paidTxId:'tx_set_1', source:'paid', reserved:[], progress:1, broken:false });
      __HA.refreshZones(); z.grade = 3;
      try { __HA_M50__.setLabels(false); } catch (e) {}
      __HA_M602__.selectZone(z.id);
      return { zid: z.id };
    }""")
    pg.wait_for_timeout(450)
    bar = pg.evaluate("() => __HA_M602__.swapBar()")
    qbtn = [bt for bt in bar['buttons'] if bt['kind'] == 'queen'][0]
    pg.mouse.click(qbtn['x'], qbtn['y'])
    pg.wait_for_timeout(650)
    r = pg.evaluate("""() => { const G = __HA.G; const z = G.zones.find(z => z.type === 'room');
      const bed = G.instances.filter(i => i.itemId.indexOf('bed') === 0)[0];
      const insp = document.getElementById('inspectBody').innerHTML;
      const m = insp.match(/data-m34slot="bed"[^>]*>([\\s\\S]*?)<\\/button>/);
      const slotTxt = m ? m[1].replace(/<[^>]+>/g, ' ').replace(/\\s+/g, ' ').trim() : null;
      return { bed: { uid: bed.uid, itemId: bed.itemId, paidCost: bed.paidCost }, cash: G.cash, refunds: G.daily.refunds, capex: G.daily.capex,
        undo: __HA_M61__.lastSwapUndo(), undoBar: __HA_M61__.undoBar(), slotTxt,
        hasPlusBed: insp.indexOf('＋ 침대') !== -1, inspHead: insp.slice(0, 120) }; }""")
    print('[S8 after swap]', json.dumps(r, ensure_ascii=False)[:600])
    assert_true(r['bed']['itemId'] == 'bed_013' and r['bed']['paidCost'] == 381 and r['cash'] == 20899, ('S8: 퀸 교체', r['bed']))
    assert_true(r['slotTxt'] is not None and ('퀸' in r['slotTxt']) and r['hasPlusBed'] is False, ('S8: 교체 후 슬롯이 실제 침대(퀸) 표시 · +침대 오표시 0', r['slotTxt']))
    assert_true(r['undoBar']['hidden'] is False and r['undo']['oldPaidCost'] == 1280 and r['undo']['oldItemId'] == 'bed_014', ('S8: 교체 즉시 되돌리기 바', r['undoBar'], r['undo']))
    # 되돌리기 바가 스왑바와 겹치지 않는지
    geo = pg.evaluate("""() => { const u = document.querySelector('.m61-undobar').getBoundingClientRect(); const b = document.getElementById('m602SwapBar').getBoundingClientRect(); const btn = document.querySelector('.m61-undo-btn').getBoundingClientRect();
      return { u: { t: Math.round(u.top), b: Math.round(u.bottom), h: Math.round(u.height) }, barT: Math.round(b.top), btnH: Math.round(btn.height), uInVp: u.bottom <= 824 && u.left >= 0 && u.right <= 384 }; }""")
    print('[S8 undo geo]', json.dumps(geo, ensure_ascii=False))
    assert_true(geo['u']['b'] <= geo['barT'] + 1 and geo['uInVp'] is True and geo['btnH'] >= 30, ('S8: 되돌리기 바가 스왑바 위·뷰포트 안', geo))
    pg.screenshot(path=str(SHOTS / '_m61_swap_undo.png'))
    ub = center_of(pg, '.m61-undo-btn')
    pg.mouse.click(ub[0], ub[1])
    pg.wait_for_timeout(650)
    r2 = pg.evaluate("""() => { const G = __HA.G; const z = G.zones.find(z => z.type === 'room');
      const beds = G.instances.filter(i => i.itemId.indexOf('bed') === 0);
      const insp = document.getElementById('inspectBody').innerHTML;
      const m = insp.match(/data-m34slot="bed"[^>]*>([\\s\\S]*?)<\\/button>/);
      return { beds: beds.map(b => ({ uid: b.uid, itemId: b.itemId, paidCost: b.paidCost, paidTxId: b.paidTxId, x: b.x, y: b.y })),
        cash: G.cash, refunds: G.daily.refunds || 0, capex: G.daily.capex || 0, undoBar: __HA_M61__.undoBar(), stats: __HA_M61__.stats(),
        slotTxt: m ? m[1].replace(/<[^>]+>/g, ' ').replace(/\\s+/g, ' ').trim() : null, hasPlusBed: insp.indexOf('＋ 침대') !== -1, toast: document.getElementById('toast').textContent,
        rs: __HA_M602__.roomStatus(z.id) }; }""")
    print('[S8 after undo]', json.dumps({k: r2[k] for k in ('beds', 'cash', 'refunds', 'capex', 'toast', 'slotTxt', 'hasPlusBed')}, ensure_ascii=False)[:700])
    assert_true(len(r2['beds']) == 1 and r2['beds'][0]['uid'] == 'bs1' and r2['beds'][0]['itemId'] == 'bed_014' and r2['beds'][0]['paidCost'] == 1280 and r2['beds'][0]['paidTxId'] == 'tx_set_1', ('S8: Undo — 원래 침대·paidCost·tx 정확 복구', r2['beds']))
    assert_true(r2['cash'] == 20000 and r2['refunds'] == 0 and r2['capex'] == 0, ('S8: Undo — 코인·환급·capex 정확 복구', [r2['cash'], r2['refunds'], r2['capex']]))
    assert_true(r2['undoBar']['hidden'] is True and r2['stats']['swapsUndone'] == 1, ('S8: Undo 후 바 숨김·통계', [r2['undoBar'], r2['stats']['swapsUndone']]))
    assert_true(r2['slotTxt'] is not None and '＋ 침대' not in r2['slotTxt'] and r2['hasPlusBed'] is False, ('S8: Undo 후 슬롯 = 패브릭 침대', r2['slotTxt']))

    # roomStatus 공통 적용: 고장 침대 → 검사창·가이드·캔버스 배지가 같은 상태
    r3 = pg.evaluate("""() => {
      const G = __HA.G; const z = G.zones.find(z => z.type === 'room'); const bed = G.instances.find(i => i.itemId === 'bed_014');
      bed.broken = true; bed.state = 'broken'; __HA.refreshZones();
      try { __HA_M602__.syncRoomStatuses(); } catch (e) {}
      if (typeof __HA_M602__.selectZone === 'function') __HA_M602__.selectZone(z.id);
      const rs = __HA_M602__.roomStatus(z.id);
      const insp = document.getElementById('inspectBody').textContent.replace(/\\s+/g, ' ');
      let guide = ''; try { guide = document.getElementById('guideText').textContent; } catch (e) {}
      return { rs, bad: z.m34Status, inspHasBroken: insp.indexOf('고장') !== -1, guideHasBroken: guide.indexOf('고장') !== -1, guide };
    }""")
    pg.wait_for_timeout(350)
    r3b = pg.evaluate("""() => ({ guide: (document.getElementById('guideText') || {}).textContent || '', rs: (function(){ const z = __HA.G.zones.find(z => z.type === 'room'); return __HA_M602__.roomStatus(z.id); })(), bad: __HA.G.zones.find(z => z.type === 'room').m34Status })""")
    print('[S8 status broken]', json.dumps({'rs': r3['rs'], 'bad': r3['bad'], 'inspHasBroken': r3['inspHasBroken'], 'guide': r3b['guide'], 'guideHasBroken': r3['guideHasBroken']}, ensure_ascii=False)[:500])
    assert_true(r3['rs']['status'] != 'ready' and r3['rs']['open'] is False, ('S8: 고장 객실 roomStatus 비영업', r3['rs']))
    assert_true(r3['inspHasBroken'] is True and ('고장' in r3b['guide']), ('S8: 검사창·가이드 동일 고장 상태 표시', [r3['inspHasBroken'], r3b['guide']]))
    assert_true(r3['bad'] in ('BROKEN', 'REPAIRING', 'BROKENBED', 'NO_BED'), ('S8: 캔버스 배지 상태 코드 일치', r3['bad']))
    # 복구: 고장 해제 → ready + 설계상 영업
    r4 = pg.evaluate("""() => {
      const G = __HA.G; const z = G.zones.find(z => z.type === 'room'); const bed = G.instances.find(i => i.itemId === 'bed_014');
      bed.broken = false; bed.state = 'ready'; z.clean = 100; __HA.refreshZones(); try { __HA_M602__.syncRoomStatuses(); } catch (e) {}
      const rs = __HA_M602__.roomStatus(z.id);
      return { rs, bad: z.m34Status }; }""")
    assert_true(r4['rs']['status'] == 'ready' and r4['rs']['open'] is True, ('S8: 복구 후 ready', r4['rs']))

    out['swap'] = {'afterSwap': {k: r[k] for k in ('bed', 'cash', 'slotTxt', 'undoBar')}, 'afterUndo': {k: r2[k] for k in ('beds', 'cash', 'refunds', 'capex', 'slotTxt')}, 'statusBroken': {'bad': r3['bad'], 'guide': r3b['guide'], 'inspHasBroken': r3['inspHasBroken']}}
    report['S8_swap'] = out
    assert_true(len(errs) == 0, ('S8 errs', errs[:4]))
    ctx.close()


def main():
    only = None
    for a in sys.argv[1:]:
        if a.startswith('--only'):
            only = a.split('=')[1] if '=' in a else None
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(SHOTS, exist_ok=True)
    rp = DATA / 'm61_report.json'
    report = {'build': BUILD, 'title': 'M6.1 1~5층 다층 호텔 + Round 4 P1 QA'}
    if only in (None, 'static'):
        run_static(report)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        try:
            if only in (None, 'migration'):
                scenario_migration(b, URL, report)
            if only in (None, 'multifloor'):
                scenario_multifloor(b, URL, report)
            if only in (None, 'layout'):
                scenario_layout(b, URL, report)
            if only in (None, 'opening'):
                scenario_opening(b, URL, report)
            if only in (None, 'swap'):
                scenario_swap(b, URL, report)
        finally:
            b.close()
    srv.shutdown()
    rp.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    if only is None:
        print('\n[ALL PASS] M6.1 QA — report:', str(rp))
    else:
        print('\n[PASS] M6.1 QA (%s)' % only)


if __name__ == '__main__':
    main()
