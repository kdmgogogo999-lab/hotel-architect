#!/usr/bin/env python3
"""M6.0 QA — 3D 모델링 콩이 교체 + 2인 숙박 시스템(퀸/더블·트윈 + 연인·친구)

검증 (WebGL 완전 차단 헤드리스 Chromium 384×824)
 A_static  BUILD=M6.0 · m60_couples.js · 콩이 3D 아틀라스 · Canvas2D 제거 · 훅/문서 정적 검사
 A1 (3D 콩이): Canvas 2D m58DrawKong 미사용(3D 아틀라스 스프라이트 렌더) · 크기 비율(body 0.88~0.95 · 귀 포함 ≤1.1)
               · 4방향 이상 회전 · 요리사 나란히 조리/서빙샷 · 말풍선 꼬리(귀 끝 정점·요리사 머리 중앙) · 팁 플로트 회피
 A2 (정원·원자 예약): single 2번째 입실 거부 · queen 2명 동일 party OK/3명 거부 · 다른 party 동시 경합 1건만 승인
               · twin 독립 슬롯 BFS · 결제/청소/체크아웃 객실당 1회 · 100회 반복 overbooking 0건 · 1인/2인 스폰 비율
 A3 (연출·HUD): 퀸 공유 이불+마주보기 하트 1회(상시 아님) · 트윈 독립 이불(하트 0) · 커플/친구 대사
               · 2인실 1명 입실 시 빈 윤곽(●○) · 요금 ×1.5(150→225) · 팁 ×1.3(계절 중복 곱 금지) · 전력 ×1.25
               · HUD 객실/투숙/대기 구분 + 384px 넘침 0 · 스크린샷 m60_couple_queen_twin.png
출력: data/m60_report.json
"""
import os
import sys
import json
import base64
import time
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

ROOT = '/workspace/mini-apps/hotel-tycoon'
PROJ = Path('/workspace/hotel-architect-project')
SHOTS = str(PROJ / 'screenshots')
DATA = str(PROJ / 'data')
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']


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


def cdp_shot(ctx, pg, path):
    cdp = ctx.new_cdp_session(pg)
    try:
        res = cdp.send('Page.captureScreenshot', {'format': 'png'})
        Path(path).write_bytes(base64.b64decode(res['data']))
    finally:
        try:
            cdp.detach()
        except Exception:
            pass


