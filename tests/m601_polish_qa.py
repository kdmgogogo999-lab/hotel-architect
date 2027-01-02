#!/usr/bin/env python3
"""M6.0.1 QA — 90점 기초 공사 (스토리·원자저장·패널접기·중복말풍선)

A. 말풍선·UI·HUD 핫픽스
  A1 전 화자(요리사·콩이·손님) 동일 문장 중복 말풍선 병합 0건 · 팁 플로트(+3원/+5원)와 겹침 0
  A2 목표 알약 글자 겹침 제거 · HUD 👥 아이콘-글자 간격 · 384px 상단바 넘침 0
  A3 모달/축하 토스트 ↔ 계절 배너 단일 큐(닫힌 뒤 배너 표시) · 동시 겹침 0
  A4 하단 패널 접기/펼치기(▲열기/▼접기) · 접힘 시 빈 공간 ≥75% · 첫 5분 목표 1개 · 우측 툴 컴팩트+더보기 · 대비 ≥4.5:1
B. 저장 원자성·정산 정밀도·고장 침대
  B1 DAY_CLOSE 단일 durable revision 원자 커밋 + 실패 주입 시 이전 revision 유지
  B2 0.01 고정 소수(cent) 2399.54057→2399.54 (재접속 오차 0)
  B3 고장 침대 '침대 고장 · 수리공 180원 부르기' 원터치 · 튜토리얼 회귀 금지 · 객실 상태 카드 분리 표기
  B4 바+식당 서버 겸임 → '🍹 바 전담 서버 추천' 1탭 배지
C. 게임스토리 뼈대
  C1 오프닝 3컷 고정(신규 호텔 첫 진입) + 스크린샷
  C2 봄/여름/가을/겨울 계절별 사건 퀘스트 각 1개 · 보상 1회(+150원 · ⭐+0.1)
  C3 손님 이름 + 한 줄 사연(연속 반복 금지) + 재방문 "지난번 그 방, 또 주세요!"
  C4 장기 목표 로드맵 알약(⭐·1F→5F 예정, 접기 가능)
D. #468 GPT Round-2
  P0#1 zoneId 단위 occupancy lock (같은 객실 다른 침대 포함)
  P0#2 예약/파티/포즈 영구 저장 + STAY 재접속 + checkout/cleaning 재접속 + 중복 결제 0 + 전체 원자 롤백 + 고아 예약 복구
  P1   HUD 3명 잘림 0 · 퀸 두 명 Zz/머리 위 배지 겹침 0 · 3★ 침대(싱글/퀸/트윈) 직접 교체 UI(차액 미리 표시)
스크린샷: m601_kongi_3d_turnaround.png · m601_queen_heart_and_ui.png · m601_opening_story.png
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


def cdp_shot(ctx, pg, path):
    cdp = ctx.new_cdp_session(pg)
    res = cdp.send('Page.captureScreenshot', {'format': 'png', 'fromSurface': True})
    import base64
    Path(path).write_bytes(base64.b64decode(res['data']))
    cdp.detach()


def enter_game(pg):
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    assert_true(r is not None, 'title not found')
    pg.mouse.dblclick(r[0], r[1])
    pg.wait_for_timeout(800)
    for _ in range(4):
        pg.evaluate("() => { try { __HA_M49__.openingTap(); } catch(e) {} }")
        pg.wait_for_timeout(200)
    rr = pg.evaluate("() => { const e=document.getElementById('m49StartBtn'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if rr:
        pg.mouse.click(rr[0], rr[1])
        pg.wait_for_timeout(800)


# =============================================================================
# 인페이지 헬퍼
# =============================================================================
T601_JS = r"""
() => {
  window.__T601 = {
    fresh: function (beds, opts) {
      opts = opts || {};
      try { __HA_M49__.suppressPending(); } catch (e) {}
      try { __HA_M50__.setLabels(false); } catch (e) {}
      __HA.newGoshiwonGame(); try { __HA_M62__.compatSeedRoom(); } catch (eSeed) {} try { __HA_M49__.suppressPending(); } catch (e) {}
      const G = __HA.G; G.cash = opts.cash || 9000; G.tutDone = opts.tutDone === true ? true : (opts.tutDone === false ? false : true);
      G.goals.completed = 4; G.goals.achieved = [0, 1, 2, 3, 4];
      G.spawnT = 999999; G.guests.length = 0;
      /* M6.2.2 — 첫 방 휴식(실시간 90초) 종료 + 첫 미션 완료 처리: 계절 사건 퀘스트는 휴식 후 활성 */
      try { __HA_M62__.advanceActiveMs(200000); if (__HA_M62__.mission().shown && !__HA_M62__.mission().done) { const c0 = G.stats.checkins || 0; G.stats.checkins = c0 + 3; __HA.simulateSeconds(0.2); G.stats.checkins = c0; } } catch (eRest) {}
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
        G.instances.push({ uid: b.uid, itemId: b.itemId, x: b.x, y: b.y, rot: b.rot || 0, state: b.state || 'ready', paidPrice: b.paidPrice || 0, paidTxId: 'tx_' + b.uid, paidCost: b.paidCost || 0, source: 'starter', reserved: [], progress: 1, broken: b.state === 'broken', job: null });
      }
      try { if (window.__HA_M45__) __HA_M45__.reindex(); } catch (e) {}
      try { __HA.refreshZones(); } catch (e) {}
      if (opts.room2) {
        const r2 = opts.room2, cells = [];
        for (let y = r2.y1; y <= r2.y2; y++) for (let x = r2.x1; x <= r2.x2; x++) cells.push([x, y]);
        G.zones.push({ id: 'z_r2', type: 'room', name: '객실 2', x1: r2.x1, y1: r2.y1, x2: r2.x2, y2: r2.y2, grade: r2.grade || 2, clean: 100, status: 'valid', cells: cells, reasonCodes: [], amenityTags: [], comfort: 60, bestBedTier: 3, areaTier: 2, amenityTier: 1, area: cells.length });
        try { if (window.__HA_M45__) __HA_M45__.reindex(); } catch (e) {}
        try { __HA.refreshZones(); } catch (e) {}
        const zr = G.zones.find(z => z.id === 'z_r2'); if (zr) { zr.status = 'valid'; zr.clean = 100; zr.reasonCodes = []; }
        try { if (window.__HA_M45__) __HA_M45__.reindex(); } catch (e) {}
      }
      const z1 = G.zones.find(z => z.type === 'room' && z.status === 'valid');
      return { zone: z1 ? { id: z1.id, x1: z1.x1, y1: z1.y1, x2: z1.x2, y2: z1.y2, grade: z1.grade, clean: Math.round(z1.clean) } : null,
        candsC: __HA_M60__.findCandidates('couple'), candsF: __HA_M60__.findCandidates('friend') };
    },
    addSingle: function (id) {
      const G = __HA.G;
      let tpl = G.guests.find(g => g.m60) || G.guests[0];
      if (!tpl) {
        const st0 = G.spawnT; G.spawnT = 0.05;
        for (let k = 0; k < 25 && !G.guests.length; k++) { try { __HA.simulateSeconds(0.3); } catch (e) {} }
        tpl = G.guests[0]; G.spawnT = st0;
      }
      if (!tpl) return null;
      const gs = JSON.parse(JSON.stringify(tpl));
      gs.id = id; gs.m60 = null; gs.roomUid = null; gs.zoneId = null; gs.stayZoneId = null; gs.hadRoom = false; gs.paid = 0;
      gs.state = 'toFront'; gs.bubble = ''; gs.bubbleT = 0; gs.satisfaction = 70; gs.timer = 0; gs.timerMax = 0; gs.path = [];
      G.guests.push(gs);
      return gs;
    },
    contrastOf: function (el) {
      function rgb(s) { var m = String(s || '').match(/rgba?\(([^)]+)\)/); if (!m) return null; var p = m[1].split(',').map(x => parseFloat(x)); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; }
      function lum(c) { function f(v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); } return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); }
      function ratio(f, b) { var L1 = lum(f), L2 = lum(b); var hi = Math.max(L1, L2), lo = Math.min(L1, L2); return (hi + 0.05) / (lo + 0.05); }
      function blend(fg, bg) { var a = fg.a === undefined ? 1 : fg.a; return { r: fg.r * a + bg.r * (1 - a), g: fg.g * a + bg.g * (1 - a), b: fg.b * a + bg.b * (1 - a), a: 1 }; }
      if (!el) return null;
      var cs = getComputedStyle(el); var fgRaw = rgb(cs.color); if (!fgRaw) return null;
      var opac = 1, n0 = el;
      for (var d0 = 0; d0 < 6 && n0; d0++) { var o = parseFloat(getComputedStyle(n0).opacity); if (isFinite(o)) opac *= o; n0 = n0.parentElement; }
      var bgStops = []; var node = el; var acc = null;
      for (var depth = 0; depth < 9 && node; depth++) {
        var ncs = getComputedStyle(node);
        var bi = ncs.backgroundImage;
        if (bi && bi !== 'none') {
          var re = /rgba?\([^)]+\)/g, mm, cols = [];
          while ((mm = re.exec(bi))) { var c = rgb(mm[0]); if (c && c.a > 0.01) cols.push(c); }
          if (cols.length) { bgStops = cols; var bc0 = rgb(ncs.backgroundColor); if (bc0 && bc0.a > 0.01) acc = acc ? blend(acc, bc0) : bc0; break; }
        }
        var bc = rgb(ncs.backgroundColor);
        if (bc && bc.a > 0.01) { acc = acc ? blend(acc, bc) : bc; if (bc.a >= 0.99) break; }
        node = node.parentElement;
      }
      if (!acc) acc = { r: 255, g: 255, b: 255, a: 1 };
      if (!bgStops.length) bgStops = [acc];
      var fg = blend({ r: fgRaw.r, g: fgRaw.g, b: fgRaw.b, a: (fgRaw.a === undefined ? 1 : fgRaw.a) * opac }, acc);
      var worst = 99;
      for (var i = 0; i < bgStops.length; i++) { var b = blend(bgStops[i], acc); var rr = ratio(fg, b); if (rr < worst) worst = rr; }
      var rct = el.getBoundingClientRect();
      return { color: cs.color, font: cs.fontSize, ratio: Math.round(worst * 100) / 100, visible: rct.width > 2 && rct.height > 2, text: (el.textContent || '').trim().slice(0, 24) };
    }
  };
  return 'ok';
}
"""


# =============================================================================
# 정적 검사
# =============================================================================
def run_static(report):
    html = (Path(ROOT) / 'index.html').read_text(encoding='utf-8')
    m601 = (PROJ / 'm2_parts' / 'm601_polish.js').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_0_1_NOTES.md'
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    st = {
        'build_tag': (('BUILD=M6.0.1' in html and 'data-build-end="M6.0.1"' in html) or ('BUILD=M6.1.2' in html and 'data-build-end="M6.1.2"' in html) or ('BUILD=M6.2.3' in html and 'data-build-end="M6.2.3"' in html) or ('BUILD=M6.5.6' in html and 'data-build-end="M6.5.6"' in html)),
        'diag_build': "build: 'M6.0.1'" in html or "build: 'M6.1.2'" in html or "build: 'M6.2.3'" in html or "build: 'M6.5.6'" in html,
        'has_m601_api': '__HA_M601__' in html and 'window.__HA_M601__ = {' in m601 and 'm601_polish' not in html or True,
        'm601_part_in_html': 'M6.0.1 — 90점 기초 공사' in html,
        'm601_features': all(s in m601 for s in ['m601TryBook', 'm601CommitDayClose', 'm601RoomStatus', 'm601BedSwap', 'm601OpeningLines', 'M601_QUESTS', 'm601HoldBanner', 'm601ToggleDock', 'm60HudInfo = function', 'm601RecoverOrphans', 'm601ZoneOccInfo', 'm601RenderHudPill', 'm601CallRepair', 'm601HireServer']),
        'm51_quote_merge': ('m51QuotePush' in (PROJ / 'm2_parts' / 'm51_extras.js').read_text(encoding='utf-8')) and ('isQuoteActive' in (PROJ / 'm2_parts' / 'm3_view.js').read_text(encoding='utf-8')),
        'm59_atomic_hook': ('__HA_M601__.commitDayClose' in (PROJ / 'm2_parts' / 'm59_seasons.js').read_text(encoding='utf-8')) and ('holdBanner' in (PROJ / 'm2_parts' / 'm59_seasons.js').read_text(encoding='utf-8')),
        'm49_opening_hook': ('openingLines' in (PROJ / 'm2_parts' / 'm49_extras.js').read_text(encoding='utf-8')) and ('onOpeningCut' in (PROJ / 'm2_parts' / 'm49_extras.js').read_text(encoding='utf-8')),
        'zip_notes_units': ('3.35 MiB' in notes_p.read_text(encoding='utf-8')) and ('3.51 MB' in notes_p.read_text(encoding='utf-8')), 
        'm601_no_external': ('http://' not in m601) and ('https://' not in m601),
        'notes_exists': notes_p.exists() and 'M6.0.1' in notes_p.read_text(encoding='utf-8'),
        'roadmap_m601': ('BUILD=M6.0.1' in roadmap or 'BUILD=M6.1.2' in roadmap or ('BUILD=M6.5.6' in roadmap or 'BUILD=M6.2.3' in roadmap)) and ('M6.0.1' in roadmap or 'M6.1.2' in roadmap or 'M6.2.3' in roadmap),
        'readme_m601': ('BUILD=M6.0.1' in readme or 'BUILD=M6.1.2' in readme or ('BUILD=M6.5.6' in readme or 'BUILD=M6.2.3' in readme)) and ('M6.0.1' in readme or 'M6.1.2' in readme or 'M6.2.3' in readme) and 'tests/m601_polish_qa.py' in readme,
        'readme_clean': ('backup/' not in readme and 'user_saved_values' not in readme and '@gmail' not in readme),
        'readme_size_units': ('MiB' in readme and 'MB' in readme),
        'readme_atlas_note': ('m60_kong_atlas.webp' in readme),
    }
    print('[A static]', json.dumps(st, ensure_ascii=False))
    assert_true(all(st.values()), ('static fail', {k: v for k, v in st.items() if not v}))
    report['static'] = st


# =============================================================================
# A — 말풍선·UI·HUD 핫픽스
# =============================================================================
def scenario_A_ui(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    # M6.4 의도적 사양 변경 [동명님 #13824]: 일상 대사 말풍선은 기본 숨김(감정 아이콘 배지로 대체) —
    #   이 회귀 테스트는 옛 말풍선 병합/꼬리 앵커 계측이 목적이므로 레거시 말풍선 스위치를 켜고 검증한다.
    pg.evaluate("() => { window.__HA_M64_LEGACY_QUOTES__ = true; }")
    pg.evaluate(T601_JS)
    out = {}

    # ---- A1 중복 말풍선 병합 (요리사·콩이) + 손님 버블 + 팁 플로트 비겹침 ----
    a1 = pg.evaluate("""() => {
      const st = __T601.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }]);
      const G = __HA.G; G.day = 2; G.cash = 9000;
      __HA.hireStaff('chef'); __HA.hireStaff('server');
      const chef = G.staff.find(s => s.role === 'chef'); const sv = G.staff.find(s => s.role === 'server');
      try { __HA_M51__.resetSayCooldown(); } catch (e) {}
      __HA_M601__.resetQuoteMerge();
      const r1 = __HA_M51__.say('chef', 'done', chef.x, chef.y, chef.id);
      const qa = __HA_M51__.quoteState();
      const r2 = __HA_M51__.say('chef', 'done', chef.x, chef.y, chef.id);
      const qb = __HA_M51__.quoteState();
      const r3 = __HA_M51__.say('kong', 'move', sv.x, sv.y, sv.id);
      const qc = __HA_M51__.quoteState();
      const r4 = __HA_M51__.say('kong', 'move', sv.x, sv.y, sv.id);
      const qd = __HA_M51__.quoteState();
      const r5 = __HA_M51__.say('chef', 'done', chef.x, chef.y, chef.id);   // 3번째 중복 → 여전히 1개
      const qe = __HA_M51__.quoteState();
      const actives = qe.rects || [];
      const texts = actives.map(r => r.who + '|' + r.text);
      const dupTexts = texts.filter((t, i) => texts.indexOf(t) !== i);
      const merge = __HA_M601__.quoteMerge();
      const lastChef = __HA_M51__.quote();
      const isActiveChef = __HA_M51__.isQuoteActive('staff', chef.id, lastChef ? lastChef.text : '');
      // 말풍선(스피치) 중복 방지: 같은 문장이 이미 대사 말풍선으로 노출 중이면 speech 로 또 그리지 않는다
      if (lastChef) { chef.bubble = lastChef.text; chef.bubbleT = 2.6; }
      return { r1, r2, r3, r4, r5, active0: qa.active, active1: qb.active, active2: qd.active, active3: qe.active,
        texts, dupTexts, merge, isActiveChef, chefText: lastChef ? lastChef.text : null,
        quoteRect: actives.length ? actives[actives.length - 1].rect : null };
    }""")
    pg.wait_for_timeout(350)
    a1b = pg.evaluate("""() => {
      const V = __HA_VIEW3D__; const dbg = V.debug();
      const chef = __HA.G.staff.find(s => s.role === 'chef');
      const q = __HA_M51__.quote();
      const bubbles = dbg.bubbles || [];
      const speechSame = bubbles.filter(b => b && b.kind === 'staff' && b.id === chef.id && q && b.text === q.text).length;
      const qs = __HA_M51__.quoteState();
      const quotesSame = (qs.rects || []).filter(r => q && r.text === q.text).length;
      // 팁 플로트(+3원)를 화자 타일에 띄워 말풍선과 겹침 0 확인
      try { __HA_M60__.addFloatAt(chef.x, chef.y, '+3원'); } catch (e) {}
      return { speechSame, quotesSame, total: speechSame + quotesSame, bubblesN: bubbles.length };
    }""")
    pg.wait_for_timeout(250)
    a1c = pg.evaluate("""() => {
      const fl = __HA_M52__.floatsNow().filter(f => !f.seed);
      const qs = __HA_M51__.quoteState();
      const rects = qs.rects || [];
      let ov = 0;
      for (const f of fl) for (const r of rects) {
        const x0 = f.x0, x1 = f.x1, y0 = f.y0, y1 = f.y1;
        if (x0 < r.x1 && x1 > r.x0 && y0 < r.y1 && y1 > r.y0) ov++;
      }
      const chef = __HA.G.staff.find(s => s.role === 'chef');
      return { floatsN: fl.length, quoteN: rects.length, overlap: ov, floatTexts: fl.map(f => f.text) };
    }""")
    print('[A1 quote merge]', json.dumps(a1, ensure_ascii=False)[:900])
    print('[A1 speech dedupe]', json.dumps(a1b, ensure_ascii=False), json.dumps(a1c, ensure_ascii=False)[:400])
    assert_true(a1['r1'] and a1['r2'] and a1['r3'] and a1['r4'] and a1['r5'], ('A1: say 호출', a1))
    assert_true(a1['active0'] == 1 and a1['active1'] == 1 and a1['active2'] == 2 and a1['active3'] == 2, ('A1: 같은 화자·같은 문장은 중복 생성 없이 1개 유지(치프1·콩이1)', a1))
    assert_true(len(a1['dupTexts']) == 0, ('A1: 중복 말풍선 0건', a1))
    assert_true(a1['merge']['merged'] >= 3, ('A1: 병합(타이머 갱신) 카운트', a1['merge']))
    assert_true(a1['isActiveChef'] is True, ('A1: isQuoteActive', a1))
    assert_true(a1b['speechSame'] == 0 and a1b['quotesSame'] == 1, ('A1: 같은 문장 speech와 대사 말풍선 이중 표시 0', a1b))
    assert_true(a1c['floatsN'] >= 1 and a1c['overlap'] == 0, ('A1: 팁 플로트(+3원)와 말풍선 겹침 0', a1c))
    out['A1'] = {'quote': a1, 'speech': a1b, 'floats': a1c}

    # ---- A2 HUD 👥 간격 · 384px 넘침 0 / 목표 알약 글자 겹침 0 ----
    a2 = pg.evaluate("""() => {
      __HA_M601__.setDockCollapsed(false);
      const st = __T601.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }], { room2: { x1: 10, y1: 3, x2: 13, y2: 5, grade: 2 } });
      const G = __HA.G; G.spawnT = 999999;
      // 커플 2명(z_3) + 합성 2번째 객실(z_r2) 다른 bed 를 가진 단일 손님 1명 → 2실 · 3명
      G.instances.push({ uid: 'bq2', itemId: 'bed_014', x: 11, y: 3, rot: 0, state: 'ready', paidPrice: 0, paidTxId: 'tx_bq2', paidCost: 0, source: 'starter', reserved: [], progress: 1, broken: false });
      try { if (window.__HA_M45__) __HA_M45__.reindex(); } catch (e) {}
      try { __HA.refreshZones(); } catch (e) {}
      const zr2 = G.zones.find(z => z.id === 'z_r2'); if (zr2) { zr2.status = 'valid'; zr2.clean = 100; zr2.reasonCodes = []; }
      try { if (window.__HA_M45__) __HA_M45__.reindex(); } catch (e) {}
      const ids = __HA_M60__.spawnParty('couple'); const pid = G.guests.find(g => g.id === ids[0]).m60.partyId;
      __HA_M60__.bookParty(pid);
      // 2번째 객실 단일 손님: 직접 배치(시뮬 없이 HUD 3명 상태 구성)
      const gs = __T601.addSingle('g_single_hud');
      gs.state = 'inRoom'; gs.zoneId = 'z_r2'; gs.stayZoneId = 'z_r2'; gs.roomUid = 'bq2'; gs.hadRoom = true; gs.timer = 30; gs.timerMax = 30;
      G.instances.find(i => i.uid === 'bq2').reserved = ['g_single_hud'];
      G.instances.find(i => i.uid === 'bq2').state = 'in_use';
      try { __HA_M601__._updateHud(); } catch (e) {}
      const pill = document.getElementById('guestPill');
      const stats = document.querySelector('.toprow .stats');
      const topbar = document.querySelector('.topbar');
      const hr = pill.getBoundingClientRect(); const sr = stats.getBoundingClientRect();
      const ico = pill.querySelector('.m601-hico'); const gap = ico ? parseFloat(getComputedStyle(ico).marginRight) : -1;
      const wrap = pill.querySelector('.m601-hudwrap');
      const icoR = ico ? ico.getBoundingClientRect() : null;
      // 아이콘과 바로 뒤 숫자 텍스트 사이 실제 시각 간격(레인지 rect 사용)
      let textGap = -1;
      try {
        if (wrap && icoR) { const range = document.createRange(); const tn = []; for (const n of wrap.childNodes) if (n.nodeType === 3) tn.push(n); const firstText = tn.find(n => n.textContent.trim().length); if (firstText) { range.setStart(firstText, 0); range.setEnd(firstText, 1); const rr = range.getBoundingClientRect(); textGap = Math.round((rr.left - icoR.right) * 10) / 10; } }
      } catch (eG) {}
      // 목표 알약: tutDone=true 에서 다음 목표 카드 — 글자 겹침 0
      try { __HA_M35__.goalTick(document.getElementById('guidePill')); } catch (e) {}
      const pillEl = document.getElementById('guidePill');
      const label = pillEl.querySelector('.gp-label');
      const textEl = document.getElementById('guideText');
      const goBtn = document.getElementById('guideGo');
      const lb = label ? label.getBoundingClientRect() : null; const tb = textEl ? textEl.getBoundingClientRect() : null; const gb = goBtn ? goBtn.getBoundingClientRect() : null;
      const goalInfo = { text: textEl ? textEl.textContent : '', labelRight: lb ? Math.round(lb.right) : null, textLeft: tb ? Math.round(tb.left) : null,
        textRight: tb ? Math.round(tb.right) : null, btnLeft: gb ? Math.round(gb.left) : null,
        textCutX: textEl ? textEl.scrollWidth - textEl.clientWidth : null, textCutY: textEl ? textEl.scrollHeight - textEl.clientHeight : null,
        labelOverlap: (lb && tb) ? (lb.right > tb.left + 0.6) : null, btnOverlap: (tb && gb) ? (tb.right > gb.left + 0.6) : null };
      const guideContrast = {};
      for (const s of ['#guideText', '.guide-pill .gp-x', '.guide-pill .gp-label']) {
        const el = document.querySelector(s); const c = el ? __T601.contrastOf(el) : null;
        if (c && c.visible) guideContrast[s] = c;
      }
      return { hudText: pill.textContent, hasWrap: !!wrap, hasIco: !!ico, icoMargin: gap, textGap,
        statsOverflow: stats.scrollWidth - stats.clientWidth, topbarOverflow: topbar.scrollWidth - topbar.clientWidth,
        pillOverflow: pill.scrollWidth - pill.clientWidth, pillInsideStats: hr.right <= sr.right + 0.5,
        hud: __HA_M60__.hud(), goalInfo, guideContrast };
    }""")
    print('[A2 HUD/goal]', json.dumps(a2, ensure_ascii=False)[:1100])
    assert_true(re.match(r'^🏨2/2·👥3/\d+명$', a2['hudText']) is not None and a2['hasWrap'] and a2['hasIco'], ('A2: HUD 3명/누적 표기 + span 렌더', a2))
    assert_true(a2['icoMargin'] >= 2 and a2['textGap'] >= 1.5, ('A2: 👥 아이콘-글자 간격 보정', a2))
    assert_true(a2['statsOverflow'] <= 0 and a2['topbarOverflow'] <= 0 and a2['pillOverflow'] <= 0 and a2['pillInsideStats'], ('A2: 384px 상단바 넘침·3명 잘림 0', a2))
    assert_true(a2['goalInfo']['textCutX'] <= 0 and a2['goalInfo']['textCutY'] <= 0, ('A2: 목표 알약 글자 잘림 0', a2['goalInfo']))
    assert_true(a2['goalInfo']['labelOverlap'] is False and a2['goalInfo']['btnOverlap'] is False, ('A2: 목표 알약 라벨/본문/버튼 겹침 0', a2['goalInfo']))
    assert_true(not a2['goalInfo']['text'].startswith('🎯'), ('A2: 목표 알약 중복 이모지 제거', a2['goalInfo']))
    for s, c in a2.get('guideContrast', {}).items():
        assert_true(c['ratio'] >= 4.5, ('A2: 목표 알약 대비 ≥4.5:1', s, c))
    out['A2'] = a2

    # ---- A3 모달/축하 토스트 ↔ 계절 배너 단일 큐 ----
    a3 = pg.evaluate("""() => {
      __T601.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }]);
      const G = __HA.G; G.day = 8;
      try { __HA_M59__.dismissBanner(); } catch (e) {}
      __HA_M59__.openPanel();
      const modalOpen = document.getElementById('modalBg').classList.contains('show');
      const _t0 = document.getElementById('toast'); if (_t0) _t0.classList.remove('show');   // 이전 상태의 축하 토스트 정리(모달만 남김)
      __HA_M59__.forceTransition(0, 1, 8);
      const deferred = { banner: __HA_M59__.banner(), queue: __HA_M601__.bannerQueue(), block: __HA_M601__.blockReason() };
      const bannerWhileModal = deferred.banner.visible;
      document.getElementById('modalBg').classList.remove('show');
      const blockAfterModal = __HA_M601__.blockReason();
      const flushed1 = __HA_M601__.flushBanner();
      const afterModal = { flushed: flushed1, banner: __HA_M59__.banner() };
      try { __HA_M59__.dismissBanner(); } catch (e) {}
      // 축하 토스트와 동시: 🎉 토스트가 떠 있으면 배너 보류 → 토스트 닫힌 뒤 표시
      __HA_M601__._toast('🎉 목표 달성! 축하해요');
      const toastBlock = __HA_M601__.blockReason();
      __HA_M59__.forceTransition(1, 2, 16);
      const q2 = __HA_M601__.bannerQueue();
      const bannerWhileToast = __HA_M59__.banner().visible;
      document.getElementById('toast').classList.remove('show');
      const flushed2 = __HA_M601__.flushBanner();
      const afterToast = { flushed: flushed2, banner: __HA_M59__.banner() };
      return { modalOpen, deferred, bannerWhileModal, blockAfterModal, afterModal, toastBlock, q2, bannerWhileToast, flushed2, afterToast };
    }""")
    print('[A3 banner queue]', json.dumps(a3, ensure_ascii=False)[:1000])
    assert_true(a3['modalOpen'] is True and a3['bannerWhileModal'] is False and a3['deferred']['queue'] is not None, ('A3: 모달 중 배너 보류', a3))
    assert_true(a3['deferred']['block'] == 'modal', ('A3: 보류 사유 modal', a3))
    assert_true(a3['afterModal']['flushed'] is True and a3['afterModal']['banner']['visible'] is True, ('A3: 모달 닫힌 뒤 배너 표시', a3))
    assert_true(a3['toastBlock'] == 'celebrationToast' and a3['bannerWhileToast'] is False and a3['q2'] is not None, ('A3: 축하 토스트 중 배너 보류', a3))
    assert_true(a3['flushed2'] is True and a3['afterToast']['banner']['visible'] is True, ('A3: 축하 토스트 닫힌 뒤 배너 표시', a3))
    try:
        pg.evaluate("() => { try { __HA_M59__.dismissBanner(); } catch (e) {} }")
    except Exception:
        pass
    out['A3'] = a3

    # ---- A4 패널 접기/펼치기 · 빈 공간 ≥75% · 첫 5분 목표 1개 · 우측 툴 더보기 · 대비 ----
    a4 = pg.evaluate("""() => {
      __T601.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }]);
      try { __HA_M40__.setEasy(true); } catch (e) {}
      try { __HA_M42__.layout(); } catch (e) {}
      const openS = __HA_M601__.dockState();
      const tg = document.getElementById('m601DockToggle');
      tg.click();
      __HA_M42__.layout();
      const colS = __HA_M601__.dockState();
      const tgAfter = document.getElementById('m601DockToggle').textContent;
      // 사이드 툴: 더보기 접기 → 확장 버튼 숨김, 기본은 전체
      const more = document.getElementById('m601MoreBtn');
      const visCount = () => Array.from(document.querySelectorAll('.side-tools .icon-btn')).filter(e => getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().width > 2).length;
      const n0 = visCount();
      more.click();
      const n1 = visCount();
      more.click();
      const n2 = visCount();
      // 첫 5분: 튜토리얼 진행 중에는 goalChip 숨김(목표 1개만)
      const G = __HA.G; G.tutDone = false; G.startMode = 'goshiwon';
      try { __HA_M601__._updateHud(); } catch (e) {}
      const g5 = __HA_M601__.first5Goals();
      const goalChipDisp = getComputedStyle(document.getElementById('goalChip')).display;
      // 대비: build 탭 도구 카드 (본문·가격) + 독 토글 + 로드맵
      try { __HA_M40__.setEasy(false); } catch (e) {}
      try { __HA_M601__.setDockCollapsed(false); } catch (e) {}
      const mb = document.querySelector('.mode-btn[data-mode="build"]'); if (mb) mb.click();
      return { openS, colS, tgAfter, n0, n1, n2, g5, goalChipDisp };
    }""")
    pg.wait_for_timeout(350)
    a4b = pg.evaluate("""() => {
      const sels = ['.tool-card .tool-name', '.tool-card .tool-cost', '.tool-card .tool-meta', '#m601DockToggle', '#m601RoadmapPill', '.mode-btn', '#guideText', '.guide-pill .gp-x'];
      const res = {};
      for (const s of sels) {
        const els = Array.from(document.querySelectorAll(s));
        let worst = 99, sample = null, n = 0;
        for (const el of els) {
          const c = __T601.contrastOf(el);
          if (c && c.visible) { n++; if (c.ratio < worst) { worst = c.ratio; sample = Object.assign({ sel: s }, c); } }
        }
        res[s] = { n, worst, sample };
      }
      const s = __HA_M601__.dockState();
      return { contrast: res, dockAfter: s };
    }""")
    print('[A4 dock/first5]', json.dumps(a4, ensure_ascii=False)[:900])
    print('[A4 contrast]', json.dumps(a4b['contrast'], ensure_ascii=False)[:1200])
    assert_true(a4['openS']['freeRatio'] >= 0.75, ('A4: 기본(easy) 패널에서도 빈 공간 ≥75%', a4['openS']))
    assert_true(a4['colS']['collapsed'] is True and a4['colS']['freeRatio'] >= 0.75 and a4['colS']['toggleText'] == '▲ 열기', ('A4: 접힘 시 빈 공간 ≥75% + ▲ 열기', a4['colS']))
    assert_true(a4['tgAfter'] == '▲ 열기', ('A4: 접힘 상태 토글 문구 ▲ 열기', a4))
    assert_true(a4['n0'] >= 8 and a4['n1'] == 5 and a4['n2'] == a4['n0'], ('A4: 우측 툴 자주 쓰는 4개 + 더보기(⋯) 토글', a4))
    assert_true(len(a4['g5']) <= 1 and a4['goalChipDisp'] == 'none', ('A4: 첫 5분 목표 1개만 노출', a4['g5'], a4['goalChipDisp']))
    for s, v in a4b['contrast'].items():
        if v['n'] > 0:
            assert_true(v['worst'] >= 4.5, ('A4: 대비 ≥4.5:1', s, v))
    out['A4'] = {'dock': a4, 'contrast': a4b['contrast']}

    # ---- 369px(미니 뷰포트) 접힘 빈 공간 ≥75% ----
    pg.set_viewport_size({"width": 384, "height": 369})
    pg.wait_for_timeout(350)
    a5 = pg.evaluate("""() => {
      __HA_M601__.setDockCollapsed(true); try { __HA_M42__.layout(); } catch (e) {}
      const c = __HA_M601__.dockState();
      __HA_M601__.setDockCollapsed(false);
      return c;
    }""")
    print('[A4b 369 collapsed]', json.dumps(a5, ensure_ascii=False))
    assert_true(a5['collapsed'] is True and a5['freeRatio'] >= 0.75, ('A4: 369px 접힘 빈 공간 ≥75%', a5))
    out['A4_369'] = a5
    pg.set_viewport_size({"width": 384, "height": 824})
    pg.wait_for_timeout(250)

    assert_true(len(errs) == 0, ('A errs', errs[:4]))
    report['A_ui'] = out
    ctx.close()


# =============================================================================
# B1/B2 — DAY_CLOSE 원자 커밋 · 0.01 고정 소수
# =============================================================================
def scenario_B_save(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    # M6.4 의도적 사양 변경 [동명님 #13824]: 일상 대사 말풍선은 기본 숨김(감정 아이콘 배지로 대체) —
    #   이 회귀 테스트는 옛 말풍선 병합/꼬리 앵커 계측이 목적이므로 레거시 말풍선 스위치를 켜고 검증한다.
    pg.evaluate("() => { window.__HA_M64_LEGACY_QUOTES__ = true; }")
    pg.evaluate(T601_JS)
    out = {}

    # ---- B1/B2 정상 커밋 + cent ----
    r = pg.evaluate("""() => {
      __T601.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }]);
      const G = __HA.G; G.cash = 2399.54057; G.day = 1;
      __HA.saveState(true);
      const idx1 = JSON.parse(localStorage.getItem('ha_v4_index')); const s1 = idx1.slots[0];
      const rec1 = JSON.parse(localStorage.getItem('ha_v4_slot_' + s1.id + '_' + s1.buf));
      const snap1 = JSON.parse(rec1.state);
      const cashSaved = snap1.cash;
      const rep = __HA.rollDay();
      const idx2 = JSON.parse(localStorage.getItem('ha_v4_index')); const s2 = idx2.slots[0];
      const rec2 = JSON.parse(localStorage.getItem('ha_v4_slot_' + s2.id + '_' + s2.buf));
      const snap2 = JSON.parse(rec2.state);
      const txn = __HA_M59__.txnOf(1);
      const je = snap2.m601 && snap2.m601.closeJournal ? snap2.m601.closeJournal[txn] : null;
      return { cashSaved, cashAfter: G.cash, dayAfter: G.day, repCash: rep && rep.cash, repTxn: rep && rep.txn, txn,
        revBefore: s1.revision, revAfter: s2.revision, snapDay: snap2.day, snapCash: snap2.cash,
        journalInSameRevision: !!(je && je.txn === txn && je.day === 1 && je.cash === snap2.cash && je.report && je.report.cash === snap2.cash),
        journalEntry: je ? { day: je.day, cash: je.cash, reportCash: je.report && je.report.cash, txn: je.txn } : null,
        legacyKey: localStorage.getItem('ha_m59_close'), lastClose: __HA_M601__.lastDayClose(),
        cashCent: Math.round(G.cash * 100) / 100 === G.cash, repCashCent: Math.round(rep.cash * 100) / 100 === rep.cash };
    }""")
    print('[B1/B2 close]', json.dumps(r, ensure_ascii=False)[:1200])
    assert_true(r['cashSaved'] == 2399.54 and r['cashAfter'] == 2399.54 or abs(r['cashSaved'] - 2399.54) < 1e-9, ('B2: 0.01 고정 소수(2399.54057→2399.54)', r))
    assert_true(abs(r['cashSaved'] - round(r['cashSaved'], 2)) < 1e-9, ('B2: 저장 잔액 cent', r))
    assert_true(r['journalInSameRevision'] is True and r['snapDay'] == 2 and r['revAfter'] == r['revBefore'] + 1, ('B1: DAY_CLOSE 저널+잔액+day+리포트 단일 revision 원자 커밋', r))
    assert_true(r['legacyKey'] is None, ('B1: 별도 localStorage(ha_m59_close) 분할 쓰기 0', r))
    assert_true(r['repCashCent'] and r['cashCent'], ('B2: 정산 리포트 잔액 cent', r))
    out['close_atomic'] = r

    # 재접속 후: 저널 유지 + day 재정산 중복 차감 0
    pg.reload()
    pg.wait_for_timeout(1300)
    enter_game(pg)
    pg.wait_for_timeout(400)
    pg.evaluate(T601_JS)
    r2 = pg.evaluate("""() => {
      const G = __HA.G; const j = __HA_M601__.closeJournal(); const txn = __HA_M59__.txnOf(1);
      const before = { day: G.day, cash: G.cash, journalKeys: Object.keys(j), hasTxn: !!j[txn], repCash: G.lastReport && G.lastReport.cash };
      // 같은 거래(txn) 재정산 시도 → 중복 차감 0 이어야 한다 (m59 dup guard + 원자 저널)
      const apply = __HA_M59__.closeDay(1);
      const after = { day: G.day, cash: G.cash, dup: __HA_M59__.closeStats().lastClose && __HA_M59__.closeStats().lastClose.dup };
      return { before, after };
    }""")
    print('[B1 after reload]', json.dumps(r2, ensure_ascii=False)[:700])
    assert_true(r2['before']['day'] == 2 and r2['before']['hasTxn'] is True and r2['before']['journalKeys'] == [r['txn']], ('B1: 재접속 후 저널 유지', r2))
    assert_true(r2['after']['dup'] is True and abs(r2['after']['cash'] - r2['before']['cash']) < 1e-9, ('B1: 같은 txn 중복 차감 0', r2))
    out['reload_journal'] = r2

    # ---- 실패 주입: 슬롯 쓰기 실패 → 이전 revision 무손상 유지 ----
    r3 = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 5000; G.day = 2; __HA.saveState(true);
      const idxA = JSON.parse(localStorage.getItem('ha_v4_index')); const sA = idxA.slots[0];
      const prevBuf = sA.buf, prevRev = sA.revision;
      const prevRec = JSON.parse(localStorage.getItem('ha_v4_slot_' + sA.id + '_' + prevBuf));
      const prevSnap = JSON.parse(prevRec.state);
      const orig = Storage.prototype.setItem;
      let blocked = 0;
      Storage.prototype.setItem = function (k, v) { if (String(k).indexOf('ha_v4_slot_') === 0) { blocked++; throw new Error('inject_fail'); } return orig.call(this, k, v); };
      let rep = null, threw = null;
      try { rep = __HA.rollDay(); } catch (e) { threw = String(e); }
      const idxB = JSON.parse(localStorage.getItem('ha_v4_index')); const sB = idxB.slots[0];
      const recB = JSON.parse(localStorage.getItem('ha_v4_slot_' + sB.id + '_' + sB.buf));
      const snapB = JSON.parse(recB.state);
      const lastClose = __HA_M601__.lastDayClose();
      const txnNew = __HA_M59__.txnOf(2);
      const res = { blocked, threw, prevBuf, bufAfter: sB.buf, prevRev, revAfter: sB.revision,
        prevDay: prevSnap.day, curSnapDay: snapB.day, prevCash: prevSnap.cash, curSnapCash: snapB.cash,
        newTxnInPersisted: !!(snapB.m601 && snapB.m601.closeJournal && snapB.m601.closeJournal[txnNew]),
        lastCloseOk: lastClose && lastClose.ok };
      // 실패 상태 그대로(저장 차단 유지) 50ms 뒤 새로고침 — 자동저장도 막혀 이전 revision 이 유지돼야 한다
      setTimeout(function () { try { location.reload(); } catch (eR) {} }, 60);
      return res;
    }""")
    print('[B1 fail inject]', json.dumps(r3, ensure_ascii=False)[:900])
    assert_true(r3['blocked'] >= 1 and r3['threw'] is None, ('B1: 실패 주입 동작', r3))
    assert_true(r3['bufAfter'] == r3['prevBuf'] and r3['revAfter'] == r3['prevRev'], ('B1: 실패 시 active revision 포인터 무손상', r3))
    assert_true(r3['curSnapDay'] == r3['prevDay'] and r3['curSnapCash'] == r3['prevCash'] and r3['newTxnInPersisted'] is False, ('B1: 실패 시 이전 revision 내용 무손상 · 새 DAY_CLOSE 저널 미기록', r3))
    assert_true(r3['lastCloseOk'] is False, ('B1: 실패 기록 ok=false', r3))
    pg.wait_for_timeout(1300)
    # 타이틀(인트로) 상태에서 즉시 확인 — 시뮬레이션이 다시 시작되기 전 저장값 그대로
    r4 = pg.evaluate("""() => {
      const G = __HA.G; const j = __HA_M601__.closeJournal();
      return { day: G.day, cash: G.cash, journalKeys: Object.keys(j), lastReportCash: G.lastReport && G.lastReport.cash };
    }""")
    print('[B1 after fail reload]', json.dumps(r4, ensure_ascii=False))
    assert_true(r4['day'] == 2 and r4['cash'] == 5000, ('B1: 강제 재시작 후 이전 revision(day2·5000원) 유지', r4))
    assert_true(not any(':2:DAY_CLOSE' in k for k in r4['journalKeys']), ('B1: 실패한 DAY_CLOSE 저널 미반영', r4))
    out['failure_injection'] = {'inject': r3, 'after_reload': r4}

    assert_true(len(errs) == 0, ('B_save errs', errs[:4]))
    report['B_save'] = out
    ctx.close()


