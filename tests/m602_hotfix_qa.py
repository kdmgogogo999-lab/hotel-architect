#!/usr/bin/env python3
"""M6.0.2 QA — 핫픽스 (GPT #474 P0/P1 + 뮤즈 #473 오프닝)

P0  청결<70 빈 객실 자동 청소 · 65/50 강제 세이브 로드 즉시 복구 · ≥70 READY 재개
    · 서비스(-10)+투숙/퇴실 100회 반복 영업 정지 0건 · 청소 중 예약 후보 제외
P1a 객실 상태 문구 분리 (CLEANING / 청결 부족 / 고장 / 필수 가구 누락 / 예약 불가)
    · 청소 중 '필수 가구 없음' 0건 · 1팀 정책 정원 '정원 2명(1팀)'
P1b 겨울 '첫눈 커플' — 단일 손님 미발동 · 실제 2인 커플(STAY) 발동/완료
P1c 3★ 침대 교체 — 384×824 실제 hit-test 탭(뒤 UI 클릭 0) · scrollTop 유지
    · 하단 고정 바 · 차액 환급 근거(유료 배분/카탈로그/차액)
P1d 오프닝 3컷 — 컷1→2→3 첫 버튼 연속 감상 · 컷2 중복 줄 0 · '하늘' 얼굴 초상
    · 카드 세로 빈 공간 축소(gap<50%) · 안내 글자 대비 ≥4.5:1 · 건너뛰기 분리
스크린샷: screenshots/m602_opening_fixed.png · screenshots/m602_clean_and_swap.png
"""
import os
import sys
import json
import math
import re
import threading
import http.server
import socketserver
import functools
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:"
    + os.environ.get("LD_LIBRARY_PATH", "")
)
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

ROOT = '/workspace/mini-apps/hotel-tycoon'
PROJ = Path('/workspace/hotel-architect-project')
SHOTS = str(PROJ / 'screenshots')
DATA = str(PROJ / 'data')
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
KONG_FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Q(socketserver.TCPServer):
    allow_reuse_address = True


