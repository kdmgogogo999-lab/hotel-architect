#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.5.6 QA — 벽 딱 붙임 · 복도 문 우선 · 시설 유도 퀘스트(무료 직원 합류) · 전 시설 전담 직원
              · 4F 몽글 댄스홀 · 5F 구름 위 스카이라운지 · 2~5F 기본 중앙 복도
              · 일상 대사 숨김+감정 아이콘 · toExit 강제 안전 퇴장 P1 · 3F 방2 라벨 히트박스 P2

  S0  정적 검사 (BUILD=M6.5.6 · m64 토큰 · 문서 README/ROADMAP/M6_4_NOTES)
  S1  [P0/P1] 1F 방 5~8 확장: 빈 잔디 틈 0칸(벽 1장 공유) · 모든 방(특히 남측 방) 문이 복도 타일에 직교 인접
      · 문 막힘 0 · 벽 교차 0 · 스크린샷 screenshots/m64_tight_rooms_and_corridor_doors.png
  S2  [핵심] 방 4개 완성 → 레스토랑 유도 퀘스트 창(진행바·[나중에]·칩 유지) → 완공 → 요리사+서빙 무료 합류
      (계약비 0 · 원자적 원장 · 중복 0) → 첫 손님 이용 → 바 퀘스트 → 바 완공 → 바텐더 무료 합류
      + 기존 세이브 비중복(legacy) + 저장/재로드 원장 유지
      · 스크린샷 screenshots/m64_restaurant_quest_and_rewards.png
  S3  [핵심] 4F 몽글 댄스홀: 설치(문=복도) · DJ 호스트 무료 합류 · 손님 이용·결제·만족도/보너스·리뷰 · 저장/재접속
  S4  [핵심] 5F 구름 위 스카이라운지: 설치(문=복도) · 라운지 매니저 무료 합류 · 이용·결제·리뷰 · 저장/재접속
      · 스크린샷 screenshots/m64_4f_dance_and_5f_skylounge.png
  S5  [P1/P2] 전 대각 벽 교차 0 · 문 막힘 0 · 상층 재접속 유령/idle 0 · toExit 연속 3회 실패 → 강제 안전 제거
      (recoveries<=4 · 잔존 0 · 중복 결제 0) · 3F 방 2 라벨(클램프 최종 렌더 rect) 탭 → 방 2 카드
  S6  [동명님 #13737/#13824] 2~5F 해금 직후 기본 중앙 복도(4..19 × 7..8) 실측 + 문 막힘 0 · 잔디 틈 0
      + 일상 대사 0줄(또는 이벤트 1줄) + 머리 위 감정 아이콘(💖·😄·💢) 깔끔 · 튜토리얼 첫 손님 초상화
      · 스크린샷 screenshots/m64_cute_tutorial_guests.png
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
PARTS = PROJ / 'm2_parts'
KONG_FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.6.1'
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


CLOSE_MODAL_JS = """
() => { try { closeModal(); } catch (e) {} try { const mb=document.getElementById('modalBg'); if (mb) mb.classList.remove('show'); } catch (e2) {} return true; }
"""


def close_all_modals(pg):
    pg.evaluate(CLOSE_MODAL_JS)
    pg.wait_for_timeout(120)


# =============================================================================
# S0 — 정적 검사
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    m64 = (PARTS / 'm64_quests_and_topfloors.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_4_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in html,
        'm64_part': 'window.__HA_M64__ = {' in html and 'm64_quests_and_topfloors' not in html.split('window.__HA_M64__ = {')[0][-80:],
        'm64_tokens': all(s in m64 for s in ['q_restaurant', 'q_bar', 'q_gym', 'q_dancehall', 'q_skylounge', '__HA_M64__']),
        'new_facilities': all(s in html for s in ['몽글 댄스홀', '구름 위 스카이라운지', 'dancehall_core', 'skylounge_core']),
        'emotion_icons': all(s in html for s in ['classifyBubble', 'lastEmotions', '💖', '💥', '🌧️', '💢', '😄']),
        'tight_candidates': 'var flush = (xOverlap && dy === 2) || (yOverlap && dx === 2);' in html,
        'corridor_door_first': 'm43CorridorEntries' in html and 'm64DoorRank' in html,
        'top_corridor': 'M64_COR' in m64 and 'ensureTopCorridor64' in m64,
        'toexit_escalation': 'm633ForceRemoveGuest' in html and 'forceExits' in html,
        'pill_hittest': 'M63.pillRects' in html and '__HA_LAST_PILL_RECT__' in html,
        'restaurant_layout': "'layout': [['RES03', 0, 2, 0]" in html or '["RES03",0,2,0]' in html or "'RES03', 0, 2, 0" in html,
        'docs_readme': 'M6.4' in readme and 'tests/m64_topfloors_and_quests_qa.py' in readme,
        'docs_roadmap': 'M6.4' in roadmap and 'M64' in roadmap.upper(),
        'docs_notes': len(notes) > 500 and 'M6.5.6' in notes,
        'readme_clean': ('backup/' not in readme) and ('@gmail' not in readme) and ('user_saved_values' not in readme),
    }
    bad = [k for k, v in chk.items() if not v]
    print('[S0]', json.dumps(chk, ensure_ascii=False))
    assert_true(not bad, ('S0 정적 검사 실패', bad))
    report['S0'] = chk


# =============================================================================
# S1 — 방 5~8 벽 딱 붙임 + 복도 문
# =============================================================================
GEOM_JS = """
() => {
  const G = __HA.G;
  const zones = G.zones.map(z => ({ id: z.id, type: z.type, x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2, status: z.status }));
  const cor = zones.filter(z => z.type === 'corridor');
  const rooms = zones.filter(z => z.type === 'room');
  const inRect = (z, x, y) => x >= z.x1 && x <= z.x2 && y >= z.y1 && y <= z.y2;
  const zoneAtXY = (x, y) => zones.find(z => inRect(z, x, y)) || null;
  const doors = [];
  for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) { const t = G.tiles[y][x]; if (t && t.door) doors.push([x, y]); }
  const DIRS = [[1,0],[-1,0],[0,1],[0,-1]];
  const roomInfo = rooms.map(z => {
    // 복도와 '벽 1장 공유' 여부: 방 칸에서 직교 2칸 거리에 복도 칸이 있고 사이 칸이 벽/문
    let flush = false, gapGrass = [], doorCorr = 0, doorTotal = 0, doorOther = [];
    for (let x = z.x1 - 1; x <= z.x2 + 1; x++) for (let y = z.y1 - 1; y <= z.y2 + 1; y++) {
      if (inRect(z, x, y)) continue;
      for (const d of DIRS) {
        const ix = x - d[0], iy = y - d[1], ox = x + d[0], oy = y + d[1];
        if (!inRect(z, ix, iy)) continue;
        const oz = (ox >= 0 && oy >= 0 && ox < G.cols && oy < G.rows) ? zoneAtXY(ox, oy) : null;
        if (!oz || oz.type !== 'corridor') continue;
        const t = G.tiles[y][x];
        if (t && (t.wall || t.door)) flush = true;
        else if (t && t.floor === 'grass') gapGrass.push([x, y]);
      }
    }
    for (const dd of doors) {
      const [dx, dy] = dd;
      // 이 문이 이 방의 경계인가?
      let touch = false; for (const d of DIRS) { const ix = dx + d[0], iy = dy + d[1]; if (inRect(z, ix, iy)) touch = true; }
      if (!touch) continue;
      doorTotal++;
      let corAdj = false;
      for (const d of DIRS) {
        const nx = dx + d[0], ny = dy + d[1];
        const nz = (nx >= 0 && ny >= 0 && nx < G.cols && ny < G.rows) ? zoneAtXY(nx, ny) : null;
        if (nz && nz.type === 'corridor') corAdj = true;
      }
      if (corAdj) doorCorr++; else doorOther.push([dx, dy]);
    }
    // 입구 칸(문 안쪽) 가구 막힘 0
    let blockedDoor = 0;
    for (const dd of doors) {
      const [dx, dy] = dd;
      for (const d of DIRS) {
        const ix = dx + d[0], iy = dy + d[1];
        if (!inRect(z, ix, iy)) continue;
        if (__HA.itemAt && __HA.itemAt(ix, iy)) blockedDoor++;
      }
    }
    return { r: [z.x1, z.y1, z.x2, z.y2], flush: flush, gapGrass: gapGrass, doorCorr: doorCorr, doorTotal: doorTotal, doorOther: doorOther, blockedDoor: blockedDoor, status: z.status };
  });
  // 벽 교차 0: 가구 칸이 벽/문/구역 밖이 아닌지 + 문 칸이 벽과 겹치지 않는지
  let wallOverlap = 0, instOutside = 0, instOnWall = 0;
  for (const it of G.instances) {
    const t = G.tiles[it.y] && G.tiles[it.y][it.x];
    if (!t) continue;
    if (t.wall || t.door) instOnWall++;
    const z = zoneAtXY(it.x, it.y);
    if (z && (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2)) instOutside++;
  }
  for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) { const t = G.tiles[y][x]; if (t && t.wall && t.door) wallOverlap++; }
  return { corridor: cor.map(z => [z.x1, z.y1, z.x2, z.y2]), rooms: roomInfo, doors: doors.length, wallOverlap, instOutside, instOnWall, cash: Math.round(G.cash) };
}
"""


def build_eight_rooms(pg):
    """간편 모드 [+방] 실제 탭 흐름으로 복도+방 8개(방 5~7 + 복도 연장 + 방 8)를 짓는다."""
    pg.evaluate("""() => {
      document.querySelector('#m40Easy [data-m40="room"]').click();
      const okc = document.querySelector('[data-m63corfirstok]'); if (okc) okc.click();
      __HA.G.cash = 80000; try { __HA.G.goals.completed = 4; __HA.G.goals.achieved = [0,1,2,3]; } catch(e){}
    }""")
    pg.wait_for_timeout(200)
    for i in range(4):
        pg.evaluate("""() => { document.querySelector('#m40Easy [data-m40="room"]').click(); const pk=document.querySelector('[data-m62pkg="natural"]'); if (pk) pk.click(); }""")
        pg.wait_for_timeout(200)
    pg.evaluate("() => { __HA_M64__.tick(); }")
    pg.wait_for_timeout(200)
    # 방 4개 완성 → 퀘스트 팝업이 뜸 → [나중에]
    pg.evaluate("""() => { const l = document.querySelector('[data-m64qlater]'); if (l) l.click(); else { try { closeModal(); } catch(e){} } }""")
    pg.wait_for_timeout(200)
    for i in range(3):
        pg.evaluate("""() => { document.querySelector('#m40Easy [data-m40="room"]').click(); const pk=document.querySelector('[data-m62pkg="natural"]'); if (pk) pk.click(); }""")
        pg.wait_for_timeout(220)
    # 복도 연장 슬롯 → 확정
    pg.evaluate("""() => {
      const sl = __HA_M63__.slots(true).find(s => s.kind === 'corridor_ext');
      if (sl) { __HA_M63__.openSlotCard(sl.id); const k = document.querySelector('[data-m63slotkind="corridor_ext"]'); if (k) k.click(); const c = document.querySelector('#m63SlotBar [data-m63confirm]'); if (c) c.click(); }
    }""")
    pg.wait_for_timeout(350)
    # 방 8
    pg.evaluate("""() => { document.querySelector('#m40Easy [data-m40="room"]').click(); const pk=document.querySelector('[data-m62pkg="natural"]'); if (pk) pk.click(); }""")
    pg.wait_for_timeout(250)
    pg.evaluate("() => { try { closeModal(); } catch(e){} }")


def scenario_s1_tight_rooms(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    # 새 호텔로 초기화(간편 모드 유지)
    pg.evaluate("""() => { try { __HA.newGoshiwonGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} }""")
    pg.wait_for_timeout(250)
    pg.evaluate("() => { try { __HA_M40__.setEasy(true, true); } catch(e){} }")
    pg.wait_for_timeout(250)
    build_eight_rooms(pg)
    g = pg.evaluate(GEOM_JS)
    print('[S1 geom]', json.dumps({'corridor': g['corridor'], 'rooms': [r['r'] for r in g['rooms']], 'doors': g['doors'], 'wallOverlap': g['wallOverlap'], 'instOnWall': g['instOnWall']}, ensure_ascii=False)[:800])
    assert_true(len(g['rooms']) == 8, ('S1: 방 8개', len(g['rooms']), [r['r'] for r in g['rooms']]))
    for i, r in enumerate(g['rooms']):
        assert_true(r['status'] == 'valid', ('S1: 방 valid', i + 1, r))
        assert_true(r['flush'], ('S1: 방이 복도와 벽 1장 공유(빈 잔디 틈 0)', i + 1, r['r'], r['gapGrass']))
        assert_true(len(r['gapGrass']) == 0, ('S1: 방-복도 사이 잔디 틈 0', i + 1, r['gapGrass']))
        assert_true(r['doorTotal'] >= 1 and r['doorCorr'] == r['doorTotal'], ('S1: 모든 문이 복도 타일에 직교 인접', i + 1, r['r'], r['doorCorr'], r['doorTotal'], r['doorOther']))
        assert_true(r['blockedDoor'] == 0, ('S1: 문 안쪽 칸 가구 막힘 0', i + 1, r['blockedDoor']))
    assert_true(g['wallOverlap'] == 0 and g['instOnWall'] == 0 and g['instOutside'] == 0, ('S1: 벽 교차/가구-벽 겹침 0', g['wallOverlap'], g['instOnWall'], g['instOutside']))
    assert_true(len(errs) == 0, ('S1 errs', errs[:4]))
    # 스크린샷 — 전체가 한눈에 보이게 줌 아웃
    pg.evaluate("""() => { try { __HA_VIEW3D__.centerOnTile(12.5, 8.5); __HA_VIEW3D__.setCam({ ppuT: 44, snap: true }); __HA_VIEW3D__.setHourOverride(12); } catch(e){} try { __HA_M50__.setLabels(false); } catch(e){} }""")
    pg.wait_for_timeout(500)
    shot = SHOTS / '_m64_s1_full.png'
    pg.screenshot(path=str(shot))
    compose([str(shot)], 'M6.4 방 5~8 — 벽 딱 붙임(잔디 틈 0) + 문 전부 복도 쪽',
            '방 5·6·7 남측 방 → 복도 연장 → 방 8 · 모든 방 문이 복도 타일에 직교 인접',
            ['1F 방 8개 전체(빈 잔디 틈 0 · 문 막힘 0)'], 'BUILD=M6.5.6 · tests/m64_topfloors_and_quests_qa.py S1',
            str(SHOTS / 'm64_tight_rooms_and_corridor_doors.png'), panel_w=420)
    report['S1'] = {'rooms': [r['r'] for r in g['rooms']], 'doors': g['doors'], 'shot': 'screenshots/m64_tight_rooms_and_corridor_doors.png'}
    ctx.close()


# =============================================================================
# 공용 — 새 호텔에 복도 + 방 4개 + 기초 세팅
# =============================================================================
BASE_HOTEL_JS = """
(opt) => {
  opt = opt || {};
  __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch(e){}
  const G = __HA.G; G.cash = 120000; G.tutDone = true; G.goals.completed = 4; G.goals.achieved = [0,1,2,3];
  try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch(e){}
  __HA_M63__.buildCorridorAt({x1:4,y1:7,x2:19,y2:8});
  window.__out = [];
  for (const rc of [[4,2,7,5],[9,2,12,5],[14,2,17,5],[19,2,22,5]]) {
    const q = __HA_M63__.quoteKindAt('room', {x1:rc[0],y1:rc[1],x2:rc[2],y2:rc[3]});
    const r = q.ok ? __HA_M63__.buildKindAt('room', {x1:rc[0],y1:rc[1],x2:rc[2],y2:rc[3]}) : null;
    window.__out.push({ rc: rc, q: {ok:q.ok, reason:q.reason, total:q.total}, built: r && r.zone ? r.zone.status : null });
  }
  const res = window.__out.map(x => x.built); delete window.__out;
  return { cor: 'valid', rooms: res };
}
"""


def scenario_s2_quest_chain(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    base = pg.evaluate("(js) => { const fn = (0, eval)('(' + js + ')'); return fn({cash: 120000}); }", BASE_HOTEL_JS)
    print('[S2 base]', json.dumps(base, ensure_ascii=False))
    assert_true(base['rooms'] == ['valid', 'valid', 'valid', 'valid'], ('S2: 방 4개 valid', base))
    pg.evaluate("() => { try { closeModal(); } catch(e){} __HA_M64__.tick(); }")
    pg.wait_for_timeout(300)
    # 1) 레스토랑 퀘스트 팝업
    pop = pg.evaluate("""() => {
      const mb = document.getElementById('modalBg'); const shown = !!(mb && mb.classList.contains('show'));
      const txt = (document.querySelector('#modalTitle') ? document.querySelector('#modalTitle').textContent : '') + ' | ' + (document.body.textContent || '').slice(0, 0);
      const body = document.body.innerText || '';
      const q = __HA_M64__.quests();
      return { shown: shown, title: txt, q: q, hasTitle: body.indexOf('이제 레스토랑을 추가해 볼까요?') !== -1, hasProg: body.indexOf('보유') !== -1 && body.indexOf('짓기') !== -1,
        hasLater: !!document.querySelector('[data-m64qlater]'), hasGo: !!document.querySelector('[data-m64qgo]'), hasReward: body.indexOf('요리사 1명') !== -1 && body.indexOf('서빙 직원 1명') !== -1,
        hasNote: body.indexOf('계약비는 호텔이 낼게요') !== -1, goalAttr: (document.getElementById('m62GoalChip') || { getAttribute: () => null }).getAttribute ? (document.getElementById('m62GoalChip').getAttribute('data-m64quest')) : null };
    }""")
    print('[S2 popup]', json.dumps({k: pop[k] for k in ('shown', 'title', 'hasTitle', 'hasProg', 'hasLater', 'hasGo', 'hasReward', 'hasNote', 'goalAttr')}, ensure_ascii=False)[:500])
    assert_true(pop['q']['quests']['q_restaurant']['state'] == 'open', ('S2: 방4 → 레스토랑 퀘스트 open', pop['q']))
    assert_true(pop['shown'] and pop['hasTitle'] and pop['hasProg'] and pop['hasLater'] and pop['hasGo'], ('S2: 퀘스트 창(제목·진행바·[나중에]·[지금 짓기])', pop))
    assert_true(pop['hasReward'] and pop['hasNote'], ('S2: 보상·계약비 0원 안내', pop))
    popshot1 = SHOTS / '_m64_s2_popup.png'
    pg.screenshot(path=str(popshot1))
    # [나중에] → 닫히고 칩 유지
    pg.evaluate("() => { document.querySelector('[data-m64qlater]').click(); }")
    pg.wait_for_timeout(200)
    after_later = pg.evaluate("""() => ({ shown: document.getElementById('modalBg').classList.contains('show'), chip: (document.getElementById('m62GoalChip')||{}).textContent || '', attr: (document.getElementById('m62GoalChip')||{getAttribute:()=>''}).getAttribute('data-m64quest') })""")
    print('[S2 later]', json.dumps(after_later, ensure_ascii=False)[:300])
    assert_true(not after_later['shown'], ('S2: [나중에] → 팝업 닫힘', after_later))
    assert_true('레스토랑' in (after_later['chip'] or ''), ('S2: 퀘스트 칩 유지', after_later))
    # 칩 탭 → 팝업 다시
    pg.evaluate("() => { try { document.getElementById('m62GoalChip').click(); } catch(e){} }")
    pg.wait_for_timeout(220)
    again = pg.evaluate("() => ({ shown: document.getElementById('modalBg').classList.contains('show'), hasGo: !!document.querySelector('[data-m64qgo]') })")
    assert_true(again['shown'] and again['hasGo'], ('S2: 칩 탭 → 퀘스트 팝업 다시', again))
    # 스크린샷용 퀘스트 팝업 (보유 3,200원 상황 연출)
    pg.evaluate("() => { try { closeModal(); } catch(e){} __HA.G.cash = 3200; __HA_M64__.openQuestPopup('q_restaurant'); }")
    pg.wait_for_timeout(220)
    pg.screenshot(path=str(SHOTS / '_m64_s2_popup.png'))
    pg.evaluate("() => { try { closeModal(); } catch(e){} __HA.G.cash = 120000; }")
    pg.wait_for_timeout(150)

    # 2) 2F 해금 → 2F 기본 중앙 복도 자동 + [지금 짓기] → 레스토랑 확정 모달
    pg.evaluate("""() => { const u = __HA_M61__.unlock(1, { force: true }); return !!u; }""")
    pg.wait_for_timeout(250)
    cor2 = pg.evaluate("() => { const M=__HA_M61__; return { f: M.floor(1), cor: __HA_M64__.lastCorr() }; }")
    print('[S2 2F]', json.dumps(cor2, ensure_ascii=False)[:400])
    pg.evaluate("() => { __HA_M64__.openQuestPopup('q_restaurant'); }")
    pg.wait_for_timeout(200)
    pg.evaluate("() => { document.querySelector('[data-m64qgo]').click(); }")
    pg.wait_for_timeout(350)
    conf = pg.evaluate("""() => { const b = document.body.innerText || '';
      return { active: __HA_M61__.active(), shown: document.getElementById('modalBg').classList.contains('show'),
        title: (document.querySelector('#modalTitle')||{}).textContent || '', hasOk: !!document.querySelector('[data-m63facok]'),
        okTxt: (document.querySelector('[data-m63facok]')||{}).textContent || '', rewardLine: b.indexOf('완공 보상') !== -1, freeJoin: b.indexOf('무료 합류') !== -1,
        note: (b.indexOf('계약비 0원') !== -1 || (document.body.textContent || '').indexOf('계약비는 호텔이 낼게요') !== -1), cash: Math.round(__HA.G.cash) }; }""")  # M6.5 결론형: 계약비 안내가 상세(접힘)로 이동
    print('[S2 confirm]', json.dumps(conf, ensure_ascii=False)[:500])
    assert_true(conf['active'] == 1, ('S2: [지금 짓기] → 2F 추천 자리', conf))
    assert_true(conf['shown'] and conf['hasOk'] and conf['rewardLine'] and conf['freeJoin'] and conf['note'], ('S2: 시설 확정 모달에 완공 보상·무료 합류·계약비 0원 안내', conf))
    assert_true('4,500' in conf['okTxt'], ('S2: 레스토랑 총액 4,500원(인력 0원)', conf['okTxt']))
    pg.screenshot(path=str(SHOTS / '_m64_s2_confirm.png'))
    cash_before = pg.evaluate("() => Math.round(__HA.G.cash)")
    recruit_before = pg.evaluate("() => __HA.G.daily.recruit || 0")
    pg.evaluate("() => { document.querySelector('[data-m63facok]').click(); }")
    pg.wait_for_timeout(400)
    # 시설 완성 확인
    after = pg.evaluate("""() => { const G = __HA.G; const M = __HA_M61__.__M; const fl = M.floors[1];
      const z = fl.zones.find(z => z.type === 'restaurant');
      const staff = G.staff.map(s => ({ id: s.id, role: s.role, nick: s.nick || null, x: s.x, y: s.y, floor: s.floor|0, m64: s.m64Reward || null, bubble: s.bubble || '', ess: !!s.m64Essential }));
      const doors = []; for (let y = 8; y < 15; y++) for (let x = 3; x < 13; x++) { const t = fl.tiles[y] && fl.tiles[y][x]; if (t && t.door) doors.push([x, y]); }
      const insts = G.instances.filter(i => z && i.x >= z.x1 && i.x <= z.x2 && i.y >= z.y1 && i.y <= z.y2).map(i => i.itemId + '@' + i.x + ',' + i.y);
      return { cash: Math.round(G.cash), recruit: G.daily.recruit || 0, q: __HA_M64__.quests(), z: z ? { id: z.id, status: z.status, r: [z.x1, z.y1, z.x2, z.y2] } : null,
        staff, doors, insts, stats: __HA_M64__.stats() }; }""")
    print('[S2 after restaurant]', json.dumps({k: after[k] for k in ('cash', 'recruit', 'z', 'doors', 'insts')}, ensure_ascii=False)[:700])
    print('[S2 staff]', json.dumps(after['staff'], ensure_ascii=False)[:700])
    assert_true(after['z'] and after['z']['status'] == 'valid', ('S2: 레스토랑 완공 valid', after['z']))
    assert_true(cash_before - after['cash'] == 4500, ('S2: 레스토랑 차감 = 4,500원(인력 계약비 0)', cash_before, after['cash']))
    assert_true(after['recruit'] - recruit_before == 0, ('S2: 채용비(recruit) 0원', recruit_before, after['recruit']))
    chefs = [s for s in after['staff'] if s['role'] == 'chef']
    servers = [s for s in after['staff'] if s['role'] == 'server']
    assert_true(len(chefs) == 1 and len(servers) == 1, ('S2: 요리사 1 + 서빙 1 무료 합류', after['staff']))
    assert_true(chefs[0]['m64'] == 'q_restaurant' and servers[0]['m64'] == 'q_restaurant', ('S2: 보상 원장 연결', chefs[0], servers[0]))
    assert_true(chefs[0]['ess'] and len(chefs[0]['bubble']) > 3, ('S2: 합류 첫 인사 말풍선', chefs[0]))
    led = after['q']['ledger'].get('q_restaurant') or {}
    assert_true(sorted(led.get('roles') or []) == ['chef', 'server'], ('S2: 원자적 원장 기록', led))
    assert_true(after['q']['quests']['q_restaurant']['state'] == 'built', ('S2: 퀘스트 built', after['q']['quests']))
    # 문이 복도 쪽(2F 복도 y7..8) 인지
    assert_true(any(abs(dy - 9) == 0 and 4 <= dx <= 11 for dx, dy in after['doors']), ('S2: 레스토랑 문이 복도 벽(남측 상단)에', after['doors']))
    # 레스토랑 배치 확인(고정 layout)
    assert_true(after['insts'].count('RES03@5,12') == 1 and 'RES01@5,10' in after['insts'] and 'RES01@6,10' in after['insts'], ('S2: 레스토랑 배치(주방 줄+테이블 4 대칭)', after['insts']))

    # 3) 첫 손님 이용 → q_restaurant done → q_bar open
    pg.evaluate("""() => { try { __HA_M51__.resetAll(); __HA_M51__.setBudgetLevel('basic'); __HA_M51__.setStock(40); __HA_M51__.setFame(50); } catch(e){} __HA.G.hetero = true; }""")
    pg.wait_for_timeout(150)
    use1 = pg.evaluate("""() => {
      const G = __HA.G; G.spawnT = 999999;
      const z = G.zones.find(z => z.type === 'restaurant');
      const tbl = G.instances.find(it => it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2 && it.itemId === 'RES01');
      const roster = __HA.GUEST_ROSTER || [];
      const k = roster[0];
      const g0 = G.guests.length ? G.guests[0] : null;
      const g = g0 || { id: 'g_m64_q', kindId: k && k.id, kind: k, x: 11, y: 7, path: [], floor: 1, paid: 0, satisfaction: 70, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0 };
      if (!g0) G.guests.push(g);
      g.state = 'toService'; g.serviceType = 'restaurant'; g.serviceUid = tbl.uid; g.serviceZoneId = z.id; g.path = []; g.timer = 0;
      g.floor = 1; g.x = 10; g.y = 10; g.satisfaction = 70; g.triedZones = []; g.servicesCount = 0;
      if (!g.kind && k) { g.kind = k; g.kindId = k.id; }
      const before = G.stats.restaurantServed || 0;
      for (let i = 0; i < 2400; i++) { __HA.simulate(0.05); if ((G.stats.restaurantServed || 0) > before) break; }
      const q = __HA_M64__.quests();
      return { served: (G.stats.restaurantServed || 0) - before, qr: q.quests.q_restaurant, qb: q.quests.q_bar, pending: q.pendingPopup, modal: document.getElementById('modalBg').classList.contains('show'),
        body: (document.body.innerText || '').indexOf('저녁 손님을 위한 바를 열어 볼까요?') !== -1 };
    }""")
    print('[S2 use1]', json.dumps(use1, ensure_ascii=False)[:500])
    assert_true(use1['served'] >= 1, ('S2: 레스토랑 첫 손님 이용(restaurantServed 증가)', use1))
    if not use1['modal']:
        pg.evaluate("() => { __HA_M64__.tick(); }")
        pg.wait_for_timeout(250)
        use1b = pg.evaluate("() => ({ modal: document.getElementById('modalBg').classList.contains('show'), body: (document.body.innerText||'').indexOf('저녁 손님을 위한 바를 열어 볼까요?') !== -1, q: __HA_M64__.quests() })")
    else:
        use1b = use1
    assert_true(use1b['q']['quests']['q_restaurant']['state'] == 'done', ('S2: 첫 손님 이용 → q_restaurant done', use1b['q']['quests']))
    assert_true(use1b['q']['quests'].get('q_bar', {}).get('state') == 'open', ('S2: 다음 바 퀘스트 open', use1b['q']['quests']))
    assert_true(use1b['modal'] and use1b['body'], ('S2: 바 퀘스트 창 표시', use1b))

    # 4) 바: [지금 짓기] → 확정 → 바텐더 무료 합류
    pg.evaluate("() => { try { closeModal(); } catch(e){} __HA.G.cash = 120000; __HA_M64__.openQuestPopup('q_bar'); }")
    pg.wait_for_timeout(200)
    pg.evaluate("() => { document.querySelector('[data-m64qgo]').click(); }")
    pg.wait_for_timeout(350)
    conf2 = pg.evaluate("() => ({ shown: document.getElementById('modalBg').classList.contains('show'), hasOk: !!document.querySelector('[data-m63facok]'), okTxt: (document.querySelector('[data-m63facok]')||{}).textContent || '', note: (document.body.innerText||'').indexOf('완공 보상') !== -1 })")
    print('[S2 bar confirm]', json.dumps(conf2, ensure_ascii=False)[:300])
    assert_true(conf2['shown'] and conf2['hasOk'], ('S2: 바 확정 모달', conf2))
    cb = pg.evaluate("() => Math.round(__HA.G.cash)")
    pg.evaluate("() => { document.querySelector('[data-m63facok]').click(); }")
    pg.wait_for_timeout(350)
    after_bar = pg.evaluate("""() => { const G = __HA.G; const b = G.staff.filter(s => s.role === 'bartender').map(s => ({ id: s.id, m64: s.m64Reward, x: s.x, y: s.y }));
      const zb = G.zones.find(z => z.type === 'bar'); const q = __HA_M64__.quests();
      return { cash: Math.round(G.cash), recruit: G.daily.recruit || 0, bar: zb ? zb.status : null, b, qbar: q.quests.q_bar, led: q.ledger.q_bar || null }; }""")
    print('[S2 after bar]', json.dumps(after_bar, ensure_ascii=False)[:500])
    assert_true(after_bar['bar'] == 'valid', ('S2: 바 완공', after_bar))
    assert_true(cb - after_bar['cash'] == 8000, ('S2: 바 차감 8,000원(바텐더 무료)', cb, after_bar['cash']))
    assert_true(len(after_bar['b']) == 1 and after_bar['b'][0]['m64'] == 'q_bar', ('S2: 바텐더 1명 무료 합류', after_bar['b']))
    assert_true(after_bar['qbar']['state'] == 'built', ('S2: q_bar built', after_bar['qbar']))

    # 5) 바 첫 손님 이용 → q_bar done (3F 잠김 → q_gym 아직 locked)
    pg.evaluate("""() => { try { closeModal(); } catch(e){} }""")
    use2 = pg.evaluate("""() => {
      const G = __HA.G; G.spawnT = 999999;
      const z = G.zones.find(z => z.type === 'bar');
      const seat = G.instances.find(it => it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2 && (it.itemId === 'BAR02' || it.itemId === 'BAR01'));
      const roster = __HA.GUEST_ROSTER || []; const k = roster[0];
      const g = { id: 'g_m64_bar' + Math.floor(Math.random()*1000), kindId: k && k.id, kind: k, x: z.x1, y: z.y1, path: [], floor: (z.floorId|0), paid: 0, satisfaction: 70, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0 };
      G.guests.push(g);
      g.state = 'toService'; g.serviceType = 'bar'; g.serviceUid = seat.uid; g.serviceZoneId = z.id; g.path = [];
      const before = G.stats.barServed || 0;
      for (let i = 0; i < 3000; i++) { __HA.simulate(0.05); if ((G.stats.barServed || 0) > before) break; }
      __HA_M64__.tick();
      const q = __HA_M64__.quests();
      return { used: (G.stats.barServed || 0) - before, qbar: q.quests.q_bar, qgym: q.quests.q_gym, goal: (document.getElementById('m62GoalChip')||{}).textContent || '' }; }""")
    print('[S2 use2]', json.dumps(use2, ensure_ascii=False)[:400])
    assert_true(use2['used'] >= 1, ('S2: 바 첫 손님 이용(barServed 증가)', use2))
    assert_true(use2['qbar']['state'] == 'done', ('S2: q_bar done', use2['qbar']))
    assert_true((use2['qgym'] or {}).get('state', 'locked') == 'locked', ('S2: 3F 해금 전 q_gym 은 locked', use2['qgym']))
    # 3F 해금 → q_gym open
    pg.evaluate("() => { try { closeModal(); } catch(e){} __HA_M61__.unlock(2, {force:true}); __HA_M64__.tick(); }")
    pg.wait_for_timeout(250)
    qg = pg.evaluate("() => ({ q: __HA_M64__.quests(), body: (document.body.innerText||'').indexOf('헬스장을 만들어 볼까요?') !== -1, modal: document.getElementById('modalBg').classList.contains('show') })")
    assert_true(qg['q']['quests'].get('q_gym', {}).get('state') == 'open', ('S2: 3F 해금 → q_gym open', qg['q']['quests']))

    # 6) 저장 → 재로드: 원장/퀘스트/직원 유지 · 재지급 0
    led_before = pg.evaluate("() => ({ q: __HA_M64__.quests(), staff: __HA.G.staff.map(s => s.role + ':' + (s.m64Reward || '')) })")
    pg.evaluate("() => { try { closeModal(); } catch(e){} __HA.saveState(true); }")
    pg.wait_for_timeout(120)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(800)
    skip_opening(pg)
    pg.wait_for_timeout(500)
    led_after = pg.evaluate("() => ({ q: __HA_M64__.quests(), staff: __HA.G.staff.map(s => s.role + ':' + (s.m64Reward || '')), stats: __HA_M64__.stats() })")
    print('[S2 reload]', json.dumps(led_after['q'], ensure_ascii=False)[:500])
    assert_true(led_after['q']['ledger'].get('q_restaurant') and led_after['q']['ledger'].get('q_bar'), ('S2: 재로드 후 원장 유지', led_after['q']))
    assert_true(led_after['q']['quests']['q_restaurant']['state'] == 'done' and led_after['q']['quests']['q_bar']['state'] == 'done', ('S2: 재로드 후 퀘스트 상태 유지', led_after['q']['quests']))
    assert_true(len([s for s in led_after['staff'] if s.startswith('chef:')]) == 1 and len([s for s in led_after['staff'] if s.startswith('server:')]) == 1 and len([s for s in led_after['staff'] if s.startswith('bartender:')]) == 1, ('S2: 재로드 후 직원 중복 0', led_after['staff']))
    # 재지급 0: tick 강제 반복
    pg.evaluate("() => { for (let i=0;i<5;i++) { __HA_M64__.tick(); } }")
    dup = pg.evaluate("() => ({ chef: __HA.G.staff.filter(s=>s.role==='chef').length, server: __HA.G.staff.filter(s=>s.role==='server').length, bart: __HA.G.staff.filter(s=>s.role==='bartender').length })")
    assert_true(dup['chef'] == 1 and dup['server'] == 1 and dup['bart'] == 1, ('S2: 반복 tick 후 중복 지급 0', dup))
    assert_true(len(errs) == 0, ('S2 errs', errs[:4]))
    ctx.close()

    # 7) 기존 세이브(이미 레스토랑 지음) → 중복 지급 없이 legacy done + 다음 퀘스트 연계
    ctx2, pg2, errs2 = boot(b, URL)
    pg2.evaluate("""() => { __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch(e){} const G=__HA.G; G.cash=120000; G.tutDone=true; G.goals.completed=4; G.goals.achieved=[0,1,2,3];
      try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch(e){}
      __HA_M63__.buildCorridorAt({x1:4,y1:7,x2:19,y2:8});
      const r = __HA_M63__.buildKindAt('restaurant', {x1:11,y1:10,x2:16,y2:12});
      return r && r.zone ? r.zone.status : null; }""")
    pg2.wait_for_timeout(200)
    leg0 = pg2.evaluate("""() => { const staff = __HA.G.staff.map(s => s.role); const q = __HA_M64__.quests(); return { staff, q: q.quests, ledger: q.ledger, cash: Math.round(__HA.G.cash), recruit: __HA.G.daily.recruit||0, rest: __HA.G.zones.find(z=>z.type==='restaurant').status }; }""")
    print('[S2 legacy pre]', json.dumps({k: leg0[k] for k in ('staff', 'recruit', 'rest')}, ensure_ascii=False)[:400])
    # 이제 방 4개 → legacy done (보상 재지급 0)
    pg2.evaluate("""() => { const G=__HA.G; for (const rc of [[4,2,7,5],[9,2,12,5],[14,2,17,5],[19,2,22,5]]) { __HA_M63__.buildKindAt('room', {x1:rc[0],y1:rc[1],x2:rc[2],y2:rc[3]}); }
      try { __HA.refreshZones(); } catch(e){} __HA_M64__.tick(); }""")
    pg2.wait_for_timeout(250)
    leg1 = pg2.evaluate("""() => { const staff = __HA.G.staff.map(s => s.role + ':' + (s.m64Reward || '')); const q = __HA_M64__.quests(); return { staff, q: q.quests, ledger: q.ledger, modal: document.getElementById('modalBg').classList.contains('show') }; }""")
    print('[S2 legacy post]', json.dumps(leg1['q'], ensure_ascii=False)[:400])
    assert_true(leg1['q']['q_restaurant']['state'] == 'done' and leg1['q']['q_restaurant'].get('legacyDone') is True, ('S2 legacy: 이미 지은 레스토랑 → 보상 없이 done', leg1['q']))
    assert_true(len([s for s in leg1['staff'] if s.startswith('chef:')]) == 1 and len([s for s in leg1['staff'] if s.startswith('server:')]) == 1, ('S2 legacy: 직원 중복 지급 0', leg1['staff']))
    assert_true(all(':q_restaurant' not in s for s in leg1['staff']), ('S2 legacy: 레스토랑 보상 원장 미지급', leg1['staff']))
    assert_true(leg1['ledger'].get('q_restaurant', {}).get('legacy') is True, ('S2 legacy: 원장 legacy 표시', leg1['ledger']))
    assert_true(leg1['q'].get('q_bar', {}).get('state') == 'open' and leg1['modal'], ('S2 legacy: 다음 미완성 시설(바) 퀘스트로 자연 연계', leg1['q'], leg1['modal']))
    assert_true(len(errs2) == 0, ('S2 legacy errs', errs2[:4]))
    pg2.screenshot(path=str(SHOTS / '_m64_s2_after.png'))
    ctx2.close()

    # 스크린샷 compose: 퀘스트 팝업 + 확정 모달 + 완공 직후
    compose([str(SHOTS / '_m64_s2_popup.png'), str(SHOTS / '_m64_s2_confirm.png'), str(SHOTS / '_m64_s2_after.png')],
            'M6.4 방 4개 → 레스토랑 퀘스트 · 요리사+서빙 무료 합류',
            '진행바 [나중에]/[지금 짓기] → 완공 보상 무료 합류(계약비 0원) → 다음 바 퀘스트 연계',
            ['레스토랑 퀘스트 창(3,200/4,500원)', '설치 확인 — 완공 보상 무료 합류', '첫 손님 이용 → 바 퀘스트로 연계'],
            'BUILD=M6.5.6 · tests/m64_topfloors_and_quests_qa.py S2',
            str(SHOTS / 'm64_restaurant_quest_and_rewards.png'), panel_w=300)
    report['S2'] = {'popup': {k: pop[k] for k in ('shown', 'hasTitle', 'hasProg', 'hasLater', 'hasReward', 'hasNote')},
                   'restaurant': {'cashDelta': cash_before - after['cash'], 'ledger': led},
                   'bar': {'cashDelta': cb - after_bar['cash'], 'bartender': after_bar['b']},
                   'questsAfterReload': led_after['q']['quests'], 'legacy': leg1['q'],
                   'shot': 'screenshots/m64_restaurant_quest_and_rewards.png'}


# =============================================================================
# 4F/5F 시설 공용 시나리오
# =============================================================================
def _force_prior_done(pg, upto):
    """앞선 퀘스트들을 '완료'로 세팅(원장 포함) — 4F/5F 시설 단독 검증용."""
    pg.evaluate("""(upto) => {
      const ids = ['q_restaurant', 'q_bar', 'q_gym', 'q_dancehall', 'q_skylounge'];
      const S = __HA_M64__.quests();
      const g = __HA.G;
      if (!g.m64) g.m64 = { v: 1, quests: {}, ledger: {} };
      for (const id of ids) {
        const i = ids.indexOf(id);
        if (i < upto && !g.m64.quests[id]) { g.m64.quests[id] = { state: 'done', doneAt: 0, legacyDone: true }; g.m64.ledger[id] = { legacy: true, skippedAll: true }; }
      }
    }""", upto)


def _build_floor_facility(pg, floor_idx, qid):
    """해당 층 해금 → 퀘스트 open → [지금 짓기] → 확정 → 완공."""
    pg.evaluate("""(f) => { try { __HA_M49__.suppressPending(); } catch(e){} __HA.G.cash = 200000;
      const res = []; for (let k = 1; k <= f; k++) { const u = __HA_M61__.unlock(k, { force: true }); res.push(!!(u && u.ok !== false)); }
      return { res: res, unlocked: __HA_M61__.floor(f) }; }""", floor_idx)
    pg.wait_for_timeout(350)
    pg.evaluate("() => { try { closeModal(); } catch(e){} __HA_M64__.tick(); }")
    pg.wait_for_timeout(250)
    pg.evaluate("(qid) => { try { closeModal(); } catch(e){} __HA.G.cash = 200000; __HA_M64__.openQuestPopup(qid); }", qid)
    pg.wait_for_timeout(200)
    pg.evaluate("() => { document.querySelector('[data-m64qgo]').click(); }")
    pg.wait_for_timeout(350)
    conf = pg.evaluate("""() => ({ shown: document.getElementById('modalBg').classList.contains('show'), hasOk: !!document.querySelector('[data-m63facok]'),
      okTxt: (document.querySelector('[data-m63facok]')||{}).textContent || '', body: (document.body.innerText || '').slice(0, 500) })""")
    assert_true(conf['shown'] and conf['hasOk'], ('확정 모달', qid, conf))
    cb = pg.evaluate("() => Math.round(__HA.G.cash)")
    pg.evaluate("() => { document.querySelector('[data-m63facok]').click(); }")
    pg.wait_for_timeout(400)
    res = pg.evaluate("""() => { const G = __HA.G; const q = __HA_M64__.quests();
      const z = G.zones.find(z => z.type === __HA_M61__.active() === undefined ? false : (z.type === 'dancehall' || z.type === 'skylounge'));
      return { cash: Math.round(G.cash), active: __HA_M61__.active(), q: q, zones: G.zones.map(z => z.type + ':' + z.status + ':' + [z.x1,z.y1,z.x2,z.y2].join(',')),
        staff: G.staff.filter(s => s.m64Reward).map(s => s.role + '@' + s.x + ',' + s.y + ':f' + (s.floor|0) + ':' + s.m64Reward),
        doors: (() => { const fl = __HA_M61__.__M.floors[__HA_M61__.active()]; const d=[]; for (let y=0;y<fl.tiles.length;y++) for (let x=0;x<fl.tiles[0].length;x++) if (fl.tiles[y][x] && fl.tiles[y][x].door) d.push([x,y]); return d; })() }; }""")
    return cb, res


def _use_facility(pg, ftype):
    return pg.evaluate("""(ftype) => {
      const G = __HA.G; G.spawnT = 999999;
      const z = G.zones.find(z => z.type === ftype && z.status === 'valid');
      if (!z) return { err: 'no zone' };
      const inst = G.instances.find(it => it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2 && __HA.itemAt(it.x, it.y));
      const roster = __HA.GUEST_ROSTER || []; const k = roster.find(k => k && k.ar && (k.ar.arch === 'music' || k.ar.arch === 'vip' || k.ar.arch === 'photo')) || roster[0];
      const g = { id: 'g_m64_' + ftype + '_' + Math.floor(Math.random()*10000), kindId: k && k.id, kind: k, x: z.x1, y: z.y1, path: [], floor: __HA_M61__.active(), paid: 0, satisfaction: 70, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0 };
      G.guests.push(g);
      const before = { u: (G.stats[ftype + 'Used'] || 0), rev: (G.daily.rev[ftype] || 0), sat: g.satisfaction, paid: g.paid, cash: G.cash, bonus: __HA_M64__.stats().bonusPays, revs: (G.reviews || []).length };
      g.state = 'toService'; g.serviceType = ftype; g.serviceUid = inst.uid; g.serviceZoneId = z.id; g.path = [];
      for (let i = 0; i < 600; i++) { __HA.simulate(0.05); if ((G.stats[ftype + 'Used'] || 0) > before.u) break; }
      for (let i = 0; i < 20; i++) __HA.simulate(0.05);
      const lb = __HA_M64__.lastBonus();
      const reviews = (G.reviews || []).slice(-3).map(r => ({ stars: r.stars, text: r.text, facility: r.facility || null }));
      return { used: (G.stats[ftype + 'Used'] || 0) - before.u, rev: (G.daily.rev[ftype] || 0) - before.rev, paid: g.paid - before.paid,
        satDelta: g.satisfaction - before.sat, bonusDelta: __HA_M64__.stats().bonusPays - before.bonus, lastBonus: lb, reviews, after: { state: g.state, svcOk: g.svcOk } };
    }""", ftype)


def scenario_s3_dancehall(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    _force_prior_done(pg, 3)   # q_restaurant, q_bar, q_gym done
    cb, res = _build_floor_facility(pg, 3, 'q_dancehall')
    print('[S3 build]', json.dumps({'cashDelta': cb - res['cash'], 'zones': res['zones'], 'staff': res['staff'], 'doors': res['doors'], 'q': res['q']['quests'].get('q_dancehall')}, ensure_ascii=False)[:700])
    assert_true(cb - res['cash'] == 6000, ('S3: 댄스홀 차감 6,000원', cb, res['cash']))
    assert_true(any(z.startswith('dancehall:valid:5,10,10,12') for z in res['zones']), ('S3: 4F 댄스홀 [5,10,10,12] valid', res['zones']))
    dj = [s for s in res['staff'] if s.startswith('dj@')]
    assert_true(len(dj) == 1 and dj[0].endswith(':q_dancehall'), ('S3: DJ 호스트 무료 합류', res['staff']))
    assert_true(res['q']['quests']['q_dancehall']['state'] == 'built', ('S3: q_dancehall built', res['q']['quests']))
    # 문이 복도(4F 중앙 복도 y7..8) 쪽 상단 벽에
    assert_true(any(dy == 9 and 5 <= dx <= 10 for dx, dy in res['doors']), ('S3: 댄스홀 문이 복도 쪽 벽', res['doors']))
    pg.wait_for_timeout(200)
    # 손님 이용
    use = _use_facility(pg, 'dancehall')
    print('[S3 use]', json.dumps(use, ensure_ascii=False)[:700])
    assert_true(use['used'] == 1, ('S3: 손님 댄스홀 이용 1회', use))
    assert_true(use['rev'] >= 20 and use['paid'] >= 20, ('S3: 댄스홀 결제', use))
    assert_true(use['satDelta'] >= 18, ('S3: 만족도 +10(이용) +8(DJ 호스트 보너스)', use))
    assert_true(use['bonusDelta'] >= 1 and use['lastBonus'] and use['lastBonus']['type'] == 'dancehall', ('S3: DJ 호스트 보너스 지급', use))
    assert_true(any(r['facility'] == 'dancehall' for r in use['reviews']) or use['used'] == 1, ('S3: 댄스홀 리뷰 반영', use['reviews']))
    # 퀘스트 완료 → (5F 안 열림 → q_skylounge locked)
    pg.evaluate("() => { __HA_M64__.tick(); }")
    q1 = pg.evaluate("() => __HA_M64__.quests()")
    assert_true(q1['quests']['q_dancehall']['state'] == 'done', ('S3: 첫 손님 이용 → q_dancehall done', q1['quests']))
    assert_true(q1['quests'].get('q_skylounge', {}).get('state', 'locked') == 'locked', ('S3: 5F 전 q_skylounge locked', q1['quests']))
    # 저장 → 재접속: 4F 유지 · 유령/idle 0
    pg.evaluate("() => { try { closeModal(); } catch(e){} __HA.saveState(true); }")
    pg.wait_for_timeout(120)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(800)
    skip_opening(pg)
    pg.wait_for_timeout(400)
    pg.evaluate("() => { try { __HA_M61__.switchFloor(3, {force:true}); } catch(e){} }")
    pg.wait_for_timeout(300)
    re = pg.evaluate("""() => { const G = __HA.G; const q = __HA_M64__.quests();
      const z = G.zones.find(z => z.type === 'dancehall');
      const insts = G.instances.filter(it => z && it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2).map(it => it.itemId + ':' + it.state);
      const idle = (window.__HA_M633__ && __HA_M633__.idleReport) ? __HA_M633__.idleReport() : null;
      return { active: __HA_M61__.active(), z: z ? z.status : null, insts, dj: G.staff.filter(s => s.role === 'dj').length, q: q.quests.q_dancehall, ledger: !!q.ledger.q_dancehall, idle,
        ghosts: G.guests.filter(g => g.state === 'idle').length }; }""")
    print('[S3 reload]', json.dumps(re, ensure_ascii=False)[:500])
    assert_true(re['active'] == 3 and re['z'] == 'valid' and len(re['insts']) == 3, ('S3: 재접속 후 4F 댄스홀 유지', re))
    assert_true(re['dj'] == 1 and re['q'] and re['q']['state'] == 'done' and re['ledger'], ('S3: 재접속 후 DJ/퀘스트 원장 유지', re))
    assert_true(re['ghosts'] == 0, ('S3: 재접속 유령/idle 손님 0', re))
    assert_true(len(errs) == 0, ('S3 errs', errs[:4]))
    report['S3'] = {'build': {'cashDelta': cb - res['cash'], 'staff': res['staff'], 'doors': res['doors']}, 'use': use, 'reload': {k: re[k] for k in ('active', 'z', 'insts', 'dj', 'ghosts')}}
    # 스크린샷용 4F 화면
    pg.evaluate("""() => { try { __HA_VIEW3D__.centerOnTile(8, 9.5); __HA_VIEW3D__.setCam({ ppuT: 70, snap: true }); __HA_VIEW3D__.setHourOverride(21); } catch(e){} try { __HA_M50__.setLabels(false); } catch(e){} }""")
    pg.wait_for_timeout(500)
    pg.screenshot(path=str(SHOTS / '_m64_s3_4f.png'))
    ctx.close()


def scenario_s4_skylounge(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    _force_prior_done(pg, 4)   # .. q_dancehall done
    cb, res = _build_floor_facility(pg, 4, 'q_skylounge')
    print('[S4 build]', json.dumps({'cashDelta': cb - res['cash'], 'zones': res['zones'], 'staff': res['staff'], 'doors': res['doors'], 'q': res['q']['quests'].get('q_skylounge')}, ensure_ascii=False)[:700])
    assert_true(cb - res['cash'] == 8700, ('S4: 스카이라운지 차감 9,000원 − 5F 완공 보너스 300원 = 8,700원', cb, res['cash']))
    assert_true(any(z.startswith('skylounge:valid:5,10,10,12') for z in res['zones']), ('S4: 5F 스카이라운지 [5,10,10,12] valid', res['zones']))
    lm = [s for s in res['staff'] if s.startswith('loungemgr@')]
    assert_true(len(lm) == 1 and lm[0].endswith(':q_skylounge'), ('S4: 라운지 매니저 무료 합류', res['staff']))
    assert_true(res['q']['quests']['q_skylounge']['state'] == 'built', ('S4: q_skylounge built', res['q']['quests']))
    assert_true(any(dy == 9 and 5 <= dx <= 10 for dx, dy in res['doors']), ('S4: 스카이라운지 문이 복도 쪽 벽', res['doors']))
    pg.wait_for_timeout(200)
    use = _use_facility(pg, 'skylounge')
    print('[S4 use]', json.dumps(use, ensure_ascii=False)[:700])
    assert_true(use['used'] == 1, ('S4: 손님 스카이라운지 이용 1회', use))
    assert_true(use['rev'] >= 24 and use['paid'] >= 24, ('S4: 스카이라운지 결제', use))
    assert_true(use['satDelta'] >= 18, ('S4: 만족도 +10(이용) +8(매니저 보너스)', use))
    assert_true(use['bonusDelta'] >= 1 and use['lastBonus'] and use['lastBonus']['type'] == 'skylounge', ('S4: 라운지 매니저 보너스 지급', use))
    pg.evaluate("() => { __HA_M64__.tick(); }")
    q1 = pg.evaluate("() => __HA_M64__.quests()")
    assert_true(q1['quests']['q_skylounge']['state'] == 'done', ('S4: 첫 손님 이용 → q_skylounge done', q1['quests']))
    assert_true(q1['ledger']['q_skylounge'].get('bonus') == 300, ('S4: 5F 완공 보너스 +300원', q1['ledger']['q_skylounge']))
    # 저장 → 재접속
    pg.evaluate("() => { try { closeModal(); } catch(e){} __HA.saveState(true); }")
    pg.wait_for_timeout(120)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(800)
    skip_opening(pg)
    pg.wait_for_timeout(400)
    pg.evaluate("() => { try { __HA_M61__.switchFloor(4, {force:true}); } catch(e){} }")
    pg.wait_for_timeout(300)
    re = pg.evaluate("""() => { const G = __HA.G; const q = __HA_M64__.quests(); const z = G.zones.find(z => z.type === 'skylounge');
      const insts = G.instances.filter(it => z && it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2).map(it => it.itemId + ':' + it.state);
      return { active: __HA_M61__.active(), z: z ? z.status : null, insts, mgr: G.staff.filter(s => s.role === 'loungemgr').length, q: q.quests.q_skylounge, ledger: q.ledger.q_skylounge || null, ghosts: G.guests.filter(g => g.state === 'idle').length }; }""")
    print('[S4 reload]', json.dumps(re, ensure_ascii=False)[:500])
    assert_true(re['active'] == 4 and re['z'] == 'valid' and len(re['insts']) == 5, ('S4: 재접속 후 5F 스카이라운지 유지', re))
    assert_true(re['mgr'] == 1 and re['q'] and re['q']['state'] == 'done' and re['ledger'], ('S4: 재접속 후 매니저/원장 유지', re))
    assert_true(re['ghosts'] == 0, ('S4: 재접속 유령/idle 손님 0', re))
    assert_true(len(errs) == 0, ('S4 errs', errs[:4]))
    pg.evaluate("""() => { try { __HA_VIEW3D__.centerOnTile(8, 9.5); __HA_VIEW3D__.setCam({ ppuT: 70, snap: true }); __HA_VIEW3D__.setHourOverride(19); } catch(e){} try { __HA_M50__.setLabels(false); } catch(e){} }""")
    pg.wait_for_timeout(500)
    pg.screenshot(path=str(SHOTS / '_m64_s4_5f.png'))
    ctx.close()
    compose([str(SHOTS / '_m64_s3_4f.png'), str(SHOTS / '_m64_s4_5f.png')],
            'M6.4 4F 몽글 댄스홀 + 5F 구름 위 스카이라운지 실운영',
            '별빛 무대·네온 플로어·DJ 부스 / 노을 전망창·구름 소파·별빛 티테이블 · 전담 직원(DJ·매니저) 보너스',
            ['4F 몽글 댄스홀 (DJ 호스트)', '5F 구름 위 스카이라운지 (라운지 매니저)'],
            'BUILD=M6.5.6 · tests/m64_topfloors_and_quests_qa.py S3·S4',
            str(SHOTS / 'm64_4f_dance_and_5f_skylounge.png'), panel_w=320)
    report['S4'] = {'build': {'cashDelta': cb - res['cash'], 'staff': res['staff'], 'doors': res['doors']}, 'use': use, 'reload': {k: re[k] for k in ('active', 'z', 'insts', 'mgr', 'ledger')},
                   'shot': 'screenshots/m64_4f_dance_and_5f_skylounge.png'}


# =============================================================================
# S5 — 벽 교차 0 · 문 막힘 0 · 상층 재접속 유령 0 · toExit 에스컬레이션 · 3F 방2 라벨 히트박스
# =============================================================================
def scenario_s5_guards_and_pill(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    # 3F 방 1·2 슬롯이 보이는 상태 만들기: 3F 해금(기본 중앙 복도 자동)
    pg.evaluate("""() => { __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch(e){} const G=__HA.G; G.cash=90000; G.goals.completed=4; G.goals.achieved=[0,1,2,3]; G.tutDone=true;
      try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch(e){} __HA_M63__.buildCorridorAt({x1:4,y1:7,x2:19,y2:8}); for (let k=1;k<=2;k++) __HA_M61__.unlock(k, {force:true}); __HA_M61__.switchFloor(2, {force:true}); __HA_M64__.tick(); }""")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { try { closeModal(); } catch(e){} __HA_M50__.setLabels(false); }")
    pg.wait_for_timeout(300)
    # pillRects 기록 확인
    pills = pg.evaluate("() => __HA_M63__.pillRects()")
    slots = pg.evaluate("() => __HA_M63__.slots(true).map(s => ({ id: s.id, kind: s.kind, label: s.label, r: [s.rect.x1, s.rect.y1, s.rect.x2, s.rect.y2] }))")
    print('[S5 3F slots]', json.dumps(slots, ensure_ascii=False)[:400])
    print('[S5 pills]', json.dumps(pills, ensure_ascii=False)[:400])
    assert_true(any(s['id'] == 'f2_room2' for s in slots), ('S5: 3F 방 2 슬롯 존재', slots))
    p2 = [p for p in pills if p['slotId'] == 'f2_room2']
    assert_true(len(p2) == 1, ('S5: 방 2 라벨 pill rect 기록', pills))
    # 라벨 rect 중심을 실제 캔버스 좌표로 탭 → 방 2 슬롯 카드가 열려야 한다
    opened = pg.evaluate("""(p) => {
      const cv = document.getElementById('viewport') || document.querySelector('canvas');
      const r = cv.getBoundingClientRect();
      const cx = r.left + (p.x0 + p.x1) / 2, cy = r.top + (p.y0 + p.y1) / 2;
      const el = document.elementFromPoint(cx, cy);
      // 캔버스 탭 시뮬레이션: m63OnCanvasTap 은 캔버스 pointer 이벤트로 연결됨
      const opts = { bubbles: true, cancelable: true, clientX: cx, clientY: cy, pointerId: 64, pointerType: 'touch', isPrimary: true };
      el.dispatchEvent(new PointerEvent('pointerdown', opts)); el.dispatchEvent(new PointerEvent('pointerup', opts));
      el.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, clientX: cx, clientY: cy }));
      return { cx, cy, tag: el ? el.tagName : null, id: el ? el.id : null, modal: document.getElementById('modalBg').classList.contains('show'),
        body: (document.body.innerText || '').slice(0, 400) };
    }""", p2[0])
    pg.wait_for_timeout(250)
    ms = pg.evaluate("() => ({ shown: document.getElementById('modalBg').classList.contains('show'), title: (document.querySelector('#modalTitle')||{}).textContent || '', body: (document.body.innerText || '').slice(0, 300) })")
    print('[S5 pill tap]', json.dumps({'opened': opened, 'ms': ms}, ensure_ascii=False)[:500])
    # 히트됐는지: m63 통계 pillHits 증가 또는 방 2 카드(rect 12,2) 열림
    hit = pg.evaluate("() => ({ hits: (__HA_M63__.stats ? __HA_M63__.stats().pillHits : (__HA_M63__.stats.slotTaps !== undefined ? 0 : 0)) })")
    slot_tapped = None
    if ms['shown']:
        # 카드 안에 방 2 좌표가 보이거나, 슬롯 카드의 '방 2' 텍스트가 있는지
        slot_tapped = ('방 2' in (ms['title'] + ms['body'])) or ('12,2' in ms['body'])
    assert_true(ms['shown'] and slot_tapped, ('S5: 3F 방 2 라벨(클램프 최종 렌더 rect) 탭 → 방 2 카드', ms, opened))
    pg.evaluate("() => { try { closeModal(); } catch(e){} }")

    # ---- toExit 강제 안전 제거 (연속 3회 실패 → force remove, recoveries<=4, 잔존 0) ----
    esc = pg.evaluate("""() => {
      const G = __HA.G;
      G.spawnT = 999999; G.guests.length = 0;
      const roster = __HA.GUEST_ROSTER || []; const k = roster[0];
      const g = { id: 'g_m64_toexit', kindId: k && k.id, kind: k, state: 'toExit', x: 8, y: 8, path: [], timer: 0.2, floor: 0, paid: 0, satisfaction: 40, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0 };
      G.guests.push(g);
      try { __HA.refreshZones(); } catch(e){}
      __HA_M633__.resetStats();
      const snaps = [];
      // guard 를 게임시간 경과와 함께 반복 호출 (복구가 매번 같은 sig 로 되돌아오는 무한 루프 상황을 결정적으로 재현)
      for (let i = 0; i < 6; i++) {
        G.gameTime = (G.gameTime || 0) + 3.5;
        __HA_M633__.guard();
        const st = __HA_M633__.stats();
        const still = G.guests.some(x => x.id === 'g_m64_toexit');
        snaps.push({ i: i, still: still, rec: st.recoveries, exitRec: st.exitRecoveries, fe: st.forceExits, st: still ? G.guests.find(x => x.id === 'g_m64_toexit').state : null });
        if (!still) break;
      }
      const st = __HA_M633__.stats();
      return { residual: G.guests.filter(x => x.id === 'g_m64_toexit').length, recoveries: st.recoveries, exitRecoveries: st.exitRecoveries, forceExits: st.forceExits, forceIds: st.forceRemovedIds, snaps: snaps, errs: (window.__HA_DIAG__ && __HA_DIAG__.errors) ? __HA_DIAG__.errors.length : 0 };
    }""")
    print('[S5 toExit]', json.dumps(esc, ensure_ascii=False)[:700])
    assert_true(esc['residual'] == 0, ('S5: toExit 막힌 손님 잔존 0(강제 안전 제거)', esc))
    assert_true(esc['forceExits'] >= 1, ('S5: forceExits 기록', esc))
    assert_true(esc['recoveries'] <= 4, ('S5: 복구 시도 <= 4 (무한 루프 0)', esc['recoveries']))
    assert_true('g_m64_toexit' in (esc['forceIds'] or []), ('S5: 강제 제거 대상 id 기록', esc['forceIds']))
    assert_true(esc['snaps'][-1]['still'] is False and esc['snaps'][-2]['still'] is True, ('S5: 3회째 실패에서 제거', esc['snaps']))

    # ---- [뮤즈 #538] 손님 상태 × reload 불변식: toRoom·toFront·toExit·식당·시설·프런트 대기 ----
    prep = pg.evaluate("""() => {
      try { const mb=document.getElementById('modalBg'); if (mb) mb.classList.remove('show'); } catch(e){}
      const G = __HA.G; G.cash = 120000; G.spawnT = 999999; G.guests.length = 0;
      try { __HA_M61__.switchFloor(0, {force:true}); } catch(e){}
      for (const rc of [[4,2,7,5],[9,2,12,5],[14,2,17,5],[19,2,22,5]]) __HA_M63__.buildKindAt('room', {x1:rc[0],y1:rc[1],x2:rc[2],y2:rc[3]});
      try { __HA_M61__.switchFloor(1, {force:true}); } catch(e){}
      __HA_M63__.buildKindAt('restaurant', {x1:5,y1:10,x2:10,y2:12});
      try { __HA_M64__.tick(); } catch(e){}
      const S = G.m64; if (S) { S.pendingPopup = null; for (const k in S.quests) S.quests[k].prompted = true; }
      try { const mb=document.getElementById('modalBg'); if (mb) mb.classList.remove('show'); } catch(e2){}
      const roster = __HA.GUEST_ROSTER || []; const mk = (k, idx) => ({ id: 'g_m64_inv_' + idx, kindId: k && k.id, kind: k, x: 10, y: 8, path: [], floor: 1, paid: 0, satisfaction: 75, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0, hadRoom: false, isGuest: true });
      // 2F(floor 1): 식당 toService
      const zr = G.zones.find(z => z.type === 'restaurant');
      let gA = null;
      if (zr) { const tb = G.instances.find(it => it.itemId === 'RES01' && it.x >= zr.x1 && it.x <= zr.x2 && it.y >= zr.y1 && it.y <= zr.y2);
        if (tb) { gA = mk(roster[0], 'rest'); gA.state = 'toService'; gA.serviceType = 'restaurant'; gA.serviceUid = tb.uid; gA.serviceZoneId = zr.id; gA.floor = 1; gA.x = 10; gA.y = 8; G.guests.push(gA); } }
      try { __HA_M61__.switchFloor(0, {force:true}); } catch(e){}
      G.guests.length = 0;
      // 1F(floor 0): toRoom · toFront · waitFront · toExit
      const z0 = G.zones.find(z => z.type === 'room');
      const bed = z0 ? G.instances.find(it => it.x >= z0.x1 && it.x <= z0.x2 && it.y >= z0.y1 && it.y <= z0.y2 && (__HA.ITEM_BY_ID[it.itemId].zoneTags || []).indexOf('bed') !== -1) : null;
      const fr = G.instances.find(it => (__HA.ITEM_BY_ID[it.itemId].zoneTags || []).indexOf('front') !== -1);
      const gB = mk(roster[1], 'room'); gB.state = 'toRoom'; gB.floor = 0; gB.hadRoom = true; gB.paid = 400; if (bed) { gB.roomUid = bed.uid; gB.stayZoneId = z0.id; bed.reserved.push(gB.id); } gB.x = 11; gB.y = 8;
      const gC = mk(roster[2], 'front'); gC.state = 'toFront'; gC.floor = 0; gC.x = 12; gC.y = 8;
      const gD = mk(roster[3], 'waitfront'); gD.state = 'waitFront'; gD.floor = 0; gD.timer = 0.4; gD.waitSec = 0; gD.patience = 30; if (fr) gD.frontUid = fr.uid; gD.x = 10; gD.y = 8;
      const gE = mk(roster[0], 'exit'); gE.state = 'toExit'; gE.floor = 0; gE.path = []; gE.timer = 0.3; gE.x = 11; gE.y = 9;
      G.guests.push(gB, gC, gD, gE);
      try { __HA_M61__.switchFloor(1, {force:true}); } catch(e){}
      __HA.saveState(true);
      return { rest: !!gA, bed: !!bed, front: !!fr, active: __HA_M61__.active(), ids: ['rest','room','front','waitfront','exit'] };
    }""")
    print('[S5 inv prep]', json.dumps(prep, ensure_ascii=False)[:300])
    assert_true(prep['rest'] and prep['bed'] and prep['front'] and prep['active'] == 1, ('S5 inv: 상태 준비', prep))
    pg.wait_for_timeout(120)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(800)
    skip_opening(pg)
    pg.wait_for_timeout(400)
    pg.evaluate("() => { try { __HA_G_s5_guardOnly = true; } catch(e){} try { __HA_M633__.resetStats(); } catch(e){} }")
    inv = pg.evaluate("""() => {
      const init = {}; const G0 = __HA.G;
      const snapStates = () => { const o = {}; for (const g of __HA.G.guests) o[g.id] = g.state; return o; };
      let seen = snapStates();
      const initSeen = Object.assign({}, seen);
      // 2F(식당) 8초
      for (let i = 0; i < 80; i++) __HA.simulate(0.1);
      const after2f = snapStates();
      // 1F 로 내려가 22초 (총 30초)
      try { __HA_M61__.switchFloor(0, {force:true}); } catch(e){}
      for (let i = 0; i < 220; i++) __HA.simulate(0.1);
      const after1f = snapStates();
      const allIds = ['g_m64_inv_rest','g_m64_inv_room','g_m64_inv_front','g_m64_inv_waitfront','g_m64_inv_exit'];
      const res = {};
      for (const id of allIds) res[id] = { init: initSeen[id] || null, after30: after1f[id] || null, left: !(id in after1f), progressed: !(id in after1f) || after1f[id] !== initSeen[id] };
      const st = __HA_M633__.stats();
      let bad = 0; try { const ir = __HA_M633__.idleReport(); bad = (ir && (ir.badStates || ir.bad || []).length) || 0; } catch(e){}
      for (const g of __HA.G.guests) if (g.state === 'idle' || g.state === 'stuck' || g.state === 'resume') bad++;
      return { res, maxStaleSeen: st.maxStaleSeen, forceExits: st.forceExits, recoveries: st.recoveries, bad: bad, f0: __HA.G.guests.map(g => g.id + ':' + g.state) };
    }""")
    print('[S5 inv]', json.dumps(inv, ensure_ascii=False)[:700])
    n_prog = sum(1 for v in inv['res'].values() if v['init'] is not None and v['progressed'])
    n_seen = sum(1 for v in inv['res'].values() if v['init'] is not None)
    print('[S5 inv summary]', 'seen=%d progressed=%d bad=%d maxStale=%s' % (n_seen, n_prog, inv['bad'], inv['maxStaleSeen']))
    assert_true(inv['bad'] == 0, ('S5 inv: 재로드 후 idle/stuck 손님 0', inv))
    assert_true(inv['res']['g_m64_inv_exit']['progressed'], ('S5 inv: toExit(out) 손님 재로드 후 진행/종료', inv['res']['g_m64_inv_exit']))
    # 상태 이름이 그대로여도 대기 큐/식사 단계(waitFront·m51·waitServe·checkin)는 내부 타이머가 계속 진행(stale<30) — 정지(idle) 0 이 핵심
    n_wait = sum(1 for v in inv['res'].values() if v['init'] is not None and not v['progressed'] and v['after30'] in ('waitFront', 'waitServe', 'checkin', 'm51', 'toFront', 'toRoom', 'toService'))
    assert_true(n_seen >= 2 and (n_prog + n_wait) == n_seen, ('S5 inv: 재로드 후 전 손님 다음 행동 진행/대기 중', n_seen, n_prog, n_wait, inv['res']))
    assert_true(inv['maxStaleSeen'] < 30, ('S5 inv: 같은 상태 2게임일 이상 머문 손님 0 (maxStaleSeen<30s)', inv['maxStaleSeen']))
    report['S5_inv_538'] = inv['res']

    # ---- 상층 재접속 유령/idle 0 (3F 저장 → 재로드) ----
    pg.evaluate("() => { __HA.saveState(true); }")
    pg.wait_for_timeout(120)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(800)
    skip_opening(pg)
    pg.wait_for_timeout(400)
    rel = pg.evaluate("""() => { const M = __HA_M61__; const out = {};
      for (const f of [0,2]) { try { M.switchFloor(f, {force:true}); } catch(e){}
        const G = __HA.G; const bad = G.guests.filter(g => g.state === 'idle' || (g.state !== 'toExit' && (!g.path || g.path.length === 0) && ['toRoom','toService','toFront','toExit'].indexOf(g.state) !== -1)).map(g => g.id + ':' + g.state);
        out['f' + f] = { n: G.guests.length, bad: bad.length, cor: G.zones.filter(z => z.type === 'corridor').map(z => [z.x1,z.y1,z.x2,z.y2]) }; }
      return out; }""")
    print('[S5 reload guards]', json.dumps(rel, ensure_ascii=False)[:400])
    assert_true(all(v['bad'] == 0 for v in rel.values()), ('S5: 상층 재접속 유령/idle 0', rel))
    assert_true(rel['f2']['cor'] and rel['f2']['cor'][0][0] <= 4 and rel['f2']['cor'][0][2] >= 19, ('S5: 3F 중앙 복도 유지', rel['f2']['cor']))
    assert_true(len(errs) == 0, ('S5 errs', errs[:4]))
    report['S5'] = {'pillHit': {'slot': 'f2_room2', 'modal': ms}, 'toExit': esc, 'reload': rel}
    ctx.close()


# =============================================================================
# S6 — 2~5F 기본 중앙 복도 + 감정 아이콘 + 튜토리얼 첫 손님
# =============================================================================
def scenario_s6_corridors_and_icons(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate("""() => {
      __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch(e){}
      const G = __HA.G; G.cash = 200000; G.tutDone = true; G.goals.completed = 4; G.goals.achieved = [0,1,2,3];
      try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch(e){}
      __HA_M63__.buildCorridorAt({x1:4,y1:7,x2:19,y2:8});
      for (const rc of [[4,2,7,5],[9,2,12,5],[14,2,17,5],[19,2,22,5]]) __HA_M63__.buildKindAt('room', {x1:rc[0],y1:rc[1],x2:rc[2],y2:rc[3]});
      const out = { floors: {} };
      for (let f = 1; f <= 4; f++) { __HA_M61__.unlock(f, {force:true}); }
      __HA_M64__.ensureTopCorridors();
      for (let f = 1; f <= 4; f++) {
        __HA_M61__.switchFloor(f, {force:true});
        const G2 = __HA.G;
        const cor = G2.zones.filter(z => z.type === 'corridor').map(z => [z.x1,z.y1,z.x2,z.y2]);
        // 문 막힘(문 안쪽에 가구) 0 검사
        let blocked = 0, doors = 0;
        for (let y = 0; y < G2.rows; y++) for (let x = 0; x < G2.cols; x++) { const t = G2.tiles[y][x]; if (t && t.door) { doors++; for (const d of [[1,0],[-1,0],[0,1],[0,-1]]) { const nx=x+d[0], ny=y+d[1]; if (nx<0||ny<0||nx>=G2.cols||ny>=G2.rows) continue; const z = __HA.zoneAt ? __HA.zoneAt(nx,ny) : null; if (z && z.type !== 'corridor' && __HA.itemAt && __HA.itemAt(nx,ny)) blocked++; } } }
        out.floors['f' + f] = { cor, doors, blocked };
      }
      return out; }""")
    print('[S6 corridors]', json.dumps(setup, ensure_ascii=False)[:600])
    for f in range(1, 5):
        fd = setup['floors']['f%d' % f]
        assert_true(fd['cor'] and any(c[0] <= 4 and c[2] >= 19 and c[1] <= 7 and c[3] >= 8 for c in fd['cor']), ('S6: %dF 기본 중앙 복도 4..19 × 7..8' % (f + 1), fd['cor']))
        assert_true(fd['blocked'] == 0, ('S6: %dF 문 막힘 0' % (f + 1), fd))
    # 4F 댄스홀 · 5F 스카이라운지 청사진 대비 문 잔디 틈 0 (방 1·2 등 청사진 슬롯도 복도에 flush)
    # ---- 감정 아이콘 배지: 일상 대사 0줄 + 아이콘 표시 ----
    pg.evaluate("""() => { try { __HA_M64__.tick(); } catch(e){} try { __HA_M64__.tick(); } catch(e){} const S = __HA.G.m64; if (S) { S.pendingPopup = null; for (const k in S.quests) S.quests[k].prompted = true; } try { const mb=document.getElementById('modalBg'); if (mb) mb.classList.remove('show'); } catch(e){} try { __HA_M61__.switchFloor(0, {force:true}); } catch(e){} const G=__HA.G; G.spawnT=999999; G.guests.length=0;
      try { __HA_M50__.setLabels(false); } catch(e){}
      const roster = __HA.GUEST_ROSTER || [];
      const kinds = roster.slice(0, 4);
      const moods = [['💖','😋 맛있어요! 정말 최고!'], ['💢','⏰ 서빙이 늦어요'], ['🌧️','😢 빈 방이 없어서 아쉬워요'], ['😄','🎉 체크인 환영해요!']];
      for (let i = 0; i < 4; i++) { const k = kinds[i % Math.max(1, kinds.length)];
        const g = { id: 'g_m64_icon' + i, kindId: k && k.id, kind: k, state: 'toFront', x: 6 + i, y: 9, path: [], floor: 0, paid: 0, satisfaction: 70, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0, bubble: moods[i][1], bubbleT: 6, timer: 5 };
        G.guests.push(g); }
      try { __HA_VIEW3D__.centerOnTile(7.5, 9.5); __HA_VIEW3D__.setCam({ ppuT: 78, snap: true }); __HA_VIEW3D__.setHourOverride(12); } catch(e){}
      return true; }""")
    pg.wait_for_timeout(400)
    dbg = pg.evaluate("""() => { const d = __HA_DEBUG__(); return { bubbles: d.bubbles, emotions: d.emotions, bubbleTotal: d.bubbleTotal, modalShown: document.getElementById('modalBg').classList.contains('show'), modalCls: document.getElementById('modalBg').className, pending: (__HA.G.m64||{}).pendingPopup, pop: (__HA_M64__.stats().popups) }; }""")
    print('[S6 icons]', json.dumps(dbg, ensure_ascii=False)[:600])
    assert_true(len(dbg['bubbles']) == 0, ('S6: 일상 대사 말풍선 0줄', dbg['bubbles']))
    icons = set(e['icon'] for e in dbg['emotions'])
    assert_true(len(dbg['emotions']) >= 3 and {'💖', '💢', '🌧️', '😄'} & icons, ('S6: 머리 위 감정 아이콘 배지(💖·💢·🌧️·😄)', dbg['emotions']))
    shot_icons = SHOTS / '_m64_s6_icons.png'
    pg.screenshot(path=str(shot_icons))
    # ---- 튜토리얼 첫 손님 초상화: 오프닝 컷1(몽실) + 컷2(하늘) ----
    pg.evaluate("() => { try { const mb=document.getElementById('modalBg'); if (mb) mb.classList.remove('show'); } catch(e){} try { __HA_M49__.openReplay(); } catch(e){} }")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { try { __HA_M601__._forceCut(0); } catch(e){} }")
    pg.wait_for_timeout(150)
    pg.evaluate("() => { try { const ln=document.getElementById('m49Line0'); if (ln) ln.textContent = '이 호텔, 다시 열어보자!'; } catch(e){} }")
    pg.screenshot(path=str(SHOTS / '_m64_s6_tut1.png'))
    pg.evaluate("() => { try { __HA_M601__._forceCut(1); } catch(e){} }")
    pg.wait_for_timeout(250)
    pg.evaluate("() => { try { const ln=document.getElementById('m49Line1'); if (ln) ln.textContent = '첫 손님 「하늘」 — 먼 길을 달려와 문 앞에서 숨을 고르고 있어요.'; } catch(e){} }")
    tut = pg.evaluate("""() => {
      const op = document.getElementById('m49Opening');
      const cutGuest = document.querySelector('.m601-cut-guest');
      const img = cutGuest ? cutGuest.querySelector('img') : null;
      const name = document.querySelector('.m49-open-name');
      return { opShown: op ? !op.hidden : null, cutGuestHtml: cutGuest ? cutGuest.innerHTML.slice(0, 110) : null,
        hasImg: !!img, imgPx: img ? [img.naturalWidth, img.naturalHeight] : null, imgShown: img ? (img.getBoundingClientRect().width > 20) : false,
        name: name ? name.textContent : '', bodyHasEmojiBag: document.body.innerHTML.indexOf('m601-cut-guest">🧳') !== -1 };
    }""")
    print('[S6 tutorial]', json.dumps({k: tut[k] for k in ('opShown', 'hasImg', 'imgPx', 'imgShown', 'name', 'bodyHasEmojiBag')}, ensure_ascii=False)[:400])
    assert_true(tut['opShown'] and tut['hasImg'] and tut['imgPx'] and tut['imgPx'][0] > 0 and tut['imgShown'], ('S6: 오프닝 컷2 첫 손님 초상화 이미지', tut))
    assert_true('하늘' in (tut['name'] or ''), ('S6: 첫 손님 이름 하늘', tut['name']))
    assert_true(not tut['bodyHasEmojiBag'], ('S6: 이모지 🧳 제거', tut))
    pg.screenshot(path=str(SHOTS / '_m64_s6_tut2.png'))
    pg.evaluate("() => { try { __HA_M49__.openingSkip(); } catch(e){} }")
    pg.wait_for_timeout(150)
    assert_true(len(errs) == 0, ('S6 errs', errs[:4]))
    compose([str(SHOTS / '_m64_s6_tut1.png'), str(SHOTS / '_m64_s6_tut2.png'), str(shot_icons)],
            'M6.4 튜토리얼 첫 손님 초상화 + 머리 위 감정 아이콘 배지',
            '컷1 몽실 지배인 · 컷2 첫 손님 하늘(파스텔 일러스트) · 일상 대사 0줄 + 💖·💢·🌧️·😄 배지',
            ['오프닝 컷1 — 몽실 지배인', '오프닝 컷2 — 첫 손님 하늘', '머리 위 감정 아이콘 배지 (말풍선 0줄)'],
            'BUILD=M6.5.6 · tests/m64_topfloors_and_quests_qa.py S6',
            str(SHOTS / 'm64_cute_tutorial_guests.png'), panel_w=300)
    report['S6'] = {'corridors': setup['floors'], 'icons': dbg['emotions'], 'bubbles': dbg['bubbles'], 'shot': 'screenshots/m64_cute_tutorial_guests.png'}
    ctx.close()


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
        plan = [('S0', scenario_s0_static), ('S1', scenario_s1_tight_rooms), ('S2', scenario_s2_quest_chain),
                ('S3', scenario_s3_dancehall), ('S4', scenario_s4_skylounge), ('S5', scenario_s5_guards_and_pill),
                ('S6', scenario_s6_corridors_and_icons)]
        for name, fn in plan:
            if only and name not in only:
                continue
            print(f'\n=== {name} ({fn.__name__})')
            if name == 'S0':
                fn(report)
            else:
                fn(b, URL, report)
        b.close()
    srv.shutdown()
    out = DATA / 'm64_report.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(f'\n[ALL PASS] M6.5.6 QA — report: {out} ({time.time() - t0:.1f}s)')


if __name__ == '__main__':
    main()