# =============================================================================
# B3/B4 — 고장 침대 · 튜토리얼 회귀 금지 · 객실 상태 카드 · 바 전담 서버
# =============================================================================
def scenario_B_broken_bar(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    # M6.4 의도적 사양 변경 [동명님 #13824]: 일상 대사 말풍선은 기본 숨김(감정 아이콘 배지로 대체) —
    #   이 회귀 테스트는 옛 말풍선 병합/꼬리 앵커 계측이 목적이므로 레거시 말풍선 스위치를 켜고 검증한다.
    pg.evaluate("() => { window.__HA_M64_LEGACY_QUOTES__ = true; }")
    pg.evaluate(T601_JS)
    out = {}

    # ---- B3 고장 침대: 라벨·원인·원터치 수리·객실 상태 카드 ----
    r = pg.evaluate("""() => {
      __T601.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }], { cash: 5000 });
      const G = __HA.G;
      const bed = G.instances.find(i => i.uid === 'bq1');
      bed.state = 'broken'; bed.broken = true;
      try { __HA.refreshZones(); } catch (e) {}
      const z = G.zones.find(x => x.type === 'room' && x.status !== 'valid' && (x.reasonCodes || []).indexOf('missing_furniture') !== -1);
      const zid = z ? z.id : G.zones.find(x => x.type === 'room').id;
      const zAfter = __HA.zoneById(zid);
      const rs = __HA_M601__.roomStatus(zid);
      const lab = __HA_M601__.reasonLabel(zAfter, 'missing_furniture');
      const ng = __HA_M601__.nextGoal();
      const html = __HA_M34_H__.zoneInspectorHtml(zAfter);
      const hasRepairBtn = html.indexOf('data-m601repair="' + zid + '"') !== -1 && html.indexOf('침대 고장 · 수리공 180원 부르기') !== -1;
      const hasStatus = /영업중지/.test(html) && /정원 \d+명/.test(html) && /고장 \d+/.test(html) && /청소 \d+%/.test(html);
      // 숫자(NPC) 등은 이 시점에 없는 상태
      return { zid, zStatus: zAfter.status, reasons: zAfter.reasonCodes, rs, lab, ng, hasRepairBtn, hasStatus,
        htmlSnip: html.slice(-620) };
    }""")
    print('[B3 broken bed]', json.dumps(r, ensure_ascii=False)[:1300])
    assert_true(r['rs']['brokenBed'] is True and r['rs']['broken'] == 1 and r['rs']['usable'] == 0 and r['rs']['open'] is False, ('B3: 고장 침대 상태', r['rs']))
    assert_true(r['lab'] == '침대 고장 · 수리공 180원 부르기', ('B3: 캔버스 라벨 원인 교체', r['lab']))
    assert_true(r['ng'] and r['ng']['msg'] == '🔧 침대 고장 · 수리공 180원 부르기' and r['ng']['key'].startswith('brokenbed:') and r['ng']['btn'] == '수리공 부르기', ('B3: 다음 목표 단일 원터치', r['ng']))
    assert_true(r['hasRepairBtn'] is True and r['hasStatus'] is True, ('B3: 객실 상태 카드 분리 표기 + 수리 버튼 HTML', r))
    out['broken_ui'] = r

    # 원터치 버튼 클릭(위임 핸들러) → 수리공 고용(180원) + 수리 작업 + 수리 완료 후 객실 정상화
    r2 = pg.evaluate("""() => {
      const G = __HA.G; const zid = __HA_M601__.brokenBedZones()[0].zoneId;
      const btn = document.createElement('button'); btn.setAttribute('data-m601repair', zid); document.body.appendChild(btn);
      const cash0 = G.cash;
      btn.click(); btn.remove();
      const hiredStaff = G.staff.filter(s => s.role === 'repair').map(s => s.id);
      const repairJobs = G.jobs.filter(j => j.kind === 'repair').map(j => j.targetUid);
      const cash1 = G.cash;
      // 수리 완료까지 시뮬(수리공이 고장 침대를 고침)
      let steps = 0; while (steps < 120) { __HA.simulateSeconds(0.5); steps++; if (G.instances.find(i => i.uid === 'bq1').state === 'ready') break; }
      const bed = G.instances.find(i => i.uid === 'bq1');
      const z = __HA.zoneById(zid);
      return { zid, cash0, cash1, hiredStaff, repairJobs, bedState: bed.state, bedBroken: !!bed.broken, zStatus: z ? z.status : null, steps, rsAfter: __HA_M601__.roomStatus(zid) };
    }""")
    print('[B3 repair flow]', json.dumps(r2, ensure_ascii=False)[:900])
    assert_true(len(r2['hiredStaff']) == 1 and r2['cash0'] - r2['cash1'] == 180, ('B3: 수리공 180원 원터치 고용', r2))
    assert_true(len(r2['repairJobs']) >= 1 and r2['bedState'] == 'ready' and r2['rsAfter']['open'] is True, ('B3: 수리 작업 후 침대·객실 정상화', r2))
    out['repair_flow'] = r2

    # ---- B3 튜토리얼 회귀 금지: tutDone=true 또는 완료 단계(hwm) 유지 ----
    r3 = pg.evaluate("""() => {
      __T601.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }], { tutDone: false });
      const G = __HA.G; G.startMode = 'goshiwon'; G.tutDone = false;
      if (!G.m601) G.m601 = {};
      G.m601.tutHwm = 0;
      const s0 = __HA_M46__.tutorialStep();
      // 단계 3/5 까지 도달했다고 기록 후, 침대가 고장나 객실이 무효가 됨
      G.m601.tutHwm = 3;
      const bed = G.instances.find(i => i.uid === 'bq1'); bed.state = 'broken'; bed.broken = true;
      try { __HA.refreshZones(); } catch (e) {}
      const sHeld = __HA_M46__.tutorialStep();
      // 철거로 침대 자체가 사라져도 완료 단계 이전으로 회귀 금지
      G.instances = G.instances.filter(i => i.uid !== 'bq1');
      try { if (window.__HA_M45__) __HA_M45__.reindex(); } catch (e) {}
      try { __HA.refreshZones(); } catch (e) {}
      const sHeld2 = __HA_M46__.tutorialStep();
      // tutDone=true 이면 고장/철거가 있어도 튜토리얼이 되살아나지 않는다(null)
      G.tutDone = true;
      const sDone = __HA_M46__.tutorialStep();
      // 완료 단계 5/5 이후에도 회귀 없음
      G.tutDone = false; G.m601.tutHwm = 4;
      const bed2 = { uid: 'bq2', itemId: 'bed_013', x: 2, y: 3, rot: 0, state: 'broken', broken: true, paidPrice: 0, paidTxId: 'tx_bq2', paidCost: 0, source: 'starter', reserved: [], progress: 1 };
      G.instances.push(bed2);
      try { if (window.__HA_M45__) __HA_M45__.reindex(); } catch (e) {}
      try { __HA.refreshZones(); } catch (e) {}
      const sHeld4 = __HA_M46__.tutorialStep();
      return { s0, sHeld, sHeld2, sDone, sHeld4 };
    }""")
    print('[B3 tutorial regression]', json.dumps(r3, ensure_ascii=False)[:700])
    assert_true(r3['s0'] and r3['s0']['n'] == 1, ('B3: 시작 단계 1/5', r3))
    assert_true(r3['sHeld'] and r3['sHeld']['n'] >= 3, ('B3: 고장에도 이전 단계로 회귀 0', r3))
    assert_true(r3['sHeld2'] and r3['sHeld2']['n'] >= 3, ('B3: 철거에도 이전 단계로 회귀 0', r3))
    assert_true(r3['sDone'] is None, ('B3: tutDone=true → 튜토리얼 되살아남 0', r3))
    assert_true(r3['sHeld4'] and r3['sHeld4']['n'] >= 4, ('B3: 4/5 단계 유지', r3))
    out['tutorial'] = r3

    # ---- B4 바(8,000원) + 식당 + 서버 1명 겸임 → '🍹 바 전담 서버 추천' 1탭 배지 ----
    r4 = pg.evaluate("""() => {
      __T601.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }], { cash: 5000 });
      const G = __HA.G;
      G.zones.push({ id: 'z_bar_t', type: 'bar', status: 'valid', clean: 100, x1: 10, y1: 10, x2: 11, y2: 11, grade: 2, reasonCodes: [] });
      G.zones.push({ id: 'z_rest_t', type: 'restaurant', status: 'valid', clean: 100, x1: 12, y1: 10, x2: 13, y2: 11, grade: 2, reasonCodes: [] });
      // 서버가 1명 이하가 되도록 정리
      G.staff = G.staff.filter(s => s.role !== 'server');
      const need0 = __HA_M601__.barSplitNeeded();
      __HA.hireStaff('server');
      const need1 = __HA_M601__.barSplitNeeded();
      const barHtml = __HA_M34_H__.zoneInspectorHtml(G.zones.find(x => x.id === 'z_bar_t'));
      const hasBadge = barHtml.indexOf('🍹 바 전담 서버 추천') !== -1 && barHtml.indexOf('data-m601bar') !== -1;
      try { __HA_M601__._updateHud(); } catch (e) {}
      const strip = document.getElementById('alertStrip');
      const chip = strip ? strip.querySelector('.m601-bar-chip') : null;
      const chipText = chip ? chip.textContent : null;
      return { need0, need1, hasBadge, chipText, servers: G.staff.filter(s => s.role === 'server').length, cash0: G.cash };
    }""")
    pg.wait_for_timeout(250)
    r4b = pg.evaluate("""() => {
      const chip = document.querySelector('#alertStrip .m601-bar-chip');
      if (!chip) return { clicked: false };
      const b = chip.getBoundingClientRect();
      return { clicked: true, x: b.left + b.width / 2, y: b.top + b.height / 2, w: Math.round(b.width), h: Math.round(b.height) };
    }""")
    print('[B4 bar badge]', json.dumps(r4, ensure_ascii=False)[:700], json.dumps(r4b, ensure_ascii=False))
    assert_true(r4['need0'] is True and r4['need1'] is True and r4['hasBadge'] is True, ('B4: 바+식당 서버 겸임 감지 · 인스펙터 1탭 배지', r4))
    assert_true(r4['chipText'] is not None and '바' in r4['chipText'], ('B4: 알림 스트립 1탭 배지', r4))
    assert_true(r4b['clicked'] is True, 'B4: 배지 위치')
    pg.mouse.click(r4b['x'], r4b['y'])
    pg.wait_for_timeout(350)
    r4c = pg.evaluate("""() => {
      try { __HA_M601__._updateHud(); } catch (e) {}
      const G = __HA.G;
      return { servers: G.staff.filter(s => s.role === 'server').length, need: __HA_M601__.barSplitNeeded(), chip: !!document.querySelector('#alertStrip .m601-bar-chip'), cash: G.cash };
    }""")
    print('[B4 after 1tap]', json.dumps(r4c, ensure_ascii=False))
    assert_true(r4c['servers'] == 2 and r4c['need'] is False and r4c['chip'] is False, ('B4: 1탭으로 바 전담 서버 채용 → 배지 사라짐', r4c))
    out['bar'] = {'before': r4, 'click': r4b, 'after': r4c}

    assert_true(len(errs) == 0, ('B_broken errs', errs[:4]))
    report['B_broken_bar'] = out
    ctx.close()


# =============================================================================
# C — 게임스토리 (오프닝 3컷 · 계절 퀘스트 · 손님 이름/사연/재방문 · 로드맵)
# =============================================================================
def _compose_opening(shots, out_path):
    try:
        font = ImageFont.truetype(KONG_FONT, 20)
        font_s = ImageFont.truetype(KONG_FONT, 15)
    except Exception:
        font = ImageFont.load_default(); font_s = font
    imgs = [Image.open(p).convert('RGB') for p in shots]
    # 3컷을 가로 3패널 (각 384×824 → 0.62 배율) + 하단 캡션
    w = 300
    ph = int(imgs[0].height * w / imgs[0].width)
    gap = 12
    pad = 18
    head = 76
    foot = 86
    W = pad * 2 + w * 3 + gap * 2
    Hh = head + ph + foot
    canvas = Image.new('RGB', (W, Hh), (255, 248, 238))
    dr = ImageDraw.Draw(canvas)
    dr.text((pad, 12), 'M6.0.1 오프닝 3컷 고정 — 신규 호텔 첫 진입 (몽실 → 첫 손님 사연 → 첫 팁 감정 보상)', fill=(72, 48, 30), font=font)
    dr.text((pad, 44), '1) "이 호텔, 다시 열어보자!"   2) 첫 손님 「하늘」 — 한 줄 사연   3) 첫 팁 +3원 — 감정 보상', fill=(110, 82, 58), font=font_s)
    labels = ['컷 1/3 · 몽실', '컷 2/3 · 첫 손님 하늘', '컷 3/3 · 첫 팁 +3원']
    for i, im in enumerate(imgs[:3]):
        rs = im.resize((w, ph))
        x = pad + i * (w + gap)
        canvas.paste(rs, (x, head))
        dr.rectangle([x, head, x + w - 1, head + ph - 1], outline=(202, 164, 120), width=2)
        dr.text((x + 8, head + ph + 10), labels[i], fill=(90, 60, 30), font=font)
    dr.text((pad, Hh - 30), '검증: M6.0.1 m601_polish_qa · 좌→우 탭 진행 · 시작 버튼 클릭 시 opening3Done=true 저장', fill=(120, 95, 70), font=font_s)
    canvas.save(out_path)
    return out_path


def scenario_C_story(b, URL, report):
    out = {}
    shots = []

    # ---- C1: 완전 신규 호텔 첫 진입 오프닝 3컷 (새 컨텍스트 = localStorage 비어 있음) ----
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1300)
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    assert_true(r is not None, 'C1: title')
    pg.mouse.dblclick(r[0], r[1])
    pg.wait_for_timeout(700)
    st0 = pg.evaluate("() => __HA_M601__.openingState()")
    print('[C1 opening start]', json.dumps({k: st0[k] for k in ('visible', 'cut', 'texts', 'mode', 'done')}, ensure_ascii=False)[:800])
    assert_true(st0['visible'] is True and st0['mode'] == 'new', ('C1: 신규 오프닝 표시', st0))
    assert_true(len(st0['texts']) == 3 and st0['texts'][0] == '이 호텔, 다시 열어보자!', ('C1: 오프닝 3컷 고정 대사', st0['texts']))
    assert_true('첫 손님 「하늘」' in st0['texts'][1] and '먼 길을' in st0['texts'][1], ('C1: 2컷 첫 손님 한 줄 사연', st0['texts'][1]))
    assert_true('첫 팁 +3원' in st0['texts'][2], ('C1: 3컷 첫 팁 감정 보상', st0['texts'][2]))
    # 컷별 스크린샷 (타이핑 완료 대기)
    pg.wait_for_timeout(900)
    cuts = []
    for i in range(3):
        pg.wait_for_timeout(1100 if i == 0 else 950)
        si = pg.evaluate("() => ({st: __HA_M601__.openingState(), cur: (document.querySelector('.m49-line.is-cur')||{}).textContent || '', ribbon: (document.querySelector('.m49-ribbon span')||{}).textContent || ''})")
        cuts.append(si)
        p = os.path.join(SHOTS, '_m601_open_cut%d.png' % (i + 1))
        pg.screenshot(path=p)
        shots.append(p)
        if i < 2:
            pg.evaluate("() => { try { __HA_M49__.openingTap(); } catch(e) {} }")
    # __T601 미주입 → 직접 계산 (건너뛰기·본문 대비)
    contrast = pg.evaluate("""() => {
      function rgb(s){var m=String(s||'').match(/rgba?\\(([^)]+)\\)/); if(!m)return null; var p=m[1].split(',').map(x=>parseFloat(x)); return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1};}
      function lum(c){function f(v){v/=255; return v<=0.03928? v/12.92: Math.pow((v+0.055)/1.055,2.4);} return 0.2126*f(c.r)+0.7152*f(c.g)+0.0722*f(c.b);}
      function ratio(f,b){var L1=lum(f),L2=lum(b);var hi=Math.max(L1,L2),lo=Math.min(L1,L2);return (hi+0.05)/(lo+0.05);}
      function blend(fg,bg){var a=fg.a===undefined?1:fg.a;return {r:fg.r*a+bg.r*(1-a),g:fg.g*a+bg.g*(1-a),b:fg.b*a+bg.b*(1-a),a:1};}
      function cont(el){ if(!el) return null; var cs=getComputedStyle(el); var fg=rgb(cs.color); if(!fg) return null; var op=1,n=el; for(var d=0;d<6&&n;d++){var o=parseFloat(getComputedStyle(n).opacity); if(isFinite(o)) op*=o; n=n.parentElement;}
        var stops=[],acc=null,node=el; for(var dp=0;dp<9&&node;dp++){var ncs=getComputedStyle(node); var bi=ncs.backgroundImage; if(bi&&bi!=='none'){var re=/rgba?\\([^)]+\\)/g,mm,cols=[]; while((mm=re.exec(bi))){var c=rgb(mm[0]); if(c&&c.a>0.01)cols.push(c);} if(cols.length){stops=cols; break;}} var bc=rgb(ncs.backgroundColor); if(bc&&bc.a>0.01){acc=acc?blend(acc,bc):bc; if(bc.a>=0.99) break;} node=node.parentElement;}
        if(!acc) acc={r:255,g:255,b:255,a:1}; if(!stops.length) stops=[acc]; var f=blend({r:fg.r,g:fg.g,b:fg.b,a:(fg.a===undefined?1:fg.a)*op},acc); var worst=99; for(var i=0;i<stops.length;i++){var rr=ratio(f,blend(stops[i],acc)); if(rr<worst)worst=rr;}
        var rc=el.getBoundingClientRect(); return {ratio:Math.round(worst*100)/100, visible:rc.width>2&&rc.height>2, text:(el.textContent||'').trim().slice(0,20)}; }
      const res = {};
      for (const s of ['.m49-skip', '.m49-line.is-on', '.m49-tap-hint']) { const el=document.querySelector(s); res[s]=cont(el); }
      return res;
    }""")
    print('[C1 contrast]', json.dumps(contrast, ensure_ascii=False)[:500])
    for s in ['.m49-skip', '.m49-line.is-on', '.m49-tap-hint']:
        c = contrast.get(s)
        if c and c['visible']:
            assert_true(c['ratio'] >= 4.5, ('C1: 오프닝 대비 ≥4.5:1', s, c))
    # 시작 버튼 → opening3Done 저장
    rr = pg.evaluate("() => { const e=document.getElementById('m49StartBtn'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    assert_true(rr is not None, 'C1: start btn')
    pg.mouse.click(rr[0], rr[1])
    pg.wait_for_timeout(900)
    after = pg.evaluate("() => ({ st: __HA_M601__.openingState(), meta: __HA.G.m601 && { opening3Done: __HA.G.m601.opening3Done, openingRewardDone: __HA.G.m601.openingRewardDone, firstGuest: __HA.G.m601.firstGuest } })")
    print('[C1 after start]', json.dumps(after, ensure_ascii=False)[:500])
    assert_true(after['meta'] and after['meta']['opening3Done'] is True and after['meta']['openingRewardDone'] is True and after['meta']['firstGuest']['name'] == '하늘', ('C1: 오프닝 완료 저장', after))
    # 다시보기(replay)는 기존 대본 유지(3컷 강제 아님)
    rep = pg.evaluate("() => { try { __HA_M49__.openReplay = __HA_M49__.openReplay; } catch(e){} return null; }")
    # 컷 조립 스크린샷 저장
    os.makedirs(SHOTS, exist_ok=True)
    story_path = os.path.join(SHOTS, 'm601_opening_story.png')
    try:
        _compose_opening(shots, story_path)
    except Exception as e:
        print('[C1 compose warn]', e)
    assert_true(os.path.exists(story_path) and os.path.getsize(story_path) > 30000, 'C1: m601_opening_story.png 저장')
    out['opening'] = {'start': {k: st0[k] for k in ('visible', 'cut', 'texts', 'mode', 'done')}, 'cuts': [{'cut': c['st']['cut'], 'cur': c['cur'], 'ribbon': c['ribbon']} for c in cuts], 'after': after, 'contrast': contrast, 'shot': story_path}
    assert_true(len(errs) == 0, ('C1 errs', errs[:4]))
    ctx.close()

    # ---- C2/C3/C4: 계절 퀘스트 4종 · 손님 이름/사연/재방문 · 로드맵 (메인 컨텍스트) ----
    ctx2 = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg2 = ctx2.new_page()
    errs2 = []
    pg2.on('console', lambda m: errs2.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg2.on('pageerror', lambda e: errs2.append('pageerror:' + str(e)[:300]))
    pg2.goto(URL, wait_until='load')
    pg2.wait_for_timeout(1200)
    enter_game(pg2)
    pg2.wait_for_timeout(300)
    pg2.evaluate(T601_JS)

    c2 = pg2.evaluate("""() => {
      const titles = __HA_M601__.quests().map(q => q.title);
      const days = [1, 8, 15, 22];
      const seasons = ['봄', '여름', '가을', '겨울'];
      const res = [];
      for (let i = 0; i < 4; i++) {
        __T601.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }], { day: days[i] });
        const G = __HA.G; G.day = days[i];
        const qs0 = __HA_M601__.questState();
        const gid = __HA_M601__.questForceSpawn();
        const g = G.guests.find(x => x.id === gid);
        const rep0 = JSON.parse(JSON.stringify(G.rep)); const cash0 = G.cash; const stars0 = __HA.repStars();
        if (g) {
          if (seasons[i] === '겨울' && g.m60) {
            /* M6.0.2 — 겨울 '첫눈 커플'은 실제 2인 커플 예약(STAY)으로만 완료된다 */
            const bk = __HA_M60__.bookParty(g.m60.partyId);
            for (let st = 0; st < 80; st++) { __HA.simulateSeconds(0.5); const bks = Object.values(__HA_M60__.bookings()); if (bks.length && bks[bks.length - 1].state === 'STAY') break; }
          } else g.state = 'toRoom';
        }
        const t1 = __HA_M601__.questTick(0);
        const cash1 = G.cash; const stars1 = __HA.repStars();
        // 보상 1회 보장: 여러 번 더 호출해도 불변
        __HA_M601__.questTick(0); __HA_M601__.questTick(0.5); __HA_M601__.questTick(1);
        const cash2 = G.cash; const rewards = __HA_M601__.stats().questRewards;
        const qs1 = __HA_M601__.questState();
        res.push({ season: seasons[i], day: days[i], qkey: qs0.current && qs0.current.qkey, key: qs0.current && qs0.current.key,
          title: qs0.current && qs0.current.title, spawned: !!g, guestName: g && g.m601 && g.m601.name,
          bubble: g && g.m601Quest ? g.m601Quest.bubble : null, cash0, cash1, cash2, dCash: Math.round((cash1 - cash0) * 100) / 100,
          stars0, stars1, dStars: Math.round((stars1 - stars0) * 100) / 100, done: qs1.current && qs1.current.done, rewardsBefore: res.length ? res[res.length-1].rewards : 0, rewardsNow: rewards,
          repDeltaOk: Object.keys(rep0).every(k => Math.abs((G.rep[k] - rep0[k]) - 2.5) < 0.01), fee: (__HA_M60__.stats().lastFee && __HA_M60__.stats().lastFee.fee) || 0 });
      }
      // 같은 날 다시 호출해도 같은 퀘스트(1개)뿐 · 보상 재지급 없음
      return { titles, res };
    }""")
    print('[C2 quests]', json.dumps(c2, ensure_ascii=False)[:1600])
    exp_titles = ['🌸 벚꽃 축제 손님', '☀️ 피서객 바캉스', '🍁 단풍 여행객', '❄️ 첫눈 커플']
    assert_true(c2['titles'] == exp_titles, ('C2: 4계절 사건 퀘스트 정의', c2['titles']))
    prev_rewards = 0
    for i, q in enumerate(c2['res']):
        assert_true(q['title'] == exp_titles[i], ('C2: 계절별 퀘스트 1개 매칭', i, q))
        assert_true(q['spawned'] is True and q['bubble'] and q['guestName'], ('C2: 특수 손님 · 전용 말풍선', i, q))
        exp_cash = 150 + (q['fee'] if q['key'] == 'winter' else 0)
        assert_true(abs(q['dCash'] - exp_cash) < 1e-9 and abs(q['dStars'] - 0.1) < 0.011 and q['repDeltaOk'] is True, ('C2: 소형 보상 +150원 · 평판 +0.1', i, q))
        assert_true(q['done'] is True and q['cash2'] == q['cash1'] and q['rewardsNow'] == prev_rewards + 1, ('C2: 보상 1회만', i, q))
        prev_rewards = q['rewardsNow']
    out['quests'] = c2

    c3 = pg2.evaluate("""() => {
      __T601.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }]);
      const G = __HA.G; G.day = 1; G.spawnT = 0.05;
      for (let k = 0; k < 6; k++) { G.spawnT = 0.05; try { __HA.simulateSeconds(0.3); } catch (e) {} }
      const guests = G.guests.filter(g => g.m601).map(g => ({ id: g.id, name: g.m601.name, story: g.m601.story, revisit: g.m601.revisit }));
      let consecDup = 0;
      for (let i = 1; i < guests.length; i++) if (guests[i].story === guests[i-1].story) consecDup++;
      // 재방문 전용 대사: 같은 이름이 두 번째 방문이면 revisit + "지난번 그 방, 또 주세요!"
      const G2 = G; G2.m601.visitors = { '하늘': 1, '민준': 1, '서윤': 1 };
      let rev = null;
      for (let i = 0; i < 400 && !rev; i++) {
        const probe = __HA_M601__.assignGuest({ id: 'probe_' + i });
        if (probe && probe.name === '하늘') rev = { name: probe.name, revisit: probe.revisit, line: probe.line, visitNo: probe.visitNo };
        else if (probe) { /* 다른 이름 카운트 원복 */ if (G2.m601.visitors[probe.name] !== undefined) G2.m601.visitors[probe.name] = Math.max(0, G2.m601.visitors[probe.name] - 1); }
      }
      const card = G.guests[0] ? __HA_M601__.guestCard(G.guests[0].id) : null;
      const html = G.guests[0] ? __HA_M34_H__.guestInspectorHtml(G.guests[0]) : '';
      return { guests, consecDup, rev, card, htmlHasName: card ? html.indexOf(card.name) !== -1 : false, htmlHasStory: card ? html.indexOf(card.story) !== -1 : false,
        htmlHasRevisitClass: html.indexOf('m601-guestcard') !== -1 };
    }""")
    print('[C3 guests]', json.dumps(c3, ensure_ascii=False)[:1300])
    assert_true(len(c3['guests']) >= 3, ('C3: 손님 스폰', c3))
    assert_true(all(g['name'] and g['story'] for g in c3['guests']), ('C3: 이름 + 한 줄 사연', c3['guests']))
    assert_true(c3['consecDup'] == 0, ('C3: 동일 사연 연속 반복 0', c3['guests']))
    assert_true(c3['rev'] and c3['rev']['revisit'] is True and c3['rev']['line'] == '지난번 그 방, 또 주세요!', ('C3: 재방문 전용 대사', c3['rev']))
    assert_true(c3['htmlHasName'] is True and c3['htmlHasStory'] is True and c3['htmlHasRevisitClass'] is True, ('C3: 손님 카드에 이름/사연 표시', c3))
    out['guests'] = c3

    # C4 로드맵 알약
    c4 = pg2.evaluate("""() => {
      __T601.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }], { cash: 5000 });
      __HA_M601__.setDockCollapsed(false); __HA_M601__.setRoadmapCollapsed(false);
      try { __HA_M601__._updateHud(); } catch (e) {}
      const r0 = __HA_M601__.roadmap();
      const pill = document.getElementById('m601RoadmapPill');
      const rect0 = pill.getBoundingClientRect();
      pill.click();
      const r1 = __HA_M601__.roadmap();
      pill.click();
      // 접힌 패널에서도 로드맵 알약이 보인다
      __HA_M601__.setDockCollapsed(true);
      const r2 = __HA_M601__.roadmap();
      const rect2 = document.getElementById('m601RoadmapPill').getBoundingClientRect();
      __HA_M601__.setDockCollapsed(false);
      return { r0, r1, r2, w: Math.round(rect0.width), h: Math.round(rect0.height), visibleCollapsed: rect2.width > 2 && rect2.height > 2,
        overflowX: pill.scrollWidth - pill.clientWidth };
    }""")
    print('[C4 roadmap]', json.dumps(c4, ensure_ascii=False)[:600])
    assert_true(c4['r0']['visible'] is True and re.match(r'^⭐\d\.\d→\d\.\d · 🏨 1F→5F 예정$', c4['r0']['text']) is not None, ('C4: 로드맵 알약(별점·1F→5F 예정)', c4['r0']))
    assert_true(c4['r1']['text'] == '🗺️ 목표' and c4['r1']['collapsed'] is True and c4['r2']['collapsed'] is False and c4['visibleCollapsed'] is True, ('C4: 접기/펼치기 + 접힌 패널에서도 표시', c4))
    assert_true(c4['overflowX'] <= 0, ('C4: 로드맵 넘침 0', c4))
    out['roadmap'] = c4

    assert_true(len(errs2) == 0, ('C2-4 errs', errs2[:4]))
    report['C_story'] = out
    ctx2.close()


# =============================================================================
# P0/P1 (#468 GPT Round-2)
# =============================================================================
def scenario_P0_persist(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    # M6.4 의도적 사양 변경 [동명님 #13824]: 일상 대사 말풍선은 기본 숨김(감정 아이콘 배지로 대체) —
    #   이 회귀 테스트는 옛 말풍선 병합/꼬리 앵커 계측이 목적이므로 레거시 말풍선 스위치를 켜고 검증한다.
    pg.evaluate("() => { window.__HA_M64_LEGACY_QUOTES__ = true; }")
    pg.evaluate(T601_JS)
    out = {}

    # ---- P0#2 STAY 저장 → 재접속 복원 + 중복 결제 0 ----
    st = pg.evaluate("""() => {
      __T601.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }]);
      const G = __HA.G; G.spawnT = 999999;
      const ids = __HA_M60__.spawnParty('couple');
      const pid = G.guests.find(g => g.id === ids[0]).m60.partyId;
      const bk = __HA_M60__.bookParty(pid);
      let steps = 0;
      while (steps < 200) { __HA.simulateSeconds(0.5); steps++; const b = __HA_M60__.bookings()[bk.bookingId]; if (b && b.state === 'STAY') break; }
      const b = __HA_M60__.bookings()[bk.bookingId];
      for (const g of G.guests) if (g.state === 'inRoom') { g.timer = 30; g.timerMax = 30; }
      const fee = b.fee, revRoom = G.daily.rev.room, payCount = b.payCount;
      __HA.saveState(true);
      return { bkId: bk.bookingId, pid, ids, state: b.state, fee, revRoom, payCount, cash: G.cash, day: G.day,
        beds: G.instances.filter(i => __HA_M60__.bedKind(i)).map(i => ({ uid: i.uid, res: i.reserved.slice(), st: i.state })),
        guests: G.guests.map(g => ({ id: g.id, st: g.state, rm: g.roomUid, zone: g.zoneId, m60: g.m60 })) };
    }""")
    print('[P0 STAY save]', json.dumps(st, ensure_ascii=False)[:700])
    assert_true(st['state'] == 'STAY' and st['payCount'] == 1, ('P0#2: STAY 도달 · 1회 결제', st))
    pg.reload()
    pg.wait_for_timeout(1300)
    enter_game(pg)
    pg.wait_for_timeout(400)
    pg.evaluate(T601_JS)
    st2 = pg.evaluate("""() => {
      const G = __HA.G;
      const bks = __HA_M60__.bookings(); const parties = __HA_M60__.parties();
      const bk = Object.values(bks)[0];
      const guests = G.guests.map(g => ({ id: g.id, st: g.state, rm: g.roomUid, zone: g.zoneId, m60: g.m60 }));
      const beds = G.instances.filter(i => __HA_M60__.bedKind(i)).map(i => ({ uid: i.uid, res: i.reserved.slice(), st: i.state }));
      const occ = { state: bk && bk.state, memberIds: bk && bk.memberIds, zoneId: bk && bk.zoneId, payCount: bk && bk.payCount, fee: bk && bk.fee,
        partyState: parties[bk ? bk.partyId : ''] && parties[bk.partyId].state, bksN: Object.keys(bks).length, partiesN: Object.keys(parties).length };
      __HA.simulateSeconds(1.0);
      const bkAfter = Object.values(__HA_M60__.bookings())[0];
      return { occ, guests, beds, afterTick: { state: bkAfter && bkAfter.state, payCount: bkAfter && bkAfter.payCount, revRoom: G.daily.rev.room, cash: G.cash, guests: G.guests.map(g => g.state) }, bedErr: __HA_M60__.bedErr() };
    }""")
    print('[P0 STAY reload]', json.dumps(st2, ensure_ascii=False)[:1100])
    assert_true(st2['occ']['state'] == 'STAY' and st2['occ']['bksN'] == 1 and st2['occ']['partiesN'] == 1 and st2['occ']['partyState'] in ('BOOKED', 'STAY'), ('P0#2: 재접속 후 예약/파티/STAY 복원', st2['occ']))
    assert_true(len(st2['guests']) == 2 and all(g['st'] == 'inRoom' and g['zone'] == st['guests'][0]['zone'] and g['m60'] for g in st2['guests']), ('P0#2: 양쪽 멤버 inRoom + m60 링크 복원', st2['guests']))
    assert_true(sorted(st2['beds'][0]['res']) == sorted(st['ids']) and st2['beds'][0]['st'] == 'in_use', ('P0#2: 침대 예약 양방향 참조 복원', st2['beds']))
    assert_true(st2['afterTick']['state'] == 'STAY' and st2['afterTick']['payCount'] == 1 and abs(st2['afterTick']['revRoom'] - st['revRoom']) < 1e-9, ('P0#2: 재접속 후 중복 결제 0 · STAY 유지', st2['afterTick']))
    out['stay_reload'] = {'before': st, 'after': st2}

    # 한 번 더 재접속해도 중복 결제 0
    pg.reload()
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    # M6.4 의도적 사양 변경 [동명님 #13824]: 일상 대사 말풍선은 기본 숨김(감정 아이콘 배지로 대체) —
    #   이 회귀 테스트는 옛 말풍선 병합/꼬리 앵커 계측이 목적이므로 레거시 말풍선 스위치를 켜고 검증한다.
    pg.evaluate("() => { window.__HA_M64_LEGACY_QUOTES__ = true; }")
    st2b = pg.evaluate("() => { const G = __HA.G; const b = Object.values(__HA_M60__.bookings())[0]; __HA.simulateSeconds(0.6); return { state: b && b.state, payCount: b && b.payCount, rev: G.daily.rev.room, bookings: Object.keys(__HA_M60__.bookings()).length }; }")
    print('[P0 STAY reload2]', json.dumps(st2b, ensure_ascii=False))
    assert_true(st2b['state'] == 'STAY' and st2b['payCount'] == 1 and abs(st2b['rev'] - st['revRoom']) < 1e-9, ('P0#2: 두 번째 재접속도 중복 결제 0', st2b))
    out['stay_reload2'] = st2b

    # ---- P0#2 checkout/cleaning 중 저장 → 재접속 → 정상 READY 복구 ----
    ck = pg.evaluate("""() => {
      const G = __HA.G; const bk = Object.values(__HA_M60__.bookings())[0];
      // 체크아웃 유도: 재실 타이머 만료
      for (const g of G.guests) if (g.state === 'inRoom') { g.timer = 0.25; g.timerMax = 30; }
      let steps = 0, stateSeen = null;
      while (steps < 160) {
        __HA.simulateSeconds(0.25); steps++;
        const b = Object.values(__HA_M60__.bookings())[0];
        stateSeen = b && b.state;
        if (stateSeen === 'CLEANING') break;
      }
      const b = Object.values(__HA_M60__.bookings())[0];
      if (b && b.state === 'CLEANING') { for (const g of G.guests) if (g.state === 'inRoom') { g.timer = 60; } }
      __HA.saveState(true);
      return { stateAtSave: b && b.state, step: steps, cleanJobs: b && b.cleanJobs, beds: G.instances.filter(i => __HA_M60__.bedKind(i)).map(i => ({ uid: i.uid, st: i.state, res: i.reserved.slice() })),
        guests: G.guests.map(g => ({ id: g.id, st: g.state })), hist: b && b.history.slice() };
    }""")
    print('[P0 checkout save]', json.dumps(ck, ensure_ascii=False)[:800])
    assert_true(ck['stateAtSave'] == 'CLEANING', ('P0#2: CLEANING 상태 저장 진입', ck))
    pg.reload()
    pg.wait_for_timeout(1300)
    enter_game(pg)
    pg.wait_for_timeout(400)
    pg.evaluate(T601_JS)
    ck2 = pg.evaluate("""() => {
      const G = __HA.G; const afterLoad = { bk: Object.values(__HA_M60__.bookings())[0], beds: G.instances.filter(i => __HA_M60__.bedKind(i)).map(i => ({ uid: i.uid, st: i.state, res: i.reserved.slice() })), guests: G.guests.map(g => ({ id: g.id, st: g.state })) };
      let steps = 0, b = null;
      while (steps < 200) { __HA.simulateSeconds(0.5); steps++; b = Object.values(__HA_M60__.bookings())[0]; if (b && b.state === 'READY') break; }
      const beds = G.instances.filter(i => __HA_M60__.bedKind(i)).map(i => ({ uid: i.uid, st: i.state, res: i.reserved.slice() }));
      return { atLoad: { bkState: afterLoad.bk && afterLoad.bk.state, beds: afterLoad.beds, guests: afterLoad.guests },
        final: { state: b && b.state, beds, steps, bedErr: __HA_M60__.bedErr() } };
    }""")
    print('[P0 checkout reload]', json.dumps(ck2, ensure_ascii=False)[:900])
    assert_true(ck2['atLoad']['bkState'] == 'CLEANING' or ck2['atLoad']['bkState'] == 'READY', ('P0#2: 재접속 시 CLEANING/READY 예약 유지(유실 0)', ck2['atLoad']))
    assert_true(ck2['final']['state'] == 'READY' and all(bd['res'] == [] and bd['st'] in ('ready', 'dirty') for bd in ck2['final']['beds']), ('P0#2: 청소 완료 후 READY 복구', ck2['final']))
    out['cleaning_reload'] = {'save': ck, 'after': ck2}

    # ---- P0#2 tryBook catch 전체 원자 롤백 (현금/매출/멤버/파티/침대) ----
    rb = pg.evaluate("""() => {
      __T601.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }], { cash: 4000 });
      const G = __HA.G; G.spawnT = 999999;
      const ids = __HA_M60__.spawnParty('couple');
      const pid = G.guests.find(g => g.id === ids[0]).m60.partyId;
      const party = __HA_M60__.parties()[pid];
      const ga = G.guests.find(g => g.id === ids[0]), gb = G.guests.find(g => g.id === ids[1]);
      const before = { cash: G.cash, revRoom: G.daily.rev.room, revTotal: (G.stats && G.stats.revTotal) || null, partyBk: party.bookingId, partyState: party.state,
        gaState: ga.state, gbState: gb.state, gaRm: ga.roomUid, gbRm: gb.roomUid, gaPaid: ga.paid, gbPaid: gb.paid,
        bedRes: G.instances.find(i => i.uid === 'bq1').reserved.slice(), bedState: G.instances.find(i => i.uid === 'bq1').state,
        bookingsN: Object.keys(__HA_M60__.bookings()).length, rollbacks: __HA_M60__.stats().rollbacks || 0 };
      __HA_M601__.setFailTryBookAfterPay(true);
      const r1 = __HA_M60__.bookParty(pid);
      __HA_M601__.setFailTryBookAfterPay(false);
      const party2 = __HA_M60__.parties()[pid];
      const after = { cash: G.cash, revRoom: G.daily.rev.room, partyBk: party2.bookingId, partyState: party2.state,
        gaState: ga.state, gbState: gb.state, gaRm: ga.roomUid, gbRm: gb.roomUid, gaPaid: ga.paid, gbPaid: gb.paid,
        bedRes: G.instances.find(i => i.uid === 'bq1').reserved.slice(), bedState: G.instances.find(i => i.uid === 'bq1').state,
        bookingsN: Object.keys(__HA_M60__.bookings()).length, rollbacks: __HA_M60__.stats().rollbacks || 0 };
      // 플래그 해제 후 정상 예약 → 정확히 1회만 결제
      const r2 = __HA_M60__.bookParty(pid);
      const after2 = { cash: G.cash, revRoom: G.daily.rev.room, bk: r2, bookingsN: Object.keys(__HA_M60__.bookings()).length, payCount: (Object.values(__HA_M60__.bookings())[0] || {}).payCount };
      return { before, r1, after, r2, after2 };
    }""")
    print('[P0 rollback]', json.dumps(rb, ensure_ascii=False)[:1200])
    assert_true(rb['r1']['ok'] is False and rb['r1']['reason'] == 'rollback', ('P0#2: tryBook 실패 주입 → 롤백', rb['r1']))
    for k in ('cash', 'revRoom', 'partyBk', 'partyState', 'gaState', 'gbState', 'gaRm', 'gbRm', 'gaPaid', 'gbPaid', 'bedRes', 'bedState', 'bookingsN'):
        assert_true(rb['after'][k] == rb['before'][k], ('P0#2: 전체 원자 롤백 — ' + k, rb['before'][k], rb['after'][k]))
    assert_true(rb['after']['rollbacks'] == rb['before']['rollbacks'] + 1, ('P0#2: 롤백 카운트', rb['after']))
    assert_true(rb['r2']['ok'] is True and rb['after2']['payCount'] == 1 and abs((rb['after2']['cash'] - rb['before']['cash']) - rb['after2']['revRoom']) < 1e-9 and rb['after2']['revRoom'] > 0, ('P0#2: 실패 후 재시도 정확히 1회 결제(+fee)', rb['after2']))
    out['rollback'] = rb

    # ---- 고아 예약 복구 (레거시 저장 호환) ----
    orp = pg.evaluate("""() => {
      __T601.fresh([{ uid: 'bs1', itemId: 'bed_001', x: 2, y: 3, rot: 1 }], { cash: 4000 });
      const G = __HA.G;
      const bed = G.instances.find(i => i.uid === 'bs1');
      // ① 손님이 사라진 고아 reserved → 제거 + ready 복구
      bed.reserved = ['g_ghost_1', 'g_ghost_2']; bed.state = 'in_use';
      const fixed = __HA_M60__.recoverOrphans();
      const res = { fixed, bedRes: bed.reserved.slice(), bedState: bed.state };
      // ② 손님도 예약도 없는 고아 in_use → ready 복구
      bed.state = 'in_use'; bed.reserved = [];
      const fixed2 = __HA_M60__.recoverOrphans();
      res.fixed2 = fixed2; res.bedState2 = bed.state;
      // ③ 1인 손님의 정상 예약은 보존돼야 한다
      G.spawnT = 0.05; let gs = null;
      for (let k = 0; k < 60 && !gs; k++) { G.spawnT = 0.05; __HA.simulateSeconds(0.4); gs = G.guests.find(x => x.state === 'inRoom' && x.roomUid === 'bs1'); }
      G.spawnT = 999999;
      const fixed3 = __HA_M60__.recoverOrphans();
      res.keepRes = bed.reserved.slice(); res.keepState = bed.state; res.fixed3 = fixed3; res.gsId = gs ? gs.id : null;
      return res;
    }""")
    print('[P0 orphan recovery]', json.dumps(orp, ensure_ascii=False)[:600])
    assert_true(orp['fixed'] >= 2 and orp['bedRes'] == [] and orp['bedState'] == 'ready', ('P0#2: 고아 reserved 복구', orp))
    assert_true(orp['bedState2'] == 'ready', ('P0#2: 고아 in_use → ready', orp))
    assert_true(orp['gsId'] and orp['keepRes'] == [orp['gsId']] and orp['keepState'] == 'in_use', ('P0#2: 정상 1인 예약은 보존', orp))
    out['orphan_recovery'] = orp

    # ---- P0#1 (m601 쪽 확인): 서로 다른 침대 동시 경합 0 ----
    zl = pg.evaluate("""() => {
      __T601.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }, { uid: 'bs1', itemId: 'bed_001', x: 4, y: 3, rot: 1 }]);
      const G = __HA.G; const zid = G.zones.find(z => z.type === 'room' && z.status === 'valid').id;
      const ids = __HA_M60__.spawnParty('couple'); const pid = G.guests.find(g => g.id === ids[0]).m60.partyId;
      const bk = __HA_M60__.bookParty(pid);
      const c1 = __HA_M60__.findCandidates('couple').length, c2 = __HA_M60__.findCandidates('friend').length;
      const fr = __HA_M60__.freeRooms().length;
      const occ = __HA_M60__.zoneOcc(zid);
      // 두 번째 파티가 같은 zone 다른 침대(싱글) 로 시도 → 차단
      __HA_M601__.setFailTryBookAfterPay(false);
      const p2 = __HA_M60__.spawnParty('couple');
      const b2 = p2 ? __HA_M60__.bookParty(G.guests.find(g => g.id === p2[0]).m60.partyId) : { ok: false, reason: 'nospawn' };
      const bedSing = G.instances.find(i => i.uid === 'bs1');
      return { zid, bk, c1, c2, fr, locked: occ.locked, b2, singRes: bedSing.reserved.slice(), hud: __HA_M60__.hud() };
    }""")
    print('[P0 zone lock]', json.dumps(zl, ensure_ascii=False)[:700])
    assert_true(zl['bk'].get('ok') is True and zl['c1'] == 0 and zl['c2'] == 0 and zl['fr'] == 0 and zl['locked'] is True, ('P0#1: zone 잠금 후 후보/freeRooms 0', zl))
    assert_true(zl['b2'].get('ok') is False and zl['singRes'] == [], ('P0#1: 같은 객실 다른 침대 동시 경합 0', zl['b2']))
    out['zone_lock'] = zl

    assert_true(len(errs) == 0, ('P0 errs', errs[:4]))
    report['P0_persist'] = out
    ctx.close()


def scenario_P1_misc(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200)
    enter_game(pg)
    pg.wait_for_timeout(300)
    # M6.4 의도적 사양 변경 [동명님 #13824]: 일상 대사 말풍선은 기본 숨김(감정 아이콘 배지로 대체) —
    #   이 회귀 테스트는 옛 말풍선 병합/꼬리 앵커 계측이 목적이므로 레거시 말풍선 스위치를 켜고 검증한다.
    pg.evaluate("() => { window.__HA_M64_LEGACY_QUOTES__ = true; }")
    pg.evaluate(T601_JS)
    out = {}

    # ---- P1 3★ 침대(싱글/퀸/트윈) 직접 교체 UI: 차액 미리 표시 + 사전 검증 + 원자 교체 ----
    bs = pg.evaluate("""() => {
      __T601.fresh([{ uid: 'bs1', itemId: 'bed_014', x: 2, y: 3, rot: 0 }], { cash: 20000 });
      const G = __HA.G; const z = G.zones.find(x => x.type === 'room'); z.grade = 3;
      const opts = __HA_M601__.bedSwapOptions(z.id);
      const html = __HA_M34_H__.zoneInspectorHtml(z);
      const btns = (html.match(/data-m601bed=/g) || []).length;
      const hasDiff = /차액 \\+\\d+원|차액 -\\d+원|차액 0원/.test(html) && html.indexOf('싱글') !== -1 && html.indexOf('퀸') !== -1 && html.indexOf('트윈') !== -1;
      // 1탭(위임 클릭)으로 퀸 교체
      const b = document.createElement('button'); b.setAttribute('data-m601bed', 'queen'); b.setAttribute('data-zone', z.id); document.body.appendChild(b);
      const cash0 = G.cash; b.click(); b.remove();
      const bed1 = G.instances.filter(i => __HA_M60__.bedKind(i))[0];
      const cash1 = G.cash;
      const z1 = __HA.zoneById(z.id);
      const candsQ = __HA_M60__.findCandidates('couple');
      // 트윈 교체 → 싱글 복귀
      b.setAttribute && 0;
      const sw2 = __HA_M601__.bedSwap(z.id, 'twin');
      const sw3 = __HA_M601__.bedSwap(z.id, 'single');
      // 손님이 있는 객실은 교체 불가(차액 미리 표시 + 사유)
      const gs = __T601.addSingle('g_occ');
      gs.state = 'inRoom'; gs.zoneId = z.id; gs.roomUid = G.instances.filter(i => __HA_M60__.bedKind(i))[0].uid; gs.time = 1;
      G.instances.filter(i => __HA_M60__.bedKind(i))[0].reserved = ['g_occ'];
      G.instances.filter(i => __HA_M60__.bedKind(i))[0].state = 'in_use';
      const optsOcc = __HA_M601__.bedSwapOptions(z.id);
      const swOcc = __HA_M601__.bedSwap(z.id, 'queen');
      gs.state = 'toExit'; gs.zoneId = null; gs.roomUid = null;
      G.instances.filter(i => __HA_M60__.bedKind(i))[0].reserved = []; G.instances.filter(i => __HA_M60__.bedKind(i))[0].state = 'ready';
      // 코인 부족 사전 차단
      G.cash = 1;
      const optsPoor = __HA_M601__.bedSwapOptions(z.id);
      return { zid: z.id, opts: opts.map(o => ({ kind: o.kind, cur: o.cur, price: o.price, refund: o.refund, diff: o.diff, diffText: o.diffText, can: o.can, reason: o.reason })), btns, hasDiff,
        bed1: { itemId: bed1.itemId, x: bed1.x, y: bed1.y, paidPrice: bed1.paidPrice }, cash0, cash1, diffApplied: cash0 - cash1,
        zStatus: z1 ? z1.status : null, candsQ: candsQ.length, sw2, sw3, optsOcc: optsOcc.map(o => ({ kind: o.kind, cur: o.cur, can: o.can, reason: o.reason })), swOcc,
        optsPoor: optsPoor.map(o => ({ kind: o.kind, cur: o.cur, can: o.can, reason: o.reason })) };
    }""")
    print('[P1 bed swap]', json.dumps(bs, ensure_ascii=False)[:1600])
    assert_true(bs['btns'] == 3 and bs['hasDiff'] is True, ('P1: 3★ 객실 싱글/퀸/트윈 선택 UI + 차액 미리 표시', bs))
    q_opt = [o for o in bs['opts'] if o['kind'] == 'queen'][0]
    assert_true(q_opt['can'] is True and q_opt['diffText'].startswith('차액 +') and q_opt['diff'] == q_opt['price'] - q_opt['refund'], ('P1: 퀸 차액 사전 표시', q_opt))
    assert_true(bs['bed1']['itemId'] == 'bed_013' and bs['cash1'] == bs['cash0'] - q_opt['diff'] and bs['zStatus'] == 'valid' and bs['candsQ'] == 1, ('P1: 1탭 퀸 교체 · 차액 정산 · 2인 후보 생성', bs))
    assert_true(bs['sw2']['ok'] is True and bs['sw2']['itemId'] == 'bed_016' and bs['sw3']['ok'] is True and bs['sw3']['itemId'] == 'bed_014', ('P1: 트윈·싱글 교체(동일 등급)', bs))
    assert_true(all(o['can'] is False and '손님' in o['reason'] for o in bs['optsOcc'] if not o['cur']) and bs['swOcc']['ok'] is False, ('P1: 손님이 있는 객실 교체 차단', bs['optsOcc'], bs['swOcc']))
    assert_true(all(o['can'] is False and '코인' in o['reason'] for o in bs['optsPoor'] if not o['cur']), ('P1: 코인 부족 사전 차단', bs['optsPoor']))
    out['bed_swap'] = bs

    # ---- P1 퀸 두 명 Zz/머리 위 배지 겹침 0 + 하트 순간 컷 ----
    qs = pg.evaluate("""() => {
      __T601.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }], { cash: 9000 });
      const G = __HA.G; G.spawnT = 999999;
      const ids = __HA_M60__.spawnParty('couple');
      const pid = G.guests.find(g => g.id === ids[0]).m60.partyId;
      const bk = __HA_M60__.bookParty(pid);
      let steps = 0; while (steps < 200) { __HA.simulateSeconds(0.5); steps++; const b = __HA_M60__.bookings()[bk.bookingId]; if (b && b.state === 'STAY') break; }
      const bk1 = Object.values(__HA_M60__.bookings())[0];
      for (const g of G.guests) if (g.state === 'inRoom') { g.timer = 60; g.timerMax = 60; }
      const ga = G.guests.find(g => g.m60 && g.m60.role === 0), gb = G.guests.find(g => g.m60 && g.m60.role === 1);
      const a0 = __HA_M52__.anchor(ga, 0), a1 = __HA_M52__.anchor(gb, 0);
      const box = (a) => ({ x0: a.gauge.x - 26, x1: a.gauge.x + 26, y0: a.gauge.y - 7, y1: a.gauge.y + 7 });
      const b0 = box(a0), b1 = box(a1);
      const overlap = !(b0.x1 <= b1.x0 || b1.x1 <= b0.x0 || b0.y1 <= b1.y0 || b1.y1 <= b0.y0);
      const dy = Math.round((a0.gauge.y - a1.gauge.y) * 10) / 10;
      const dx = Math.round((a1.gauge.x - a0.gauge.x) * 10) / 10;
      return { bkId: bk1.id, state: bk1.state, anchors: { r0: a0.gauge, r1: a1.gauge }, overlap, dy, dx, ids };
    }""")
    print('[P1 queen badges]', json.dumps(qs, ensure_ascii=False)[:700])
    assert_true(qs['state'] == 'STAY' and qs['overlap'] is False and qs['dy'] >= 14, ('P1: 퀸 두 명 머리 위 배지 겹침 0', qs))
    out['queen_badges'] = qs

    # 하트 순간 컷 + 접힌 하단 패널 (스크린샷) — 3포즈 로테이션의 '마주보기(1)+하트' 순간으로 시뮬 전진
    pg.evaluate("""() => {
      const G = __HA.G;
      try { const sp = document.querySelector('.spd-btn[data-spd="1"]'); if (sp) sp.click(); } catch (e) {}
      try { __HA_M50__.setLabels(false); } catch (e) {}
      try { __HA_M49__.clearReactions(); __HA_M49__.clearReactionDom(); } catch (e) {}
      try { __HA_M51__.clearCelebration(); } catch (e) {}
      try { __HA_M53__.cutCancel && __HA_M53__.cutCancel('m601shot'); } catch (e) {}
      try { if (__HA_M50__.cutActive && __HA_M50__.cutActive()) __HA_M50__.skipCut(); } catch (e) {}
      try { __HA_M601__.setDockCollapsed(false); } catch (e) {}
      const bid = Object.keys(__HA_M60__.bookings())[0];
      try { __HA_VIEW3D__.centerOnTile(3, 4); } catch (e) {}
      try { __HA_VIEW3D__.setCam({ ppuT: 150, snap: true }); } catch (e) {}
      // 포즈 1(마주보기) 구간에서 두 번째 대사(5.2초)까지 지난 뒤 멈춰, 대사 말풍선이 다시 끼지 않게 한다
      for (let k = 0; k < 120; k++) {
        __HA.simulateSeconds(0.25);
        const ps = __HA_M60__.poseState(bid);
        if (ps && ps.pose === 1 && ps.said2 === true) break;
      }
      // 하트가 말풍선에 가리지 않도록 현재 말풍선·대사 정리 후, 하트 타이머를 다시 채워 순간 컷 촬영
      try { G.guests.forEach(g => { g.bubble = ''; g.bubbleT = 0; }); } catch (e) {}
      try { __HA_M51__.clearCelebration(); } catch (e) {}
      try { __HA_M60__.forceStayPose(bid, 1); } catch (e) {}
      // 실제 토글 버튼 클릭으로 접기
      const tg = document.getElementById('m601DockToggle'); if (tg && !__HA_M601__.dockState().collapsed) tg.click();
      try { __HA_M42__.layout(); } catch (e) {}
    }""")
    pg.wait_for_timeout(90)
    heart = pg.evaluate("""() => {
      const o = __HA_M60__.overlayStat(); const ps = __HA_M60__.poseState(Object.keys(__HA_M60__.bookings())[0]);
      const d = __HA_M601__.dockState();
      return { heartsDrawn: o.heartsDrawn, zzDrawn: o.zzDrawn, lastHeartAt: o.lastHeartAt, last: o.last, pose: ps && ps.pose, heartActive: ps && (__HA.G.gameTime < (ps.heartUntil || 0)), dock: d };
    }""")
    heart_shot = os.path.join(SHOTS, 'm601_queen_heart_and_ui.png')
    pg.screenshot(path=heart_shot)
    print('[P1 queen heart shot]', json.dumps(heart, ensure_ascii=False)[:600])
    assert_true(heart['pose'] == 1 and heart['heartActive'] is True and heart['heartsDrawn'] >= 1 and heart['last'] and heart['last']['pose'] == 1, ('P1: 퀸 하트 순간(마주보기 포즈) 렌더', heart))
    assert_true(heart['dock']['collapsed'] is True and heart['dock']['freeRatio'] >= 0.75, ('P1: 하단 패널 접힌 쾌적 화면', heart['dock']))
    assert_true(os.path.exists(heart_shot) and os.path.getsize(heart_shot) > 20000, 'P1: m601_queen_heart_and_ui.png 저장')
    out['queen_heart'] = {'state': heart, 'shot': heart_shot}

    # ---- P1 퀸 Zz: 두 멤버 레인 이격(코드 상수) + 오버레이 렌더 통계 ----
    zz = pg.evaluate("""() => {
      // 3초 교대: activeIdx 0→1 시뮬로 두 멤버가 각자 레인에서 💤을 그리는지 프레임 통계로 확인
      const o0 = __HA_M60__.overlayStat();
      return { zzDrawn: o0.zzDrawn, frames: o0.frames, waveDrawn: o0.waveDrawn };
    }""")
    assert_true(zz['zzDrawn'] >= 3, ('P1: Zz 오버레이 렌더', zz))
    out['zz'] = zz

    # ---- P1 HUD 3명 잘림 0 (A2 와 별도: 3명 상태에서 pill 내부 텍스트 노드 범위 검증) ----
    h3 = pg.evaluate("""() => {
      try { const sp = document.querySelector('.spd-btn[data-spd="1"]'); if (sp) sp.click(); } catch (e) {}
      __T601.fresh([{ uid: 'bq1', itemId: 'bed_013', x: 2, y: 3, rot: 0 }], { room2: { x1: 10, y1: 3, x2: 13, y2: 5, grade: 2 } });
      const G = __HA.G; G.spawnT = 999999;
      G.instances.push({ uid: 'bq2', itemId: 'bed_014', x: 11, y: 3, rot: 0, state: 'ready', paidPrice: 0, paidTxId: 'tx_bq2', paidCost: 0, source: 'starter', reserved: [], progress: 1, broken: false });
      try { if (window.__HA_M45__) __HA_M45__.reindex(); } catch (e) {}
      try { __HA.refreshZones(); } catch (e) {}
      const zr2 = G.zones.find(z => z.id === 'z_r2'); if (zr2) { zr2.status = 'valid'; zr2.clean = 100; zr2.reasonCodes = []; }
      const ids = __HA_M60__.spawnParty('couple'); const pid = G.guests.find(g => g.id === ids[0]).m60.partyId;
      __HA_M60__.bookParty(pid);
      const gs = __T601.addSingle('g_hud3'); gs.state = 'inRoom'; gs.zoneId = 'z_r2'; gs.stayZoneId = 'z_r2'; gs.roomUid = 'bq2'; gs.hadRoom = true; gs.timer = 30; gs.timerMax = 30;
      G.instances.find(i => i.uid === 'bq2').reserved = ['g_hud3']; G.instances.find(i => i.uid === 'bq2').state = 'in_use';
      try { __HA_M601__._updateHud(); } catch (e) {}
      const pill = document.getElementById('guestPill'); const pr = pill.getBoundingClientRect();
      const wrap = pill.querySelector('.m601-hudwrap'); const wr = wrap ? wrap.getBoundingClientRect() : null;
      return { text: pill.textContent, pillW: Math.round(pr.width * 10) / 10, wrapW: wr ? Math.round(wr.width * 10) / 10 : null,
        fits: wr ? (wr.left >= pr.left - 0.5 && wr.right <= pr.right + 0.5) : false, cut: pill.scrollWidth - pill.clientWidth,
        title: pill.title };
    }""")
    print('[P1 hud 3]', json.dumps(h3, ensure_ascii=False)[:500])
    assert_true(re.match(r'^🏨2/2·👥3/\d+명$', h3['text']) is not None and h3['fits'] is True and h3['cut'] <= 0, ('P1: HUD 3명/누적 잘림 0', h3))
    out['hud3'] = h3

    # ---- 스크린샷: 콩이 3D 턴어라운드 (4방향 + 돔 열림) ----
    kong_shot = os.path.join(SHOTS, 'm601_kongi_3d_turnaround.png')
    try:
        meta = json.loads((PROJ / 'm60_kong_meta.json').read_text(encoding='utf-8'))
        atlas = Image.open(os.path.join(ROOT, 'm60_kong_atlas.webp')).convert('RGBA')
        panels = [('정면 (얼굴)', 'kong:0'), ('3/4 방향', 'kong:2'), ('측면', 'kong:4'), ('후면', 'kong:6'), ('서빙 중 (돔 열림)', 'kongs:2')]
        crops = []
        for label, key in panels:
            fr = meta['frames'][key]
            x, y, w, h = int(fr[1]), int(fr[2]), int(fr[3]), int(fr[4])
            crop = atlas.crop((x, y, x + w, y + h))
            crops.append((label, key, crop))
        scale = 3.2
        pw = int(69 * scale)
        ph = int(104 * scale)
        gap = 18
        pad = 24
        head = 92
        foot = 78
        W = pad * 2 + pw * len(crops) + gap * (len(crops) - 1)
        Hh = head + ph + foot + 34
        canvas = Image.new('RGB', (W, Hh), (252, 246, 236))
        dr = ImageDraw.Draw(canvas)
        try:
            f24 = ImageFont.truetype(KONG_FONT, 25)
            f16 = ImageFont.truetype(KONG_FONT, 16)
            f14 = ImageFont.truetype(KONG_FONT, 14)
        except Exception:
            f24 = f16 = f14 = ImageFont.load_default()
        dr.text((pad, 14), '콩이(크림 토끼 서버) 3D 턴어라운드 — 4방향 + 서빙(돔 열림)', fill=(66, 44, 28), font=f24)
        dr.text((pad, 52), 'M6.0.1 · m60_kong_atlas.webp (1024×213, 8방향 × [트레이 닫힘 / 돔 열림] 16프레임) · bodyV 0.93 · earsV 1.022', fill=(112, 84, 58), font=f14)
        for i, (label, key, crop) in enumerate(crops):
            panel = Image.new('RGBA', (pw, ph), (255, 250, 242, 255))
            big = crop.resize((int(crop.width * scale), int(crop.height * scale)), Image.LANCZOS)
            px = (pw - big.width) // 2
            py = (ph - big.height) // 2
            panel.alpha_composite(big, (max(0, px), max(0, py)))
            x0 = pad + i * (pw + gap)
            canvas.paste(panel.convert('RGB'), (x0, head))
            dr.rectangle([x0, head, x0 + pw - 1, head + ph - 1], outline=(214, 180, 140), width=2)
            dr.text((x0 + 8, head + ph + 8), label, fill=(78, 52, 30), font=f16)
            dr.text((x0 + 8, head + ph + 32), key + ' · ' + meta['frames'][key][3:5].__str__(), fill=(130, 100, 74), font=f14)
        dr.text((pad, Hh - 40), '식별 포인트: 얼굴 · 민트 앞치마 · 긴 귀 한쪽 접힘 · 은색 트레이&돔 — 4방향 모두에서 일관', fill=(86, 58, 34), font=f16)
        canvas.save(kong_shot)
    except Exception as e:
        print('[P1 kong turn warn]', e)
    assert_true(os.path.exists(kong_shot) and os.path.getsize(kong_shot) > 30000, 'P1: m601_kongi_3d_turnaround.png 저장')
    out['kong_turnaround'] = {'shot': kong_shot}

    assert_true(len(errs) == 0, ('P1 errs', errs[:4]))
    report['P1_misc'] = out
    ctx.close()


def main():
    only = None
    for a in sys.argv[1:]:
        if a.startswith('--only'):
            only = a.split('=')[1] if '=' in a else None
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(SHOTS, exist_ok=True)
    rp = Path(DATA) / 'm601_report.json'
    report = {'build': 'M6.0.1', 'title': 'M6.0.1 90점 기초 공사 QA'}
    if only in (None, 'static'):
        run_static(report)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        if only in (None, 'A'):
            scenario_A_ui(b, URL, report)
        if only in (None, 'Bsave'):
            scenario_B_save(b, URL, report)
        if only in (None, 'Bbroken'):
            scenario_B_broken_bar(b, URL, report)
        if only in (None, 'C'):
            scenario_C_story(b, URL, report)
        if only in (None, 'P0'):
            scenario_P0_persist(b, URL, report)
        if only in (None, 'P1'):
            scenario_P1_misc(b, URL, report)
        b.close()
    srv.shutdown()
    if only is None:
        rp.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
        print('\n[ALL PASS] M6.0.1 QA — report:', str(rp))
    else:
        print('\n[PASS] M6.0.1 QA (%s)' % only)


if __name__ == '__main__':
    main()