def server():
    srv = Q(('127.0.0.1', 0), functools.partial(H, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def assert_true(cond, msg):
    if not cond:
        raise AssertionError(msg)


def skip_opening(pg):
    """타이틀 더블클릭 → 오프닝은 API로 빨리 넘기고 인트로 닫기"""
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if r:
        pg.mouse.dblclick(r[0], r[1])
        pg.wait_for_timeout(600)
    pg.evaluate("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} }")
    pg.wait_for_timeout(200)
    for _ in range(3):
        rr = pg.evaluate("() => { const e=document.getElementById('m49Opening'); const b=document.getElementById('m49StartBtn'); if(!e||e.hidden||!b) return null; const r=b.getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]; }")
        if not rr:
            break
        pg.mouse.click(rr[0], rr[1])
        pg.wait_for_timeout(300)
    pg.evaluate("() => { try { if (window.__HA_M34__ && __HA_M34__.enterGame && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} }")
    pg.wait_for_timeout(250)


def compose_montage(images, labels, title, subtitle, footer, out_path, width=300):
    try:
        font = ImageFont.truetype(KONG_FONT, 20)
        font_s = ImageFont.truetype(KONG_FONT, 15)
    except Exception:
        font = ImageFont.load_default(); font_s = font
    imgs = [Image.open(p).convert('RGB') for p in images]
    ph = int(imgs[0].height * width / imgs[0].width)
    gap = 12; pad = 18
    head = 76; foot = 56
    W = pad * 2 + width * len(imgs) + gap * (len(imgs) - 1)
    Hh = head + ph + foot
    canvas = Image.new('RGB', (W, Hh), (255, 248, 238))
    dr = ImageDraw.Draw(canvas)
    dr.text((pad, 12), title, fill=(72, 48, 30), font=font)
    dr.text((pad, 44), subtitle, fill=(110, 82, 58), font=font_s)
    for i, im in enumerate(imgs):
        rs = im.resize((width, ph))
        x = pad + i * (width + gap)
        canvas.paste(rs, (x, head))
        dr.rectangle([x, head, x + width - 1, head + ph - 1], outline=(202, 164, 120), width=2)
        dr.text((x + 8, head + ph + 10), labels[i], fill=(90, 60, 30), font=font)
    dr.text((pad, Hh - 28), footer, fill=(120, 95, 70), font=font_s)
    canvas.save(out_path)
    return out_path


# =============================================================================
def run_static(report):
    html = (Path(ROOT) / 'index.html').read_text(encoding='utf-8')
    m602 = (PROJ / 'm2_parts' / 'm602_hotfix.js').read_text(encoding='utf-8')
    m601 = (PROJ / 'm2_parts' / 'm601_polish.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes = PROJ / 'M6_0_2_NOTES.md'
    st = {
        'build_tag': ('BUILD=M6.5.5' in html and 'data-build-end="M6.5.5"' in html),
        'diag_build': "build: 'M6.5.5'" in html,
        'm602_part_in_html': 'M6.0.2 — 핫픽스' in html,
        'm602_features': all(s in m602 for s in ['m602AutoCleanTick', 'm602RoomStatus', 'm602ReasonLabel', 'm602RoomInspectorHtml', 'm602SyncBedBar', 'm602HaneulPortrait', 'm602ZoneCleanJobs', 'M602.stats', '__HA_M602__']),
        'winter_couple_guard': ('첫눈 커플' in m601 and "q.key === 'winter'" in m601 and 'm60SpawnParty' in m601),
        'opening_start_next': ('m49StartNext' in (PROJ / 'm2_parts' / 'm49_extras.js').read_text(encoding='utf-8')),
        'm602_no_external': ('src="http' not in m602 and 'fetch(' not in m602 and m602.count('http://') == 1),
        'notes_exists': notes.exists() and 'M6.0.2' in notes.read_text(encoding='utf-8'),
        'roadmap_m602': ('BUILD=M6.5.5' in roadmap or 'BUILD=M6.2.3' in roadmap) and 'M6.2.3' in roadmap,
        'readme_m602': ('BUILD=M6.5.5' in readme or 'BUILD=M6.2.3' in readme) and 'M6.2.3' in readme and 'tests/m602_hotfix_qa.py' in readme,
        'readme_clean': ('backup/' not in readme and 'user_saved_values' not in readme and '@gmail' not in readme),
        'readme_size_units': ('MiB' in readme and 'MB' in readme),
    }
    print('[static]', json.dumps(st, ensure_ascii=False))
    assert_true(all(st.values()), ('static fail', {k: v for k, v in st.items() if not v}))
    report['static'] = st


# =============================================================================
# P0 — 청결<70 자동 청소 · 세이브 로드 복구 · 100회 반복
# =============================================================================
def scenario_clean(b, URL, report):
    out = {}
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    skip_opening(pg)

    # (1) clean=65 · clean=50 강제 세이브 → 재로드 → 자동 청소 job → ≥70 READY 재개
    reloads = {}
    for val in (65, 50):
        r = pg.evaluate("""(val) => {
          __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} const G = __HA.G; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0;
          const z = G.zones.find(z => z.type === 'room'); z.clean = val;
          try { __HA.refreshZones(); } catch(e){}
          const rs0 = __HA_M602__.roomStatus(z.id);
          __HA.saveState(true);
          return { zid: z.id, rs0, jobs0: __HA_M602__.jobs().length };
        }""", val)
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1100)
        after_load = pg.evaluate("""() => {
          const G = __HA.G; const z = G.zones.find(z => z.type === 'room');
          const jobs = __HA_M602__.zoneCleanJobs(z.id);
          const rs = __HA_M602__.roomStatus(z.id);
          return { clean: z.clean, jobs: jobs.length, rs, freeRooms: __HA_M602__.freeRoomsLen(), m34: z.m34Status };
        }""")
        assert_true(after_load['jobs'] >= 1, ('P0: 로드 직후 자동 청소 job 생성', val, after_load))
        assert_true(after_load['rs']['open'] is False and after_load['rs']['cleaning'] is True, ('P0: clean<70은 영업중/READY 아님 + 청소 중', val, after_load['rs']))
        assert_true(after_load['freeRooms'] == 0, ('P0: 청소 중 빈 객실은 예약 후보 0', val, after_load))
        rec = pg.evaluate("""() => {
          const G = __HA.G; const z = G.zones.find(z => z.type === 'room');
          let steps = 0;
          for (let i = 0; i < 120; i++) { __HA.simulateSeconds(0.5); steps++; const rs = __HA_M602__.roomStatus(z.id); if (rs.status === 'ready' && rs.clean >= 70 && __HA_M602__.zoneCleanJobs(z.id).length === 0) break; }
          const rs = __HA_M602__.roomStatus(z.id);
          return { steps, rs, freeRooms: __HA_M602__.freeRoomsLen(), m34: z.m34Status, valid: z.status, clean: z.clean };
        }""")
        assert_true(rec['rs']['status'] == 'ready' and rec['rs']['clean'] >= 70 and rec['rs']['open'] is True, ('P0: 청소 후 ≥70 READY 재개', val, rec))
        assert_true(rec['freeRooms'] >= 1 and rec['valid'] == 'valid' and rec['m34'] == 'READY', ('P0: 예약 재개', val, rec))
        reloads[str(val)] = {'before': r, 'afterLoad': after_load, 'recovered': rec}
    out['reload_recover'] = reloads

    # (2) 청소 중 상태 분리 + 1팀 정책 정원 표기 + 스크린샷(청소 상태)
    cl = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} const G = __HA.G; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 20000;
      try { if (window.__HA_M34__ && __HA_M34__.enterGame && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){}
      try { __HA_M49__.suppressPending(); } catch(e){}
      const z = G.zones.find(z => z.type === 'room'); const bed = G.instances.find(i => i.itemId.indexOf('bed') === 0);
      bed.state = 'dirty'; z.clean = 75; __HA.enqueueJob('clean', bed.uid, z.id); __HA.refreshZones();
      try { __HA_M50__.setLabels(true); } catch(e){}
      __HA_M602__.syncRoomStatuses(); __HA_M602__.selectZone(z.id);
      const rs = __HA_M602__.roomStatus(z.id);
      const html = __HA_M34_H__.zoneInspectorHtml(z);
      const rl = __HA_M602__.reasonLabel(z, 'missing_furniture');
      return { zid: z.id, rs, rl, m34: z.m34Status, valid: z.status, rc: z.reasonCodes.slice(),
        htmlHasMissing: (html.indexOf('필수 가구 없음') !== -1 || html.indexOf('필수 가구 누락') !== -1),
        htmlHasCleaning: html.indexOf('청소') !== -1 };
    }""")
    assert_true(cl['rs']['status'] == 'cleaning' and cl['rs']['statusLabel'].find('청소 중') != -1, ('P1: 청소 중 상태 분리', cl))
    assert_true(cl['rl'] == '🧹 청소 중' and cl['m34'] == 'CLEANING' and cl['valid'] == 'valid' and cl['rc'] == [], ('P1: 청소 중 임시 유효·라벨', cl))
    assert_true(cl['htmlHasMissing'] is False and cl['htmlHasCleaning'] is True, ('P1: 청소 중 필수 가구 없음 0건', cl))
    out['cleaning_state'] = cl

    # 캔버스 라벨(방 배지)도 '필수 가구 없음' 0건 · 청소 중 표시
    pg.wait_for_timeout(700)
    badges = pg.evaluate("""() => { try { const d = __HA_VIEW3D__.debug(); return { badges: d.roomBadges || [], labels: (d.labels || []).filter(function(l){ return String(l && (l.text || l)).indexOf('필수 가구') !== -1; }) }; } catch(e) { return { err: String(e) }; } }""")
    print('[P1 badges]', json.dumps(badges, ensure_ascii=False)[:500])
    assert_true('err' not in badges and len(badges['labels']) == 0, ('P1: 캔버스 라벨 필수 가구 없음 0건', badges))
    assert_true(any(x.get('status') == 'CLEANING' for x in badges['badges']), ('P1: 청소 중 배지', badges))
    pg.screenshot(path=os.path.join(SHOTS, '_m602_clean_state.png'))
    out['cleaning_badges'] = badges

    # 정원 1팀 정책: 퀸+싱글 혼재 객실 → '정원 2명(1팀)'
    cap = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} const G = __HA.G; G.tutDone = true; G.guests.length = 0;
      const z = G.zones.find(z => z.type === 'room'); const old = G.instances.find(i => i.itemId.indexOf('bed') === 0); const x = old.x, y = old.y;
      G.instances.splice(G.instances.indexOf(old), 1);
      G.instances.push({ uid:'bq', itemId:'bed_013', x:x, y:y, rot:0, state:'ready', paidPrice:381, paidCost:381, paidTxId:'tx_1', source:'paid', reserved:[], progress:1, broken:false });
      G.instances.push({ uid:'bs', itemId:'bed_014', x:x+1, y:y, rot:0, state:'ready', paidPrice:314, paidCost:314, paidTxId:'tx_2', source:'paid', reserved:[], progress:1, broken:false });
      __HA.refreshZones();
      const rs = __HA_M602__.roomStatus(z.id);
      __HA_M34__.refreshRoomStatus(); __HA_M602__.syncRoomStatuses();
      return { cap: rs.capacity, capText: rs.capacityText, status: rs.status };
    }""")
    print('[P1 capacity]', json.dumps(cap, ensure_ascii=False)[:300])
    assert_true(cap['capText'] == '정원 2명(1팀)' and cap['cap'] == 2, ('P1: 1팀 정책 정원 표기', cap))
    out['capacity'] = cap

    # (3) 100회 서비스(-10) + 투숙/퇴실 반복 → 영업 정지 0건
    stress = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} const G = __HA.G; G.tutDone = true; G.spawnT = 0.05; G.guests.length = 0;
      G.cash = 5000; try { __HA.hireStaff('repair'); } catch (e) {} G.cash = 5000;
      let tpl = null;
      for (let k = 0; k < 40 && !tpl; k++) { __HA.simulateSeconds(0.25); if (G.guests.length) tpl = JSON.parse(JSON.stringify(G.guests[0])); }
      G.guests.length = 0; G.spawnT = 99999; G.jobs.length = 0;
      const zone = () => G.zones.find(z => z.type === 'room');
      const auto0 = __HA_M602__.stats().autoCleanJobs;
      let stalls = 0, maxWait = 0, minClean = 100, log = [];
      for (let it = 0; it < 100; it++) {
        let z = zone(); z.clean = Math.max(0, z.clean - 10);   /* 서비스 종료 경로 -10 */
        const gs = JSON.parse(JSON.stringify(tpl));
        gs.id = 'g_st_' + it; gs.m60 = null; gs.roomUid = null; gs.zoneId = null; gs.stayZoneId = null; gs.hadRoom = false; gs.paid = 0;
        gs.state = 'toFront'; gs.bubble = ''; gs.bubbleT = 0; gs.satisfaction = 70; gs.timer = 0; gs.timerMax = 0; gs.path = []; delete gs.reserved;
        G.guests.push(gs);
        let waited = 0, done = false;
        for (let st = 0; st < 240; st++) {
          __HA.simulateSeconds(0.25); waited += 0.25;
          const g = G.guests.find(x => x.id === gs.id);
          if (g && g.state === 'inRoom' && g.timer > 0.6) g.timer = 0.5;
          const zz = zone(); if (zz.clean < minClean) minClean = zz.clean;
          const rs = __HA_M602__.roomStatus(zz.id);
          if (!g && rs.status === 'ready' && __HA_M602__.zoneCleanJobs(zz.id).length === 0 && G.jobs.length === 0) { done = true; break; }
        }
        if (waited > maxWait) maxWait = waited;
        const zz = zone(); const rs = __HA_M602__.roomStatus(zz.id);
        if (!done || rs.status !== 'ready' || zz.clean < 70) {
          stalls++;
          if (log.length < 4) log.push({ it, waited, status: rs.status, clean: zz.clean, jobs: G.jobs.map(j => j.kind + ':' + j.state) });
        }
      }
      const zf = zone(); const rsf = __HA_M602__.roomStatus(zf.id);
      return { stalls, maxWait: Math.round(maxWait * 10) / 10, minClean: Math.round(minClean), final: { clean: zf.clean, status: rsf.status, valid: zf.status },
        freeRooms: __HA_M602__.freeRoomsLen(), autoJobsCreated: __HA_M602__.stats().autoCleanJobs - auto0, stats: __HA_M602__.stats(), log };
    }""")
    print('[P0 stress 100]', json.dumps({k: stress[k] for k in ('stalls', 'maxWait', 'minClean', 'final', 'freeRooms', 'autoJobsCreated', 'log')}, ensure_ascii=False)[:800])
    assert_true(stress['stalls'] == 0, ('P0: 100회 반복 영업 정지 0건', stress))
    assert_true(stress['final']['status'] == 'ready' and stress['final']['clean'] >= 70 and stress['freeRooms'] >= 1, ('P0: 반복 후 정상 영업', stress))
    out['stress100'] = {k: stress[k] for k in ('stalls', 'maxWait', 'minClean', 'final', 'freeRooms', 'autoJobsCreated', 'stats')}
    report['P0_clean'] = out

    assert_true(len(errs) == 0, ('P0 errs', errs[:4]))
    ctx.close()


# =============================================================================
# P1b — 겨울 '첫눈 커플' 실제 2인 커플 전용
# =============================================================================
def _setup_room_with_bed(pg, item_id):
    return pg.evaluate("""(itemId) => {
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} const G = __HA.G; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 20000;
      const z = G.zones.find(z => z.type === 'room'); const old = G.instances.find(i => i.itemId.indexOf('bed') === 0);
      const x = old.x, y = old.y; G.instances.splice(G.instances.indexOf(old), 1);
      const price = { bed_013: 381, bed_014: 314, bed_016: 381 }[itemId] || 314;
      G.instances.push({ uid:'bq', itemId:itemId, x:x, y:y, rot:0, state:'ready', paidPrice:price, paidCost:price, paidTxId:'tx_1', source:'paid', reserved:[], progress:1, broken:false });
      __HA.refreshZones();
      return z.id;
    }""", item_id)


def scenario_winter(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    skip_opening(pg)

    # (1) 겨울 · 싱글 침대만 있는 호텔: 단일 손님으로 퀘스트 미발동
    _setup_room_with_bed(pg, 'bed_014')
    single_res = pg.evaluate("""() => {
      const G = __HA.G; G.day = 22; try { __HA_M59__.resync(); } catch(e){}
      const qs0 = __HA_M601__.questState();
      const gid = __HA_M601__.questForceSpawn();
      const tick = __HA_M601__.questTick(0);
      return { title: qs0.current && qs0.current.title, key: qs0.current && qs0.current.key, gid, guests: G.guests.length, spawned: qs0.current && qs0.current.spawned, tick };
    }""")
    print('[winter single-bed]', json.dumps(single_res, ensure_ascii=False)[:400])
    assert_true(single_res['key'] == 'winter' and single_res['title'] == '❄️ 첫눈 커플', ('P1b: 겨울 퀘스트', single_res))
    assert_true(single_res['gid'] is None and single_res['guests'] == 0 and single_res['spawned'] is False, ('P1b: 단일 침대 겨울 단일 손님 미발동', single_res))

    # (2) 겨울 · 퀸 침대 호텔: 실제 2인 커플 파티 스폰 → toRoom 상태만으로는 미완료 → 실제 예약 STAY → 완료
    _setup_room_with_bed(pg, 'bed_013')
    couple_res = pg.evaluate("""() => {
      const G = __HA.G; G.day = 22; try { __HA_M59__.resync(); } catch(e){}
      const qs0 = __HA_M601__.questState();
      const cash0 = G.cash, stars0 = __HA.repStars();
      const gid = __HA_M601__.questForceSpawn();
      const g = G.guests.find(x => x.id === gid);
      const party = g && g.m60 ? __HA_M60__.parties()[g.m60.partyId] : null;
      const partyInfo = party ? { id: party.id, type: party.type, n: party.memberIds.length } : null;
      const tags = G.guests.map(x => ({ id: x.id, name: x.m601 && x.m601.name, role: x.m60 && x.m60.role, tag: !!x.m601Quest, couple: !!(x.m601Quest && x.m601Quest.couple) }));
      // 단일 손님처럼 toRoom 상태만 만든 경우 → 커플 예약 없음 → 완료되면 안 된다
      if (g) { g.state = 'toRoom'; }
      const tickBefore = __HA_M601__.questTick(0);
      const doneBefore = __HA_M601__.questState().current.done;
      // 실제 2인 커플 예약 → STAY
      let bk = null;
      if (party) bk = __HA_M60__.bookParty(party.id);
      for (let i = 0; i < 100; i++) { __HA.simulateSeconds(0.5); const bks = Object.values(__HA_M60__.bookings()); if (bks.length && bks[bks.length - 1].state === 'STAY') break; }
      const cashStay = G.cash; const rewardsStay = __HA_M601__.stats().questRewards;
      const tickAfter = __HA_M601__.questTick(0);
      const qs1 = __HA_M601__.questState();
      const cash1 = G.cash, stars1 = __HA.repStars();
      const booking = Object.values(__HA_M60__.bookings()).slice(-1)[0];
      const lastQ = __HA_M601__.stats().lastQuest; const lastFee = __HA_M60__.stats().lastFee; const lastTip = __HA_M60__.stats().lastTip;
      return { title: qs0.current && qs0.current.title, gid, party: partyInfo, tags, tickBefore, doneBefore, bk, tickAfter,
        done: qs1.current.done, dCash: Math.round((cash1 - cashStay) * 100) / 100, dStars: Math.round((stars1 - stars0) * 100) / 100, cashFlow: Math.round((cash1 - cash0) * 100) / 100,
        rewards: __HA_M601__.stats().questRewards, rewardsStay, lastQ, lastFee, lastTip, booking: booking ? booking.state : null };
    }""")
    print('[winter couple]', json.dumps(couple_res, ensure_ascii=False)[:900])
    assert_true(couple_res['party'] and couple_res['party']['type'] == 'couple' and couple_res['party']['n'] == 2, ('P1b: 겨울 퀘스트 2인 커플 파티 스폰', couple_res))
    assert_true(len(couple_res['tags']) == 2 and all(t['tag'] and t['couple'] for t in couple_res['tags']), ('P1b: 두 멤버 모두 커플 퀘스트 태그', couple_res['tags']))
    assert_true(couple_res['doneBefore'] is False, ('P1b: toRoom(단일) 상태만으로는 미완료', couple_res))
    assert_true(couple_res['bk'] and couple_res['bk'].get('ok') is True and couple_res['booking'] == 'STAY', ('P1b: 실제 커플 예약 STAY', couple_res))
    assert_true(couple_res['done'] is True and couple_res['rewards'] == 1 and couple_res['rewardsStay'] == 1, ('P1b: 커플 STAY 시 완료·보상 1회', couple_res))
    assert_true(couple_res['lastQ'] and couple_res['lastQ']['reward'] == 150 and abs(couple_res['lastQ']['rep'] - 0.1) < 1e-9 and abs(couple_res['dStars'] - 0.1) < 0.011, ('P1b: 완료 보상 +150원·⭐+0.1 기록', couple_res))
    fee = (couple_res['lastFee'] or {}).get('fee', 0)
    assert_true(couple_res['cashFlow'] >= 150 and couple_res['cashFlow'] - fee >= 149.0, ('P1b: 퀘스트 보상 150원 지급', couple_res, fee))
    report['P1b_winter'] = {'singleBed': single_res, 'couple': couple_res}
    assert_true(len(errs) == 0, ('P1b errs', errs[:4]))
    ctx.close()


# =============================================================================
# P1c — 3★ 침대 교체: hit-test 탭 · scrollTop 유지 · 하단 고정 바 · 환급 근거
# =============================================================================
def scenario_swap(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    skip_opening(pg)

    setup = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} const G = __HA.G; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0; G.cash = 20000;
      const z = G.zones.find(z => z.type === 'room'); const old = G.instances.find(i => i.itemId.indexOf('bed') === 0); const x = old.x, y = old.y;
      G.instances.splice(G.instances.indexOf(old), 1);
      G.instances.push({ uid:'bs1', itemId:'bed_014', x:x, y:y, rot:0, state:'ready', paidPrice:1280, paidCost:1280, paidTxId:'tx_set_1', source:'paid', reserved:[], progress:1, broken:false });
      __HA.refreshZones(); z.grade = 3;
      try { __HA_M50__.setLabels(false); } catch(e){}
      __HA_M602__.selectZone(z.id);
      return { zid: z.id, opts: __HA_M602__.bedSwapOptions(z.id).map(o => ({ kind:o.kind, cur:o.cur, can:o.can, price:o.price, refund:o.refund, diff:o.diff, diffText:o.diffText, basis:o.basis, catalog:o.catalog, funding:o.fundingText })) };
    }""")
    print('[swap setup]', json.dumps(setup, ensure_ascii=False)[:900])
    opts = {o['kind']: o for o in setup['opts']}
    assert_true(opts['queen']['can'] is True and opts['queen']['diff'] == -899 and opts['queen']['basis'] == 1280 and opts['queen']['catalog'] == 314 and opts['queen']['price'] == 381, ('P1c: 차액·환급 근거 계산', opts['queen']))
    assert_true('1,280원' in opts['queen']['funding'] and '381원' in opts['queen']['funding'] and '899원 환급' in opts['queen']['funding'], ('P1c: 환급 근거 문구', opts['queen']))

    pg.wait_for_timeout(500)
    m = pg.evaluate("() => ({ bar: __HA_M602__.swapBar(), insp: __HA_M602__.inspectorMetrics() })")
    bar = m['bar']; insp = m['insp']
    print('[swap bar]', json.dumps({'bar': {k: bar[k] for k in ('hidden','zone','rect','buttons')}, 'insp': insp}, ensure_ascii=False)[:1300])
    assert_true(bar['exists'] and bar['hidden'] is False and len(bar['buttons']) == 3, ('P1c: 하단 고정 교체 바 노출', bar))
    assert_true(bar['rect']['y'] + bar['rect']['h'] <= 824 and bar['rect']['x'] >= 0 and bar['rect']['x'] + bar['rect']['w'] <= 384, ('P1c: 바가 384px 뷰포트 안', bar['rect']))
    assert_true(all(bt['h'] >= 44 for bt in bar['buttons']), ('P1c: 교체 버튼 최소 터치 44px', bar['buttons']))
    txt = bar['text']
    assert_true('차액 -899원' in txt and '899원 환급' in txt and '유료 구매 배분 1,280원' in txt and '카탈로그 314원' in txt, ('P1c: 카드에 차액·환급 근거 표시', txt))
    # 검사창 자체도 열려 있고 스크롤 가능
    assert_true(insp and insp['open'] is True and insp['scrollHeight'] > insp['clientHeight'], ('P1c: 검사창 스크롤 가능', insp))

    # scrollTop 보존: 검사창을 스크롤한 채 HUD 갱신(250ms)이 여러 번 지나도 위치 유지
    st = pg.evaluate("""() => { const pe = document.getElementById('inspectPanel'); pe.scrollTop = 120; return pe.scrollTop; }""")
    pg.wait_for_timeout(700)
    st_after = pg.evaluate("() => document.getElementById('inspectPanel').scrollTop")
    print('[scrollTop]', st, '->', st_after)
    assert_true(st > 0 and abs(st_after - st) <= 2, ('P1c: 검사창 scrollTop 보존', st, st_after))
    pg.screenshot(path=os.path.join(SHOTS, '_m602_swap_ui.png'))

    # 실제 hit-test 탭: 하단 바의 '퀸' 버튼 중심을 마우스로 클릭
    qbtn = [bt for bt in bar['buttons'] if bt['kind'] == 'queen'][0]
    pg.evaluate("""() => { window.__T602clicks = []; document.addEventListener('click', function(e){ var t = e.target; window.__T602clicks.push({ tag: t && t.tagName, bed: (t && t.closest && t.closest('[data-m601bed]')) ? t.closest('[data-m601bed]').getAttribute('data-m601bed') : null, preset: !!(t && t.closest && t.closest('[data-m43preset]')), panel: !!(t && t.closest && t.closest('.inspect-panel')) }); }, true); }""")
    pg.mouse.click(qbtn['x'], qbtn['y'])
    pg.wait_for_timeout(500)
    res = pg.evaluate("""() => {
      const G = __HA.G; const z = G.zones.find(z => z.type === 'room'); const bed = G.instances.filter(i => i.itemId.indexOf('bed') === 0)[0];
      return { clicks: window.__T602clicks, bed: { uid: bed.uid, itemId: bed.itemId, paidCost: bed.paidCost, x: bed.x, y: bed.y }, cash: G.cash,
        rs: __HA_M602__.roomStatus(z.id), valid: z.status, toast: (document.getElementById('toast') || {}).textContent,
        stats: __HA_M602__.stats(), bar: { hidden: __HA_M602__.swapBar().hidden, text: __HA_M602__.swapBar().text }, inspOpen: document.getElementById('inspectPanel').classList.contains('show') };
    }""")
    print('[swap click result]', json.dumps(res, ensure_ascii=False)[:1200])
    assert_true(len(res['clicks']) >= 1 and all(c['bed'] in ('queen', 'twin', 'single') and c['preset'] is False for c in res['clicks']), ('P1c: 탭이 교체 버튼에만 도달(뒤 UI 클릭 0)', res['clicks']))
    assert_true(res['bed']['itemId'] == 'bed_013' and res['bed']['paidCost'] == 381, ('P1c: 1탭으로 퀸 침대 교체', res['bed']))
    assert_true(res['cash'] == 20000 + 1280 - 381, ('P1c: 차액 정확 정산(+1,280 환급 −381)', res['cash']))
    assert_true(res['valid'] == 'valid' and res['rs']['status'] == 'ready' and res['rs']['capacityText'] == '정원 2명(1팀)', ('P1c: 교체 후 객실 정상·2인 정원', res['rs']))
    assert_true(res['stats']['bedSwaps'] == 1 and '퀸' in res['toast'] and '-899' in res['toast'], ('P1c: 교체 토스트·통계', res['toast']))
    assert_true(res['inspOpen'] is True and res['bar']['hidden'] is False, ('P1c: 교체 후 검사창 유지·바 갱신', res))
    report['P1c_swap'] = {'setup': setup, 'bar': {k: bar[k] for k in ('rect', 'buttons')}, 'insp': insp, 'scroll': [st, st_after], 'result': res}
    assert_true(len(errs) == 0, ('P1c errs', errs[:4]))
    ctx.close()