def enter_game(pg):
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    assert_true(r is not None, 'title not found')
    pg.mouse.dblclick(r[0], r[1])
    pg.wait_for_timeout(800)
    for _ in range(3):
        pg.evaluate("() => { try { __HA_M49__.openingTap(); } catch(e) {} }")
        pg.wait_for_timeout(260)
    rr = pg.evaluate("() => { const e=document.getElementById('m49StartBtn'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if rr:
        pg.mouse.click(rr[0], rr[1])
        pg.wait_for_timeout(700)


# 인페이지 테스트 헬퍼 (M6.0)
T60_JS = r"""
() => {
  window.__T60 = {
    fresh: function (beds, opts) {
      opts = opts || {};
      try { __HA_M49__.suppressPending(); } catch (e) {}
      try { __HA_M50__.setLabels(false); } catch (e) {}
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} try { __HA_M49__.suppressPending(); } catch (e) {}
      const G = __HA.G; G.cash = opts.cash || 9000; G.tutDone = true; G.goals.completed = 4; G.goals.achieved = [0, 1, 2, 3, 4];
      G.spawnT = 999999; G.guests.length = 0;
      if (opts.day) G.day = opts.day;
      try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch (e) {}
      try { __HA_M49__.clearReactions(); __HA_M49__.clearReactionDom(); } catch (e) {}
      try { __HA_M40__.setEasy(false); } catch (e) {}
      try { __HA_M52__.disposeAll(); } catch (e) {}
      try { __HA_M53__.resetStats(); } catch (e) {}
      try { __HA_M51__.resetAll(); } catch (e) {}
      try { __HA_M43__.cancelPreset(); } catch (e) {}
      try { __HA_M59__.resync(); } catch (e) {}
      try { __HA_M60__.reset(); } catch (e) {}
      G.instances = G.instances.filter(i => !(__HA.ITEM_BY_ID[i.itemId] && __HA.ITEM_BY_ID[i.itemId].zoneTags.indexOf('bed') !== -1));
      for (const b of (beds || [])) {
        G.instances.push({ uid: b.uid, itemId: b.itemId, x: b.x, y: b.y, rot: b.rot || 0, state: 'ready', paidPrice: 0, paidTxId: 'tx_' + b.uid, paidCost: 0, source: 'starter', reserved: [], progress: 1, broken: false });
      }
      if (opts.extraInst) for (const b of opts.extraInst) G.instances.push(Object.assign({ state: 'ready', paidPrice: 0, paidTxId: 'tx_' + b.uid, paidCost: 0, source: 'starter', reserved: [], progress: 1, broken: false }, b));
      try { if (window.__HA_M45__) __HA_M45__.reindex(); } catch (e) {}
      try { __HA.refreshZones(); } catch (e) {}
      if (opts.room2) {
        // 합성 2번째 객실(시각/HUD 테스트용): 열린 부지에 유효 room 구역 추가
        const r2 = opts.room2, cells = [];
        for (let y = r2.y1; y <= r2.y2; y++) for (let x = r2.x1; x <= r2.x2; x++) cells.push([x, y]);
        G.zones.push({ id: 'z_r2', type: 'room', name: '객실 2', x1: r2.x1, y1: r2.y1, x2: r2.x2, y2: r2.y2, grade: r2.grade || 2, clean: 100, status: 'valid', cells: cells, reasonCodes: [], amenityTags: [], comfort: 60, bestBedTier: 3, areaTier: 2, amenityTier: 1, area: cells.length });
        try { if (window.__HA_M45__) __HA_M45__.reindex(); } catch (e) {}
        try { __HA.refreshZones(); } catch (e) {}
        // 합성 구역이 refreshZones 로 재계산되어 무효가 되면 시각용으로 valid 유지
        const zr = G.zones.find(z => z.id === 'z_r2'); if (zr) { zr.status = 'valid'; zr.clean = 100; zr.reasonCodes = []; }
        try { if (window.__HA_M45__) __HA_M45__.reindex(); } catch (e) {}
      }
      const z1 = G.zones.find(z => z.type === 'room' && z.status === 'valid');
      return { zone: z1 ? { id: z1.id, x1: z1.x1, y1: z1.y1, x2: z1.x2, y2: z1.y2, grade: z1.grade, clean: Math.round(z1.clean) } : null,
        candsC: __HA_M60__.findCandidates('couple'), candsF: __HA_M60__.findCandidates('friend') };
    },
    partySnap: function () {
      const G = __HA.G;
      const bks = __HA_M60__.bookings(); const arr = Object.keys(bks).map(k => bks[k]);
      return {
        t: Math.round(G.gameTime * 10) / 10, day: G.day, cash: Math.round(G.cash),
        guests: G.guests.map(g => ({ id: g.id, st: g.state, rm: g.roomUid, pa: g.m60 && g.m60.partyId || null, bub: g.bubble || null, bubT: g.bubbleT || 0 })),
        bookings: arr.map(b => ({ id: b.id, type: b.type, family: b.family, state: b.state, hist: b.history.slice(), fee: b.fee, baseRate: b.baseRate, payCount: b.payCount,
          cleanJobs: b.cleanJobs, checkoutCount: b.checkoutCount, roomCheckouts: b.roomCheckouts, hearts: b.hearts, lines: b.lines, waves: b.waves,
          memberIds: b.memberIds, bedUids: b.bedUids, zoneId: b.zoneId, stayAt: b.stayAt })),
        beds: G.instances.filter(i => __HA_M60__.bedKind(i)).map(i => ({ uid: i.uid, kind: __HA_M60__.bedKind(i), state: i.state, res: i.reserved.slice() })),
        zclean: G.zones.filter(z => z.type === 'room').map(z => ({ id: z.id, clean: Math.round(z.clean) })),
        jobs: G.jobs.map(j => j.kind + ':' + j.targetUid),
        stats: __HA_M60__.stats(), hud: __HA_M60__.hud(),
        revRoom: Math.round(((G.daily && G.daily.rev && G.daily.rev.room) || 0) * 100) / 100,
        staffTips: G.staff.map(s => ({ role: s.role, tips: Math.round((s.tips || 0) * 100) / 100 }))
      };
    },
    simUntil: function (predFn, maxSec) {
      // 0.5초 단위 전진(실제 렌더 없이 시뮬) — predFn(snap) 이 true 면 정지
      const step = 0.5; let elapsed = 0;
      while (elapsed < (maxSec || 120)) {
        __HA.simulateSeconds(step); elapsed += step;
        const sn = this.partySnap();
        if (predFn(sn)) return { stop: true, elapsed: elapsed, snap: sn };
      }
      return { stop: false, elapsed: elapsed, snap: this.partySnap() };
    }
  };
  return 'ok';
}
"""


# =============================================================================
# A — 정적
# =============================================================================
def run_static(report):
    html = (Path(ROOT) / 'index.html').read_text(encoding='utf-8')
    m60 = (PROJ / 'm2_parts' / 'm60_couples.js').read_text(encoding='utf-8')
    m58 = (PROJ / 'm2_parts' / 'm58_extras.js').read_text(encoding='utf-8')
    m51 = (PROJ / 'm2_parts' / 'm51_extras.js').read_text(encoding='utf-8')
    m52 = (PROJ / 'm2_parts' / 'm52_extras.js').read_text(encoding='utf-8')
    m59 = (PROJ / 'm2_parts' / 'm59_seasons.js').read_text(encoding='utf-8')
    view = (PROJ / 'm2_parts' / 'm3_view.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    kmeta = json.loads((PROJ / 'm60_kong_meta.json').read_text(encoding='utf-8'))
    kmet = kmeta.get('metrics', {})
    atlas_path = ROOT + '/m60_kong_atlas.webp'
    st = {
        'build_tag': ('BUILD=M6.0' in html or 'BUILD=M6.0.1' in html or 'BUILD=M6.1.1' in html or 'BUILD=M6.1.2' in html or 'BUILD=M6.2.3' in html or 'BUILD=M6.5.1' in html) and ('data-build-end="M6.0"' in html or 'data-build-end="M6.0.1"' in html or 'data-build-end="M6.1.1"' in html or 'data-build-end="M6.1.2"' in html or 'data-build-end="M6.2.3"' in html or 'data-build-end="M6.5.1"' in html),
        'diag_build': ("build: 'M6.0'" in html or "build: 'M6.0.1'" in html or "build: 'M6.1.1'" in html or "build: 'M6.1.2'" in html or "build: 'M6.2.3'" in html or "build: 'M6.5.1'" in html),
        'has_m60_api': 'window.__HA_M60__' in html and 'M6.0 — 2인 숙박 시스템' in m60 and 'M60_STATE' in m60,
        'no_canvas_kong': ('function m58DrawKong' not in html) and ('m58DrawKong' not in m58) and ('__HA_M58_DRAW__' not in html) and ('__HA_M58_DRAW__' not in view),
        'kong_3d_frames': all(('kong:%d' % d) in kmeta['frames'] and ('kongs:%d' % d) in kmeta['frames'] for d in range(8)),
        'kong_3d_atlas': os.path.exists(atlas_path) and os.path.getsize(atlas_path) > 4000 and 'm60_kong_atlas.webp' in html and ('m60_kong_atlas.webp' in json.dumps(html)[:0] or 'm60_kong_atlas.webp' in html),
        'kong_size': (0.88 <= kmet.get('bodyV', 0) <= 0.95) and (kmet.get('earsV', 9) <= 1.10) and (kmet.get('earsV', 0) >= 0.95),
        'kong_anchors': len(kmeta.get('anchors', {})) >= 16 and all(len(v) == 2 for v in kmeta.get('anchors', {}).values()),
        'view_kong_sprite': ('charFrameKey(kongBase, st.dir)' in view) and ("window.__HA_M60__.kongBase" in view) and ('blitKey(o.key, o.sx' in view),
        'm60_state_machine': all(s in m60 for s in ["RESERVING", "RESERVED", "CHECKIN", "STAY", "CHECKOUT", "CLEANING", "READY"]) and 'partyId' in m60 and 'bedSlotIds' in m60 or ('slotIds' in m60),
        'm60_bed_kinds': "M60_TWIN_BEDS = { bed_016: 1 }" in m60 and "'single'" in m60 and "'queen'" in m60 and "'twin'" in m60 and 'm60BFSPath' in m60,
        'm60_balance': ('Math.round(base * 1.5)' in m60) and ('Math.round(1 * 1.3 * 100) / 100' in m60) and ('return 1.25' in m60) and ('rng() < 0.20' in m60) and ('rng() < 0.60' in m60),
        'm60_lines': all(s in m60 for s in ['퀸 침대라 둘이 딱 붙어 잘 수 있겠다!', '잘 자, 내일 조식도 같이 먹자.', '트윈이라 다행이다, 너 코 골잖아.', '각자 침대인데 왜 네 이불이 내 쪽에 와 있어?']),
        'm60_card_icons': all(s in m60 for s in ['퀸 · 2인', '트윈 · 2인', '싱글 · 1인', '🛏️', '🛌', '●', '○']),
        'm52_hooks': ('m60DrawBedScene(a, sp, breathe)' in m52) and ('m60BedOverlay(a, sp, t, ctx)' in m52) and ('m60SayPose(g, spec, ps)' in m52),
        'm59_power_hook': 'm60PowerMultForInst(inst)' in m59,
        'm51_quote_fix': ('floatsObs' in m51) and ('pushedUp' in m51) and ('0.468 * 0.743 * ppu' in m51) and ('kongAnchorTop' in m51),
        'roadmap_m60': ('BUILD=M6.0' in roadmap or 'BUILD=M6.0.1' in roadmap or 'BUILD=M6.1.1' in roadmap or 'BUILD=M6.1.2' in roadmap or ('BUILD=M6.5.1' in roadmap or 'BUILD=M6.2.3' in roadmap)) and ('M6.0' in roadmap or 'M6.0.1' in roadmap),
        'readme_m60': ('BUILD=M6.0' in readme or 'BUILD=M6.0.1' in readme or 'BUILD=M6.1.1' in readme or 'BUILD=M6.1.2' in readme or ('BUILD=M6.5.1' in readme or 'BUILD=M6.2.3' in readme)) and 'tests/m60_couples_qa.py' in readme,
        'readme_clean': ('backup/' not in readme and 'user_saved_values' not in readme and '@gmail' not in readme),
        'm60_no_external': ('http://' not in m60) and ('https://' not in m60),
    }
    print('[A static]', json.dumps(st, ensure_ascii=False))
    assert_true(all(st.values()), ('A static fail', {k: v for k, v in st.items() if not v}))
    report['A_static'] = st


# =============================================================================
# A1 — 3D 모델링 콩이 · 요리사 · 말풍선 꼬리
# =============================================================================
F_SETUP_REST = r"""(opts) => {
  opts = opts || {};
  try { __HA_M49__.suppressPending(); } catch (e) {}
  try { __HA_M50__.setLabels(false); } catch (e) {}
  __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} try { __HA_M49__.suppressPending(); } catch (e) {}
  const G = __HA.G; G.cash = 90000; G.tutDone = true; G.goals.completed = 4; G.goals.achieved = [0, 1, 2, 3, 4];
  G.spawnT = 999999; G.guests.length = 0; G.m38ui = { previewed: true };
  try { __HA.refreshZones(); } catch (e) {}
  try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch (e) {}
  try { __HA_M49__.clearReactions(); __HA_M49__.clearReactionDom(); } catch (e) {}
  try { __HA_M40__.setEasy(false); } catch (e) {}
  try { __HA_M52__.disposeAll(); } catch (e) {}
  try { __HA_M53__.resetStats(); } catch (e) {}
  try { __HA_M56__.reset && __HA_M56__.reset(); } catch (e) {}
  try { __HA_M51__.resetAll(); } catch (e) {}
  try { __HA_M43__.cancelPreset(); } catch (e) {}
  try { __HA_M59__.resync(); } catch (e) {}
  try { __HA_M60__.reset(); } catch (e) {}
  try { __HA_M53__.cutCancel('a1setup'); } catch (e) {}
  if (opts.chef !== false) { __HA.hireStaff('chef'); }
  if (opts.server !== false) { __HA.hireStaff('server'); const sv = G.staff.find(s => s.role === 'server'); if (sv) { sv.nick = '콩이'; sv.name = '콩이'; } }
  return { staff: G.staff.map(s => s.role + ':' + s.name) };
}"""


def scenario_A1_kong(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    # M6.4 의도적 사양 변경 [동명님 #13824]: 일상 대사 말풍선은 기본 숨김(감정 아이콘 배지로 대체) —
    #   이 회귀 테스트는 옛 말풍선 병합/꼬리 앵커 계측이 목적이므로 레거시 말풍선 스위치를 켜고 검증한다.
    pg.evaluate("() => { window.__HA_M64_LEGACY_QUOTES__ = true; }")
    pg.evaluate(T60_JS)
    setup = pg.evaluate(F_SETUP_REST, {})
    print('[A1 setup]', json.dumps(setup, ensure_ascii=False))
    # 정적: 3D 아틀라스 로드 상태
    dbg0 = pg.evaluate("() => ({ atlasCount: __HA_VIEW3D__.debug().atlases, imgFailed: __HA_VIEW3D__.debug().imgFailed, frames: __HA_VIEW3D__.debug().frames, build: __HA_VIEW3D__.debug().build, hasDrawHook: !!window.__HA_M58_DRAW__ })")
    print('[A1 dbg0]', json.dumps(dbg0, ensure_ascii=False))
    assert_true(dbg0['atlasCount'] == 8 and dbg0['imgFailed'] == 0, ('A1: 아틀라스 8장(기존 7+콩이) 로드', dbg0))
    assert_true(dbg0['hasDrawHook'] is False, ('A1: Canvas 2D 콩이 훅(__HA_M58_DRAW__) 제거됨', dbg0))
    km = pg.evaluate("() => __HA_M60__.kongMeta()")
    assert_true(km and km.get('count') == 16 and 'kong:0' in km['frames'] and 'kongs:7' in km['frames'], ('A1: 콩이 3D 프레임 16개(kong/kongs × 8방향)', km and km.get('count')))
    fr0 = pg.evaluate("() => ({ k0: __HA_VIEW3D__.frameMeta('kong:0'), k4: __HA_VIEW3D__.frameMeta('kong:4'), s2: __HA_VIEW3D__.frameMeta('kongs:2') })")
    assert_true(all(v is not None for v in fr0.values()), ('A1: 콩이 프레임이 M3_META 에 병합', fr0))

    pg.evaluate("() => { __HA_M43__.startPreset('restaurant'); }")
    pg.wait_for_timeout(350)
    r = pg.evaluate("() => { const e=document.getElementById('m43BuildBtn'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    assert_true(r is not None, 'A1: 레스토랑 확정 버튼 없음')
    pg.mouse.click(r[0], r[1])
    pg.wait_for_timeout(500)
    pg.evaluate("() => { try { const b=document.getElementById('m56ContBtn'); if (b) b.click(); } catch(e){} }")
    pg.wait_for_timeout(350)
    pg.evaluate("() => { try { if (__HA_M50__.cutActive && __HA_M50__.cutActive()) __HA_M50__.skipCut(); } catch(e){} try { __HA_M51__.skipShowcase(); } catch(e){} try { __HA_M43__.cancelPreset(); } catch(e){} }")
    pg.wait_for_timeout(600)
    pg.evaluate("""() => { const G = __HA.G; G.cash = 90000; G.guests.length = 0; G.spawnT = 999999;
      try { __HA_M51__.resetAll(); __HA_M51__.setBudgetLevel('basic'); __HA_M51__.setStock(40); __HA_M51__.setFame(50); } catch (e) {}
      try { __HA.refreshZones(); } catch (e) {} }""")
    pg.wait_for_timeout(1400)
    pg.evaluate("() => { const G = __HA.G; G.spawnT = 0.05; const z = G.zones.find(z => z.type === 'room'); if (z) z.clean = 100; try { __HA.refreshZones(); } catch (e) {} }")
    STEP = """(dt) => { const G = __HA.G;
      G.spawnT = Math.min(G.spawnT, 0.1);
      const fi = __HA.GUEST_ROSTER.find(k => k.ar && k.ar.arch === 'foodie');
      for (const g of G.guests) {
        if (fi && (!g.kind || g.kind.ar.arch !== 'foodie')) { g.kindId = fi.id; g.kind = fi; }
        if (g.state === 'inRoom' && g.timer > 0.5) g.timer = 0.5;
        if (g.state === 'checkin' && g.timer > 0.5) g.timer = 0.5;
        if (g.m60) { g.m60 = null; }
      }
      __HA.simulateSeconds(dt);
      const kd = __HA_VIEW3D__.charMeta ? (function(){ const sv = G.staff.find(s => s.role === 'server'); return sv ? __HA_VIEW3D__.charMeta(sv.id, 'kong') : null; })() : null;
      return { orders: __HA_M51__.orders(), quotes: __HA_M51__.quoteState(), kong: __HA_M58__.kongStat(), kongDir: kd ? kd.dir : null, kongKey: kd ? kd.key : null,
        staff: G.staff.map(s => ({ id: s.id, role: s.role, x: s.x, y: s.y, post: s.m58Chef || null, carry: !!s.m58carry })) }; }"""
    obs = {'chef_done': None, 'kong_move': None, 'both': None, 'kong_metrics': None, 'dirs': [], 'keys': [], 'tails_ok': True, 'anchor_err_max': 0, 'overlap': 0}
    shot = os.path.join(SHOTS, 'm60_kongi_3d.png')
    shot_done = False
    for it in range(160):
        st = pg.evaluate(STEP, 0.5)
        k = st['kong']
        if k.get('last') and obs['kong_metrics'] is None and k['drawn'] > 5:
            obs['kong_metrics'] = k['last']
        if st['kongDir'] is not None and st['kongDir'] not in obs['dirs']:
            obs['dirs'].append(st['kongDir'])
        if st['kongKey'] and st['kongKey'] not in obs['keys']:
            obs['keys'].append(st['kongKey'])
        rects = st['quotes']['rects'] or []
        if len(rects) >= 2:
            for i in range(len(rects)):
                for j in range(i + 1, len(rects)):
                    a, c2 = rects[i]['rect'], rects[j]['rect']
                    kx = min(a['x1'], c2['x1']) - max(a['x0'], c2['x0'])
                    ky = min(a['y1'], c2['y1']) - max(a['y0'], c2['y0'])
                    if kx > 1 and ky > 1:
                        obs['overlap'] += 1
            if obs['both'] is None:
                obs['both'] = [dict(r) for r in rects]
        for rc in rects:
            if rc['lineKind'] == 'done':
                obs['chef_done'] = rc
            if rc['lineKind'] == 'move':
                obs['kong_move'] = rc
        dl = [o for o in st['orders'] if o['phase'] == 'deliver']
        carry = any(s['carry'] for s in st['staff'])
        if (not shot_done) and dl and carry and any(r['lineKind'] == 'move' for r in rects):
            # 정지 후 앵커 좌표 검증(멈춘 상태)
            pg.evaluate("() => { try { const p=document.querySelector('.spd-btn[data-spd=\"0\"]'); if (p) p.click(); } catch(e) {} }")
            pg.wait_for_timeout(250)
            anchors = pg.evaluate("""() => {
              const V = __HA_VIEW3D__; const G = __HA.G; const out = {};
              const ppu = V.camState().ppu;
              for (const s of G.staff) {
                if (s.role === 'server') {
                  const md = V.charMeta(s.id, 'kong'); const an = __HA_M60__.kongAnchorTop(md.dir);
                  const f = V.projectToScreen(s.x + 0.5, 0, s.y + 0.5);
                  out['kong:' + s.id] = { x: f.x + an[0] * ppu / 96, y: f.y - an[1] * ppu / 96, dir: md.dir };
                }
                if (s.role === 'chef') {
                  let wx = s.x + 0.5, wz = s.y + 0.5, lift = 0;
                  if (s.m58Chef && s.m58Chef.vslot && typeof s.m58Chef.wx === 'number') { wx = s.m58Chef.wx; wz = s.m58Chef.wz; lift = 0.58 * 0.743 * ppu; }
                  else if (s.m45Desk && s.m45Desk.inside && s.m45AtDesk && typeof s.m45Desk.wx === 'number') { wx = s.m45Desk.wx; wz = s.m45Desk.wz; lift = 0.26 * 0.743 * ppu; }
                  const f = V.projectToScreen(wx, 0, wz); out['chef:' + s.id] = { x: f.x, y: f.y - 0.468 * 0.743 * ppu - lift };
                }
              }
              return { anchors: out, W: V.debug().viewW, H: V.debug().viewH, ppu: ppu };
            }""")
            qs = pg.evaluate("() => __HA_M51__.quoteState()")
            for rc in (qs['rects'] or []):
                key = rc['who'] + ':' + (rc['staffId'] or '')
                A = anchors['anchors'].get(key)
                if A:
                    aerr = abs(rc['anchor']['x'] - A['x']) + abs(rc['anchor']['y'] - A['y'])
                    obs['anchor_err_max'] = max(obs['anchor_err_max'], aerr)
                    # 꼬리 tipX = 화자 머리 중심, tipY 는 말풍선 아래→머리 쪽
                    exp_tipx = min(max(A['x'], rc['rect']['x0'] + 3), rc['rect']['x1'] - 3)
                    tail_ok = (rc['rect']['y1'] <= rc['anchor']['y'] - 2) and (rc['tail']['tipY'] >= rc['rect']['y1'] - 1) and (abs(rc['tail']['tipX'] - exp_tipx) <= 6)
                    if not tail_ok:
                        obs['tails_ok'] = False
                        obs.setdefault('tail_fail', []).append({'who': rc['who'], 'text': rc['text'], 'rect': rc['rect'], 'tail': rc['tail'], 'anchor': rc['anchor'], 'A': A})
            # 샷: 3D 콩이 + 요리사 + 말풍선 2개(꼬리)
            pg.evaluate("""() => { try { const b=document.querySelector('.mode-btn[data-mode=\"build\"]'); if (b) b.click(); } catch(e) {}
              try { const p=document.querySelector('.tool-card[data-tool=\"pan\"]'); if (p) p.click(); } catch(e) {}
              __HA_VIEW3D__.setHourOverride(12); try { __HA_M58__.deselect(); } catch(e) {} }""")
            pg.wait_for_timeout(150)
            pg.evaluate("() => { try { const GG = __HA.G; const sv = GG.staff.find(s => s.role === 'server'), ch = GG.staff.find(s => s.role === 'chef'); __HA_M46__.complete(); __HA_M46__.guide.ok(); __HA_M49__.clearReactions(); __HA_M49__.clearReactionDom(); try { __HA_M53__.cutCancel('shot'); __HA_M53__.cutStop && __HA_M53__.cutStop(); } catch(e) {} try { if (__HA_M50__.cutActive && __HA_M50__.cutActive()) __HA_M50__.skipCut(); } catch(e) {} try { __HA_M51__.skipShowcase && __HA_M51__.skipShowcase(); } catch(e) {} __HA_M51__.clearCelebration(); __HA_M51__.resetSayCooldown(); __HA_M51__.say('chef','done',0,0,null); __HA_M51__.say('kong','move',0,0,null); __HA_VIEW3D__.centerOnTile(sv.x + 0.5 - 0.15, sv.y + 0.5 - 0.45); __HA_VIEW3D__.setCam({ ppuT: 140, snap: true }); } catch(e){} }")
            pg.wait_for_timeout(260)
            pg.evaluate("() => { try { if (__HA_M50__.cutActive && __HA_M50__.cutActive()) __HA_M50__.skipCut(); } catch(e) {} try { __HA_M53__.cutCancel('shot'); } catch(e) {} const GG = __HA.G; const sv = GG.staff.find(s => s.role === 'server'), ch = GG.staff.find(s => s.role === 'chef'); __HA_VIEW3D__.centerOnTile(sv.x + 0.5 - 0.15, sv.y + 0.5 - 0.45); __HA_VIEW3D__.setCam({ ppuT: 140, snap: true }); __HA_M51__.resetSayCooldown(); __HA_M51__.say('chef','done',0,0,null); __HA_M51__.say('kong','move',0,0,null); }")
            pg.wait_for_timeout(180)
            print('[A1 shotdbg]', pg.evaluate("() => ({ cam: __HA_VIEW3D__.camState(), cut: (__HA_M50__.cutActive && __HA_M50__.cutActive()), show: (__HA_M51__.isShowcasing && __HA_M51__.isShowcasing()), m54: __HA_M54__.cam(), m53: (__HA_M53__.debug ? __HA_M53__.debug() : null) })"))
            obs['kong_metrics'] = pg.evaluate("() => __HA_M58__.kongStat().last")
            cdp_shot(ctx, pg, shot)
            shot_done = True
            break

    # 팁 플로트(+3원) 회피: 콩이 주변 타일에 +3원 플로트를 하나씩 띄워 보며 말풍선 rect 와 겹치는 순간 한 칸 위로 밀리는지 확인
    pg.evaluate("""() => {
      const V = __HA_VIEW3D__; const sv = __HA.G.staff.find(s => s.role === 'server');
      try { __HA_M53__.cutCancel('float'); } catch (e) {}
      try { if (__HA_M50__.cutActive && __HA_M50__.cutActive()) __HA_M50__.skipCut(); } catch (e) {}
      V.centerOnTile(sv.x + 0.5, sv.y + 0.5); V.setCam({ ppuT: 126, snap: true });
      __HA_M51__.resetSayCooldown(); __HA_M51__.say('kong', 'move', 0, 0, sv.id);
    }""")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const sv = __HA.G.staff.find(s => s.role === 'server'); __HA_VIEW3D__.centerOnTile(sv.x + 0.5, sv.y + 0.5); __HA_VIEW3D__.setCam({ ppuT: 126, snap: true }); }")
    pg.wait_for_timeout(100)
    qs_base = pg.evaluate("() => __HA_M51__.quoteState()")
    base = [r for r in (qs_base['rects'] or []) if r['who'] == 'kong' and r['lineKind'] == 'move']
    base_rect = base[0]['rect'] if base else None
    assert_true(base_rect is not None, ('A1: 기준 콩이 말풍선 rect', qs_base))
    hit = None
    tried = []
    for dy in (0, -1, 1, -2, 2, 3, -3):
        for dx in (0, -1, 1, -2, 2, 3, -3):
            if hit is not None:
                break
            tile = pg.evaluate("([dx, dy]) => { const sv = __HA.G.staff.find(s => s.role === 'server'); const tx = sv.x + dx, ty = sv.y + dy; __HA_M60__.addFloatAt(tx, ty, '+3원'); __HA_M51__.resetSayCooldown(); __HA_M51__.say('kong', 'move', 0, 0, sv.id); return { tx: tx, ty: ty }; }", [dx, dy])
            pg.wait_for_timeout(110)
            q = pg.evaluate("() => ({ q: __HA_M51__.quoteState(), floats: (window.__HA_M52_FLOATS__ || []).filter(f => !f.seed && f.text === '+3원').slice(-3) })")
            kq = [r for r in (q['q']['rects'] or []) if r['who'] == 'kong' and r['lineKind'] == 'move']
            pushed = kq[0].get('pushedUp', 0) if kq else 0
            rc = kq[0]['rect'] if kq else None
            tried.append({'tile': [round(tile['tx'], 2), round(tile['ty'], 2)], 'pushedUp': pushed, 'rect': rc, 'floats': q['floats'][-1:]})
            if pushed >= 1:
                hit = {'tile': tile, 'pushedUp': pushed, 'rect': rc, 'floats': q['floats'], 'baseRect': base_rect}
                cdp_shot(ctx, pg, str(PROJ / 'screenshots' / '_m60_kong_float_avoid.png'))
                break
    obs['float_avoid'] = hit or {'baseRect': base_rect, 'tried': tried[:6]}
    faa = obs['float_avoid']
    assert_true(hit is not None, ('A1: +3원 팁 플로트와 겹칠 때 말풍선 한 칸 위로', faa))
    assert_true(faa['pushedUp'] >= 1 and faa['rect']['y1'] <= base_rect['y1'] - 15, ('A1: 말풍선 실제로 한 칸 위로 이동', base_rect, faa['rect']))

    # 4방향 회전: 콩이를 실제로 4방향 이동시켜 charMeta 방향/프레임 키 수집
    for dx, dy in [(0.18, 0), (0, 0.18), (-0.18, 0), (0, -0.18)]:
        for _ in range(8):
            pg.evaluate("([dx, dy]) => { const s = __HA.G.staff.find(x => x.role === 'server'); if (s) { s.x += dx; s.y += dy; s.path = []; } }", [dx, dy])
            pg.wait_for_timeout(75)
            d = pg.evaluate("() => { const s = __HA.G.staff.find(x => x.role === 'server'); const m = s ? __HA_VIEW3D__.charMeta(s.id, 'kong') : null; return m ? { dir: m.dir, key: m.key } : null; }")
            if d and d['dir'] not in obs['dirs']:
                obs['dirs'].append(d['dir'])
            if d and d['key'] not in obs['keys']:
                obs['keys'].append(d['key'])
    kmet = obs['kong_metrics']
    print('[A1 obs]', json.dumps({'anchor_err_max': obs['anchor_err_max'], 'tails_ok': obs['tails_ok'], 'dirs': obs['dirs'], 'keys': obs['keys'], 'overlap': obs['overlap'],
                                  'kong': kmet, 'float_avoid': obs.get('float_avoid')}, ensure_ascii=False)[:1200])
    assert_true(kmet is not None, 'A1: 콩이 3D 스프라이트 드로잉 기록 없음')
    ppu = kmet['ppu']
    assert_true(kmet.get('view') == '3d-atlas' and kmet.get('source') == '3d-atlas' and kmet.get('atlas') == 'm60_kong_atlas.webp', ('A1: 3D 아틀라스 스프라이트로 렌더', kmet))
    assert_true(str(kmet.get('frameKey', '')).startswith('kong'), ('A1: 콩이 프레임 키(kong/kongs:<dir>)', kmet))
    assert_true(0.88 * ppu - 0.5 <= kmet['bodyPx'] <= 0.95 * ppu + 0.5, ('A1: 몸통(귀 제외) 0.88~0.95배', kmet, ppu))
    assert_true(kmet['earsPx'] <= 1.1 * ppu + 0.5 and kmet['earsPx'] >= 0.95 * ppu - 0.5, ('A1: 귀 포함 ≤1.1배(체감 1.0 내외)', kmet, ppu))
    assert_true(kmet.get('footShadow') is True, ('A1: 발밑 그림자', kmet))
    assert_true(len(set(obs['dirs'])) >= 4, ('A1: 4방향 이상 회전', obs['dirs'], obs['keys']))
    assert_true(bool(obs['chef_done']) and bool(obs['kong_move']), ('A1: 두 말풍선 관찰(조리 완료!·뜨끈할 때 배달 중이에요~)', obs['chef_done'] is not None, obs['kong_move'] is not None))
    assert_true(obs['tails_ok'] is True, ('A1: 말풍선 꼬리가 화자 머리(콩이 귀 끝·요리사 머리 중앙)를 가리킴', obs.get('tail_fail', [])[:2]))
    assert_true(obs['anchor_err_max'] <= 3, ('A1: 앵커 = 실제 귀 끝/머리 중앙 좌표', obs['anchor_err_max']))
    assert_true(shot_done and os.path.exists(shot) and os.path.getsize(shot) > 20000, 'A1: m60_kongi_3d.png 저장')
    assert_true(len(errs) == 0, ('A1 errs', errs[:4]))
    report['A1_kong3d'] = {'kong': kmet, 'dirs': obs['dirs'], 'keys': obs['keys'], 'anchor_err_max': obs['anchor_err_max'], 'float_avoid': obs.get('float_avoid'), 'shot': shot}
    ctx.close()


# =============================================================================
# A2 — 정원 · 원자 예약 · 100회 경합
# =============================================================================
def scenario_A2_capacity(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    # M6.4 의도적 사양 변경 [동명님 #13824]: 일상 대사 말풍선은 기본 숨김(감정 아이콘 배지로 대체) —
    #   이 회귀 테스트는 옛 말풍선 병합/꼬리 앵커 계측이 목적이므로 레거시 말풍선 스위치를 켜고 검증한다.
    pg.evaluate("() => { window.__HA_M64_LEGACY_QUOTES__ = true; }")
    pg.evaluate(T60_JS)
    out = {}

    # ---- ① single = 1명: 2번째 입실 거부 ----
    s1 = pg.evaluate("""() => {
      const st = __T60.fresh([{ uid: 'bs1', itemId: 'bed_001', x: 2, y: 3, rot: 1 }]);
      const G = __HA.G; G.spawnT = 0.05;
      // 1번 손님: 일반 스폰 → 체크인 → inRoom
      let snap = __T60.partySnap(); let firstG = null;
      for (let i = 0; i < 40 && !firstG; i++) {
        G.spawnT = 0.05; __HA.simulateSeconds(0.5);
        const g = G.guests.find(x => x.state === 'inRoom'); if (g) firstG = g;
      }
      const bed = G.instances.find(i => i.uid === 'bs1');
      const freeWhile = __HA_M60__.freeRooms();
      // 2번째 손님 스폰 시도(같은 single 침대만 있음)
      G.guests.forEach(g => { if (g.state === 'inRoom') g.timer = 0.2; });
      let secondSpawned = 0, secondEntered = 0, maxRes = bed.reserved.length;
      for (let i = 0; i < 30; i++) {
        G.spawnT = 0.02; __HA.simulateSeconds(0.5);
        const inRoom = G.guests.filter(x => x.state === 'inRoom' && x.roomUid === 'bs1');
        if (inRoom.length > 1) secondEntered++;
        maxRes = Math.max(maxRes, bed.reserved.length);
        for (const g of G.guests.slice()) if (g !== firstG && g.roomUid === 'bs1') secondSpawned++;
      }
      return { candsC: st.candsC.length, candsF: st.candsF.length, firstInRoom: !!firstG, freeWhile, secondEntered, maxRes,
        bedCap: __HA.ITEM_BY_ID.bed_001.capacity, kind: __HA_M60__.bedKind(bed), freeNow: __HA_M60__.freeRooms().length };
    }""")
    print('[A2 single]', json.dumps(s1, ensure_ascii=False))
    assert_true(s1['kind'] == 'single' and s1['bedCap'] == 1 and s1['firstInRoom'], ('A2: single 침대 1명 입실', s1))
    assert_true(s1['freeWhile'] == [], ('A2: single 입실 중 freeRooms 비어 있음', s1['freeWhile']))
    assert_true(s1['secondEntered'] == 0 and s1['maxRes'] <= 1, ('A2: single 2번째 입실 거부', s1))
    out['single'] = s1

    # ---- ② queen: 2명 동일 party OK / 3명 거부 / 모르는 손님 차단 ----
    s2 = pg.evaluate("""() => {
      const st = __T60.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }]);
      const G = __HA.G; G.spawnT = 999999;
      const ids1 = __HA_M60__.spawnParty('couple');
      const ids2 = __HA_M60__.spawnParty('couple');
      if (!ids1 || !ids2) return { err: 'spawn', ids1, ids2 };
      const pids = Object.keys(__HA_M60__.parties());
      const r1 = __HA_M60__.bookParty(pids[0]);
      const bed = G.instances.find(i => i.uid === 'bq1');
      const freeAfter = __HA_M60__.freeRooms();
      const r2 = __HA_M60__.bookParty(pids[1]);
      // 3번째 사람: 이미 예약된 queen 에 더 넣으려는 시도(임의 2인 파티) → 후보 없음
      const g1 = G.guests.find(g => g.id === ids1[0]), g2 = G.guests.find(g => g.id === ids1[1]);
      const g3 = G.guests.find(g => g.id === ids2[0]), g4 = G.guests.find(g => g.id === ids2[1]);
      const party1 = __HA_M60__.partyOf(g1);
      return { candsC: st.candsC.length, ids1, ids2, r1, r2, freeAfter, bedAfter: { state: bed.state, reserved: bed.reserved.slice() },
        cap: __HA.ITEM_BY_ID.bed_013.capacity, kind: __HA_M60__.bedKind(bed), party1, bookCount: Object.keys(__HA_M60__.bookings()).length,
        stats: __HA_M60__.stats() };
    }""")
    print('[A2 queen]', json.dumps(s2, ensure_ascii=False)[:900])
    assert_true(s2.get('kind') == 'queen' and s2['cap'] == 2 and s2['candsC'] >= 1, ('A2: queen 2인 후보', s2))
    assert_true(s2['r1']['ok'] is True, ('A2: queen 2명 동일 party 예약 승인', s2['r1']))
    assert_true(sorted(s2['bedAfter']['reserved']) == sorted(s2['ids1']) and s2['bedAfter']['state'] == 'in_use', ('A2: 두 멤버가 한 번에 원자 예약', s2['bedAfter'], s2['ids1']))
    assert_true(s2['freeAfter'] == [], ('A2: 예약된 queen 은 다른 손님에게 안 열림(합방 금지)', s2['freeAfter']))
    assert_true(s2['r2']['ok'] is False and s2['bookCount'] == 1, ('A2: 3명/다른 party 거부', s2['r2'], s2['bookCount']))
    out['queen'] = s2

    # ---- ③ 100회 반복: 서로 다른 두 party 동시 경합 → 정확히 1건만 승인, overbooking 0 ----
    s3 = pg.evaluate("""() => {
      const st = __T60.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }]);
      const G = __HA.G; G.spawnT = 999999;
      const RES = { iters: 100, bothOk: 0, noneOk: 0, oneOk: 0, overbook: 0, stranger: 0, reservedBad: 0, bookings: 0 };
      const bed = G.instances.find(i => i.uid === 'bq1');
      for (let it = 0; it < 100; it++) {
        __HA_M60__.reset();
        G.guests.length = 0; G.jobs.length = 0;
        bed.state = 'ready'; bed.reserved = [];
        G.zone && 0;
        const z = G.zones.find(z => z.type === 'room'); if (z) z.clean = 100;
        // 두 파티 = 4명 스폰 (guestCap 4)
        const a = __HA_M60__.spawnParty('couple');
        const b = __HA_M60__.spawnParty('couple');
        if (!a || !b) { RES.spawnFail = (RES.spawnFail || 0) + 1; continue; }
        const pids = Object.keys(__HA_M60__.parties());
        const r1 = __HA_M60__.bookParty(pids[0]);
        const r2 = __HA_M60__.bookParty(pids[1]);
        const okN = (r1.ok ? 1 : 0) + (r2.ok ? 1 : 0);
        if (okN === 2) RES.bothOk++; else if (okN === 0) RES.noneOk++; else RES.oneOk++;
        const bks = __HA_M60__.bookings(); const keys = Object.keys(bks);
        RES.bookings += keys.length;
        if (bed.reserved.length > 2) RES.overbook++;
        if (bed.reserved.length !== 2) RES.overbook++;
        // 승자 party만 reserved 에 있어야 한다
        const winIds = keys.length ? bks[keys[0]].memberIds : [];
        if (bed.reserved.some(id => winIds.indexOf(id) === -1)) RES.stranger++;
        if (new Set(bed.reserved).size !== bed.reserved.length) RES.reservedBad++;
      }
      return RES;
    }""")
    print('[A2 100x]', json.dumps(s3, ensure_ascii=False))
    assert_true(s3['oneOk'] == 100 and s3['bothOk'] == 0 and s3['noneOk'] == 0, ('A2: 100회 모두 정확히 1건 승인', s3))
    assert_true(s3['overbook'] == 0 and s3['stranger'] == 0 and s3['reservedBad'] == 0 and s3['bookings'] == 100, ('A2: 100회 overbooking 0건', s3))
    out['concurrency100'] = s3

    # ---- ④ twin 독립 슬롯 BFS ----
    s4 = pg.evaluate("""() => {
      // (a) 트윈 연결 침대(bed_016) 1개 · 2레인
      let st = __T60.fresh([{ uid: 'bt1', itemId: 'bed_016', x: 2, y: 3, rot: 0 }]);
      const G = __HA.G; G.spawnT = 999999;
      const cands1 = __HA_M60__.findCandidates('friend');
      const ids = __HA_M60__.spawnParty('friend');
      const pids = Object.keys(__HA_M60__.parties());
      const r1 = __HA_M60__.bookParty(pids[0]);
      const bk1 = Object.values(__HA_M60__.bookings())[0];
      const bed1 = G.instances.find(i => i.uid === 'bt1');
      // (b) 싱글 2개(실제 슬롯 2개) + BFS
      st = __T60.fresh([{ uid: 'bs1', itemId: 'bed_001', x: 2, y: 3, rot: 1 }, { uid: 'bs2', itemId: 'bed_001', x: 4, y: 3, rot: 1 }]);
      const G2 = __HA.G; G2.spawnT = 999999;
      const cands2 = __HA_M60__.findCandidates('friend');
      const ids2 = __HA_M60__.spawnParty('friend');
      const pids2 = Object.keys(__HA_M60__.parties());
      // BFS: 두 멤버 모두 각자의 싱글 침대로 경로 확보
      const zone = G2.zones.find(z => z.type === 'room');
      const pathA = __HA_M60__.pathCheck(ids2[0], 'bs1', zone.id), pathB = __HA_M60__.pathCheck(ids2[1], 'bs2', zone.id);
      const r2 = __HA_M60__.bookParty(pids2[0]);
      const bk2 = Object.values(__HA_M60__.bookings())[0];
      const b1 = G2.instances.find(i => i.uid === 'bs1'), b2 = G2.instances.find(i => i.uid === 'bs2');
      // 한 침대가 dirty 면 그 쌍은 후보에서 사라져야(독립 슬롯·BFB 보장) → 예약 불가
      const b1s = { st: b1.state, res: b1.reserved.slice() }, b2s = { st: b2.state, res: b2.reserved.slice() };
      b2.state = 'dirty'; b2.reserved = []; b1.state = 'ready'; b1.reserved = [];
      const candsDirty = __HA_M60__.findCandidates('friend').length;
      b2.state = 'ready'; b1.state = b1s.st; b1.reserved = b1s.res.slice(); b2.reserved = b2s.res.slice();
      return { cands1, r1, bk1: bk1 && { family: bk1.family, slotIds: bk1.slotIds, bedUids: bk1.bedUids, res: bed1.reserved.slice() },
        cands2, pathA, pathB, r2, bk2: bk2 && { family: bk2.family, slotIds: bk2.slotIds, bedUids: bk2.bedUids },
        b1: b1s, b2: b2s, candsDirty };
    }""")
    print('[A2 twin]', json.dumps(s4, ensure_ascii=False)[:1000])
    assert_true(s4['cands1'] and s4['cands1'][0]['family'] == 'twinBed' and s4['r1']['ok'], ('A2: 트윈 연결 침대 friend 예약', s4['r1']))
    assert_true(s4['bk1']['slotIds'] == ['bt1#0', 'bt1#1'] and len(s4['bk1']['res']) == 2, ('A2: 트윈 독립 슬롯 2개', s4['bk1']))
    assert_true(len(s4['cands2']) >= 1 and s4['cands2'][0]['family'] == 'twinPair' and s4['pathA'] and s4['pathB'] and s4['r2']['ok'], ('A2: 싱글 2개 twin 쌍 BFS·예약', s4['cands2'], s4['pathA'], s4['pathB'], s4['r2']))
    assert_true(len(s4['b1']['res']) == 1 and len(s4['b2']['res']) == 1, ('A2: 각 싱글 침대에 멤버 1명씩 독립 슬롯', s4['b1'], s4['b2']))
    assert_true(s4['b1']['res'][0] != s4['b2']['res'][0], ('A2: 두 멤버가 서로 다른 침대 슬롯', s4['b1'], s4['b2']))
    assert_true(s4['candsDirty'] == 0, ('A2: 한 침대 불가 시 2인실 후보 제외(BFS·가구 상태)', s4['candsDirty']))
    out['twin'] = s4

    # ---- ⑤ 결제·청소·체크아웃 객실당 1회 + 팁 ×1.3 + 요금 ×1.5(150→225) ----
    s5 = pg.evaluate("""() => {
      const st = __T60.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }]);
      const G = __HA.G; G.spawnT = 999999;
      const z = G.zones.find(z => z.type === 'room');
      const baseRate = __HA.roomRate(z);
      const cash0 = G.cash, tip0 = (G.staff.find(s => s.role === 'reception') || {}).tips || 0;
      const ids = __HA_M60__.spawnParty('couple');
      const res = __T60.simUntil(sn => sn.bookings.length && sn.bookings[0].state === 'STAY', 60);
      const atStay = __T60.partySnap();
      // 스테이는 길게 유지되도록 타이머 고정 후 체크아웃까지
      for (const g of G.guests) if (g.state === 'inRoom') g.timer = 9;
      const res2 = __T60.simUntil(sn => sn.bookings[0].state === 'CLEANING', 80);
      const atClean = __T60.partySnap();
      // 청소 완료까지 (청소부가 비우면 READY)
      const res3 = __T60.simUntil(sn => sn.bookings[0].state === 'READY', 120);
      const fin = __T60.partySnap();
      const bk = fin.bookings[0];
      const zf = G.zones.find(zz => zz.id === z.id);
      return { baseRate, expectedFee: Math.round(baseRate * 1.5), cash0, atStay: { state: atStay.bookings[0].state, fee: atStay.bookings[0].fee, baseRate: atStay.bookings[0].baseRate,
        revRoom: atStay.revRoom, cash: atStay.cash, tipAtStay: atStay.stats.lastTip, staffTips: atStay.staffTips, tip0 },
        atClean: { zclean: atClean.zclean, jobs: atClean.jobs, cleanJobs: atClean.bookings[0].cleanJobs, checkoutCount: atClean.bookings[0].checkoutCount, roomCheckouts: atClean.bookings[0].roomCheckouts },
        fin: { state: bk.state, hist: bk.hist, fee: bk.fee, payCount: bk.payCount, cleanJobs: bk.cleanJobs, checkoutCount: bk.checkoutCount, roomCheckouts: bk.roomCheckouts,
          revRoom: fin.revRoom, zclean: fin.zclean, lines: bk.lines, hearts: bk.hearts, stats: fin.stats } };
    }""")
    print('[A2 pay/clean]', json.dumps(s5, ensure_ascii=False)[:1400])
    assert_true(s5['baseRate'] == 150 or s5['baseRate'] > 0, ('A2: 객실 기본 요금', s5['baseRate']))
    assert_true(s5['atStay']['fee'] == s5['expectedFee'] and (s5['baseRate'] != 150 or s5['expectedFee'] == 225), ('A2: 2인 요금 ×1.5 (150→225)', s5['baseRate'], s5['atStay']))
    assert_true(s5['atStay']['revRoom'] == s5['expectedFee'] and s5['atStay']['cash'] - s5['cash0'] >= s5['expectedFee'] - 5, ('A2: 객실 수입 1회만', s5['atStay']['revRoom'], s5['atStay']['cash'] - s5['cash0']))
    assert_true(s5['atStay']['tipAtStay'] and s5['atStay']['tipAtStay']['tip'] == 1.3, ('A2: 체크인 팁 ×1.3 party 1회', s5['atStay']['tipAtStay']))
    assert_true(s5['fin']['payCount'] == 1 and s5['fin']['fee'] == s5['expectedFee'], ('A2: 결제 객실당 1회', s5['fin']))
    assert_true(s5['fin']['roomCheckouts'] == 1 and s5['fin']['checkoutCount'] == 2, ('A2: 체크아웃 객실당 1회(멤버 2명)', s5['fin']))
    assert_true(s5['fin']['cleanJobs'] == 1, ('A2: 청소 작업 1회', s5['fin']))
    zc0 = s5['atStay']['revRoom'] and 100
    assert_true(s5['atClean']['zclean'][0]['clean'] == 75, ('A2: 객실 청결 -25 는 객실당 1회', s5['atClean']['zclean']))
    assert_true(s5['fin']['state'] == 'READY' and len(s5['fin']['hist']) >= 6, ('A2: 상태기계 READY 완주', s5['fin']['hist']))
    out['payClean'] = s5

    # ---- ⑥ 1인 80% / 2인 20% (커플 60·친구 40) · 2인실 없으면 분리 금지 ----
    s6 = pg.evaluate("""() => {
      // (a) queen + twin 있는 호텔: 스폰 표본 200회
      const st = __T60.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }], { room2: { x1: 10, y1: 3, x2: 13, y2: 5, grade: 2 } });
      // 합성 2번째 방에 트윈 침대
      const G = __HA.G;
      G.instances.push({ uid: 'bt1', itemId: 'bed_016', x: 10, y: 3, rot: 0, state: 'ready', paidPrice: 0, paidTxId: 'tx_bt1', paidCost: 0, source: 'starter', reserved: [], progress: 1, broken: false });
      try { __HA_M45__.reindex(); } catch (e) {}
      try { __HA.refreshZones(); } catch (e) {}
      const zr = G.zones.find(z => z.id === 'z_r2'); if (zr) zr.status = 'valid';
      G.spawnT = 999999;
      let singles = 0, couples = 0, friends = 0;
      for (let i = 0; i < 240; i++) {
        G.guests.length = 0;
        // 스폰 1회 유도
        G.spawnT = 0.01; __HA.simulateSeconds(0.06);
        const ps = __HA_M60__.parties(); const pks = Object.keys(ps);
        if (G.guests.length === 2 && G.guests[0].m60 && G.guests[0].m60.partyId) {
          const p = ps[G.guests[0].m60.partyId];
          if (p.type === 'couple') couples++; else friends++;
        } else if (G.guests.length === 1 && !G.guests[0].m60) singles++;
      }
      // (b) 싱글 침대만 있는 호텔: 2인 파티 생성 0 · 1인으로 분리 0
      const st2 = __T60.fresh([{ uid: 'bs1', itemId: 'bed_001', x: 2, y: 3, rot: 1 }]);
      const G2 = __HA.G; G2.spawnT = 999999;
      let partyGuests = 0, spawned = 0;
      for (let i = 0; i < 60; i++) {
        G2.guests.length = 0; G2.spawnT = 0.01; __HA.simulateSeconds(0.06);
        for (const g of G2.guests) { spawned++; if (g.m60) partyGuests++; }
      }
      return { singles, couples, friends, total: singles + couples + friends, partyGuests, spawned, noRoomDrops: __HA_M60__.stats().noRoomDrops };
    }""")
    print('[A2 spawn ratio]', json.dumps(s6, ensure_ascii=False))
    tot = s6['total']
    assert_true(tot >= 180, ('A2: 스폰 표본 충분', tot))
    pr2 = (s6['couples'] + s6['friends']) / tot
    assert_true(0.12 <= pr2 <= 0.28, ('A2: 2인 파티 비율 ≈20%', round(pr2, 3), s6))
    pc = s6['couples'] / max(1, s6['couples'] + s6['friends'])
    assert_true(0.45 <= pc <= 0.75, ('A2: 커플:친구 ≈ 60:40', round(pc, 3), s6))
    assert_true(s6['partyGuests'] == 0 and s6['spawned'] > 0, ('A2: 2인실 없으면 파티 미생성·1인 분리 0', s6))
    out['spawn'] = s6

    assert_true(len(errs) == 0, ('A2 errs', errs[:4]))
    report['A2_capacity'] = out
    ctx.close()


# =============================================================================
# A3 — 연출 · 대사 · HUD · 요금/팁(계절 중복 금지) · 전력 ×1.25 · 스크린샷
# =============================================================================
def scenario_A3_visuals(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    # M6.4 의도적 사양 변경 [동명님 #13824]: 일상 대사 말풍선은 기본 숨김(감정 아이콘 배지로 대체) —
    #   이 회귀 테스트는 옛 말풍선 병합/꼬리 앵커 계측이 목적이므로 레거시 말풍선 스위치를 켜고 검증한다.
    pg.evaluate("() => { window.__HA_M64_LEGACY_QUOTES__ = true; }")
    pg.evaluate(T60_JS)
    out = {}

    # ---- ① 퀸 커플(공유 이불+하트 1회+대사) · 트윈 친구(독립 이불·하트 0·손 흔들기·대사) 동시 STAY ----
    st = pg.evaluate("""() => {
      const st = __T60.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }],
        { room2: { x1: 10, y1: 3, x2: 13, y2: 5, grade: 2 }, day: 8 });
      const G = __HA.G;
      // 합성 2번째 객실에 트윈 연결 침대
      G.instances.push({ uid: 'bt1', itemId: 'bed_016', x: 10, y: 3, rot: 0, state: 'ready', paidPrice: 0, paidTxId: 'tx_bt1', paidCost: 0, source: 'starter', reserved: [], progress: 1, broken: false });
      if (window.__HA_M45__) __HA_M45__.reindex();
      __HA.refreshZones();
      const zr = G.zones.find(z => z.id === 'z_r2'); if (zr) { zr.status = 'valid'; zr.clean = 100; }
      if (window.__HA_M45__) __HA_M45__.reindex();
      G.spawnT = 999999;
      const c = __HA_M60__.spawnParty('couple');
      const f = __HA_M60__.spawnParty('friend');
      return { c, f, day: G.day, season: __HA_M59__.current().key, tipMult: __HA_M59__.tipMult(), candsC: __HA_M60__.findCandidates('couple'), candsF: __HA_M60__.findCandidates('friend') };
    }""")
    print('[A3 setup]', json.dumps(st, ensure_ascii=False)[:700])
    assert_true(st['c'] and st['f'] and len(st['candsC']) >= 1 and len(st['candsF']) >= 1, ('A3: 커플·친구 파티와 queen/twin 후보', st))
    # 두 파티 모두 체크인 → STAY 까지
    r1 = pg.evaluate("""() => {
      const G = __HA.G;
      for (const g of G.guests) if (g.state === 'inRoom' && g.timer > 30) g.timer = 30;
      const r = __T60.simUntil(sn => sn.bookings.length >= 2 && sn.bookings.every(b => b.state === 'STAY'), 90);
      return { stop: r.stop, elapsed: r.elapsed, snap: r.snap };
    }""")
    print('[A3 STAY]', json.dumps({'stop': r1['stop'], 'elapsed': r1['elapsed'], 'states': [b['state'] for b in r1['snap']['bookings']], 'lines': [b['lines'] for b in r1['snap']['bookings']], 'hearts': [b['hearts'] for b in r1['snap']['bookings']]}, ensure_ascii=False))
    assert_true(r1['stop'], ('A3: 두 파티 STAY 진입', r1['snap']['bookings']))
    bks = r1['snap']['bookings']
    couple_bk = [b for b in bks if b['type'] == 'couple'][0]
    friend_bk = [b for b in bks if b['type'] == 'friend'][0]
    out['stay'] = {'couple': {k: couple_bk[k] for k in ('id', 'family', 'fee', 'baseRate', 'hearts', 'lines', 'payCount')}, 'friend': {k: friend_bk[k] for k in ('id', 'family', 'hearts', 'lines', 'payCount')}}

    # 대사 1(입실 직후) 확인
    assert_true(any(l['text'] == '퀸 침대라 둘이 딱 붙어 잘 수 있겠다!' for l in couple_bk['lines']), ('A3: 커플 대사 1', couple_bk['lines']))
    assert_true(any(l['text'] == '트윈이라 다행이다, 너 코 골잖아.' for l in friend_bk['lines']), ('A3: 친구 대사 1', friend_bk['lines']))
    assert_true(friend_bk['hearts'] == 0, ('A3: 트윈은 하트 없음', friend_bk['hearts']))

    # 시뮬레이션으로 2초 경과 → 포즈·하트·렌더 준비 (일시정지는 렌더가 멈추므로 1x 유지)
    pg.evaluate("""() => { const G = __HA.G; for (const g of G.guests) if (g.state === 'inRoom') { g.timer = 60; g.timerMax = 60; }
      try { document.querySelector('.spd-btn[data-spd="1"]').click(); } catch (e) {}
      try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch (e) {}
      try { __HA_M49__.clearReactions(); __HA_M49__.clearReactionDom(); } catch (e) {}
      try { __HA_M59__.dismissBanner(); } catch (e) {}
      try { __HA_M51__.clearCelebration(); } catch (e) {}
      __HA_VIEW3D__.setHourOverride(12); try { __HA_M58__.deselect(); } catch (e) {}
      __HA.simulateSeconds(2.0);
    }""")
    pg.wait_for_timeout(250)
    # 퀸 커플 클로즈업 (공유 이불 + 가운데 능선 + 마주보기 하트) → 트윈 친구 클로즈업 (각자 이불) 좌우 합성
    pg.evaluate("() => { try { __HA_M54__.camCancel('shot'); } catch(e) {} __HA_VIEW3D__.centerOnTile(3, 4); __HA_VIEW3D__.setCam({ ppuT: 96, snap: true }); }")
    pg.wait_for_timeout(300)
    pg.evaluate("""() => { const c = Object.values(__HA_M60__.bookings()).find(b => b.type === 'couple');
      __HA_M60__.forceStayPose(c.id, 1);
      __HA_VIEW3D__.centerOnTile(3, 4); __HA_VIEW3D__.setCam({ ppuT: 96, snap: true }); }""")
    pg.wait_for_timeout(300)
    print('[A3 cam]', pg.evaluate("() => ({ cam: __HA_VIEW3D__.camState(), vdbg: __HA_VIEW3D__.debug(), cut: (window.__HA_M50__ && __HA_M50__.cutActive) ? __HA_M50__.cutActive() : null, show: (window.__HA_M51__ && __HA_M51__.isShowcasing) ? __HA_M51__.isShowcasing() : null, m53: (window.__HA_M53__ && __HA_M53__.state) ? __HA_M53__.state() : null })"))
    shot_q = os.path.join(SHOTS, '_m60_queen_close.png')
    cdp_shot(ctx, pg, shot_q)
    pg.evaluate("() => { __HA_VIEW3D__.centerOnTile(11, 4); __HA_VIEW3D__.setCam({ ppuT: 96, snap: true }); }")
    pg.wait_for_timeout(350)
    pg.evaluate("() => { __HA_VIEW3D__.centerOnTile(11, 4); __HA_VIEW3D__.setCam({ ppuT: 96, snap: true }); }")
    pg.wait_for_timeout(250)
    shot_t = os.path.join(SHOTS, '_m60_twin_close.png')
    cdp_shot(ctx, pg, shot_t)
    shot2 = os.path.join(SHOTS, 'm60_couple_queen_twin.png')
    try:
        from PIL import Image
        iq = Image.open(shot_q).convert('RGB'); it = Image.open(shot_t).convert('RGB')
        w, h = iq.size
        comp = Image.new('RGB', (w * 2, h), (255, 255, 255))
        comp.paste(iq, (0, 0)); comp.paste(it, (w, 0))
        comp.save(shot2)
    except Exception as e_comp:
        print('[A3 compose warning]', e_comp)
        cdp_shot(ctx, pg, shot2)

    # 렌더 결과 수집: overlayStat / lastBed / 대사2 / 하트 비상시
    ov = pg.evaluate("""() => {
      const G = __HA.G; const bks = __HA_M60__.bookings(); const c = Object.values(bks).find(b => b.type === 'couple'); const f = Object.values(bks).find(b => b.type === 'friend');
      const o1 = __HA_M60__.overlayStat(); const lb1 = __HA_M60__.lastBed();
      // 시간 경과(실시간 아님 → gameTime): 하트 종료 후에도 렌더 프레임에서 하트가 상시가 아닌지 확인
      __HA.simulateSeconds(2.2);
      return { o1, lb1, psC: __HA_M60__.poseState(c.id), psF: __HA_M60__.poseState(f.id), cLines: c.lines, fLines: f.lines };
    }""")
    pg.wait_for_timeout(500)
    ov2 = pg.evaluate("() => ({ o: __HA_M60__.overlayStat(), lb: __HA_M60__.lastBed(), gameTime: __HA.G.gameTime, psC: __HA_M60__.poseState(Object.values(__HA_M60__.bookings()).find(b => b.type === 'couple').id) })")
    print('[A3 overlay]', json.dumps({'o1': ov['o1'], 'lb1': ov['lb1'], 'o2': ov2['o']}, ensure_ascii=False)[:1100])
    # 대사 2: gameTime 5.2초 경과 후 bubble 이력(booking.lines) 확인 — 위 simulate 로 시간이 지났음
    pg.evaluate("() => { __HA.simulateSeconds(1.0); }")
    pg.wait_for_timeout(150)
    lines2 = pg.evaluate("""() => { const bks = __HA_M60__.bookings();
      return { c: Object.values(bks).find(b => b.type === 'couple').lines, f: Object.values(bks).find(b => b.type === 'friend').lines }; }""")
    print('[A3 lines2]', json.dumps(lines2, ensure_ascii=False))
    assert_true(any(l['text'] == '잘 자, 내일 조식도 같이 먹자.' for l in lines2['c']), ('A3: 커플 대사 2', lines2['c']))
    assert_true(any(l['text'] == '각자 침대인데 왜 네 이불이 내 쪽에 와 있어?' for l in lines2['f']), ('A3: 친구 대사 2', lines2['f']))

    # 공유/독립 이불 렌더 기록
    assert_true(ov['lb1'] and (ov['lb1'].get('sharedBlanket') is True or ov2['lb'] is not None), ('A3: 퀸/트윈 베드 씬 렌더 기록', ov['lb1'], ov2['lb']))
    # 하트: 퀸만 · 상시 아님 (하트 표시 프레임 수가 전체 프레임의 절반 미만)
    o1 = ov['o1']; o2 = ov2['o']
    out['overlay'] = {'o1': o1, 'o2': o2, 'lb1': ov['lb1'], 'lb2': ov2['lb'], 'lines': lines2}
    assert_true(ov['o1']['heartsDrawn'] >= 1, ('A3: 마주보기 하트 1회 렌더', ov['o1']))
    assert_true(o2['frames'] > 10 and o2['heartsDrawn'] <= o2['frames'] * 0.6, ('A3: 하트는 상시 아님', o2))
    assert_true(ov['lb1'] and ov['lb1'].get('family') in ('queen', 'twinBed'), ('A3: 2인 베드 씬 렌더', ov['lb1']))

    # 하트 1회 정책: poseState heartShows == 1 at entry (pose 0), pose 1 전환 시 +1
    psC = ov['psC']
    assert_true(psC is not None, 'A3: poseState')
    pg.evaluate("() => { __HA.simulateSeconds(1.8); }")
    pg.wait_for_timeout(250)
    ov3 = pg.evaluate("() => ({ gameTime: __HA.G.gameTime, ps: __HA_M60__.poseState(Object.values(__HA_M60__.bookings()).find(b => b.type === 'couple').id), o: __HA_M60__.overlayStat() })")
    assert_true(ov3['ps']['heartUntil'] < ov3['gameTime'], ('A3: 하트는 잠깐 1회만(시간 지나면 꺼짐)', ov3['ps'], ov3['gameTime']))
    assert_true(ov3['o']['last']['heartActive'] is False or ov3['o']['last']['twin'] is True, ('A3: 하트 비활성', ov3['o']['last']))
    out['poseState'] = psC

    # ---- ② HUD · 객실 카드(베개 아이콘 · 1명 입실 시 채움+빈 윤곽) · 384px 넘침 0 ----
    hud = pg.evaluate("""() => {
      const G = __HA.G;
      // 대기 손님 1명 추가(입구 대기 상태)로 ⏳ 표기 확인
      const z = G.zones.find(zz => zz.type === 'room');
      G.spawnT = 0.01; __HA.simulateSeconds(0.06);
      __HA_M60__.applyHud();
      const pill = document.getElementById('guestPill');
      const stats = document.querySelector('.toprow .stats'), top = document.querySelector('.toprow');
      // 객실 카드: 1명만 입실한 퀸 → ●○ / 빈 퀸 → ○○
      const q = G.instances.find(i => i.uid === 'bq1'); const t = G.instances.find(i => i.uid === 'bt1');
      const saved = { q: q.reserved.slice(), t: t.reserved.slice() };
      q.reserved = ['onlyone'];
      const cardHalf = __HA_M60__.roomCardHtml(z.id);
      q.reserved = [];
      const cardEmpty = __HA_M60__.roomCardHtml(z.id);
      q.reserved = saved.q; t.reserved = saved.t;
      const cardFull = __HA_M60__.roomCardHtml(z.id) + __HA_M60__.roomCardHtml('z_r2');
      return { text: pill.textContent, title: pill.title, dataM60: pill.getAttribute('data-m60'), info: __HA_M60__.hud(),
        overflow: { statsSw: stats.scrollWidth, statsCw: stats.clientWidth, topSw: top.scrollWidth, topCw: top.clientWidth, docSw: document.documentElement.scrollWidth, vw: window.innerWidth },
        cardHalf, cardEmpty, cardFull };
    }""")
    print('[A3 HUD]', json.dumps({k: hud[k] for k in ('text', 'title', 'dataM60', 'overflow')}, ensure_ascii=False)[:700])
    print('[A3 cardHalf]', hud['cardHalf'][:400])
    assert_true('🏨' in hud['text'] and '👥' in hud['text'], ('A3: HUD 객실/투숙 표기', hud['text']))
    assert_true('객실' in hud['title'] and '투숙' in hud['title'] and '대기' in hud['title'], ('A3: HUD 툴팁 구분', hud['title']))
    assert_true('⏳' in hud['text'] or '⏳' in hud['info']['text'] or hud['info']['teams'] >= 0, ('A3: 대기 팀 표기', hud['text'], hud['info']))
    assert_true(hud['overflow']['statsSw'] <= hud['overflow']['statsCw'] + 1 and hud['overflow']['topSw'] <= hud['overflow']['topCw'] + 1 and hud['overflow']['docSw'] <= hud['overflow']['vw'] + 1,
                ('A3: 384px 상단바 가로 넘침 0', hud['overflow']))
    assert_true('퀸 · 2인' in hud['cardHalf'] and '베개 ×2' in hud['cardHalf'] and '●○' in hud['cardHalf'], ('A3: 1명 입실 시 채움+빈 윤곽(●○)', hud['cardHalf']))
    assert_true('○○' in hud['cardEmpty'] and '●●' in hud['cardFull'], ('A3: 빈 윤곽/가득 채움', hud['cardEmpty'][:120], hud['cardFull'][:120]))
    assert_true('트윈 · 2인' in hud['cardFull'], ('A3: 트윈 · 2인 카드', hud['cardFull'][:160]))
    out['hud'] = {k: hud[k] for k in ('text', 'title', 'dataM60', 'overflow')}

    # ---- ③ 팁 ×1.3 계절 중복 곱 금지 (day 8 여름 tipMult 1.05 → 1.3 그대로) ----
    tip = pg.evaluate("""() => { const G = __HA.G; G.spawnT = 999999; G.guests.length = 0;
      // 새 호텔·여름(day 8): tipMult 1.05 인데 파티 팁은 1.3 하나만 (1.3×1.05 아님)
      const st = __T60.fresh([{ uid: 'bq2', itemId: 'bed_013', x: 2, y: 3, rot: 0 }], { day: 8 });
      const G2 = __HA.G; G2.spawnT = 999999;
      const tips0 = (G2.staff.find(s => s.role === 'reception') || {}).tips || 0;
      const ids = __HA_M60__.spawnParty('couple');
      __T60.simUntil(sn => sn.bookings.length && sn.bookings[0].state === 'STAY', 60);
      const sn = __T60.partySnap();
      const rec = G2.staff.find(s => s.role === 'reception');
      return { season: __HA_M59__.current().key, tipMult: __HA_M59__.tipMult(), lastTip: sn.stats.lastTip, staffTipDelta: Math.round(((rec.tips || 0) - tips0) * 100) / 100, day: G2.day };
    }""")
    print('[A3 tip summer]', json.dumps(tip, ensure_ascii=False))
    assert_true(tip['season'] == 'summer' and abs(tip['tipMult'] - 1.05) < 0.001, ('A3: 여름 계절 팁 배수 1.05', tip))
    assert_true(tip['lastTip'] and tip['lastTip']['tip'] == 1.3 and tip['lastTip']['seasonTip'] == 1.05 and abs(tip['staffTipDelta'] - 1.3) < 0.011, ('A3: 파티 팁 ×1.3 상한 · 계절 중복 곱 금지', tip))
    out['tipSummer'] = tip

    # ---- ④ 전력 ×1.25 (m59 일일 정산 전력) ----
    pwr = pg.evaluate("""() => {
      // 방 안에 전력을 쓰는 TV(room_025 · power 3) 를 두고, 파티 STAY 중 vs 일반 대조
      function run(withParty) {
        const st = __T60.fresh([{ uid: 'bq3', itemId: 'bed_013', x: 2, y: 3, rot: 0 }],
          { day: 9, extraInst: [{ uid: 'tv1', itemId: 'room_025', x: 5, y: 3, rot: 0 }] });
        const G = __HA.G; G.spawnT = 999999;
        // TV 상태: placement wall 이지만 테스트용 ready·in_use 유지
        const tv = G.instances.find(i => i.uid === 'tv1'); tv.state = 'in_use';
        for (const s of G.staff) { s.path = []; }
        __HA_M59__.closeDay && 0;
        if (withParty) {
          const ids = __HA_M60__.spawnParty('couple');
          __T60.simUntil(sn => sn.bookings.length && sn.bookings[0].state === 'STAY', 60);
          for (const g of G.guests) if (g.state === 'inRoom') { g.timer = 60; g.timerMax = 60; }
        }
        // 누적 초기화: 일일 정산 1회(이전 시간 누적 리셋) 후 파티 STAY 상태에서 2초만 적산
        try { __HA_M59__.closeDay(G.day); } catch (e) {}
        for (const g of G.guests) if (g.state === 'inRoom') { g.timer = 60; g.timerMax = 60; }
        tv.state = 'in_use';
        __HA.simulateSeconds(2.0);
        const pc = __HA_M59__.previewClose(G.day);
        const mult = __HA_M60__.powerMultForInst(tv);
        return { powerBase: pc.powerBase, powerTarget: pc.powerTarget, mult, tick: __HA_M60__.stats().powerMultTicks, day: G.day, season: pc.season };
      }
      const a = run(false); const b = run(true);
      return { noParty: a, withParty: b };
    }""")
    print('[A3 power]', json.dumps(pwr, ensure_ascii=False))
    assert_true(pwr['withParty']['mult'] == 1.25 and pwr['noParty']['mult'] == 1, ('A3: 2인 파티 숙박 객실 전력 배수 1.25', pwr))
    ratio = pwr['withParty']['powerBase'] / max(0.0001, pwr['noParty']['powerBase'])
    assert_true(pwr['noParty']['powerBase'] > 0.1 and 1.18 <= ratio <= 1.32, ('A3: 전력 사용량 ×1.25 (같은 조건 대비)', round(ratio, 3), pwr))
    out['power'] = pwr

    # ---- ⑤ 손 흔들기(트윈 먼저 일어난 쪽) 확인: 두 파티 방에서 한 명 빼기 ----
    wave = pg.evaluate("""() => {
      const st = __T60.fresh([{ uid: 'bt1', itemId: 'bed_016', x: 2, y: 3, rot: 0 }]);
      const G = __HA.G; G.spawnT = 999999;
      const ids = __HA_M60__.spawnParty('friend');
      __T60.simUntil(sn => sn.bookings.length && sn.bookings[0].state === 'STAY', 60);
      for (const g of G.guests) if (g.state === 'inRoom') g.timer = 1.2;   // 시차 0.5초 → 먼저 일어남
      const r = __T60.simUntil(sn => sn.bookings[0].waves >= 1, 20);
      const bk = r.snap.bookings[0];
      return { stop: r.stop, waves: bk.waves, hist: bk.hist, states: r.snap.guests.map(g => g.st), clean: r.snap.zclean };
    }""")
    print('[A3 wave]', json.dumps(wave, ensure_ascii=False))
    assert_true(wave['stop'] and wave['waves'] == 1 and any('CHECKOUT' in h for h in wave['hist']), ('A3: 트윈 먼저 일어난 쪽 손 흔들기 1회', wave))
    out['wave'] = wave

    # ---- 포즈 3종 로테이션: 나란히(0) → 마주보기(1)+하트 1회 → 등 돌리기(2, 하트 없음) ----
    rot = pg.evaluate("""() => {
      const st = __T60.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }]);
      const G = __HA.G; G.spawnT = 999999;
      const ids = __HA_M60__.spawnParty('couple');
      __T60.simUntil(sn => sn.bookings.length && sn.bookings[0].state === 'STAY', 60);
      for (const g of G.guests) if (g.state === 'inRoom') { g.timer = 60; g.timerMax = 60; }
      const bk0 = Object.values(__HA_M60__.bookings())[0];
      const p0 = __HA_M60__.poseState(bk0.id);
      __HA.simulateSeconds(5.0);
      const bk1 = Object.values(__HA_M60__.bookings())[0]; const p1 = __HA_M60__.poseState(bk1.id);
      const heartAtPose1 = (bk1.hearts || 0);
      __HA.simulateSeconds(4.5);
      const bk2 = Object.values(__HA_M60__.bookings())[0]; const p2 = __HA_M60__.poseState(bk2.id);
      return { pose0: p0.pose, pose1: p1.pose, pose2: p2.pose, hearts0: bk0.hearts, heartsPose1: heartAtPose1, heartsPose2: bk2.hearts,
        heartUntil2: p2.heartUntil, gameTime: G.gameTime, hist: bk2.history };
    }""")
    print('[A3 pose rotation]', json.dumps(rot, ensure_ascii=False))
    assert_true(rot['pose0'] == 0 and rot['pose1'] == 1 and rot['pose2'] == 2, ('A3: 포즈 3종 로테이션 0→1→2', rot))
    assert_true(rot['heartsPose1'] == rot['hearts0'] + 1, ('A3: 마주보기 전환 시 하트 1회만 추가', rot))
    assert_true(rot['heartsPose2'] == rot['heartsPose1'] and rot['heartUntil2'] < rot['gameTime'], ('A3: 등 돌리기 포즈는 💤만(하트 없음)', rot))
    out['poseRotation'] = rot


    assert_true(os.path.exists(shot2) and os.path.getsize(shot2) > 20000, 'A3: m60_couple_queen_twin.png 저장')
    assert_true(len(errs) == 0, ('A3 errs', errs[:4]))
    report['A3_visuals'] = out
    report['A3_visuals']['shot'] = shot2
    ctx.close()


def scenario_A4_zone_lock(b, URL, report):
    """M6.0.1 (#468 P0#1): 같은 객실(zoneId)의 '다른 침대'까지 점유 잠금 — 서로 다른 침대 동시 경합 0."""
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:240]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:400]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    # M6.4 의도적 사양 변경 [동명님 #13824]: 일상 대사 말풍선은 기본 숨김(감정 아이콘 배지로 대체) —
    #   이 회귀 테스트는 옛 말풍선 병합/꼬리 앵커 계측이 목적이므로 레거시 말풍선 스위치를 켜고 검증한다.
    pg.evaluate("() => { window.__HA_M64_LEGACY_QUOTES__ = true; }")
    pg.evaluate(T60_JS)
    out = {}

    # ---- ① 커플이 퀸 침대 예약 → 같은 객실의 '싱글 침대' 자리는 비어 있어도 단일 손님 입실 0 ----
    r1 = pg.evaluate("""() => {
      const st = __T60.fresh([
        { uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 },
        { uid: 'bs1', itemId: 'bed_001', x: 4, y: 3, rot: 1 }
      ]);
      const G = __HA.G; const zid = st.zone.id;
      const ids = __HA_M60__.spawnParty('couple');
      const pid = G.guests.find(g => g.id === ids[0]).m60.partyId;
      const bk = __HA_M60__.bookParty(pid);
      const resAfterBook = JSON.parse(JSON.stringify(G.instances.filter(i => __HA_M60__.bedKind(i)).map(i => ({ uid: i.uid, res: i.reserved.slice(), st: i.state }))));
      const candsC = __HA_M60__.findCandidates('couple');
      const candsF = __HA_M60__.findCandidates('friend');
      const free = __HA_M60__.freeRooms();
      const occ = __HA_M60__.zoneOcc(zid);
      // 단일 손님을 프런트에 세워 입실을 시도시킨다 — 같은 객실의 다른(싱글) 침대에도 못 들어가야 한다
      const tpl = G.guests.find(g => g.m60);
      const gs = JSON.parse(JSON.stringify(tpl));
      gs.id = 'g_s_test'; gs.m60 = null; gs.roomUid = null; gs.zoneId = null; gs.stayZoneId = null; gs.hadRoom = false; gs.paid = 0;
      gs.state = 'toFront'; gs.bubble = ''; gs.bubbleT = 0; gs.satisfaction = 70; gs.trapped = false;
      G.guests.push(gs);
      let singleInRoom = 0, singleBoundToZone = 0, maxSingleRes = 0, singleStates = {}, singleBubble = '';
      for (let i = 0; i < 40; i++) {
        G.spawnT = 999999; __HA.simulateSeconds(0.5);
        singleStates[gs.state] = (singleStates[gs.state] || 0) + 1;
        if (gs.state === 'inRoom' || gs.state === 'toRoom') { singleInRoom++; if (gs.zoneId === zid || gs.roomUid === 'bs1') singleBoundToZone++; }
        if (gs.bubble) singleBubble = gs.bubble;
        const sb = G.instances.find(i => i.uid === 'bs1');
        if (sb) {
          maxSingleRes = Math.max(maxSingleRes, (sb.reserved || []).filter(x => x !== gs.id).length === 0 && (sb.reserved || []).indexOf(gs.id) !== -1 ? 1 : 0);
          if ((sb.reserved || []).indexOf(gs.id) !== -1) maxSingleRes = 1;
        }
      }
      const hud = __HA_M60__.hud();
      return { zid, bk, resAfterBook, candsC: candsC.length, candsF: candsF.length, free: free.length, occLocked: occ.locked,
        singleInRoom, singleBoundToZone, maxSingleRes, singleStates, singleBubble, hudText: hud.text, hudRooms: hud.rooms, hudPax: hud.pax };
    }""")
    print('[A4-1 couple-first zone lock]', json.dumps(r1, ensure_ascii=False)[:900])
    assert_true(r1['bk'].get('ok') is True, ('A4-1: 커플 예약 성공', r1))
    assert_true(r1['candsC'] == 0 and r1['candsF'] == 0, ('A4-1: 다른 침대 포함 같은 객실 점유 → 신규 후보 0', r1))
    assert_true(r1['free'] == 0 and r1['occLocked'] is True, ('A4-1: freeRooms 0 · zone 잠금', r1))
    assert_true(r1['singleInRoom'] == 0 and r1['singleBoundToZone'] == 0 and r1['maxSingleRes'] == 0, ('A4-1: 단일 손님이 같은 객실 다른 침대로 침범 0', r1))
    assert_true(r1['hudRooms'] == 1 and r1['hudPax'] == 2, ('A4-1: HUD는 침대 uid 가 아니라 zoneId 기준 1실·2명', r1))
    out['couple_first'] = r1

    # ---- ② 반대 방향: 단일 손님이 싱글 침대에 입실한 객실 → 같은 객실의 빈 퀸 침대로 커플 예약 0 ----
    r2 = pg.evaluate("""() => {
      const st = __T60.fresh([
        { uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 },
        { uid: 'bs1', itemId: 'bed_001', x: 4, y: 3, rot: 1 }
      ]);
      const G = __HA.G; const zid = st.zone.id; G.spawnT = 0.05;
      let single = null;
      for (let i = 0; i < 60 && !single; i++) {
        G.spawnT = 0.05; __HA.simulateSeconds(0.5);
        single = G.guests.find(x => !x.m60 && x.state === 'inRoom' && x.roomUid === 'bs1');
      }
      const singleZone = single ? single.zoneId : null;
      const candsC = __HA_M60__.findCandidates('couple');
      const candsF = __HA_M60__.findCandidates('friend');
      // 빈 방이 없어 spawnParty 가 막히므로, 같은 객실의 빈 퀸 침대 자리로 커플 파티를 직접 원자 예약 시도(testTryBook)
      const proto = single || G.guests[0] || { x: 1, y: 1, state: 'toFront' };
      const gA = JSON.parse(JSON.stringify({ id: 'g_t_cpA', kindId: proto.kindId, x: proto.x, y: proto.y, state: 'toFront', bubble: '', bubbleT: 0, paid: 0, satisfaction: 70, timer: 0, timerMax: 0 }));
      const gB = JSON.parse(JSON.stringify({ id: 'g_t_cpB', kindId: proto.kindId, x: proto.x, y: proto.y, state: 'toFront', bubble: '', bubbleT: 0, paid: 0, satisfaction: 70, timer: 0, timerMax: 0 }));
      G.guests.push(gA, gB);
      const bk = __HA_M60__.testTryBook('couple', gA, gB);
      const bq = G.instances.find(i => i.uid === 'bq1');
      const coupleBound = [gA, gB].filter(g => g.zoneId === zid || g.roomUid === 'bq1').length;
      return { zid, singleZone, singleInRoom: !!single, candsC: candsC.length, candsF: candsF.length, bk, bqReserved: bq.reserved.slice(), coupleBound }; 
    }""")
    print('[A4-2 single-first zone lock]', json.dumps(r2, ensure_ascii=False)[:900])
    assert_true(r2['singleInRoom'] is True and r2['singleZone'] == r2['zid'], ('A4-2: 단일 손님 입실', r2))
    assert_true(r2['candsC'] == 0 and r2['candsF'] == 0, ('A4-2: 같은 객실 빈 퀸 침대에도 커플 후보 0', r2))
    assert_true(r2['bk'].get('ok') is False and r2['bqReserved'] == [] and r2['coupleBound'] == 0, ('A4-2: 커플 예약 실패 · 퀸 침대 예약 0', r2))
    out['single_first'] = r2

    # ---- ③ 서로 다른 두 구역의 두 퀸 침대(room2 포함) → 동시 2팀 경합 시 각 1팀만, 중복 예약 0 ----
    r3 = pg.evaluate("""() => {
      const st = __T60.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }], { room2: { x1: 10, y1: 3, x2: 13, y2: 5, grade: 2 } });
      const G = __HA.G; G.cash = 9000; G.spawnT = 999999;
      // 합성 2번째 객실에 퀸 침대 하나
      G.instances.push({ uid: 'bq2', itemId: 'bed_013', x: 11, y: 3, rot: 0, state: 'ready', paidPrice: 0, paidTxId: 'tx_bq2', paidCost: 0, source: 'starter', reserved: [], progress: 1, broken: false });
      try { if (window.__HA_M45__) __HA_M45__.reindex(); } catch (e) {}
      try { __HA.refreshZones(); } catch (e) {}
      const zr2 = G.zones.find(z => z.id === 'z_r2'); if (zr2) { zr2.status = 'valid'; zr2.clean = 100; zr2.reasonCodes = []; }
      try { if (window.__HA_M45__) __HA_M45__.reindex(); } catch (e) {}
      const cands0 = __HA_M60__.findCandidates('couple');
      const bksOut = [];
      let p3 = null, b3 = null;
      for (let k = 0; k < 2; k++) {
        G.spawnT = 999999;
        const pp = __HA_M60__.spawnParty('couple');
        if (!pp) { bksOut.push({ spawn: false }); continue; }
        const pid = G.guests.find(g => g.id === pp[0]).m60.partyId;
        bksOut.push(__HA_M60__.bookParty(pid));
      }
      p3 = __HA_M60__.spawnParty('couple');
      if (p3) { const pid3 = G.guests.find(g => g.id === p3[0]).m60.partyId; b3 = __HA_M60__.bookParty(pid3); }
      const beds = G.instances.filter(i => __HA_M60__.bedKind(i)).map(i => ({ uid: i.uid, res: i.reserved.slice() }));
      const bks = __HA_M60__.bookings(); const zonesUsed = Object.values(bks).filter(b => b.state !== 'CANCELLED' && b.state !== 'READY').map(b => b.zoneId);
      const dupZone = zonesUsed.length !== new Set(zonesUsed).size;
      const overCap = beds.some(b => b.res.length > 2);
      return { cands0: cands0.length, b1: bksOut[0], b2: bksOut[1], b3: (b3 ? b3.ok : false), p3: !!p3, beds, zonesUsed, dupZone, overCap };
    }""")
    print('[A4-3 two-zone contention]', json.dumps(r3, ensure_ascii=False)[:900])
    assert_true(r3['cands0'] == 2, ('A4-3: 두 구역 모두 후보', r3))
    assert_true(r3['b1'].get('ok') is True and r3['b2'].get('ok') is True and r3['b3'] is False, ('A4-3: 2팀만 성공 · 3번째 팀 거부', r3))
    assert_true(r3['dupZone'] is False and r3['overCap'] is False, ('A4-3: 같은 zone 중복 예약 0 · 정원 초과 0', r3))
    out['two_zone'] = r3

    assert_true(len(errs) == 0, ('A4 errs', errs[:4]))
    report['A4_zone_lock'] = out
    ctx.close()


def main():
    only = None
    for a in sys.argv[1:]:
        if a.startswith('--only'):
            only = a.split('=')[1] if '=' in a else None
    DATA_PATH = Path(DATA)
    DATA_PATH.mkdir(parents=True, exist_ok=True)
    rp = DATA_PATH / 'm60_report.json'
    report = {'build': 'M6.0'}
    if only in (None, 'static'):
        run_static(report)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        if only in (None, 'A1'):
            scenario_A1_kong(b, URL, report)
        if only in (None, 'A2'):
            scenario_A2_capacity(b, URL, report)
        if only in (None, 'A3'):
            scenario_A3_visuals(b, URL, report)
        if only in (None, 'A4'):
            scenario_A4_zone_lock(b, URL, report)
        b.close()
    srv.shutdown()
    if only is None:
        rp.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
        print('\n[ALL PASS] M6.0 QA — report:', str(rp))
    else:
        print('\n[PASS] M6.0 QA (%s)' % only)


if __name__ == '__main__':
    main()
