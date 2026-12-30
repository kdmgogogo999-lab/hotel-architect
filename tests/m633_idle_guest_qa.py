#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.5.6 QA — 재접속 이동 손님 idle 정지 P1 + 다층 방치수익 전 층 집계 P2 + 뮤즈 P2 마감

  S0  정적 검사 (BUILD=M6.5.6 · m633 토큰 · m40 전 층 방치수익 · m3_view pillRightLimit · m63 시설등급 다음 행동 · 문서)
  S1  [P1] 이동 중(toRoom·toService·결제 직후) 유료 손님 저장 → 재로드 (1F/2F/5F 화면):
        · 정지(idle/stuck/resume) 손님 0명 · 스냅샷 필드(state/roomUid/paid/floor/timerMax) 보존
        · 재로드 직후 같은 손님이 목표 객실/시설로 정상 재개 → 입실(inRoom) → 체크아웃 완료(퇴장)
        · 중복 결제 0(손님 paid 변화 0 · 방 매출 0 · checkins 0) · 유령 예약 0 · 수용량 누수 0
        · toService(헬스장): 재개 → 이용(using) → 요금 1회만 결제 → 퇴장
  S2  [P1] 이미 idle 상태로 망가진 구 세이브 주입 → 로드 직후 자동 복구
        (a) idle + 객실 살아 있음 → toRoom 재개 → inRoom → 정상 체크아웃(중복 결제 0)
        (b) idle + kindId 불량(유형 유실) → 기본 유형으로 복구 → 정상 재개
        (c) idle + 객실 삭제 → 로드 직후 안전 퇴장 + 정산 안내 토스트 + 예약 해제 · 유령 0 · 중복 결제 0
  S3  [P1] 이동 실패 강제 상황에서도 영구 idle 0명, 일정 시간 내 안전 복구/퇴장
        (a) toRoom 저장본에서 목표 침대 삭제 → 로드 즉시 안전 퇴장(예약 0 · 퇴장 완료)
        (b) 이동 중 경로 차단(벽으로 둘러싸기) → 20게임초 안에 안전 퇴장, 정지 상태 잔존 0 · 유령 0 · 중복 결제 0
  S4  [P2] 다층(1~5F) 호텔에서 1F vs 5F 보는 중 방치수익 계산값 동일 — 해금 전 층 객실 합산(1F 전용보다 큼)
  S5  [P2] 3F 화면 우측 상단 노란 라벨(방 슬롯) 우측 툴바 가림 0px · 평점 정체 시설등급 안내 다음 행동 문구
        · 스크린샷 screenshots/m633_idle_recovery_and_offline.png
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


def reload_paused(pg):
    """재로드 직후(오프닝/타이틀 일시정지 상태 = 시뮬 정지)에서 복원 결과를 관찰한다."""
    pg.reload(wait_until='load')
    pg.wait_for_timeout(700)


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
# 공용 JS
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