# =============================================================================
# P1d — 오프닝 3컷 다듬기
# =============================================================================
CONTRAST_JS = """(sels) => {
  function rgb(s){var m=String(s||'').match(/rgba?\\(([^)]+)\\)/); if(!m)return null; var p=m[1].split(',').map(x=>parseFloat(x)); return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1};}
  function lum(c){function f(v){v/=255; return v<=0.03928? v/12.92 : Math.pow((v+0.055)/1.055,2.4);} return 0.2126*f(c.r)+0.7152*f(c.g)+0.0722*f(c.b);}
  function ratio(f,b){var L1=lum(f),L2=lum(b);var hi=Math.max(L1,L2),lo=Math.min(L1,L2);return (hi+0.05)/(lo+0.05);}
  function blend(fg,bg){var a=fg.a===undefined?1:fg.a;return {r:fg.r*a+bg.r*(1-a),g:fg.g*a+bg.g*(1-a),b:fg.b*a+bg.b*(1-a),a:1};}
  function cont(el){ if(!el) return null; var cs=getComputedStyle(el); var fg=rgb(cs.color); if(!fg) return null; var op=1,n=el; for(var d=0;d<6&&n;d++){var o=parseFloat(getComputedStyle(n).opacity); if(isFinite(o)) op*=o; n=n.parentElement;}
    var stops=[],acc=null,node=el; for(var dp=0;dp<9&&node;dp++){var ncs=getComputedStyle(node); var bi=ncs.backgroundImage; if(bi&&bi!=='none'){var re=/rgba?\\([^)]+\\)/g,mm,cols=[]; while((mm=re.exec(bi))){var c=rgb(mm[0]); if(c&&c.a>0.01)cols.push(c);} if(cols.length){stops=cols; break;}} var bc=rgb(ncs.backgroundColor); if(bc&&bc.a>0.01){acc=acc?blend(acc,bc):bc; if(bc.a>=0.99) break;} node=node.parentElement;}
    if(!acc) acc={r:255,g:255,b:255,a:1}; if(!stops.length) stops=[acc]; var f=blend({r:fg.r,g:fg.g,b:fg.b,a:(fg.a===undefined?1:fg.a)*op},acc); var worst=99; for(var i=0;i<stops.length;i++){var rr=ratio(f,blend(stops[i],acc)); if(rr<worst)worst=rr;}
    var rc=el.getBoundingClientRect(); return {ratio:Math.round(worst*100)/100, visible: rc.width>2&&rc.height>2, font: cs.fontSize, text:(el.textContent||'').trim().slice(0,24)}; }
  const out = {}; for (const s of sels) out[s] = cont(document.querySelector(s)); return out;
}"""