CLOSE_GOAL_MODAL_JS = """
async (quietMs) => {
  quietMs = quietMs || 250;
  let closed = 0, lastSeen = Date.now();
  for (let i = 0; i < 80; i++) {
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

# 격리: toRoom 유료 손님 1명만 남기고 저장(다른 손님·예약 정리) → 지정 층 화면에서 저장
ISOLATE_TO_ROOM_SAVE_JS = """
(f) => {
  const G = __HA.G;
  let n = 0;
  while (n < 30000 && !G.guests.some(g => g.state === 'toRoom' && (g.paid || 0) > 0 && g.roomUid)) {
    __HA.simulate(0.05); if (G.spawnT > 1.5) G.spawnT = 0.4; n++;
  }
  const g = G.guests.find(x => x.state === 'toRoom' && (x.paid || 0) > 0 && x.roomUid);
  if (!g) return { found: false, n, states: G.guests.map(x => x.id + ':' + x.state) };
  G.guests = G.guests.filter(x => x.id === g.id);
  try { __HA_M632__.salvage(); __HA_M632__.reconcile({ manual: true }); } catch (e) {}
  __HA_M61__.switchFloor(f, { force: true });
  const snap = __HA.snapshot();
  const sg = snap.guests.find(x => String(x.id) === String(g.id)) || null;
  __HA.saveState(true);
  G.spawnT = 99999;
  const bed = (__HA_M61__.allInstances() || []).find(it => it.uid === g.roomUid) || null;
  return { found: true, n, id: g.id, paid: g.paid || 0, roomUid: g.roomUid, stayZoneId: g.stayZoneId, floor: g.floor | 0, pathLen: g.path ? g.path.length : 0,
    snapG: sg ? { state: sg.state, floor: sg.floor, roomUid: sg.roomUid, stayZoneId: sg.stayZoneId, zoneId: sg.zoneId, paid: sg.paid, hadRoom: sg.hadRoom, timer: sg.timer, timerMax: sg.timerMax, dest: sg.dest || null } : null,
    active: __HA_M61__.active(), checkins: G.stats.checkins, revRoom: (G.daily.rev.room || 0),
    bed: bed ? { state: bed.state, reserved: bed.reserved.slice() } : null,
    guestCap: __HA.guestCap ? __HA.guestCap() : null };
}
"""

AFTER_RELOAD_JS = """
(gid) => {
  const G = __HA.G;
  const g = G.guests.find(x => String(x.id) === String(gid)) || null;
  const rep = __HA_M633__.idleReport();
  const toastEl = document.getElementById('toast');
  return { active: __HA_M61__.active(), t: Math.round(G.gameTime * 100) / 100, day: G.day, n: G.guests.length,
    g: g ? { id: g.id, state: g.state, floor: g.floor | 0, pathLen: g.path ? g.path.length : 0, paid: g.paid || 0, roomUid: g.roomUid || null, serviceUid: g.serviceUid || null,
             zoneId: g.zoneId || null, stayZoneId: g.stayZoneId || null, timer: g.timer, timerMax: g.timerMax || null, kind: g.kind ? (g.kind.name || null) : null, kindId: g.kindId, isGuest: g.isGuest === true } : null,
    badStates: G.guests.filter(x => ['idle', 'stuck', 'resume'].indexOf(x.state) !== -1 || !x.state).map(x => x.id + ':' + x.state),
    idleBad: rep.filter(r => r.bad).map(r => r.id + ':' + r.state),
    ghosts: __HA_M632__.ghostReport(), lastLoad632: __HA_M632__.lastLoad(), lastLoad633: __HA_M633__.lastLoad(),
    m633stats: __HA_M633__.stats(), checkins: G.stats.checkins, revRoom: (G.daily.rev.room || 0), cash: Math.round(G.cash),
    diagErrs: (window.__HA_DIAG__.errors || []).slice(0, 4), toast: toastEl ? (toastEl.textContent || '').trim() : '',
    reserved: __HA_M632__.reservations() };
}
"""

# 재로드 직후(오프닝 정지 상태) 다른 손님 정리 + 스폰 중지 → 재개 손님만 추적
PREP_WATCH_JS = """
(gid) => {
  const G = __HA.G;
  G.guests = G.guests.filter(x => String(x.id) === String(gid));
  G.spawnT = 99999;
  try { __HA_M632__.salvage(); __HA_M632__.reconcile({ manual: true }); } catch (e) {}
  G.spawnT = 99999;
  return { n: G.guests.length, spawnT: G.spawnT, id: G.guests[0] ? G.guests[0].id : null, state: G.guests[0] ? G.guests[0].state : null };
}
"""

# 재개된 손님 1명을 추적(최대 maxSec 게임초): 상태 전이 · 정지 · 결제 변화 · 예약 누수
WATCH_JS = """
(args) => {
  const gid = args[0]; const maxSec = args[1] || 80;
  const G = __HA.G; G.spawnT = 99999;
  const seen = []; const bad = []; let maxStale = 0; let paid0 = null; let paidChanges = 0; let prevPaid = null;
  let inRoom = false; let gone = false; let using = false;
  const checkins0 = G.stats.checkins; const rev0 = (G.daily.rev.room || 0);
  const gym0 = (G.stats.gymUsed || 0); const spa0 = (G.stats.spaUsed || 0); const bar0 = (G.stats.barServed || 0); const res0 = (G.stats.restaurantServed || 0);
  let last = null; let days = 0; let day0 = G.day; let revDayReset = false;
  const steps = Math.round(maxSec / 0.05);
  for (let i = 0; i < steps; i++) {
    __HA.simulate(0.05);
    if (G.spawnT < 50000) G.spawnT = 99999;
    if (G.day !== day0) { revDayReset = true; }
    const g = G.guests.find(x => String(x.id) === String(gid)) || null;
    const st = g ? g.state : 'gone';
    if (st !== last) { seen.push(st); last = st; }
    if (g) {
      if (paid0 === null) { paid0 = g.paid || 0; prevPaid = paid0; }
      if (Math.abs((g.paid || 0) - (prevPaid || 0)) > 0.001) { paidChanges++; prevPaid = g.paid || 0; }
      if (g.state === 'inRoom') inRoom = true;
      if (g.state === 'using' || g.state === 'waitServe' || g.state === 'm51') using = true;
      if (['idle', 'stuck', 'resume'].indexOf(g.state) !== -1) bad.push(st);
    }
    const rep = __HA_M633__.idleReport();
    for (const r of rep) if (r.stale > maxStale) maxStale = r.stale;
    if (!g) { gone = true; break; }
  }
  const g = G.guests.find(x => String(x.id) === String(gid)) || null;
  const revRoomDelta = revDayReset ? 0 : Math.round(((G.daily.rev.room || 0) - rev0) * 100) / 100;
  return { seen: seen, inRoom: inRoom, using: using, gone: gone, bad: bad, maxStale: Math.round(maxStale * 100) / 100,
    paidDelta: Math.round(((g ? (g.paid || 0) : (prevPaid || 0)) - (paid0 || 0)) * 100) / 100, paidChanges: paidChanges,
    checkinsDelta: G.stats.checkins - checkins0, revRoomDelta: revRoomDelta,
    gymDelta: (G.stats.gymUsed || 0) - gym0, spaDelta: (G.stats.spaUsed || 0) - spa0, barDelta: (G.stats.barServed || 0) - bar0, restDelta: (G.stats.restaurantServed || 0) - res0,
    final: g ? { state: g.state, paid: g.paid || 0 } : null, ghosts: __HA_M632__.ghostReport().total,
    nGuests: G.guests.length, reserved: __HA_M632__.reservations(),
    lastLoad633: __HA_M633__.lastLoad(), m633stats: __HA_M633__.stats(), t: Math.round(G.gameTime * 100) / 100, day: G.day,
    diagErrs: (window.__HA_DIAG__.errors || []).slice(0, 3) };
}
"""

MUTATE_SAVE_JS = """
(mode) => {
  /* V4 저장 구조: ha_v4_index { activeId, slots[] } · ha_v4_slot_<id>_A/B { state, checksum } */
  function h633(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = (h * 16777619) >>> 0; } return h.toString(16); }
  const idx = JSON.parse(localStorage.getItem('ha_v4_index') || 'null');
  if (!idx || !idx.activeId) return { mutated: null, why: 'no-index' };
  const id = idx.activeId;
  const keys = ['ha_v4_slot_' + id + '_A', 'ha_v4_slot_' + id + '_B'];
  let mutated = null; let gid = null; let roomUid = null;
  for (const key of keys) {
    let rec = null; try { rec = JSON.parse(localStorage.getItem(key) || 'null'); } catch (e) { rec = null; }
    if (!rec || typeof rec.state !== 'string') continue;
    const snap = JSON.parse(rec.state);
    if (!snap || !Array.isArray(snap.guests) || !snap.guests.length) continue;
    let g = snap.guests.find(x => x.state === 'toRoom') || snap.guests[0];
    if (!g) continue;
    gid = g.id; roomUid = g.roomUid || null;
    if (mode === 'legacy_idle') {
      g.state = 'idle'; delete g.path; g.bubble = ''; g.bubbleT = 0;
    } else if (mode === 'legacy_idle_badkind') {
      g.state = 'idle'; g.kindId = 999999; delete g.kind;
    } else if (mode === 'target_deleted') {
      const uid = roomUid;
      snap.guests.forEach(gg => { if (String(gg.id) === String(gid)) gg.state = 'idle'; });
      snap.instances = (snap.instances || []).filter(it => !it || it.uid !== uid);
      if (snap.m61 && snap.m61.floors) {
        for (const fl of snap.m61.floors) { if (fl && Array.isArray(fl.instances)) fl.instances = fl.instances.filter(it => !it || it.uid !== uid); }
      }
    } else if (mode === 'legacy_idle_room_deleted') {
      const uid = roomUid;
      g.state = 'idle';
      snap.instances = (snap.instances || []).filter(it => !it || it.uid !== uid);
      if (snap.m61 && snap.m61.floors) {
        for (const fl of snap.m61.floors) { if (fl && Array.isArray(fl.instances)) fl.instances = fl.instances.filter(it => !it || it.uid !== uid); }
      }
    }
    const stateBody = JSON.stringify(snap);
    rec.state = stateBody;
    rec.checksum = h633(stateBody);
    localStorage.setItem(key, JSON.stringify(rec));
    mutated = key;
  }
  return { mutated: mutated, gid: gid, roomUid: roomUid, keys: keys, activeId: id };
}
"""

# 라이브 상태를 구 세이브처럼 망가뜨린 뒤 reload(pagehide 저장 → 재로드)로 주입한다.
LIVE_MUTATE_RELOAD_JS = """
(mode) => {
  try { __HA_M633__.pause(true); } catch (eP) {}   /* reload 직전 라이브 가드가 먼저 고치지 않게 */
  const G = __HA.G; const M = __HA_M61__.__M;
  const g = G.guests.find(x => x.state === 'toRoom') || G.guests[0];
  if (!g) return { ok: false };
  const info = { gid: g.id, roomUid: g.roomUid || null, paid: g.paid || 0 };
  if (mode === 'legacy_idle') {
    g.state = 'idle'; g.path = []; g.bubble = ''; g.bubbleT = 0;
  } else if (mode === 'legacy_idle_nokind') {
    /* 유형 필드 유실(구 세이브): kind 객체·isGuest 플래그가 없음 (kindId 는 유효) */
    g.state = 'idle'; g.path = []; delete g.kind; delete g.isGuest;
  } else if (mode === 'target_deleted' || mode === 'legacy_idle_room_deleted') {
    const uid = g.roomUid;
    g.state = 'idle'; g.path = [];
    for (let f = 0; f < 5; f++) {
      const fl = M.floors[f]; if (!fl || !Array.isArray(fl.instances)) continue;
      for (let i = fl.instances.length - 1; i >= 0; i--) if (fl.instances[i] && fl.instances[i].uid === uid) fl.instances.splice(i, 1);
    }
  }
  G.spawnT = 99999;
  setTimeout(() => { try { location.reload(); } catch (e) {} }, 10);
  return { ok: true, mode: mode, gid: info.gid, roomUid: info.roomUid, state: g.state, paid: info.paid };
}
"""


# =============================================================================
# S0 — 정적 검사
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    m633 = (PROJ / 'm2_parts' / 'm633_fixes.js').read_text(encoding='utf-8')
    m632 = (PROJ / 'm2_parts' / 'm632_fixes.js').read_text(encoding='utf-8')
    m40 = (PROJ / 'm2_parts' / 'm40_extras.js').read_text(encoding='utf-8')
    m3v = (PROJ / 'm2_parts' / 'm3_view.js').read_text(encoding='utf-8')
    m63 = (PROJ / 'm2_parts' / 'm63_simple_ux.js').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes = PROJ / 'M6_3_3_NOTES.md'
    qa = PROJ / 'tests' / 'm633_idle_guest_qa.py'
    st = {
        'build_tag': 'BUILD=M6.5.6' in html and 'data-build-end="M6.5.6"' in html,
        'diag_build': "build: 'M6.5.6'" in html and "h3DiagSet('build', 'M6.5.6')" in html,
        'm633_part_in_html': 'window.__HA_M633__ = {' in html and "build: 'M6.5.6'" in m633,
        'm633_injected_in_build': 'm633_fixes.js' in bld and 'm633extras' in bld,
        'm633_no_external': ('http://' not in m633) and ('https://' not in m633),
        'm633_tokens': all(s in m633 for s in ['m633AfterRestore', 'm633ResumeToRoom', 'm633ResumeService', 'm633RecoverGuest', 'm633SafeExit', 'm633GuardTick', 'm633PillRightLimit', 'idleReport', 'pillRightLimit']),
        'm633_snapshot_fields': all(s in m633 for s in ['g.floor', 'g.frontUid', 'g.timerMax', 'm34WaitZone', 'm61Wait', 'dest']),
        'm633_guard_thresholds': ('stale >= 3.0' in m633) and ('stale >= 0.8' in m633) and ('M633.acc >= 0.5' in m633),
        'm633_no_idle_forever': ('m633SafeExit' in m633) and ('m633ReleaseHolds' in m633),
        'm632_keep_resume': ("guest.state === 'resume'" in m632),
        'm40_offline_all_floors': ('__HA_M61__.__M.floors' in m40) and ('fl.unlocked' in m40) and ('m40OfflineRooms' in m40),
        'm3v_pill_right_limit': ('pillRightLimit' in m3v) and ('m633SafeR' in m3v),
        'm63_grade_next_action': ('청결·가구·시설 추가' in m63) and ("name: '시설등급'" in m63),
        'notes_exists': notes.exists() and ('M6.5.6' in notes.read_text(encoding='utf-8')) and ('m633_idle_guest_qa.py' in notes.read_text(encoding='utf-8')),
        'roadmap_m633': 'M6.5.6' in roadmap and 'tests/m633_idle_guest_qa.py' in roadmap,
        'readme_m633': 'M6.5.6' in readme and 'tests/m633_idle_guest_qa.py' in readme,
        'readme_clean': ('backup/' not in readme) and ('user_saved_values' not in readme) and ('@gmail' not in readme),
        'qa_exists': qa.exists(),
        'qa_build_const': ("BUILD = 'M6.5.6'" in qa.read_text(encoding='utf-8')),
    }
    report['S0_static'] = st
    bad = [k for k, v in st.items() if v is not True]
    print('[S0 static]', json.dumps(st, ensure_ascii=False))
    assert_true(not bad, ('S0 static 실패', bad, {k: st[k] for k in bad}))


# =============================================================================
# S1 — toRoom (1F/2F/5F 화면) + toService 저장→재로드 정상 재개
# =============================================================================
def scenario_s1_resume_cycle(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate("(" + SETUP_HOTEL_JS + ")()")
    print('[S1 setup]', json.dumps(setup, ensure_ascii=False)[:400])
    assert_true(setup['cor'] == 'valid' and setup['rooms'] == ['valid'] * 4, ('S1: 1F 중앙 복도 + 방 4실', setup))
    assert_true(setup['unlocks'] == [True] * 4, ('S1: 2F~5F 해금', setup['unlocks']))
    pg.wait_for_timeout(300)
    pg.evaluate(CLOSE_GOAL_MODAL_JS)

    res = {'views': {}, 'toService': {}}
    for f, name in [(0, '1F'), (1, '2F'), (4, '5F')]:
        sv = pg.evaluate(ISOLATE_TO_ROOM_SAVE_JS, f)
        print(f'[S1 {name} save]', json.dumps({k: sv.get(k) for k in ('found', 'n', 'id', 'paid', 'roomUid', 'floor', 'pathLen', 'snapG', 'active', 'bed')}, ensure_ascii=False)[:600])
        assert_true(sv['found'] is True, (f'S1 {name}: toRoom 유료 손님 발견', sv.get('states')))
        sg = sv['snapG']
        assert_true(sg and sg['state'] == 'toRoom' and sg['roomUid'] == sv['roomUid'] and sg['paid'] == sv['paid'] and sg['floor'] == sv['floor'], (f'S1 {name}: 스냅샷 이동·결제·층 필드 보존', sg))
        assert_true(sg['timer'] is not None and sg['timerMax'] is not None, (f'S1 {name}: 스냅샷 timer/timerMax 보존', sg))
        assert_true(sv['active'] == f, (f'S1 {name}: 저장 시 보는 층 = {name}', sv['active']))
        assert_true(sv['bed'] and sv['id'] in sv['bed']['reserved'], (f'S1 {name}: 저장 시 침대 예약 유지', sv['bed']))

        reload_paused(pg)
        a = pg.evaluate(AFTER_RELOAD_JS, sv['id'])
        print(f'[S1 {name} after reload]', json.dumps({k: a.get(k) for k in ('active', 'g', 'badStates', 'idleBad', 'lastLoad633', 'toast', 'diagErrs')}, ensure_ascii=False)[:700])
        assert_true(a['active'] == f, (f'S1 {name}: 재접속 후 보던 층 유지', a['active']))
        assert_true(len(a['badStates']) == 0 and len(a['idleBad']) == 0, (f'S1 {name}: 로드 직후 정지(idle/stuck/resume) 손님 0명', a['badStates'], a['idleBad']))
        g0 = a['g']
        assert_true(g0 is not None and g0['state'] == 'toRoom' and g0['paid'] == sv['paid'] and g0['roomUid'] == sv['roomUid'] and g0['pathLen'] > 0,
                    (f'S1 {name}: 재로드 직후 결제 손님 toRoom 정상 재개(경로 재계산)', g0))
        assert_true(a['lastLoad633'] and a['lastLoad633']['rooms'] >= 1, (f'S1 {name}: m633 load 복구 기록 toRoom', a['lastLoad633']))
        assert_true(a['lastLoad633']['exits'] == 0, (f'S1 {name}: 재개 가능한 손님은 퇴장 0', a['lastLoad633']))
        assert_true(a['ghosts']['total'] == 0, (f'S1 {name}: 재로드 직후 유령 예약 0', a['ghosts']))
        assert_true(a['lastLoad632'] and a['lastLoad632']['removed'] == 0, (f'S1 {name}: 유효한 이동 손님 예약은 유령으로 지우지 않음', a['lastLoad632']))
        assert_true(len(a['diagErrs']) == 0, (f'S1 {name}: 재로드 후 JS 오류 0', a['diagErrs']))
        assert_true(a['m633stats']['errors'] == 0, (f'S1 {name}: m633 오류 0', a['m633stats']))

        prepw = pg.evaluate(PREP_WATCH_JS, sv['id'])
        assert_true(prepw['n'] == 1 and prepw['id'] == sv['id'], (f'S1 {name}: 재개 손님 1명만 추적', prepw))
        skip_opening(pg)
        pg.wait_for_timeout(120)
        w = pg.evaluate(WATCH_JS, [sv['id'], 70])
        print(f'[S1 {name} watch]', json.dumps({k: w.get(k) for k in ('seen', 'inRoom', 'gone', 'bad', 'maxStale', 'paidDelta', 'paidChanges', 'checkinsDelta', 'revRoomDelta', 'ghosts', 'nGuests')}, ensure_ascii=False)[:500])
        assert_true('toRoom' in w['seen'] and w['inRoom'] is True and w['gone'] is True, (f'S1 {name}: toRoom → inRoom → 체크아웃 완료(퇴장)', w['seen']))
        assert_true(len(w['bad']) == 0, (f'S1 {name}: 재개 후에도 idle/stuck/resume 0', w['bad']))
        assert_true(w['maxStale'] < 3.5, (f'S1 {name}: 이동 정지 3.5게임초 미만 (영구 idle 0)', w['maxStale']))
        assert_true(w['paidDelta'] == 0 and w['paidChanges'] == 0, (f'S1 {name}: 중복 결제 0 (손님 paid 변화 0)', w['paidDelta'], w['paidChanges']))
        assert_true(w['checkinsDelta'] == 0, (f'S1 {name}: 재체크인 0', w['checkinsDelta']))
        assert_true(w['revRoomDelta'] <= 0.001, (f'S1 {name}: 방 매출 중복 0', w['revRoomDelta']))
        assert_true(w['ghosts'] == 0 and w['nGuests'] == 0, (f'S1 {name}: 퇴장 후 유령 예약 0 · 손님 목록 비움(수용량 누수 0)', w['ghosts'], w['nGuests']))
        assert_true(all(len(x['reserved']) == 0 for x in w['reserved']), (f'S1 {name}: 퇴장 후 잔존 예약 0', w['reserved']))
        assert_true(len(errs) == 0, (f'S1 {name} errs', errs[:4]))
        res['views'][name] = {'save': sv, 'after': {k: a.get(k) for k in ('active', 'g', 'lastLoad633')}, 'watch': w}

    # ---- toService (헬스장) 저장→재로드 ----
    pg.evaluate(CLOSE_GOAL_MODAL_JS)
    prep = pg.evaluate("""() => {
      const G = __HA.G; G.cash = Math.max(G.cash, 90000); G.tutDone = true;
      const r = __HA_M63__.buildKindAt('gym', {x1:21, y1:9, x2:24, y2:11});
      const z = G.zones.find(x => x.type === 'gym');
      return { ok: !!r, zone: z ? z.status : null, cash: Math.round(G.cash) };
    }""")
    print('[S1 gym]', json.dumps(prep, ensure_ascii=False)[:200])
    assert_true(prep['ok'] and prep['zone'] == 'valid', ('S1: 1F 헬스장 건설', prep))
    svc = pg.evaluate("""(f) => {
      const G = __HA.G; G.spawnT = 0.4;
      let n = 0;
      while (n < 30000 && !G.guests.some(x => x.state === 'toService' && x.serviceUid)) {
        __HA.simulate(0.05); if (G.spawnT > 1.5) G.spawnT = 0.4; n++;
      }
      const g = G.guests.find(x => x.state === 'toService' && x.serviceUid);
      if (!g) return { found: false, n, states: G.guests.map(x => x.id + ':' + x.state).slice(0, 20) };
      G.guests = G.guests.filter(x => x.id === g.id);
      try { __HA_M632__.salvage(); __HA_M632__.reconcile({ manual: true }); } catch (e) {}
      __HA_M61__.switchFloor(f, { force: true });
      const snap = __HA.snapshot();
      const sg = snap.guests.find(x => String(x.id) === String(g.id)) || null;
      __HA.saveState(true);
      G.spawnT = 99999;
      return { found: true, n, id: g.id, paid: g.paid || 0, serviceUid: g.serviceUid, serviceType: g.serviceType, serviceZoneId: g.serviceZoneId, floor: g.floor | 0,
        snapG: sg ? { state: sg.state, serviceUid: sg.serviceUid, serviceZoneId: sg.serviceZoneId, serviceType: sg.serviceType, paid: sg.paid, floor: sg.floor } : null,
        active: __HA_M61__.active(), gymUsed: G.stats.gymUsed || 0 };
    }""", 1)
    print('[S1 toService save]', json.dumps(svc, ensure_ascii=False)[:500])
    assert_true(svc['found'] is True, ('S1: toService 손님 발견', svc.get('states')))
    assert_true(svc['snapG'] and svc['snapG']['state'] == 'toService' and svc['snapG']['serviceUid'] == svc['serviceUid'], ('S1: toService 스냅샷 필드 보존', svc['snapG']))
    assert_true(svc['active'] == 1, ('S1: toService 저장 시 2F 화면', svc['active']))
    reload_paused(pg)
    a2 = pg.evaluate(AFTER_RELOAD_JS, svc['id'])
    print('[S1 toService after reload]', json.dumps({k: a2.get(k) for k in ('active', 'g', 'badStates', 'lastLoad633', 'diagErrs')}, ensure_ascii=False)[:600])
    assert_true(a2['active'] == 1, ('S1 toService: 재접속 후 2F 화면 유지', a2['active']))
    assert_true(len(a2['badStates']) == 0 and len(a2['idleBad']) == 0, ('S1 toService: 로드 직후 정지 손님 0', a2['badStates']))
    g2 = a2['g']
    assert_true(g2 is not None and g2['state'] == 'toService' and g2['serviceUid'] == svc['serviceUid'] and (g2['pathLen'] > 0 or g2['serviceType'] == 'restaurant'),
                ('S1 toService: 재로드 직후 시설로 정상 재개', g2))
    assert_true(a2['lastLoad633'] and a2['lastLoad633']['service'] >= 1, ('S1 toService: m633 load 복구 기록 toService', a2['lastLoad633']))
    assert_true(a2['ghosts']['total'] == 0 and a2['lastLoad632'] and a2['lastLoad632']['removed'] == 0, ('S1 toService: 유령 예약 0', a2['ghosts'], a2['lastLoad632']))
    prepw2 = pg.evaluate(PREP_WATCH_JS, svc['id'])
    assert_true(prepw2['n'] == 1 and prepw2['id'] == svc['id'], ('S1 toService: 재개 손님 1명만 추적', prepw2))
    skip_opening(pg)
    pg.wait_for_timeout(120)
    w2 = pg.evaluate(WATCH_JS, [svc['id'], 70])
    print('[S1 toService watch]', json.dumps({k: w2.get(k) for k in ('seen', 'using', 'gone', 'bad', 'maxStale', 'paidDelta', 'paidChanges', 'gymDelta', 'ghosts', 'nGuests')}, ensure_ascii=False)[:500])
    assert_true('toService' in w2['seen'] and w2['using'] is True and w2['gone'] is True, ('S1 toService: toService → 이용(using) → 퇴장', w2['seen']))
    assert_true(len(w2['bad']) == 0 and w2['maxStale'] < 3.5, ('S1 toService: 정지/idle 0', w2['bad'], w2['maxStale']))
    assert_true(w2['gymDelta'] == 1 and w2['paidChanges'] == 1 and w2['paidDelta'] > 0, ('S1 toService: 헬스장 요금 1회만 결제(중복 0)', w2['gymDelta'], w2['paidChanges'], w2['paidDelta']))
    assert_true(w2['checkinsDelta'] == 0, ('S1 toService: 재체크인 0', w2['checkinsDelta']))
    assert_true(w2['ghosts'] == 0 and w2['nGuests'] == 0, ('S1 toService: 퇴장 후 유령 0 · 손님 목록 비움', w2['ghosts'], w2['nGuests']))
    assert_true(len(errs) == 0, ('S1 errs', errs[:4]))
    res['toService'] = {'save': svc, 'after': {k: a2.get(k) for k in ('active', 'g', 'lastLoad633')}, 'watch': w2}
    report['S1_resume_cycle'] = res
    ctx.close()


# =============================================================================
# S2 — 이미 idle 상태로 망가진 구 세이브 주입 → 로드 직후 자동 복구
# =============================================================================
def scenario_s2_legacy_idle(b, URL, report):
    out = {}
    for mode in ['legacy_idle', 'legacy_idle_nokind', 'legacy_idle_room_deleted']:
        ctx, pg, errs = boot(b, URL)
        setup = pg.evaluate("(" + SETUP_HOTEL_JS + ")()")
        assert_true(setup['rooms'] == ['valid'] * 4 and setup['unlocks'] == [True] * 4, (f'S2 {mode}: 셋업', setup))
        pg.wait_for_timeout(250)
        pg.evaluate(CLOSE_GOAL_MODAL_JS)
        sv = pg.evaluate(ISOLATE_TO_ROOM_SAVE_JS, 2)   # 3F 화면에서 저장
        assert_true(sv['found'] is True, (f'S2 {mode}: toRoom 저장본 준비', sv.get('states')))
        mut = pg.evaluate(LIVE_MUTATE_RELOAD_JS, mode)
        print(f'[S2 {mode} mutate]', json.dumps(mut, ensure_ascii=False)[:200])
        assert_true(mut.get('ok') is True and mut.get('gid') == sv['id'], (f'S2 {mode}: 구 세이브 변조 대상 동일', mut, sv['id']))
        pg.wait_for_timeout(1100)   # location.reload() + 부트(오프닝 정지 상태)
        a = pg.evaluate(AFTER_RELOAD_JS, sv['id'])
        print(f'[S2 {mode} after reload]', json.dumps({k: a.get(k) for k in ('active', 'g', 'badStates', 'idleBad', 'lastLoad633', 'toast', 'ghosts', 'diagErrs')}, ensure_ascii=False)[:700])
        assert_true(a['active'] == 2, (f'S2 {mode}: 보던 3F 화면 유지', a['active']))
        assert_true(len(a['badStates']) == 0 and len(a['idleBad']) == 0, (f'S2 {mode}: 로드 직후 idle 손님 0', a['badStates'], a['idleBad']))
        assert_true(a['ghosts']['total'] == 0, (f'S2 {mode}: 유령 예약 0', a['ghosts']))
        assert_true(len(a['diagErrs']) == 0, (f'S2 {mode}: JS 오류 0', a['diagErrs']))
        g0 = a['g']
        assert_true(g0 is not None, (f'S2 {mode}: 손님 유지(유형 복구 포함)', a['g'], a['lastLoad633']))
        if mode == 'legacy_idle_room_deleted':
            assert_true(g0['state'] == 'toExit', (f'S2 {mode}: 로드 직후 안전 퇴장 상태', g0))
            assert_true(a['lastLoad633'] and a['lastLoad633']['exits'] >= 1, (f'S2 {mode}: 안전 퇴장 기록', a['lastLoad633']))
            assert_true(a['m633stats']['toastCount'] >= 1 and '안전하게 정산' in a['toast'], (f'S2 {mode}: 정산 안내 토스트', a['toast'], a['m633stats']))
        else:
            assert_true(g0['state'] == 'toRoom' and g0['paid'] == sv['paid'] and g0['pathLen'] > 0, (f'S2 {mode}: 로드 직후 자동 재개(toRoom)', g0))
            assert_true(a['lastLoad633'] and a['lastLoad633']['rooms'] >= 1, (f'S2 {mode}: m633 load 재개 기록', a['lastLoad633']))
            if mode == 'legacy_idle_nokind':
                assert_true(g0['kind'] is not None and g0['isGuest'] is True, (f'S2 {mode}: 손님 유형(kind/isGuest) 복구', g0, a['m633stats']))
        prepw = pg.evaluate(PREP_WATCH_JS, sv['id'])
        assert_true(prepw['n'] == 1 and prepw['id'] == sv['id'], (f'S2 {mode}: 재개 손님 1명만 추적', prepw))
        skip_opening(pg)
        pg.wait_for_timeout(120)
        w = pg.evaluate(WATCH_JS, [sv['id'], 70])
        print(f'[S2 {mode} watch]', json.dumps({k: w.get(k) for k in ('seen', 'inRoom', 'gone', 'bad', 'maxStale', 'paidDelta', 'paidChanges', 'checkinsDelta', 'revRoomDelta', 'ghosts', 'nGuests')}, ensure_ascii=False)[:500])
        if mode == 'legacy_idle_room_deleted':
            assert_true(len(w['seen']) >= 1 and w['gone'] is True, (f'S2 {mode}: 로드 후 안전 퇴장 완료', w['seen']))
            assert_true(len(w['bad']) == 0, (f'S2 {mode}: 정지 상태 0', w['bad']))
        else:
            assert_true(w['inRoom'] is True and w['gone'] is True, (f'S2 {mode}: toRoom → inRoom → 정상 체크아웃', w['seen']))
            assert_true(len(w['bad']) == 0 and w['maxStale'] < 3.5, (f'S2 {mode}: 정지 0', w['bad'], w['maxStale']))
        assert_true(w['paidDelta'] == 0 and w['paidChanges'] == 0, (f'S2 {mode}: 중복 결제 0', w['paidDelta'], w['paidChanges']))
        assert_true(w['checkinsDelta'] == 0 and w['revRoomDelta'] <= 0.001, (f'S2 {mode}: 재체크인·방 매출 중복 0', w['checkinsDelta'], w['revRoomDelta']))
        assert_true(w['ghosts'] == 0 and w['nGuests'] == 0, (f'S2 {mode}: 예약 해제·유령 0·손님 목록 비움', w['ghosts'], w['nGuests']))
        assert_true(all(len(x['reserved']) == 0 for x in w['reserved']), (f'S2 {mode}: 잔존 예약 0', w['reserved']))
        assert_true(len(errs) == 0, (f'S2 {mode} errs', errs[:4]))
        out[mode] = {'mutate': mut, 'after': {k: a.get(k) for k in ('active', 'g', 'lastLoad633', 'toast', 'm633stats')}, 'watch': w}
        ctx.close()
    report['S2_legacy_idle'] = out


# =============================================================================
# S3 — 이동 실패 강제: (a) 목표 삭제 로드 (b) 경로 차단 라이브
# =============================================================================
def scenario_s3_failure_defense(b, URL, report):
    out = {}
    # (a) toRoom 저장본에서 목표 침대 삭제 → 로드 즉시 안전 퇴장
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate("(" + SETUP_HOTEL_JS + ")()")
    assert_true(setup['rooms'] == ['valid'] * 4, ('S3a: 셋업', setup))
    pg.wait_for_timeout(250)
    pg.evaluate(CLOSE_GOAL_MODAL_JS)
    sv = pg.evaluate(ISOLATE_TO_ROOM_SAVE_JS, 0)
    assert_true(sv['found'] is True, ('S3a: toRoom 저장본 준비', sv.get('states')))
    mut = pg.evaluate(LIVE_MUTATE_RELOAD_JS, 'target_deleted')
    print('[S3a mutate]', json.dumps(mut, ensure_ascii=False)[:200])
    assert_true(mut.get('ok') is True and mut.get('gid') == sv['id'], ('S3a: 목표 삭제 변조 대상 동일', mut, sv['id']))
    pg.wait_for_timeout(1100)   # location.reload() + 부트(오프닝 정지 상태)
    a = pg.evaluate(AFTER_RELOAD_JS, sv['id'])
    print('[S3a after reload]', json.dumps({k: a.get(k) for k in ('g', 'badStates', 'idleBad', 'lastLoad633', 'toast', 'ghosts', 'm633stats')}, ensure_ascii=False)[:700])
    assert_true(len(a['badStates']) == 0 and len(a['idleBad']) == 0, ('S3a: 로드 직후 영구 idle 0', a['badStates'], a['idleBad']))
    g0 = a['g']
    assert_true(g0 is not None and g0['state'] == 'toExit', ('S3a: 목표 삭제 → 즉시 안전 퇴장 상태', g0))
    assert_true(a['lastLoad633'] and a['lastLoad633']['exits'] >= 1, ('S3a: 안전 퇴장 기록', a['lastLoad633']))
    assert_true(a['m633stats']['toastCount'] >= 1 and '안전하게 정산' in a['toast'], ('S3a: 정산 안내 토스트', a['toast'], a['m633stats']))
    assert_true(a['ghosts']['total'] == 0, ('S3a: 유령 예약 0', a['ghosts']))
    prepw = pg.evaluate(PREP_WATCH_JS, sv['id'])
    assert_true(prepw['n'] == 1 and prepw['id'] == sv['id'], ('S3a: 재개 손님 1명만 추적', prepw))
    skip_opening(pg)
    pg.wait_for_timeout(120)
    w = pg.evaluate(WATCH_JS, [sv['id'], 30])
    print('[S3a watch]', json.dumps({k: w.get(k) for k in ('seen', 'gone', 'bad', 'paidDelta', 'paidChanges', 'checkinsDelta', 'revRoomDelta', 'ghosts', 'nGuests')}, ensure_ascii=False)[:400])
    assert_true(w['gone'] is True and len(w['bad']) == 0, ('S3a: 30게임초 내 안전 퇴장 완료 · 정지 0', w['seen'], w['bad']))
    assert_true(w['paidDelta'] == 0 and w['paidChanges'] == 0 and w['checkinsDelta'] == 0 and w['revRoomDelta'] <= 0.001, ('S3a: 중복 결제·재체크인 0', w))
    assert_true(w['ghosts'] == 0 and w['nGuests'] == 0 and all(len(x['reserved']) == 0 for x in w['reserved']), ('S3a: 예약·유령 0 · 수용량 반환', w['ghosts'], w['reserved']))
    assert_true(len(errs) == 0, ('S3a errs', errs[:4]))
    out['target_deleted'] = {'mutate': mut, 'after': {k: a.get(k) for k in ('g', 'lastLoad633', 'toast')}, 'watch': w}
    ctx.close()

    # (b) 이동 중 경로 차단(벽으로 둘러싸기) → 일정 시간 내 복구/안전 퇴장
    ctx2, pg2, errs2 = boot(b, URL)
    setup2 = pg2.evaluate("(" + SETUP_HOTEL_JS + ")()")
    assert_true(setup2['rooms'] == ['valid'] * 4, ('S3b: 셋업', setup2))
    pg2.wait_for_timeout(250)
    pg2.evaluate(CLOSE_GOAL_MODAL_JS)
    sv2 = pg2.evaluate(ISOLATE_TO_ROOM_SAVE_JS, 0)
    assert_true(sv2['found'] is True, ('S3b: toRoom 저장본 준비', sv2.get('states')))
    reload_paused(pg2)
    skip_opening(pg2)
    pg2.wait_for_timeout(100)
    # 손님 위치 확인 후 주변 4칸을 벽으로 막는다 (경로 차단 강제)
    blk = pg2.evaluate("""(gid) => {
      const G = __HA.G; const g = G.guests.find(x => String(x.id) === String(gid));
      if (!g) return { ok: false, why: 'no-guest' };
      const f = g.floor | 0; const M = __HA_M61__.__M;
      const fl = M.floors[f]; const tx = Math.round(g.x), ty = Math.round(g.y);
      const blocked = [];
      for (const d of [[1,0],[-1,0],[0,1],[0,-1]]) {
        const nx = tx + d[0], ny = ty + d[1];
        if (nx < 0 || ny < 0 || nx >= G.cols || ny >= G.rows) continue;
        const t = fl.tiles[ny] && fl.tiles[ny][nx]; if (!t) continue;
        t.wall = true; t.door = false; blocked.push([nx, ny]);
      }
      __HA_M61__.refreshAll();
      const before = { state: g.state, x: g.x, y: g.y, pathLen: g.path ? g.path.length : 0 };
      /* 경로가 남아 있으면 벽을 지나치게 되므로 그대로 강제 재계산 유도 */
      let n = 0; const seen = []; const bad = []; let maxStale = 0; let paid0 = g.paid || 0; let paidChanges = 0; let prevPaid = paid0;
      const checkins0 = G.stats.checkins; const rev0 = (G.daily.rev.room || 0); let dayReset = false; const day0 = G.day;
      G.spawnT = 99999;
      for (let i = 0; i < 600; i++) {
        __HA.simulate(0.05); if (G.spawnT < 50000) G.spawnT = 99999;
        if (G.day !== day0) dayReset = true;
        const gg = G.guests.find(x => String(x.id) === String(gid)) || null;
        const st = gg ? gg.state : 'gone';
        if (seen[seen.length - 1] !== st) seen.push(st);
        if (gg) {
          if (Math.abs((gg.paid || 0) - prevPaid) > 0.001) { paidChanges++; prevPaid = gg.paid || 0; }
          if (['idle', 'stuck', 'resume'].indexOf(gg.state) !== -1) bad.push(gg.state);
        }
        const rep = __HA_M633__.idleReport();
        for (const r of rep) if (r.stale > maxStale) maxStale = r.stale;
        if (!gg) { n = i; break; }
        n = i;
      }
      const gg = G.guests.find(x => String(x.id) === String(gid)) || null;
      return { ok: true, blocked: blocked, before: before, seen: seen, ticks: n, gone: !gg,
        final: gg ? { state: gg.state, pathLen: gg.path ? gg.path.length : 0 } : null, bad: bad, maxStale: Math.round(maxStale * 100) / 100,
        paidDelta: Math.round(((gg ? (gg.paid || 0) : prevPaid) - paid0) * 100) / 100, paidChanges: paidChanges,
        checkinsDelta: G.stats.checkins - checkins0, revRoomDelta: dayReset ? 0 : Math.round(((G.daily.rev.room || 0) - rev0) * 100) / 100,
        ghosts: __HA_M632__.ghostReport().total, nGuests: G.guests.length, reserved: __HA_M632__.reservations(),
        m633stats: __HA_M633__.stats(), wallBlocks: __HA_M63__.stats().wallBlocks || 0, t: Math.round(G.gameTime * 100) / 100 };
    }""", sv2['id'])
    print('[S3b block]', json.dumps({k: blk.get(k) for k in ('ok', 'blocked', 'before', 'seen', 'ticks', 'gone', 'final', 'bad', 'maxStale', 'paidChanges', 'ghosts', 'wallBlocks')}, ensure_ascii=False)[:600])
    assert_true(blk.get('ok') is True, ('S3b: 차단 준비', blk))
    assert_true(blk['gone'] is True, ('S3b: 경로 차단 후 30게임초 안에 안전 퇴장/복구 완료 (영구 idle 0)', blk.get('seen'), blk.get('final')))
    assert_true(len(blk['bad']) == 0 and blk['maxStale'] < 4.0, ('S3b: idle/stuck 잔존 0 · 정지 4게임초 미만', blk['bad'], blk['maxStale']))
    assert_true(blk['paidChanges'] == 0 and blk['checkinsDelta'] == 0 and blk['revRoomDelta'] <= 0.001, ('S3b: 중복 결제·재체크인 0', blk))
    assert_true(blk['ghosts'] == 0 and blk['nGuests'] == 0 and all(len(x['reserved']) == 0 for x in blk['reserved']), ('S3b: 예약 해제·유령 0 · 수용량 반환', blk['ghosts'], blk['reserved']))
    assert_true(len(errs2) == 0, ('S3b errs', errs2[:4]))
    out['path_blocked_live'] = blk
    report['S3_failure_defense'] = out
    ctx2.close()


# =============================================================================
# S4 — 다층 방치수익 전 층 합산 (1F vs 5F 화면 동일)
# =============================================================================
def scenario_s4_offline_all_floors(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate("(" + SETUP_HOTEL_JS + ")()")
    assert_true(setup['rooms'] == ['valid'] * 4 and setup['unlocks'] == [True] * 4, ('S4: 셋업', setup))
    pg.wait_for_timeout(250)
    pg.evaluate(CLOSE_GOAL_MODAL_JS)
    r = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 60000;
      const hBase = __HA_M40__.offlineHourly(); const cBase = __HA_M40__.offlineCalc(7200000);
      /* 2F 방 2실 + 5F 방 1실 추가 */
      __HA_M61__.switchFloor(1, { force: true });
      const r1 = __HA_M63__.buildKindAt('room', {x1:7, y1:2, x2:10, y2:5});
      const r2 = __HA_M63__.buildKindAt('room', {x1:12, y1:2, x2:15, y2:5});
      __HA_M61__.switchFloor(4, { force: true });
      try { __HA_M61__.ensureLanding(4, { noSave: true }); } catch (e0) {}
      const r3 = __HA_M63__.buildKindAt('room', {x1:7, y1:2, x2:10, y2:5});
      const res = { build: [r1 && r1.zone ? r1.zone.status : null, r2 && r2.zone ? r2.zone.status : null, r3 && r3.zone ? r3.zone.status : null] };
      const probe = (f) => { __HA_M61__.switchFloor(f, { force: true }); return { active: __HA_M61__.active(), hourly: __HA_M40__.offlineHourly(), calc: __HA_M40__.offlineCalc(7200000), hourly8: __HA_M40__.offlineCalc(8 * 3600 * 1000) }; };
      res.base = { hourly: hBase, rooms: cBase.rooms, amt: cBase.amt };
      res.f0 = probe(0); res.f1 = probe(1); res.f4 = probe(4);
      /* 기대값: 해금된 전 층(0..4) valid 객실 roomRate 합 × 6 × 평판 배수 */
      const M = __HA_M61__.__M; let n = 0, sum = 0; const perFloor = [];
      for (let f = 0; f < M.floors.length; f++) {
        const fl = M.floors[f]; if (!fl || (f > 0 && !fl.unlocked)) continue;
        let fn = 0; for (const z of (fl.zones || [])) { if (z && z.type === 'room' && z.status === 'valid') { fn++; n++; sum += __HA.roomRate(z); } }
        perFloor.push(fn);
      }
      const rep = (typeof repStars === 'function') ? repStars() : 3;
      const mult = 1 + Math.max(0, Math.min(0.25, (rep - 3) * 0.05));
      res.expected = { rooms: n, rateSum: sum, hourly: Math.round(sum * 6 * mult), perFloor: perFloor, rep: Math.round(rep * 100) / 100 };
      return res;
    }""")
    print('[S4 offline]', json.dumps(r, ensure_ascii=False)[:800])
    assert_true(r['build'] == ['valid', 'valid', 'valid'], ('S4: 2F 방 2실 + 5F 방 1실 건설', r['build']))
    assert_true(r['expected']['rooms'] == 7 and r['expected']['perFloor'][0] == 4 and r['expected']['perFloor'][1] == 2 and r['expected']['perFloor'][4] == 1, ('S4: 전 층 객실 수 7 (1F4·2F2·5F1)', r['expected']))
    assert_true(r['f0']['hourly'] == r['f4']['hourly'] == r['f1']['hourly'] == r['expected']['hourly'], ('S4: 1F/2F/5F 어느 화면에서 봐도 방치수익 동일(전 층 합산)', r['f0']['hourly'], r['f4']['hourly'], r['expected']['hourly']))
    assert_true(r['f0']['calc']['rooms'] == 7 and r['f4']['calc']['rooms'] == 7 and r['f1']['calc']['rooms'] == 7, ('S4: 방치수익 객실 수 = 7실', r['f0']['calc'], r['f4']['calc']))
    assert_true(r['f0']['calc']['amt'] == r['f4']['calc']['amt'] == r['f1']['calc']['amt'], ('S4: 2시간 방치 수익 동일', r['f0']['calc']['amt'], r['f4']['calc']['amt']))
    assert_true(r['f0']['hourly'] > r['base']['hourly'] and r['f0']['calc']['rooms'] > r['base']['rooms'], ('S4: 전 층 합산이 1F 단독(구 동작)보다 큼', r['base'], r['f0']['hourly']))
    assert_true(r['f0']['hourly8'] == r['f4']['hourly8'], ('S4: 8시간 캡 계산도 동일', r['f0']['hourly8']['amt'], r['f4']['hourly8']['amt']))
    assert_true(len(errs) == 0, ('S4 errs', errs[:4]))
    report['S4_offline_all_floors'] = r
    ctx.close()