def scenario_opening(b, URL, report):
    out = {}
    shots = []
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1300)
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    assert_true(r is not None, 'P1d: title')
    pg.mouse.dblclick(r[0], r[1])
    pg.wait_for_timeout(800)

    st0 = pg.evaluate("() => __HA_M601__.openingState()")
    assert_true(st0['visible'] is True and st0['mode'] == 'new' and len(st0['texts']) == 3, ('P1d: 신규 오프닝 3컷', st0))

    cuts = []
    for i in range(3):
        pg.wait_for_timeout(1300)
        info = pg.evaluate("""() => {
          const card = document.getElementById('m49OpenCard').getBoundingClientRect(); const vh = innerHeight;
          const lines = Array.from(document.querySelectorAll('.m49-line')).map(e => ({ cls: e.className, disp: getComputedStyle(e).display, txt: e.textContent }));
          const visible = lines.filter(l => l.disp !== 'none' && l.txt.length > 0).map(l => l.txt);
          const pt = document.getElementById('m49OpenPortrait').innerHTML;
          return { cut: document.getElementById('m49Opening').getAttribute('data-m601cut'), st: __HA_M601__.openingState(),
            visibleLines: visible, allLines: lines.map(l => ({ cls: l.cls, disp: l.disp })), card: { t: Math.round(card.top), b: Math.round(card.bottom), h: Math.round(card.height), w: Math.round(card.width) },
            gapRatio: Math.round(((card.top + (vh - card.bottom)) / vh) * 1000) / 1000,
            portraitGuest: pt.indexOf('m602-guestportrait') !== -1, portraitSvg: pt.indexOf('<svg') !== -1, portraitLuggage: pt.indexOf('🧳') !== -1,
            btn: document.getElementById('m49StartBtn').textContent, skip: document.getElementById('m49SkipBtn').textContent, skipHidden: document.getElementById('m49SkipBtn').hidden,
            hint: { txt: document.getElementById('m49TapHint').textContent, font: getComputedStyle(document.getElementById('m49TapHint')).fontSize } };
        }""")
        contrast = pg.evaluate(CONTRAST_JS, ['.m49-line.is-on', '.m49-skip', '.m49-tap-hint'])
        info['contrast'] = contrast
        cuts.append(info)
        p = os.path.join(SHOTS, '_m602_open_cut%d.png' % (i + 1))
        pg.screenshot(path=p)
        shots.append(p)
        if i < 2:
            bb = pg.evaluate("() => { const b=document.getElementById('m49StartBtn').getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
            pg.mouse.click(bb[0], bb[1])
            pg.wait_for_timeout(300)

    print('[opening cuts]', json.dumps([{k: c[k] for k in ('cut', 'visibleLines', 'card', 'gapRatio', 'portraitGuest', 'btn', 'hint')} for c in cuts], ensure_ascii=False)[:1500])
    # 컷 1→2→3 연속: 첫 버튼 클릭만으로 전진 (위 루프의 버튼 클릭)
    assert_true(cuts[0]['cut'] == '1' and cuts[1]['cut'] == '2' and cuts[2]['cut'] == '3', ('P1d: 첫 버튼으로 컷 1→2→3 연속', [c['cut'] for c in cuts]))
    # 중복 줄 제거: 각 컷은 자기 대사 1줄만 표시
    assert_true(len(cuts[0]['visibleLines']) == 1 and cuts[0]['visibleLines'][0] == st0['texts'][0], ('P1d: 컷1 단일 대사', cuts[0]['visibleLines']))
    assert_true(len(cuts[1]['visibleLines']) == 1 and cuts[1]['visibleLines'][0] == st0['texts'][1] and '다시 열어보자' not in cuts[1]['visibleLines'][0], ('P1d: 컷2 중복 줄 제거', cuts[1]['visibleLines']))
    assert_true(len(cuts[2]['visibleLines']) == 1 and cuts[2]['visibleLines'][0] == st0['texts'][2], ('P1d: 컷3 단일 대사', cuts[2]['visibleLines']))
    # 하늘 얼굴 초상 (가방 아이콘 아님)
    assert_true(cuts[1]['portraitGuest'] is True and cuts[1]['portraitSvg'] is True and cuts[1]['portraitLuggage'] is False, ('P1d: 하늘 얼굴 초상', cuts[1]))
    # 버튼 문구: 컷1·2 다음 대사, 컷3 시작
    assert_true('다음 대사' in cuts[0]['btn'] and '다음 대사' in cuts[1]['btn'] and '시작해요' in cuts[2]['btn'], ('P1d: 버튼 문구 전환', [c['btn'] for c in cuts]))
    assert_true('건너뛰기' in cuts[0]['skip'], ('P1d: 건너뛰기 분리', cuts[0]['skip']))
    # 카드 세로 빈 공간 < 50% · 컴팩트 비율
    for i, c in enumerate(cuts):
        assert_true(c['gapRatio'] < 0.5 and c['card']['h'] >= 400, ('P1d: 카드 세로 빈 공간 축소(<50%)', i + 1, c['gapRatio'], c['card']))
    # 안내 글자 가독성/대비
    for i, c in enumerate(cuts):
        hc = c['contrast']['.m49-tap-hint']
        sc = c['contrast']['.m49-skip']
        lc = c['contrast']['.m49-line.is-on']
        assert_true(hc and hc['visible'] and hc['ratio'] >= 4.5 and float(hc['font'].replace('px', '')) >= 11, ('P1d: 안내 글자 대비·크기', i + 1, hc))
        if i < 2:
            assert_true(sc and sc['visible'] and sc['ratio'] >= 4.5, ('P1d: 건너뛰기 대비', i + 1, sc))
        else:
            assert_true(c.get('skipHidden') is True, ('P1d: 컷3 건너뛰기 제거(M6.1)', i + 1, c.get('skipHidden')))
        assert_true(lc and lc['visible'] and lc['ratio'] >= 4.5, ('P1d: 본문 대비', i + 1, lc))

    # 컷3에서 시작 버튼 → 완료 저장
    bb = pg.evaluate("() => { const b=document.getElementById('m49StartBtn').getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    pg.mouse.click(bb[0], bb[1])
    pg.wait_for_timeout(700)
    after = pg.evaluate("() => ({ vis: !document.getElementById('m49Opening').hidden, st: __HA_M601__.openingState(), meta: __HA.G.m601 && { opening3Done: __HA.G.m601.opening3Done, openingRewardDone: __HA.G.m601.openingRewardDone, firstGuest: __HA.G.m601.firstGuest } })")
    print('[opening after]', json.dumps(after, ensure_ascii=False)[:400])
    assert_true(after['vis'] is False and after['meta'] and after['meta']['opening3Done'] is True and after['meta']['openingRewardDone'] is True and after['meta']['firstGuest']['name'] == '하늘', ('P1d: 오프닝 완료 저장', after))
    out['cuts'] = [{k: c[k] for k in ('cut', 'visibleLines', 'card', 'gapRatio', 'portraitGuest', 'btn', 'hint', 'contrast')} for c in cuts]
    out['after'] = after
    # montage
    try:
        font = ImageFont.truetype(KONG_FONT, 20); font_s = ImageFont.truetype(KONG_FONT, 15)
    except Exception:
        font = ImageFont.load_default(); font_s = font
    imgs = [Image.open(p).convert('RGB') for p in shots]
    w = 300; ph = int(imgs[0].height * w / imgs[0].width); gap = 12; pad = 18; head = 76; foot = 76
    W = pad * 2 + w * 3 + gap * 2; Hh = head + ph + foot
    canvas = Image.new('RGB', (W, Hh), (255, 248, 238)); dr = ImageDraw.Draw(canvas)
    dr.text((pad, 12), 'M6.0.2 오프닝 3컷 — 중복 줄 0 · 하늘 얼굴 초상 · 컴팩트 비율(빈 공간 <50%) · 첫 버튼 연속 감상', fill=(72, 48, 30), font=font)
    dr.text((pad, 44), '1/3 몽실 → 2/3 첫 손님 하늘 얼굴 → 3/3 첫 팁 +3원 · 각 컷 자기 대사 1줄 · 버튼: 다음 대사 보기 > / 좋아요, 시작해요!', fill=(110, 82, 58), font=font_s)
    labels = ['컷 1/3 · 몽실 (다음 대사 보기 >)', '컷 2/3 · 하늘 얼굴 초상 (중복 줄 0)', '컷 3/3 · 첫 팁 +3원 (시작해요!)']
    for i, im in enumerate(imgs[:3]):
        rs = im.resize((w, ph)); x = pad + i * (w + gap); canvas.paste(rs, (x, head))
        dr.rectangle([x, head, x + w - 1, head + ph - 1], outline=(202, 164, 120), width=2)
        dr.text((x + 8, head + ph + 10), labels[i], fill=(90, 60, 30), font=font)
    dr.text((pad, Hh - 44), '검증: m602_hotfix_qa · gapRatio %.3f/%.3f/%.3f (<0.5) · 안내 대비 %.2f:1 · 첫 버튼 클릭만으로 1→2→3→시작(opening3Done=true)' % (cuts[0]['gapRatio'], cuts[1]['gapRatio'], cuts[2]['gapRatio'], cuts[0]['contrast']['.m49-tap-hint']['ratio']), fill=(120, 95, 70), font=font_s)
    story_path = os.path.join(SHOTS, 'm602_opening_fixed.png')
    canvas.save(story_path)
    out['shot'] = story_path
    assert_true(os.path.exists(story_path) and os.path.getsize(story_path) > 30000, 'P1d: m602_opening_fixed.png 저장')
    assert_true(len(errs) == 0, ('P1d errs', errs[:4]))
    ctx.close()

    # ---- 건너뛰기 분리: 첫 컷에서 건너뛰기 → 즉시 종료 (컷 진행 없음) ----
    ctx2 = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg2 = ctx2.new_page()
    pg2.goto(URL, wait_until='load'); pg2.wait_for_timeout(1200)
    r2 = pg2.evaluate("() => { const e=document.querySelector('.m34-title'); const b=e.getBoundingClientRect(); return [b.left+b.width/2,b.top+b.height/2]; }")
    pg2.mouse.dblclick(r2[0], r2[1]); pg2.wait_for_timeout(800)
    sb = pg2.evaluate("() => { const b=document.getElementById('m49SkipBtn').getBoundingClientRect(); return [b.left+b.width/2,b.top+b.height/2]; }")
    pg2.mouse.click(sb[0], sb[1]); pg2.wait_for_timeout(500)
    skip = pg2.evaluate("() => ({ vis: !document.getElementById('m49Opening').hidden, st: __HA_M601__.openingState(), m49: __HA.G.m49 })")
    print('[skip]', json.dumps(skip, ensure_ascii=False)[:400])
    assert_true(skip['vis'] is False and skip['m49'] and skip['m49'].get('lastResult') == 'skip' and skip['m49'].get('skippedOpen') is True, ('P1d: 건너뛰기 분리 동작', skip))
    out['skip'] = skip
    ctx2.close()
    report['P1d_opening'] = out


# =============================================================================
def compose_clean_and_swap(report):
    a = os.path.join(SHOTS, '_m602_clean_state.png')
    bpath = os.path.join(SHOTS, '_m602_swap_ui.png')
    if not (os.path.exists(a) and os.path.exists(bpath)):
        return None
    try:
        font = ImageFont.truetype(KONG_FONT, 20); font_s = ImageFont.truetype(KONG_FONT, 15)
    except Exception:
        font = ImageFont.load_default(); font_s = font
    imgs = [Image.open(a).convert('RGB'), Image.open(bpath).convert('RGB')]
    w = 360; ph = int(imgs[0].height * w / imgs[0].width); gap = 14; pad = 18; head = 78; foot = 78
    W = pad * 2 + w * 2 + gap; Hh = head + ph + foot
    canvas = Image.new('RGB', (W, Hh), (255, 248, 238)); dr = ImageDraw.Draw(canvas)
    dr.text((pad, 12), 'M6.0.2 청소 상태 분리 + 3★ 침대 교체 바 (384×824)', fill=(72, 48, 30), font=font)
    dr.text((pad, 44), '왼쪽: 청소 중 → 청소 중 표시 · 필수 가구 없음 0건   오른쪽: 3★ 교체 하단 바 · 환급 근거 · 실제 탭', fill=(110, 82, 58), font=font_s)
    labels = ['청소 중 상태 분리 (필수 가구 누락 아님)', '3★ 침대 교체 하단 바 — 899원 환급 근거']
    for i, im in enumerate(imgs[:2]):
        rs = im.resize((w, ph)); x = pad + i * (w + gap); canvas.paste(rs, (x, head))
        dr.rectangle([x, head, x + w - 1, head + ph - 1], outline=(202, 164, 120), width=2)
        dr.text((x + 8, head + ph + 10), labels[i], fill=(90, 60, 30), font=font)
    dr.text((pad, Hh - 44), 'm602_hotfix_qa · 65/50→≥70 READY · 100회 정지 0건 · hit-test 교체(뒤 UI 0) · scrollTop 유지 · +899 정산', fill=(120, 95, 70), font=font_s)
    out = os.path.join(SHOTS, 'm602_clean_and_swap.png')
    canvas.save(out)
    return out


def main():
    only = None
    for a in sys.argv[1:]:
        if a.startswith('--only'):
            only = a.split('=')[1] if '=' in a else None
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(SHOTS, exist_ok=True)
    rp = Path(DATA) / 'm602_report.json'
    report = {'build': 'M6.0.2', 'title': 'M6.0.2 핫픽스 QA'}
    if only in (None, 'static'):
        run_static(report)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        if only in (None, 'clean'):
            scenario_clean(b, URL, report)
        if only in (None, 'winter'):
            scenario_winter(b, URL, report)
        if only in (None, 'swap'):
            scenario_swap(b, URL, report)
        if only in (None, 'opening'):
            scenario_opening(b, URL, report)
        b.close()
    srv.shutdown()
    if only in (None, 'clean', 'swap', 'opening'):
        shot = compose_clean_and_swap(report)
        if shot:
            report['clean_and_swap_shot'] = shot
            assert_true(os.path.exists(shot) and os.path.getsize(shot) > 30000, 'm602_clean_and_swap.png 저장')
    if only is None:
        rp.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
        print('\n[ALL PASS] M6.0.2 QA — report:', str(rp))
    else:
        print('\n[PASS] M6.0.2 QA (%s)' % only)


if __name__ == '__main__':
    main()