# =============================================================================
# S5 — 3F 노란 라벨 가림 0px · 시설등급 다음 행동 문구 · 스크린샷
# =============================================================================
def scenario_s5_label_tip_screenshot(b, URL, report):
    SHOTS.mkdir(exist_ok=True)
    # ---------- (1) 3F 라벨 가림 0px ----------
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate("(" + SETUP_HOTEL_JS + ")({cash: 90000, nostaff: true, unlockAll: false})")
    assert_true(setup['rooms'] == ['valid'] * 4, ('S5: 1F 준비', setup['rooms']))
    pg.evaluate("""() => { const G = __HA.G; G.cash = 90000; G.goals.completed = 1; G.spawnT = 99999; G.guests.length = 0;
      __HA_M61__.unlock(1, { force: true }); __HA_M61__.unlock(2, { force: true }); __HA_M61__.switchFloor(2, { force: true }); }""")
    pg.wait_for_timeout(700)
    pg.evaluate(CLOSE_GOAL_MODAL_JS, 500)
    pg.evaluate("""() => { window.__HA_PILL_LOG_ON__ = true; window.__HA_PILL_LOG__ = []; window.__HA_PILL_STATS__ = { total: 0, clipped: 0, minX: 9999, maxX: -1 }; }""")
    pg.wait_for_timeout(600)
    lab = pg.evaluate("""() => {
      const rect = (el) => { if (!el) return null; const b = el.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; };
      const vr = document.getElementById('viewport').getBoundingClientRect();
      const st = document.querySelector('.side-tools'); const rail = document.getElementById('m61FloorRail');
      const obs = [];
      if (st && st.getBoundingClientRect().width > 2) { const b = st.getBoundingClientRect(); obs.push({ name: '.side-tools', l: b.left - vr.left, t: b.top - vr.top, r: b.right - vr.left, b: b.bottom - vr.top }); }
      if (rail && rail.getBoundingClientRect().width > 2) { const b = rail.getBoundingClientRect(); obs.push({ name: '#m61FloorRail', l: b.left - vr.left, t: b.top - vr.top, r: b.right - vr.left, b: b.bottom - vr.top }); }
      const pills = (window.__HA_PILL_LOG__ || []).slice(-30);
      const W = 384;
      const overlaps = []; const roomPills = [];
      for (const p of pills) {
        const hh = 17; const y0 = p.y - hh / 2, y1 = p.y + hh / 2;
        let hit = false;
        for (const o of obs) { if (p.x1 > o.l + 0.5 && p.x0 < o.r - 0.5 && y1 > o.t + 0.5 && y0 < o.b - 0.5) { hit = true; overlaps.push({ text: p.text, x0: p.x0, x1: p.x1, y: p.y, obs: o.name, obsL: Math.round(o.l * 10) / 10 }); } }
        if (/방 [12] · 400원/.test(p.text)) roomPills.push({ text: p.text, x0: p.x0, x1: p.x1, raw0: p.raw0, y: p.y, clamped: p.clamped, hit: hit });
      }
      return { obs: obs, pills: pills, overlaps: overlaps, roomPills: roomPills, active: __HA_M61__.active(), stats: window.__HA_PILL_STATS__ };
    }""")
    print('[S5 label]', json.dumps({'obs': lab['obs'], 'overlaps': lab['overlaps'], 'roomPills': lab['roomPills'], 'active': lab['active']}, ensure_ascii=False)[:700])
    assert_true(lab['active'] == 2, ('S5: 3F 화면', lab['active']))
    assert_true(len(lab['roomPills']) >= 1, ('S5: 3F 방 슬롯 라벨 기록', lab['pills']))
    assert_true(len(lab['overlaps']) == 0, ('S5: 우측 툴바·층 레일 뒤로 가려지는 라벨 0개 (가림 0px)', lab['overlaps']))
    side = [o for o in lab['obs'] if o['name'] == '.side-tools']
    assert_true(len(side) == 1, ('S5: 우측 툴바 관찰', lab['obs']))
    for rp in lab['roomPills']:
        assert_true(rp['x1'] <= side[0]['l'] - 2.9 and rp['x0'] >= 3, ('S5: 방 슬롯 라벨이 툴바 왼쪽 안전 여백 안(겹침 0)', rp, side[0]['l']))
    assert_true(any(rp['clamped'] for rp in lab['roomPills']), ('S5: 방 슬롯 라벨이 우측 한계로 클램프됨', lab['roomPills']))
    assert_true(lab['stats']['clipped'] == 0, ('S5: 알약 잘림 0', lab['stats']))
    shot_3f = SHOTS / '_m633_s_3f.png'
    pg.evaluate(CLOSE_GOAL_MODAL_JS, 350)
    pg.wait_for_timeout(150)
    pg.screenshot(path=str(shot_3f))
    ctx.close()
    assert_true(len(errs) == 0, ('S5 label errs', errs[:4]))

    # ---------- (2) 평점 정체 시설등급 안내 다음 행동 ----------
    ctxT, pgT, errsT = boot(b, URL)
    tip = pgT.evaluate("""() => {
      const inf = __HA_M63__.ratingInfo();
      const f = inf.factors.find(x => x.k === 'grade');
      return { tip: f ? f.tip : null, weakest: inf.weakest, stars: inf.stars };
    }""")
    print('[S5 rating tip]', json.dumps(tip, ensure_ascii=False)[:300])
    assert_true(tip['tip'] and '청결·가구·시설 추가' in tip['tip'], ('S5: 시설등급 안내에 다음 행동 문구', tip))
    toast = pgT.evaluate("""() => {
      const G = __HA.G; G.tutDone = true;
      try { __HA_M46__.guide && __HA_M46__.guide.skip && __HA_M46__.guide.skip(); } catch (e) {}
      G.rep = { clean: 60, wait: 60, grade: 20, kind: 60, price: 60 };
      G.stats.reviewsTotal = Math.max(5, G.stats.reviewsTotal || 0);
      G.spawnT = 99999;
      __HA.simulate(0.05);
      G.gameTime += 50;
      __HA.simulate(0.05);
      const el = document.getElementById('toast');
      return { text: el ? (el.textContent || '').replace(/\\s+/g, ' ').trim() : '', stars: __HA_M63__.ratingInfo().stars };
    }""")
    print('[S5 rating toast]', json.dumps(toast, ensure_ascii=False)[:300])
    # M6.5 의도적 사양 변경 [동명님 #13993 · 뮤즈 #542]: 평점 토스트 결론형 — '새 시설을 열면 별점이 쑥 올라가요!'
    assert_true('새 시설을 열면 별점이 쑥 올라가요!' in toast['text'], ('S5: 평점 정체 토스트 결론형', toast))
    assert_true(len(errsT) == 0, ('S5 tip errs', errsT[:4]))
    ctxT.close()

    # ---------- (3) 스크린샷 패널: 5F 재접속 재개 / 3F 라벨 / 방치수익 전 층 합산 모달 ----------
    # 패널 A: 5F 화면에서 저장→재로드(시뮬 정지 순간) → toRoom 재개 상태
    ctxA, pgA, errsA = boot(b, URL)
    pgA.evaluate("(" + SETUP_HOTEL_JS + ")()")
    pgA.wait_for_timeout(250)
    pgA.evaluate(CLOSE_GOAL_MODAL_JS)
    svA = pgA.evaluate(ISOLATE_TO_ROOM_SAVE_JS, 4)
    assert_true(svA['found'] is True, ('S5 shot: 5F toRoom 저장', svA.get('states')))
    reload_paused(pgA)
    skip_opening(pgA)
    pgA.wait_for_timeout(120)
    aA = pgA.evaluate(AFTER_RELOAD_JS, svA['id'])
    pgA.evaluate(CLOSE_GOAL_MODAL_JS, 400)
    shot_a = SHOTS / '_m633_s_5f.png'
    pgA.screenshot(path=str(shot_a))
    ctxA.close()

    # 패널 C: 전 층 방치수익 모달 (1F 4실 + 2F 2실 + 5F 1실 = 7실)
    ctxC, pgC, errsC = boot(b, URL)
    pgC.evaluate("(" + SETUP_HOTEL_JS + ")()")
    pgC.wait_for_timeout(250)
    pgC.evaluate(CLOSE_GOAL_MODAL_JS)
    offC = pgC.evaluate("""() => {
      const G = __HA.G; G.cash = 60000;
      __HA_M61__.switchFloor(1, { force: true });
      __HA_M63__.buildKindAt('room', {x1:7, y1:2, x2:10, y2:5});
      __HA_M63__.buildKindAt('room', {x1:12, y1:2, x2:15, y2:5});
      __HA_M61__.switchFloor(4, { force: true });
      try { __HA_M61__.ensureLanding(4, { noSave: true }); } catch (e0) {}
      __HA_M63__.buildKindAt('room', {x1:7, y1:2, x2:10, y2:5});
      __HA_M61__.switchFloor(4, { force: true });
      return { hourly: __HA_M40__.offlineHourly(), rooms: __HA_M40__.offlineCalc(7200000).rooms };
    }""")
    print('[S5 shot offline]', json.dumps(offC, ensure_ascii=False)[:200])
    assert_true(offC['rooms'] == 7, ('S5 shot: 전 층 7실 방치수익', offC))
    pgC.wait_for_timeout(2200)
    pgC.evaluate(CLOSE_GOAL_MODAL_JS, 400)
    mod = pgC.evaluate("""() => {
      try { closeModal(); } catch (e) {}
      __HA_M40__.prepareOffline(7200);
      const shown = __HA_M40__.showOffline();
      return { shown: shown, title: (document.getElementById('modalTitle') || {}).textContent || '', body: (document.getElementById('modalBody') || {}).innerText ? document.getElementById('modalBody').innerText.replace(/\\s+/g, ' ') : '' };
    }""")
    print('[S5 shot modal]', json.dumps(mod, ensure_ascii=False)[:300])
    assert_true(mod['shown'] is True and '객실 7실' in mod['body'], ('S5: 방치수익 모달 전 층 7실 표기', mod))
    pgC.wait_for_timeout(250)
    shot_c = SHOTS / '_m633_s_off.png'
    pgC.screenshot(path=str(shot_c))
    ctxC.close()
    assert_true(len(errsA) == 0 and len(errsC) == 0, ('S5 shot errs', errsA[:2], errsC[:2]))

    compose([str(shot_a), str(shot_3f), str(shot_c)],
            'M6.5.6 — 재접속 이동 손님 정상 재개 · 3F 라벨 가림 0 · 방치수익 전 층 합산 (384×824)',
            '5F 보는 중 저장→재로드: 결제 손님 toRoom 정상 재개(idle 0) · 3F 방 라벨 우측 툴바 겹침 0px · 1F/5F 어느 화면에서도 방치수익 7실 합산 동일',
            ['1. 5F 재접속 — 결제 손님 toRoom 재개 (정지 0)', '2. 3F 방 슬롯 라벨 — 툴바 뒤 가림 0px', '3. 방치수익 — 1F+2F+5F 7실 합산 (화면 무관 동일)'],
            'tests/m633_idle_guest_qa.py · S1/S4/S5 · BUILD=M6.5.6',
            str(SHOTS / 'm633_idle_recovery_and_offline.png'))
    for f in [shot_a, shot_3f, shot_c]:
        try:
            f.unlink()
        except Exception:
            pass
    report['S5_label_tip_screenshot'] = {'obs': lab['obs'], 'overlaps': lab['overlaps'], 'roomPills': lab['roomPills'], 'pillStats': lab['stats'],
                                          'ratingTip': tip, 'ratingToast': toast, 'offlineModal': mod,
                                          'screenshot': 'screenshots/m633_idle_recovery_and_offline.png'}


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
        plan = [('S0', scenario_s0_static), ('S1', scenario_s1_resume_cycle), ('S2', scenario_s2_legacy_idle),
                ('S3', scenario_s3_failure_defense), ('S4', scenario_s4_offline_all_floors), ('S5', scenario_s5_label_tip_screenshot)]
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
    out = DATA / 'm633_report.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'\n[ALL PASS] M6.5.6 QA — report: {out} ({time.time() - t0:.1f}s)')


if __name__ == '__main__':
    main()
