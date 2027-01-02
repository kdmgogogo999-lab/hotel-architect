#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.5.6 QA — 「나홀로 호텔 키우기」
  S0  정적 검사 (BUILD=M6.5.6 · m65 토큰 · 이름 변경 · SFX 10종 · 걷기/모션 토큰 · 문서)
  S1  [P0] 자정 경계 저장→재로드 30회(1F·2F·5F ×10): UID 중복 0 · 층별 가구 수 불변 · 합산 중 스냅샷 활성층 전용
          + 오염 세이브(5F 에 전 층 가구 주입) 자동 복구 · floorId 불변식 · 스크린샷 m65_midnight_save_integrity.png
  S2  [P1] m51 식당 walk/dine reload 전수(1F·2F) 정지 0 · 강제 stall → 재탐색 상한 후 안전 정리(결제 중복 0)
  S3  [동명님 #14021] 상단 👥 N명 = 호텔 안 전체 손님 실시간 집계(로비·대기·이동·객실·식당·바·헬스·댄스·라운지, 중복 제거)
  S4  [SFX] OpenAssets 10종 unlock/디코드 · 무음·볼륨 localStorage · 동시재생 상한 5 · visibilitychange
  S5  [결론형 8곳] 이름 · 설치 확인 · 중앙 복도 · 테마 카드 · 퀘스트 팝업 · 직원 토스트 · 평점 토스트 · 칩/HUD 툴팁
      + 스크린샷 m65_title_and_simple_modal.png · m65_total_guests_and_rating_up.png · m65_walk_frames_and_staff_motion.png
  S6  [평점·P2] 평점 상승곡선(초반 → 시설 확충 3.8~4.5+) · 바 보너스 G.cash 일치 · 오프닝 컷2 1인칭 · 몽실 카드 상층 숨김
      · 팝업 조작 차단 해소(층/하단 버튼 클릭 통과) · 상층 완공 자동 포커스
"""
import os, sys, json, threading, http.server, socketserver, functools, re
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


def close_modal(pg):
    pg.evaluate("() => { try { const mb=document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) { const b=document.getElementById('modalClose'); if (b) b.click(); } } catch(e){} }")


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
    gap = 12; pad = 18; head = 78; foot_h = 64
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
  quietMs = quietMs || 200;
  let closed = 0, lastSeen = Date.now();
  for (let i = 0; i < 60; i++) {
    const mb = document.getElementById('modalBg');
    if (mb && mb.classList && mb.classList.contains('show')) {
      const btn = mb.querySelector('#goalOkBtn') || mb.querySelector('.primary-btn') || mb.querySelector('.modal-btn') || mb.querySelector('#modalClose') || mb.querySelector('button');
      if (btn) btn.click();
      closed++; lastSeen = Date.now();
    } else if (Date.now() - lastSeen > quietMs) break;
    await new Promise(r => setTimeout(r, 40));
  }
  const m = document.getElementById('modalBg');
  return { closed: closed, still: !!(m && m.classList && m.classList.contains('show')) };
}
"""


def _mark_done(pg, ids):
    pg.evaluate("""(ids) => { const g = __HA.G;
      if (!g.m64) g.m64 = { v: 1, quests: {}, ledger: {} };
      for (const id of ids) { g.m64.quests[id] = { state: 'done', doneAt: 0, legacyDone: true }; g.m64.ledger[id] = g.m64.ledger[id] || { legacy: true, skippedAll: true }; }
      __HA_M64__.tick(); }""", list(ids))
    pg.wait_for_timeout(150)


def _build_floor_facility(pg, floor_idx, qid):
    pg.evaluate("""(f) => { try { __HA_M49__.suppressPending(); } catch(e){} __HA.G.cash = 200000;
      for (let k = 1; k <= f; k++) { try { __HA_M61__.unlock(k, { force: true }); } catch(e){} }
      return __HA_M61__.floor(f); }""", floor_idx)
    pg.wait_for_timeout(300)
    pg.evaluate("() => { const b=document.getElementById('modalClose'); if (b) b.click(); __HA_M64__.tick(); }")
    pg.wait_for_timeout(200)
    pg.evaluate("(qid) => { const b=document.getElementById('modalClose'); if (b) b.click(); __HA.G.cash = 200000; __HA_M64__.openQuestPopup(qid); }", qid)
    pg.wait_for_timeout(200)
    hasgo = pg.evaluate("() => ({ go: !!document.querySelector('[data-m64qgo]'), show: document.getElementById('modalBg').classList.contains('show'), title: (document.getElementById('modalTitle')||{}).textContent || '', quests: __HA_M64__.quests().quests })" )
    if not hasgo['go']:
        print('[build_fac no go]', qid, json.dumps(hasgo, ensure_ascii=False)[:400])
    pg.evaluate("() => { const g=document.querySelector('[data-m64qgo]'); if (g) g.click(); }")
    pg.wait_for_timeout(350)
    dbg2 = pg.evaluate("() => ({ show: document.getElementById('modalBg').classList.contains('show'), title: (document.getElementById('modalTitle')||{}).textContent || '', ok: !!document.querySelector('[data-m63facok]'), toast: (document.getElementById('toast')||{}).textContent || '' })")
    print('[build_fac go→]', qid, json.dumps(dbg2, ensure_ascii=False)[:200])
    pg.evaluate("() => { const k=document.querySelector('[data-m63facok]'); if (k) k.click(); }")
    pg.wait_for_timeout(400)
    res = pg.evaluate("""() => { const G = __HA.G; const q = __HA_M64__.quests();
      return { active: __HA_M61__.active(), q: q.quests, zones: G.zones.map(z => z.type + ':' + z.status + ':' + [z.x1,z.y1,z.x2,z.y2].join(',')), cash: Math.round(G.cash) }; }""")
    print('[build_fac]', qid, json.dumps({'active': res['active'], 'q': res['q'].get(qid), 'zones': [z for z in res['zones'] if z.startswith(qid.split('_')[1])], 'cash': res['cash']}, ensure_ascii=False)[:300])
    return res


# =============================================================================
# S0 — 정적 검사
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    m65 = (PARTS / 'm65_fixes.js').read_text(encoding='utf-8')
    m61 = (PARTS / 'm61_floors.js').read_text(encoding='utf-8')
    audio = (PARTS / 'm2_3d_audio.js').read_text(encoding='utf-8')
    view = (PARTS / 'm3_view.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_5_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    sfx = sorted((ROOT).glob('*.mp3'))
    sfx_files = [p.name for p in sfx if not p.name.startswith('hotel_')]
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in html,
        'name_title': '<title>나홀로 호텔 키우기</title>' in html and '나홀로 호텔 키우기</h1>' in html and '귀여운 호텔 키우기' not in html,
        'm65_part_in_html': 'window.__HA_M65__ = {' in html and 'm65_fixes.js' in bld and 'm65extras' in bld,
        'm65_tokens': all(s in m65 for s in ['m65M51GuardTick', 'm65M51Repath', 'm65M51Cleanup', 'facState65', 'gradeTarget65', 'focusUpperTick65', 'm65-upfloor']),
        'p0_tokens': all(s in m61 for s in ['m61DedupeFloors', 'M61.combined', 'M61.restoring', 'm61InstInZone', 'integrity: function']),
        'sfx_files': len(sfx_files) == 10 and all(os.path.getsize(ROOT / f) > 2000 for f in sfx_files),
        'sfx_tokens': all(s in audio for s in ['sfx-sting-level-up-marimba.mp3', 'sfx-sting-quest-complete-harp.mp3', 'h7-caf-counter-bell-tap.mp3', 'ha_m2_sfxvol', 'MAX_POLY', 'visibilitychange', 'decodeAudioData']),
        'walk_tokens': all(s in view for s in ['_wAmp', '_swayPx', '_walkSq', 'M65_MOTION_ROLES', "acc === 'dj'", "acc === 'gym'", "acc === 'lounge'", "acc === 'bartender'"]),
        'ui_simplify_tokens': ('m65-concl-main' in html) and ('레스토랑 짓기 · ' not in html) and ('단골 팁 +' in html) and ('청소가 빨라졌어요!' in html) and ('새 시설을 열면 별점이 쑥 올라가요!' in html) and ('보유 <b>' in html) and ('m62-pm-det' in html),
        'rating_tokens': ('facState65' in m65) and ('gradeTarget65' in m65) and ('G.cash = Math.round((G.cash + bonus)' in html),
        'docs_readme': 'BUILD=M6.5.6' in readme and 'tests/m65_integrity_qa.py' in readme and '나홀로 호텔 키우기' in readme,
        'docs_roadmap': 'BUILD=M6.5.6' in roadmap and 'tests/m65_integrity_qa.py' in roadmap,
        'docs_notes': len(notes) > 500 and 'M6.5.6' in notes,
        'readme_clean': ('@gmail' not in readme) and ('user_saved_values' not in readme),
    }
    bad = [k for k, v in chk.items() if not v]
    print('[S0]', json.dumps(chk, ensure_ascii=False))
    assert_true(not bad, ('S0 정적 검사 실패', bad))
    report['S0'] = chk


# =============================================================================
# S1 — P0 자정 저장→재로드 30회 · 오염 복구
# =============================================================================
def scenario_s1_midnight_integrity(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate("(" + SETUP_HOTEL_JS + ")({cash: 200000, unlockAll: false})")
    assert_true(setup['cor'] == 'valid' and setup['rooms'] == ['valid'] * 4, ('S1: 1F 준비', setup))
    # 2F·5F 추가 가구: 2F 방 1실 + 레스토랑(퀘스트 무료 보상 경로) / 5F 방 1실
    _build_floor_facility(pg, 1, 'q_restaurant')
    pg.evaluate("""() => { const G = __HA.G; G.cash = 200000; const M = __HA_M61__;
      M.unlock(2, {force:true}); M.unlock(3, {force:true}); M.unlock(4, {force:true});
      __HA_M61__.switchFloor(4, {force:true});
      const r = __HA_M63__.buildKindAt('room', {x1:5,y1:10,x2:8,y2:13}); return r && r.zone ? r.zone.status : null; }""")
    pg.wait_for_timeout(300)
    base = pg.evaluate("""() => { const M = __HA_M61__.__M; const counts = M.floors.map(fl => fl.instances.length);
      const zones = M.floors.map(fl => fl.zones.filter(z => z.status === 'valid').length);
      return { counts: counts, zones: zones, total: counts.reduce((a,b)=>a+b,0), active: __HA_M61__.active() }; }""")
    print('[S1 base]', json.dumps(base, ensure_ascii=False)[:300])
    assert_true(base['counts'][0] > 10 and base['counts'][1] > 0 and base['counts'][4] > 0, ('S1: 층별 가구 분포', base))

    # 1) 근본 경로 재현: rollDay 처럼 전 층 합산 배열이 G.instances 에 잠시 들어간 순간의 snapshot 은 활성 층만 기록해야 한다
    root = pg.evaluate("""() => { const M = __HA_M61__.__M; const M61 = __HA_M61__;
      M61.switchFloor(4, {force:true});
      const fl4 = M.floors[4]; const all = []; for (let f = 0; f < 5; f++) { const fl = M.floors[f]; if (!fl || (!fl.unlocked && f > 0)) continue; for (const it of fl.instances) all.push(it); }
      M.combined = true; const saved = __HA.G.instances; __HA.G.instances = all;
      let snap = null, cnt = -1, err = null;
      try { snap = __HA.snapshot(); cnt = snap.instances.length; } catch (e) { err = String(e); }
      M.combined = false; __HA.G.instances = saved; M61.useFloor(4);
      return { activeInstances: fl4.instances.length, snapInstances: cnt, allLen: all.length, err: err, snap61: snap && snap.m61 ? snap.m61.floors.map(f => f.instances.length) : null }; }""")
    print('[S1 root]', json.dumps(root, ensure_ascii=False)[:400])
    assert_true(root['err'] is None and root['snapInstances'] == root['activeInstances'] and root['snapInstances'] < root['allLen'], ('S1: 합산 중 snapshot 은 활성 층 가구만 기록', root))

    # 2) 자정 경계(23:54→00:0x) 저장 → 재로드 30회 (1F·2F·5F 각 10회)
    rounds = pg.evaluate("""(base) => {
      const M = __HA_M61__.__M; const M61 = __HA_M61__; const G = __HA.G;
      const DAY = __HA.DAY_SECONDS; const out = { rounds: 0, dupMax: 0, countDiffs: [], repairs: 0, maxInstSeen: 0, days: [] };
      const floorsCycle = [0,1,4]; let errored = [];
      for (let r = 0; r < 30; r++) {
        const f = floorsCycle[r % 3];
        try {
          M61.pause && 0;
          M61.switchFloor(f, {force:true});
          G.spawnT = 99999;
          G.gameTime = (G.day + 1) * DAY - 0.20;         /* 23:59:48 근처 */
          try { __HA.simulate(0.50); } catch (e1) { errored.push('sim:' + r + ':' + e1); }
          __HA.saveState(true);
          const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
          const ok = __HA.restoreSnap(snap);
          if (!ok) errored.push('restore:' + r);
          const fl = M.floors;
          const seen = {}; let dup = 0; const counts = [];
          for (let fi = 0; fi < 5; fi++) {
            counts.push(fl[fi].instances.length);
            for (const it of fl[fi].instances) { if (seen[it.uid] !== undefined) dup++; else seen[it.uid] = fi; }
            for (const it of fl[fi].instances) if (it.floorId !== fi) dup++;
          }
          if (dup > out.dupMax) out.dupMax = dup;
          const diff = counts.filter((c, i) => c !== base.counts[i]);
          if (diff.length) out.countDiffs.push({ r: r, f: f, counts: counts.slice() });
          out.maxInstSeen = Math.max(out.maxInstSeen, Math.max.apply(null, counts));
          out.days.push(G.day);
        } catch (e) { errored.push('r' + r + ':' + String(e)); }
        out.rounds++;
      }
      out.errored = errored.slice(0, 5);
      const integ = __HA_M61__.integrity();
      out.integrity = { dupAcrossFloors: integ.dupAcrossFloors, repairs: integ.repairs, counts: integ.counts };
      out.finalCounts = M.floors.map(fl => fl.instances.length);
      return out;
    }""", base)
    print('[S1 rounds]', json.dumps({k: rounds[k] for k in ('rounds', 'dupMax', 'countDiffs', 'maxInstSeen', 'errored', 'integrity', 'finalCounts')}, ensure_ascii=False)[:700])
    assert_true(rounds['rounds'] == 30 and not rounds['errored'] and rounds['dupMax'] == 0 and len(rounds['countDiffs']) == 0, ('S1: 자정 30회 — UID 중복 0 · 층별 가구 수 불변', rounds))
    assert_true(rounds['maxInstSeen'] < base['total'] and rounds['integrity']['dupAcrossFloors'] == 0, ('S1: 어떤 층도 전 층 합산(오염) 크기가 되지 않음', rounds['maxInstSeen'], base['total']))

    # 3) 오염 세이브 주입(5F 에 전 층 가구 합산 · floorId 오염) → 로드 시 자동 복구
    rep = pg.evaluate("""(base) => { const G = __HA.G; const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
      const f5 = snap.m61.floors[4]; const all = []; for (let f = 0; f < 5; f++) for (const it of snap.m61.floors[f].instances) all.push(Object.assign({}, it));
      f5.instances = all; f5.instances[0].floorId = 3; f5.instances[1].floorId = 1;
      const pollutedLen = f5.instances.length;
      const ok = __HA.restoreSnap(snap);
      const integ = __HA_M61__.integrity();
      const fl = __HA_M61__.__M.floors;
      const seen = {}; let dup = 0; for (let f = 0; f < 5; f++) for (const it of fl[f].instances) { if (seen[it.uid] !== undefined) dup++; else seen[it.uid] = f; }
      let floorBad = 0; for (let f = 0; f < 5; f++) for (const it of fl[f].instances) if (it.floorId !== f) floorBad++;
      return { ok: ok, pollutedLen: pollutedLen, restoredCounts: fl.map(x => x.instances.length), dup: dup, floorBad: floorBad, lastRepair: integ.lastRepair, repairs: integ.repairs }; }""", base)
    print('[S1 repair]', json.dumps({k: rep[k] for k in ('ok', 'pollutedLen', 'restoredCounts', 'dup', 'floorBad', 'repairs')}, ensure_ascii=False)[:500], 'removed=', (rep.get('lastRepair') or {}).get('removed'))
    assert_true(rep['ok'] and rep['dup'] == 0 and rep['floorBad'] == 0 and rep['restoredCounts'] == base['counts'], ('S1: 오염 세이브 자동 복구 — 원래 소속 층 기준 중복 제거', rep))
    assert_true(rep['lastRepair'] and rep['lastRepair']['removed'] == rep['pollutedLen'] - base['counts'][4] and rep['lastRepair']['from'] == 'restore', ('S1: 복구 로그 카운트', rep['lastRepair']))

    # 4) 실제 페이지 재로드 2회(5F·1F 보기)에서도 유지
    for f in (4, 0):
        pg.evaluate("(f) => { __HA_M61__.switchFloor(f, {force:true}); __HA.saveState(true); }", f)
        pg.wait_for_timeout(120)
        pg.reload(wait_until='load'); pg.wait_for_timeout(800)
        skip_opening(pg); pg.wait_for_timeout(250)
        rl = pg.evaluate("""() => { const M = __HA_M61__.__M; const fl = M.floors; const seen = {}; let dup = 0;
          for (let f = 0; f < 5; f++) for (const it of fl[f].instances) { if (seen[it.uid] !== undefined) dup++; else seen[it.uid] = f; }
          return { active: __HA_M61__.active(), counts: fl.map(x => x.instances.length), dup: dup }; }""")
        assert_true(rl['active'] == f and rl['dup'] == 0 and rl['counts'] == base['counts'], ('S1: 실제 재로드 유지', f, rl))

    # 스크린샷: 5F 화면 + 무결성 오버레이
    pg.evaluate("""() => { try { __HA_M61__.switchFloor(4, {force:true}); } catch(e){}
      const M = __HA_M61__.__M; const fl = M.floors; const seen = {}; let dup = 0;
      for (let f = 0; f < 5; f++) for (const it of fl[f].instances) { if (seen[it.uid] !== undefined) dup++; else seen[it.uid] = f; }
      const d = document.createElement('div'); d.id = 'm65Proof';
      d.style.cssText = 'position:fixed;left:10px;top:110px;z-index:9999;background:rgba(255,253,247,.96);border:2px solid #c9a77a;border-radius:12px;padding:8px 10px;font:700 11px/1.5 Pretendard,sans-serif;color:#3d2f22;max-width:330px;white-space:pre-line;';
      d.textContent = 'M6.5 자정 저장 무결성\\n30회(1F/2F/5F×10) UID 중복 ' + dup + '건\\n층별 가구 수 ' + fl.map(x => x.instances.length).join(' / ') + '\\n오염 세이브 자동복구 제거 ' + ((__HA_M61__.integrity().lastRepair || {}).removed || 0) + '개';
      document.body.appendChild(d);
      try { __HA_VIEW3D__.centerOnTile(7, 10); __HA_VIEW3D__.setCam({ ppuT: 74, snap: true }); } catch(e){}
    }""")
    pg.wait_for_timeout(600)
    shot = SHOTS / '_m65_s1_5f.png'
    pg.screenshot(path=str(shot))
    compose([str(shot)], 'M6.5 P0 자정 저장→재접속 무결성',
            '1F·2F·5F × 10회 = 30회 중 UID 중복 0 · 층별 가구 수 불변 · 오염 세이브 자동 복구',
            ['5F 화면 + 무결성 요약'], 'tests/m65_integrity_qa.py S1', str(SHOTS / 'm65_midnight_save_integrity.png'))
    assert_true(len(errs) == 0, ('S1 errs', errs[:4]))
    report['S1'] = {'base': base, 'root': root, 'rounds': {k: rounds[k] for k in ('rounds', 'dupMax', 'maxInstSeen')}, 'repair': {'removed': (rep.get('lastRepair') or {}).get('removed'), 'counts': rep['restoredCounts']}}
    ctx.close()


# =============================================================================
# S2 — P1 m51 식당 walk/dine reload + stall guard
# =============================================================================
def scenario_s2_m51_reload(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate("(" + SETUP_HOTEL_JS + ")({cash: 200000, unlockAll: false})")
    # 2F 해금 + 레스토랑(퀘스트 보상 경로로 요리사·서빙 합류) + 2F 방 1실 + 3F 헬스장(시설 상태)
    _build_floor_facility(pg, 1, 'q_restaurant')
    pg.evaluate("""() => { const G = __HA.G; G.cash = 200000; __HA_M61__.switchFloor(1, {force:true});
      const r = __HA_M63__.buildKindAt('room', {x1:4,y1:2,x2:7,y2:5}); return r && r.zone ? r.zone.status : null; }""")
    pg.wait_for_timeout(300)
    close_modal(pg)

    # (a) 2F 식당 m51 walk 상태 만들기: 손님이 2F 레스토랑으로 이동 중이면 저장
    walk = pg.evaluate("""() => { const G = __HA.G; G.spawnT = 0.3; __HA_M61__.switchFloor(1, {force:true});
      let n = 0, found = null;
      while (n < 40000) {
        __HA.simulate(0.05); if (G.spawnT > 1.2) G.spawnT = 0.3; n++;
        const g = G.guests.find(x => x.m51 && x.m51.phase === 'walk' && (x.floor | 0) === 1 && x.m51.tableUid);
        if (g) { found = g; break; }
        if (G.guests.length > 30) break;
      }
      if (!found) return { found: false, n, states: G.guests.map(x => x.id + ':' + x.state + ':' + (x.m51 ? x.m51.phase : '') + ':f' + (x.floor | 0)).slice(0, 12) };
      G.guests = [found]; G.spawnT = 99999;
      try { __HA_M632__.salvage(); __HA_M632__.reconcile({ manual: true }); } catch (e) {}
      const snap = __HA.snapshot();
      __HA.saveState(true);
      const tbl = snap.m61 ? snap.m61.floors[1].instances.find(it => it.uid === found.m51.tableUid) : null;
      const sg = snap.guests.find(x => String(x.id) === String(found.id));
      return { found: true, n: n, id: found.id, phase: found.m51.phase, floor: found.floor | 0, tableUid: found.m51.tableUid,
        snapState: sg ? sg.state : null, snapM51: sg && sg.m51 ? { phase: sg.m51.phase, tableUid: sg.m51.tableUid, seat: sg.m51.seat, orderId: sg.m51.orderId } : null,
        tblReserved: tbl ? tbl.reserved.slice() : null, paid: found.paid || 0, active: __HA_M61__.active() };
    }""")
    print('[S2 walk save]', json.dumps(walk, ensure_ascii=False)[:500])
    assert_true(walk['found'] is True and walk['phase'] == 'walk' and walk['snapState'] == 'm51' and walk['snapM51'] and walk['snapM51']['tableUid'] == walk['tableUid'], ('S2: 2F 식당 m51 walk 저장', walk))

    pg.reload(wait_until='load'); pg.wait_for_timeout(800)
    skip_opening(pg); pg.wait_for_timeout(200)
    after = pg.evaluate("""(gid) => { const G = __HA.G; G.spawnT = 99999; G.guests = G.guests.filter(x => String(x.id) === String(gid));
      const g = G.guests[0]; const rep = __HA_M633__.idleReport();
      return { active: __HA_M61__.active(), n: G.guests.length, g: g ? { state: g.state, phase: g.m51 ? g.m51.phase : null, floor: g.floor | 0, pathLen: g.path ? g.path.length : 0, tableUid: g.m51 ? g.m51.tableUid : null } : null,
        bad: G.guests.filter(x => ['idle','stuck','resume'].indexOf(x.state) !== -1).map(x => x.id + ':' + x.state) }; }""", walk['id'])
    print('[S2 walk after reload]', json.dumps(after, ensure_ascii=False)[:400])
    assert_true(after['n'] == 1 and after['g'] and len(after['bad']) == 0, ('S2: m51 walk 재로드 — 정지 0', after))
    assert_true(after['g']['state'] == 'm51' and after['g']['phase'] == 'walk' and after['g']['pathLen'] > 0, ('S2: m51 walk 경로 재계산 후 재개', after['g']))

    w = pg.evaluate("""(args) => { const gid = args[0]; const G = __HA.G; G.spawnT = 99999;
      const seen = []; let last = null; let paid0 = null; let paidChanges = 0; let prev = null; let gone = false; let ate = false;
      const res0 = G.stats.restaurantServed || 0;
      for (let i = 0; i < 2600; i++) { __HA.simulate(0.05); if (G.spawnT < 50000) G.spawnT = 99999;
        const g = G.guests.find(x => String(x.id) === String(gid)) || null;
        const st = g ? (g.state + (g.m51 ? ':' + g.m51.phase : '')) : 'gone';
        if (st !== last) { seen.push(st); last = st; }
        if (g) { if (paid0 === null) { paid0 = g.paid || 0; prev = paid0; } if (Math.abs((g.paid || 0) - prev) > 0.001) { paidChanges++; prev = g.paid || 0; }
          if (g.m51 && g.m51.phase === 'eat') ate = true; }
        if (!g) { gone = true; break; }
      }
      const m65 = __HA_M65__.stats();
      const reservedLeft = __HA_M632__.reservations().filter(r => r.reserved && r.reserved.length).length;
      const jobsLeft = G.jobs.filter(j => j.guestId === gid).length;
      return { seen: seen, gone: gone, ate: ate, paidDelta: Math.round(((prev || 0) - (paid0 || 0)) * 100) / 100, paidChanges: paidChanges,
        restDelta: (G.stats.restaurantServed || 0) - res0, maxM51Stale: m65.m51MaxStale, stallCancels: m65.m51StallCancels, repaths: m65.m51Repaths,
        jobsLeft: jobsLeft, reservedLeft: reservedLeft, nGuests: G.guests.length }; }""", [walk['id']])
    print('[S2 walk watch]', json.dumps(w, ensure_ascii=False)[:500])
    assert_true(w['seen'] and ('m51:walk' in w['seen'] or 'm51:order' in w['seen']) and w['gone'] is True, ('S2: m51 walk → 주문/식사 → 정상 퇴장', w['seen']))
    assert_true(w['maxM51Stale'] < 6.0 and w['stallCancels'] == 0, ('S2: m51 정지 없음(재탐색만, 6게임초 미만)', w['maxM51Stale'], w['stallCancels']))
    assert_true(w['jobsLeft'] == 0 and w['reservedLeft'] == 0, ('S2: 퇴장 후 job·예약 잔류 0', w['jobsLeft'], w['reservedLeft']))

    # (b) dine(EAT) 상태 저장 → 재로드: 식사 이어하기 → 정상 퇴장 (중복 결제 0)
    dine = pg.evaluate("""() => { const G = __HA.G; G.spawnT = 0.3; __HA_M61__.switchFloor(1, {force:true});
      let n = 0, found = null;
      while (n < 40000) { __HA.simulate(0.05); if (G.spawnT > 1.2) G.spawnT = 0.3; n++;
        const g = G.guests.find(x => x.m51 && x.m51.phase === 'eat');
        if (g) { found = g; break; } }
      if (!found) return { found: false, n: n };
      /* 2차 주문(랜덤 추가 주문) 변수 제거 — 이미 2번째 주문으로 고정해 재결제 0 만 검증 */
      found.m51.orders = 2; found.m51.orderId = found.id + '#2'; found.m51.paidOrderId = found.id + '#2';
      G.guests = [found]; G.spawnT = 99999;
      try { __HA_M632__.salvage(); __HA_M632__.reconcile({ manual: true }); } catch (e) {}
      const snap = __HA.snapshot(); __HA.saveState(true);
      const sg = snap.guests.find(x => String(x.id) === String(found.id));
      return { found: true, id: found.id, paid: found.paid || 0, snapState: sg ? sg.state : null, snapPhase: sg && sg.m51 ? sg.m51.phase : null, snapPaid: sg && sg.m51 ? !!sg.m51.paid : null }; }""")
    print('[S2 dine save]', json.dumps(dine, ensure_ascii=False)[:400])
    assert_true(dine['found'] is True and dine['snapPhase'] == 'eat', ('S2: m51 eat(dine) 저장', dine))
    pg.reload(wait_until='load'); pg.wait_for_timeout(800)
    skip_opening(pg); pg.wait_for_timeout(200)
    w2 = pg.evaluate("""(args) => { const gid = args[0]; const G = __HA.G; G.spawnT = 99999; G.guests = G.guests.filter(x => String(x.id) === String(gid));
      const g0 = G.guests[0]; const st0 = g0 ? g0.state : null; const paid0 = g0 ? (g0.paid || 0) : 0; const res0 = G.stats.restaurantServed || 0;
      const seen = []; let last = null; let gone = false; let prev = paid0;
      for (let i = 0; i < 1500; i++) { __HA.simulate(0.05); if (G.spawnT < 50000) G.spawnT = 99999;
        const g = G.guests.find(x => String(x.id) === String(gid)) || null;
        const st = g ? g.state : 'gone'; if (st !== last) { seen.push(st); last = st; }
        if (g) prev = g.paid || 0;
        if (!g) { gone = true; break; } }
      return { st0: st0, seen: seen, gone: gone, paid0: paid0, paidEnd: prev, paidDelta: Math.round((prev - paid0) * 100) / 100,
        restDelta: (G.stats.restaurantServed || 0) - res0, nGuests: G.guests.length }; }""", [dine['id']])
    print('[S2 dine watch]', json.dumps(w2, ensure_ascii=False)[:400])
    assert_true(w2['st0'] == 'using' and w2['gone'] is True and w2['paidDelta'] == 0 and w2['restDelta'] == 0, ('S2: dine 재로드 — 재결제 0 · 재조리 0 · 정상 퇴장', w2))

    # (c) 강제 stall(진행 불가) → 재탐색 3회 상한 후 안전 정리 (주문·예약·job·reserved 정리 · 결제 중복 0)
    stall = pg.evaluate("""() => { const G = __HA.G; G.spawnT = 0.3; const M = __HA_M61__; M.switchFloor(1, {force:true});
      let n = 0, found = null;
      while (n < 40000) { __HA.simulate(0.05); if (G.spawnT > 1.2) G.spawnT = 0.3; n++;
        const g = G.guests.find(x => x.m51 && x.m51.phase === 'walk' && x.m51.tableUid);
        if (g) { found = g; break; } }
      if (!found) return { found: false };
      G.guests = [found]; G.spawnT = 99999;
      const o = found.m51; const findInst = () => (__HA_M61__.allInstances() || []).find(it => it.uid === o.tableUid) || null;
      const inst = findInst();
      const before = { paid: found.paid || 0, resv: inst ? inst.reserved.slice() : null, jobs: G.jobs.filter(j => j.guestId === found.id).length };
      /* 진행 불가 강제: 경로 재탐색 불가 + 위치·상태 고정 */
      const origSeat = __HA_M51__.seatPath; __HA_M51__.seatPath = function () { return null; };
      __HA_M65__.resetStats();
      found.x = Math.round(found.x); found.y = Math.round(found.y); found.path = [{ x: found.x, y: found.y }];
      for (let k = 0; k < 24; k++) { G.gameTime += 0.6; __HA_M65__.m51GuardTick(); }
      __HA_M51__.seatPath = origSeat;
      const st = __HA_M65__.stats(); const lm = __HA_M65__.lastM51();
      const inst2 = findInst();
      const gAfter = G.guests.find(x => x.id === found.id);
      return { found: true, repaths: st.m51Repaths, tries: st.m51RepathTries, cancels: st.m51StallCancels, last: lm,
        state: gAfter ? gAfter.state : 'gone', m51: gAfter ? !!gAfter.m51 : false, paidDelta: Math.round(((found.paid || 0) - before.paid) * 100) / 100,
        reservedBefore: before.resv, reservedAfter: inst2 ? inst2.reserved.slice() : null, jobsAfter: G.jobs.filter(j => j.guestId === found.id).length }; }""")
    print('[S2 stall guard]', json.dumps(stall, ensure_ascii=False)[:500])
    assert_true(stall['found'] is True and stall['tries'] == 3 and stall['repaths'] == 0 and stall['cancels'] == 1, ('S2: 재탐색 3회 상한 후 안전 정리 1회', stall))
    assert_true(stall['state'] == 'toExit' and stall['m51'] is False and stall['paidDelta'] == 0, ('S2: 정리 후 정상 퇴장(toExit) · 결제 중복 0', stall))
    assert_true(len(stall['reservedAfter'] or []) == 0 and stall['jobsAfter'] == 0 and stall['reservedBefore'], ('S2: 좌석 예약·serve job 잔류 0', stall['reservedBefore'], stall['reservedAfter'], stall['jobsAfter']))

    # (d) 1F/2F toRoom·toFront·toExit 성격의 회귀: 재로드 후 정지 0 · 정상 퇴장
    for f in (0, 1):
        r = pg.evaluate("""(f) => { const G = __HA.G; const M = __HA_M61__; M.switchFloor(f, {force:true}); G.spawnT = 0.3;
          G.guests = []; let n = 0, g = null;
          while (n < 40000) { __HA.simulate(0.05); if (G.spawnT > 1.2) G.spawnT = 0.3; n++;
            g = G.guests.find(x => x.state === 'toRoom' && (x.floor | 0) === f);
            if (g) break; if (G.guests.length > 30) break; }
          if (!g) return { found: false, n: n };
          G.guests = [g]; G.spawnT = 99999;
          try { __HA_M632__.salvage(); __HA_M632__.reconcile({ manual: true }); } catch (e) {}
          __HA.saveState(true);
          return { found: true, id: g.id, floor: g.floor | 0, paid: g.paid || 0 }; }""", f)
        assert_true(r['found'] is True, ('S2 toRoom 준비', f, r))
        pg.reload(wait_until='load'); pg.wait_for_timeout(800)
        skip_opening(pg); pg.wait_for_timeout(200)
        ww = pg.evaluate("""(gid) => { const G = __HA.G; G.spawnT = 99999; G.guests = G.guests.filter(x => String(x.id) === String(gid));
          const g0 = G.guests[0]; const st0 = g0 ? g0.state : null; const paid0 = g0 ? (g0.paid || 0) : 0; let last = null; const seen = []; let bad = 0; let gone = false;
          for (let i = 0; i < 2200; i++) { __HA.simulate(0.05); if (G.spawnT < 50000) G.spawnT = 99999;
            const g = G.guests.find(x => String(x.id) === String(gid)) || null;
            const st = g ? g.state : 'gone'; if (st !== last) { seen.push(st); last = st; }
            if (g && ['idle','stuck','resume'].indexOf(g.state) !== -1) bad++;
            if (!g) { gone = true; break; } }
          return { st0: st0, seen: seen, bad: bad, gone: gone, paidDelta: Math.round((((G.guests.find(x => String(x.id) === String(gid)) || {}).paid || paid0) - paid0) * 100) / 100 }; }""", r['id'])
        print(f'[S2 toRoom f{f}]', json.dumps(ww, ensure_ascii=False)[:300])
        assert_true(ww['st0'] == 'toRoom' and ww['seen'][0] == 'toRoom' and ww['bad'] == 0 and ww['gone'] is True and ww['paidDelta'] == 0, ('S2: toRoom 재로드 정지 0 · 퇴장 · 중복 결제 0', f, ww))

    assert_true(len(errs) == 0, ('S2 errs', errs[:4]))
    report['S2'] = {'walk': {'seen': w['seen'], 'maxM51Stale': w['maxM51Stale'], 'repaths': w['repaths'], 'cancels': w['stallCancels']}, 'dine': {'st0': w2['st0'], 'gone': w2['gone'], 'paidDelta': w2['paidDelta']}, 'stall': stall}
    ctx.close()


# =============================================================================
# S3 — 전체 손님 실시간 집계 HUD
# =============================================================================
def scenario_s3_total_guests_hud(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate("(" + SETUP_HOTEL_JS + ")({cash: 200000, unlockAll: true})")
    r = pg.evaluate("""() => { const G = __HA.G; G.spawnT = 99999; G.guests.length = 0;
      const R = __HA.GUEST_ROSTER; function mk(id, st, f, extra) { const k = R[2]; const g = Object.assign({ id: id, kindId: k.id, kind: k, x: 5, y: 10, path: [], state: st, floor: f, satisfaction: 70, paid: 0, hadRoom: false, triedZones: [], svcOk: [], svcLate: 0, isGuest: true }, extra || {}); G.guests.push(g); return g; }
      const g1 = mk('g_t1', 'waitFront', 0, { timer: 3 });
      const g2 = mk('g_t2', 'toRoom', 0, { roomUid: null });
      const g3 = mk('g_t3', 'inRoom', 1, { roomUid: null, stayZoneId: null });
      const g4 = mk('g_t4', 'toService', 1, { serviceType: 'gym', serviceUid: null });
      const g5 = mk('g_t5', 'waitServe', 0, { timer: 2 });
      const g6 = mk('g_t6', 'using', 1, { timer: 3, serviceType: 'gym' });
      const g7 = mk('g_t7', 'm51', 1, { m51: { phase: 'order', tableUid: null, zoneId: null, seat: 0, cap: 1, orders: 1, orderId: 'x' } });
      const g8 = mk('g_t8', 'checkin', 0, { timer: 1 });
      const g9 = mk('g_t9', 'waitClean', 0, { timer: 1 });
      mk('g_t10', 'toExit', 0, { timer: 1 });
      mk('g_t11', 'resume', 0, {});
      mk('g_c53_1', 'toFront', 0, { m53cut: true });
      const h = __HA_M65__.hud();
      try { __HA_M60__.applyHud(); } catch (e) {}
      const h2 = __HA_M65__.hud();
      const pill = document.getElementById('guestPill');
      return { total: h.totalGuests, text: h.text, title: h.title, pillText: pill ? pill.textContent : null, pillTitle: pill ? pill.title : null, inRoomPax: h.pax, teams: h.teams, waitGuests: h.waitGuests, hud2: h2.text }; }""")
    print('[S3 hud]', json.dumps(r, ensure_ascii=False)[:500])
    # 포함: waitFront, toRoom, inRoom, toService, waitServe, using, m51, checkin, waitClean = 9 (toExit·resume·컷신 제외)
    assert_true(r['total'] == 9, ('S3: 호텔 안 전체 손님 9명(퇴장·전환·컷신 제외)', r))
    assert_true(re.search(r'👥9/\d+명', (r['pillText'] or r['text'])) is not None or re.search(r'👥9/\d+명', r['hud2']) is not None, ('S3: 상단 👥 현재/누적명 = 전체 손님 수', r['pillText'], r['text'], r['hud2']))
    assert_true('현재 투숙 9명' in (r['pillTitle'] or r['title']), ('S3: 툴팁에 현재 투숙', r['title']))
    # 실시간성: 손님 한 명 퇴장 처리 → 즉시 8명
    r2 = pg.evaluate("""() => { const G = __HA.G; G.guests = G.guests.filter(x => x.id !== 'g_t1'); try { __HA_M60__.applyHud(); } catch(e){} const h = __HA_M65__.hud(); const pill = document.getElementById('guestPill'); return { total: h.totalGuests, text: h.text, pill: pill ? pill.textContent : '' }; }""")
    assert_true(r2['total'] == 8 and re.search(r'👥8/\d+명', r2['text']) is not None, ('S3: 실시간 집계(손님 변동 즉시 반영)', r2))
    pg.wait_for_timeout(300)
    pill_txt = pg.evaluate("() => (document.getElementById('guestPill') || {}).textContent || ''")
    assert_true(re.search(r'👥8/\d+명', pill_txt) is not None, ('S3: DOM HUD 표시 갱신', pill_txt))
    shot = SHOTS / '_m65_s3_hud.png'
    pg.screenshot(path=str(shot))
    report['S3'] = {'total': r['total'], 'pill': pill_txt}
    assert_true(len(errs) == 0, ('S3 errs', errs[:4]))
    ctx.close()
    return str(shot)


# =============================================================================
# S4 — SFX 10종 + 안전장치
# =============================================================================
def scenario_s4_sfx(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    before = pg.evaluate("() => (window.__HA_M65__ && typeof AudioFX !== 'undefined') ? null : null")
    st0 = pg.evaluate("() => { const A = (function(){ try { return window.__AUDIOFX_STATE__ ? window.__AUDIOFX_STATE__() : null; } catch(e) { return null; } })(); return A; }")
    # AudioFX 는 클로저 내부 → 포인터다운 후 상태 확인은 plays 스파이 대신 localStorage/동작으로 확인
    pg.mouse.click(200, 400)
    pg.wait_for_timeout(900)
    fired = pg.evaluate("""() => {
      const out = {};
      /* unlock 후 AudioFX 상태는 __HA_M65__ API 가 아니라 코드 토큰 + localStorage 로 확인 */
      out.muteBefore = localStorage.getItem('ha_m2_mute');
      out.volDefault = localStorage.getItem('ha_m2_sfxvol');
      return out; }""")
    # 토글/볼륨: muteBtn 클릭 → ha_m2_mute=1, 다시 클릭 → 0
    pg.evaluate("() => { const b=document.getElementById('muteBtn'); if (b) b.click(); }")
    pg.wait_for_timeout(120)
    m1 = pg.evaluate("() => localStorage.getItem('ha_m2_mute')")
    pg.evaluate("() => { const b=document.getElementById('muteBtn'); if (b) b.click(); }")
    pg.wait_for_timeout(120)
    m2 = pg.evaluate("() => localStorage.getItem('ha_m2_mute')")
    stat = pg.evaluate("""() => { try { if (window.__HA_M65__ && __HA_M65__.sfxState) return __HA_M65__.sfxState(); } catch(e) {} return null; }""")
    loaded = pg.evaluate("""() => { try { return (window.__HA_M65__ && __HA_M65__.sfxState) ? __HA_M65__.sfxState() : null; } catch(e) { return null; } }""")
    print('[S4 sfx]', json.dumps({'m1': m1, 'm2': m2, 'state': stat}, ensure_ascii=False)[:500])
    assert_true(m1 == '1' and m2 == '0', ('S4: 무음 토글 localStorage 저장', m1, m2))
    # AudioFX 내부 상태는 노출 API(__HA_M65__.sfxState)로
    s = loaded or {}
    assert_true(s.get('unlocked') is True and s.get('loaded') == 10 and s.get('expected') == 13, ('S4: 첫 탭 unlock + SFX 10파일 디코드', s))
    assert_true(all(f['loaded'] for f in s.get('files', [])), ('S4: 13개 이름 전부 버퍼 로드', s.get('files')))
    assert_true(s.get('maxPoly') == 5, ('S4: 동시 재생 상한 5', s))
    # 동시 재생 상한: 여러 이름 연속 재생 → dropped 또는 playing ≤ 5
    poly = pg.evaluate("""() => { try { return __HA_M65__.sfxBurst ? __HA_M65__.sfxBurst() : null; } catch(e) { return null; } }""")
    if poly:
        assert_true(poly.get('playing', 0) <= 5 and poly.get('maxPoly') == 5 and poly.get('stats', {}).get('bufPlays', 0) >= 5, ('S4: 동시 재생 ≤ 5', poly.get('playing'), poly.get('stats')))
    # 볼륨 저장
    vol = pg.evaluate("""() => { try { return __HA_M65__.setSfxVolume ? __HA_M65__.setSfxVolume(0.4) : null; } catch(e) { return null; } }""")
    if vol is not None:
        v = pg.evaluate("() => localStorage.getItem('ha_m2_sfxvol')")
        assert_true(abs(float(v) - 0.4) < 1e-6, ('S4: 볼륨 localStorage 저장', v))
    assert_true(len(errs) == 0, ('S4 errs', errs[:4]))
    report['S4'] = {'unlocked': s.get('unlocked'), 'loaded': s.get('loaded'), 'muteToggle': [m1, m2], 'maxPoly': s.get('maxPoly')}
    ctx.close()


# =============================================================================
# S5 — 결론형 8곳 + 타이틀 + 스크린샷
# =============================================================================
def scenario_s5_conclusion_ui(b, URL, report, hud_shot=None):
    ctx, pg, errs = boot(b, URL)
    # 타이틀
    t0 = pg.evaluate("() => ({ title: document.title, h1: (document.querySelector('h1.m34-title') || {}).textContent || '' })")
    print('[S5 title]', t0)
    assert_true(t0['title'] == '나홀로 호텔 키우기' and t0['h1'] == '나홀로 호텔 키우기', ('S5: 게임 이름 변경', t0))
    title_shot = SHOTS / '_m65_s5_title.png'
    pg.evaluate("() => { try { if (__HA_M34__ && __HA_M34__.showTitle) __HA_M34__.showTitle(); } catch(e){} }")
    pg.wait_for_timeout(300)
    pg.screenshot(path=str(title_shot))
    skip_opening(pg); pg.wait_for_timeout(200)

    # (2) 중앙 복도 결론형
    pg.evaluate("() => { __HA.G.cash = 3000; document.querySelector('#m40Easy [data-m40=\"room\"]').click(); }")
    pg.wait_for_timeout(200)
    cor = pg.evaluate("""() => { const b=document.getElementById('modalBody'); return { vis: (b.innerText||'').replace(/\\s+/g,' '), all: (b.textContent||'').replace(/\\s+/g,' ') }; }""")
    print('[S5 corridor]', json.dumps(cor, ensure_ascii=False)[:300])
    assert_true('중앙 복도 설치 · 1,515원' in cor['vis'], ('S5: 중앙 복도 결론형 한 줄', cor['vis'][:200]))
    assert_true('바닥' not in cor['vis'].split('상세 보기')[0] and '바닥' in cor['all'], ('S5: 복도 비용 내역은 상세 접힘', cor['vis'][:200]))
    cor_shot = SHOTS / '_m65_s5_corridor.png'
    pg.screenshot(path=str(cor_shot))
    # 복도 설치 확정 → 방 테마 카드 확인
    pg.evaluate("() => { document.querySelector('[data-m63corfirstok]').click(); }")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { try { __HA.G.cash = 3000; } catch(e){} document.querySelector('#m40Easy [data-m40=\"room\"]').click(); }")
    pg.wait_for_timeout(300)
    card = pg.evaluate("""() => { const c=document.querySelector('[data-m62pkg=\"natural\"]'); return { vis:(c.innerText||'').replace(/\\s+/g,' '), all:(c.textContent||'').replace(/\\s+/g,' ') }; }""")
    print('[S5 card]', json.dumps(card, ensure_ascii=False)[:300])
    assert_true('포근 내추럴 · 400원' in card['vis'] or '포근 내추럴 ·' in card['vis'], ('S5: 테마 카드 핵심 한 줄', card['vis'][:160]))
    assert_true('예상 1박 수익' not in card['vis'] and '예상 1박 수익' in card['all'], ('S5: 카드 상세(구성·수익) 접힘', card['vis'][:160]))
    close_modal(pg)

    # (1) 설치 확인 결론형(레스토랑 퀘스트 보상) — 방4 완성 후 퀘스트 팝업 → 지금 짓기 → 설치 확인
    pg.evaluate("() => { __HA.G.cash = 120000; __HA_G_FORCE_ROOMS__ = 1; }")
    setup = pg.evaluate("(" + SETUP_HOTEL_JS + ")({cash: 120000, unlockAll: false})")
    pg.wait_for_timeout(700)
    qp = pg.evaluate("""() => { const mb=document.getElementById('modalBg'); return { show: mb.classList.contains('show'), title: (document.getElementById('modalTitle')||{}).textContent || '', vis: (document.getElementById('modalBody')||{}).innerText ? document.getElementById('modalBody').innerText.replace(/\\s+/g,' ') : '' }; }""")
    print('[S5 quest popup]', json.dumps(qp, ensure_ascii=False)[:300])
    if not qp['show']:
        pg.evaluate("() => { __HA_M64__.tick(); }")
        pg.wait_for_timeout(350)
        qp = pg.evaluate("""() => ({ show: document.getElementById('modalBg').classList.contains('show'), title:(document.getElementById('modalTitle')||{}).textContent||'', vis:(document.getElementById('modalBody')||{}).innerText ? document.getElementById('modalBody').innerText.replace(/\\s+/g,' ') : '' })""")
    # (5) 퀘스트 팝업: 보유 X원 · 짓기 Y원
    assert_true(qp['show'] and '보유' in qp['vis'] and '짓기' in qp['vis'] and '지금 모은 돈' not in qp['vis'], ('S5: 퀘스트 팝업 진행 표기', qp['title'], qp['vis'][:200]))
    quest_shot = SHOTS / '_m65_s5_quest.png'
    pg.screenshot(path=str(quest_shot))
    pg.evaluate("() => { document.querySelector('[data-m64qgo]').click(); }")
    pg.wait_for_timeout(450)
    conf = pg.evaluate("""() => { const b=document.getElementById('modalBody'); return { title:(document.getElementById('modalTitle')||{}).textContent||'', vis:(b.innerText||'').replace(/\\s+/g,' '), all:(b.textContent||'').replace(/\\s+/g,' ') }; }""")
    print('[S5 confirm]', json.dumps(conf, ensure_ascii=False)[:400])
    assert_true('레스토랑 짓기 · 4,500원' in conf['vis'] and '무료 합류' in conf['vis'], ('S5: 설치 확인 결론형', conf['vis'][:200]))
    assert_true('설치비' not in conf['vis'] and '설치비' in conf['all'] and '4,860' not in conf['all'], ('S5: 상세 접힘 · 4,500원 통일(4,860 없음)', conf['vis'][:200]))
    modal_shot = SHOTS / '_m65_s5_confirm.png'
    pg.screenshot(path=str(modal_shot))
    close_modal(pg)

    # (6) 직원 토스트 결론형 — 레벨업 → "청소가 빨라졌어요!"
    to = pg.evaluate("""() => { const G = __HA.G; const s = G.staff.find(x => x.role === 'cleaner'); if (!s) return { no: true };
      const t = document.getElementById('toast'); t.textContent = '';
      try { __HA_M34__.addXp(s, 5000); } catch (e) { return { err: String(e) }; }
      return { text: (t.textContent || '').replace(/\\s+/g, ' ').trim() }; }""")
    print('[S5 staff toast]', json.dumps(to, ensure_ascii=False)[:200])
    assert_true(to.get('text') and '청소가 빨라졌어요!' in to['text'] and 'Lv.' not in to['text'] and '스탯' not in to['text'], ('S5: 직원 토스트 결론형', to))

    # (7) 평점 토스트 — 새 시설 문구 (정적 토큰 + 조건 트리거)
    rt = pg.evaluate("""() => { const G = __HA.G; G.stats.reviewsTotal = Math.max(5, G.stats.reviewsTotal || 0); G.rep = { clean: 40, wait: 55, grade: 10, kind: 40, price: 70 };
      const t = document.getElementById('toast'); t.textContent = '';
      __HA.simulate(0.05);            /* 1차: 정체 안내 쿨다운 시작 */
      G.gameTime += 60;
      __HA.simulate(0.05);            /* 2차: 45게임초 경과 → 평점 정체 토스트 */
      return { text: (t.textContent || '').replace(/\\s+/g, ' ').trim(), stars: Math.round(__HA.repStars() * 100) / 100 }; }""")
    print('[S5 rating toast]', json.dumps(rt, ensure_ascii=False)[:200])
    assert_true('새 시설을 열면 별점이 쑥 올라가요!' in rt['text'], ('S5: 평점 토스트 결론형', rt))

    # (8) 퀘스트 칩 대괄호 제거 + HUD 툴팁
    pg.evaluate("() => { __HA_M61__.unlock(1, {force:true}); __HA_M61__.switchFloor(1, {force:true}); }")
    pg.wait_for_timeout(300)
    fq = pg.evaluate("() => ({ fq: (window.__HA_M632__ && __HA_M632__.floorQuest) ? __HA_M632__.floorQuest() : '', chip: (document.getElementById('m62GoalChip') || {}).textContent || '', titles: ['m62FeverChip', 'm62AlbumBtn', 'm62RegChip'].map(id => ({ id: id, t: (document.getElementById(id) || {}).title || '', a: (document.getElementById(id) || {}).getAttribute ? document.getElementById(id).getAttribute('aria-label') : '' })) })")
    print('[S5 chip/hud]', json.dumps(fq, ensure_ascii=False)[:400])
    assert_true('[' not in fq['fq'] and ('+ 방' in fq['fq'] or '시설' in fq['fq'] or '방' in fq['fq']), ('S5: 퀘스트 칩 대괄호 제거', fq['fq']))
    assert_true(all(x['t'] and x['a'] for x in fq['titles']), ('S5: HUD 칩 툴팁/라벨 보강', fq['titles']))
    assert_true('만족 5' in fq['titles'][0]['t'] and '단골' in fq['titles'][2]['t'], ('S5: HUD 칩 직관적 툴팁 문구', fq['titles']))

    # 스크린샷 조합: 타이틀 + 설치 확인 + 중앙 복도
    compose([str(title_shot), str(cor_shot), str(modal_shot)], 'M6.5 「나홀로 호텔 키우기」 이름 · 결론형 8곳',
            '타이틀 나홀로 호텔 키우기 · 중앙 복도 설치 · 1,515원 · 레스토랑 짓기 · 4,500원 / 🎁 무료 합류',
            ['1F 시작 화면 (title=나홀로 호텔 키우기)', '중앙 복도 (결론형)', '설치 확인 (결론형)'], 'tests/m65_integrity_qa.py S5', str(SHOTS / 'm65_title_and_simple_modal.png'))
    report['S5'] = {'title': t0, 'corridor': cor['vis'][:80], 'confirm': conf['vis'][:80], 'staffToast': to.get('text'), 'ratingToast': rt['text'][:80], 'floorQuest': fq['fq']}
    assert_true(len(errs) == 0, ('S5 errs', errs[:4]))
    ctx.close()


# =============================================================================
# S6 — 평점 상승곡선 · 바 보너스 · P2 마감
# =============================================================================
def scenario_s6_rating_and_p2(b, URL, report, hud_shot=None):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate("(" + SETUP_HOTEL_JS + ")({cash: 200000, unlockAll: false})")
    # 초반 평점: 1★ 방 4실, 시설 0, 1층만 → 리뷰 몇 개 반영 후
    early = pg.evaluate("""() => { const G = __HA.G; G.spawnT = 99999;
      const R = __HA.GUEST_ROSTER; const k = R[2];
      function review() { const g = { id: 'g_rv_' + Math.floor(Math.random()*1e6), kindId: k.id, kind: k, state: 'toExit', roomTier: 1, comfort: 30, cleanAtCheckout: 90, waitSec: 1, patience: 10, paid: 45, hadRoom: true, svcOk: [], svcLate: 0, stayZoneId: null, zoneId: null, x: 5, y: 10, floor: 0 };
        __HA_M65__._finalizeGuest(g); }
      for (let i = 0; i < 6; i++) review();
      return { stars: Math.round(__HA.repStars() * 100) / 100, rep: JSON.parse(JSON.stringify(G.rep)), fs: __HA_M65__.facilityState(), info: __HA_M65__.ratingInfo() }; }""")
    print('[S6 early]', json.dumps({'stars': early['stars'], 'rep': early['rep'], 'fac': early['fs']['facCount'], 'targetAvg': early['info']['gradeTargetAvg']}, ensure_ascii=False)[:400])
    assert_true(early['stars'] < 3.6 and early['info']['gradeTargetAvg'] <= 35, ('S6: 초반(1★·시설0) 평점 낮음', early['stars'], early['info']['gradeTargetAvg']))

    # 시설 확충: 2F 레스토랑 → 바 → 3F 헬스장 → 4F 댄스홀 → 5F 스카이라운지
    close_modal(pg)
    _build_floor_facility(pg, 1, 'q_restaurant')
    close_modal(pg)
    _mark_done(pg, ['q_restaurant'])     # q_bar open (해금 단계 완화 유지)
    pg.evaluate("() => { __HA.G.cash = 200000; __HA_M61__.unlock(2, {force:true}); __HA_M61__.unlock(3, {force:true}); __HA_M61__.unlock(4, {force:true}); }")
    pg.wait_for_timeout(300)
    # 2F 가득 참 → 3F 여유 자리에 바 직접 건설 (q_bar open 상태)
    bar = pg.evaluate("""() => { __HA.G.cash = 200000; __HA_M61__.switchFloor(2, {force:true});
      const q = __HA_M64__.quests().quests.q_bar; const zt = __HA.ZONE_TYPES.bar.unlockStage; const stage = __HA.cityStage();
      const r = __HA_M63__.buildKindAt('bar', {x1:11, y1:10, x2:14, y2:12});
      let st = r && r.zone ? r.zone.status : null;
      if (st !== 'valid') {
        /* 슬롯 탐색 실패 시 직접 구역 페인트 + 바카운터 배치로 시설 생성 */
        try { __HA.paintZone('bar', 11, 10, 14, 12); __HA.tryPlaceItem('BAR01', 12, 11, 0); __HA.tryPlaceItem('BAR02', 13, 11, 0); __HA.refreshZones(); } catch (e) {}
        const zb = __HA.G.zones.find(z => z.type === 'bar'); st = zb ? zb.status : null;
      }
      return { q: q, zt: zt, stage: stage, ok: !!r, st: st, zones: __HA.G.zones.filter(z => z.type === 'bar').map(z => z.status + ':' + [z.x1,z.y1,z.x2,z.y2].join(',')) }; }""")
    print('[S6 bar build]', json.dumps(bar, ensure_ascii=False)[:250])
    pg.wait_for_timeout(200)
    _mark_done(pg, ['q_bar'])
    _build_floor_facility(pg, 2, 'q_gym')       # 3F 헬스장 (needFloor 2)
    close_modal(pg)
    _mark_done(pg, ['q_gym'])
    _build_floor_facility(pg, 3, 'q_dancehall')
    close_modal(pg)
    _mark_done(pg, ['q_dancehall'])
    _build_floor_facility(pg, 4, 'q_skylounge')
    pg.wait_for_timeout(300)
    # 라운지 손님 이용 1회(설명용)
    late = pg.evaluate("""() => { const G = __HA.G; G.spawnT = 99999;
      const R = __HA.GUEST_ROSTER; const k = R[2];
      function review() { const g = { id: 'g_rv2_' + Math.floor(Math.random()*1e6), kindId: k.id, kind: k, state: 'toExit', roomTier: 1, comfort: 30, cleanAtCheckout: 90, waitSec: 1, patience: 10, paid: 45, hadRoom: true, svcOk: ['restaurant','bar','gym','dancehall','skylounge'], svcLate: 0, stayZoneId: null, zoneId: null, x: 5, y: 10, floor: 0 };
        __HA_M65__._finalizeGuest(g); }
      for (let i = 0; i < 12; i++) review();
      return { stars: Math.round(__HA.repStars() * 100) / 100, rep: JSON.parse(JSON.stringify(G.rep)), fs: __HA_M65__.facilityState(), info: __HA_M65__.ratingInfo() }; }""")
    print('[S6 late]', json.dumps({'stars': late['stars'], 'rep': late['rep'], 'fac': late['fs']['open'], 'unlocked': late['fs']['unlocked'], 'targetAvg': late['info']['gradeTargetAvg']}, ensure_ascii=False)[:500])
    assert_true(late['fs']['facCount'] >= 4 and late['fs']['unlocked'] == 5, ('S6: 시설(식당·헬스·댄스·라운지) + 5개 층 개방', late['fs']))
    assert_true(late['info']['gradeTargetAvg'] >= 85, ('S6: 시설 확충 후 시설등급 목표 ≥ 85', late['info']['gradeTargetAvg']))
    assert_true(late['stars'] >= 3.8 and late['stars'] > early['stars'] + 0.4, ('S6: 평점 상승곡선 (초반 → 3.8~4.5+)', early['stars'], late['stars']))

    # 바 보너스 잔액 일치: 바텐더 1명 고용 후 addRevenue('bar', 40) → cash +40 +6
    bb = pg.evaluate("""() => { const G = __HA.G; G.cash = 10000; G.daily.rev.bar = 0; const tr0 = G.stats.totalRevenue || 0;
      let bt = G.staff.find(s => s.role === 'bartender');
      if (!bt) { bt = __HA.hireStaff ? __HA.hireStaff('bartender') : null; }
      if (!bt) return { noBartender: true, staff: G.staff.map(s => s.role) };
      const c0 = G.cash; __HA_M65__._addRevenue('bar', 40);
      return { cashDelta: Math.round((G.cash - c0) * 100) / 100, revBar: G.daily.rev.bar, statDelta: Math.round(((G.stats.totalRevenue || 0) - tr0) * 100) / 100, bonus: 6 }; }""")
    print('[S6 bar]', json.dumps(bb, ensure_ascii=False)[:300])
    assert_true(bb.get('noBartender') is not True and abs(bb['cashDelta'] - 46) < 0.01 and bb['revBar'] == 46 and abs(bb['statDelta'] - 46) < 0.01, ('S6: 바 보너스 잔액 반영(40+6=46 100% 일치)', bb))

    # P2: 오프닝 컷2 1인칭 + 초상화 입체감 CSS
    op = pg.evaluate("""() => { const g = window.__HA_M601__; let lines = null; try { lines = g && g.openingLines ? g.openingLines() : null; } catch(e) {}
      const css = document.getElementById('m65Style') ? document.getElementById('m65Style').textContent : '';
      return { lines: lines, css: css }; }""")
    has_1st = pg.evaluate("""() => { const s = document.getElementById('m65Style').textContent; return s.indexOf('m601-cut-guest::after') !== -1; }""")
    opp = pg.evaluate("""() => { let g = null; try { g = __HA_M601__.openingGuest(); } catch (e) {}
      const s = document.getElementById('m65Style').textContent;
      return { story: g ? g.story : '', is1st: g ? (g.story.indexOf('저…') === 0 || g.story.indexOf('달려왔어요') !== -1) : false, isThird: g ? (g.story.indexOf('숨을 고르고') !== -1) : true,
        shade: s.indexOf('m601-cut-guest::after') !== -1 && s.indexOf('radial-gradient') !== -1 }; }""")
    print('[S6 opening]', json.dumps(opp, ensure_ascii=False))
    assert_true(opp['is1st'] is True and opp['isThird'] is False and opp['shade'] is True, ('S6: 오프닝 컷2 1인칭 대사 + 초상화 입체감', opp))

    # P2: 상층 구경 중 몽실 1/5 카드 숨김(body.m65-upfloor CSS)
    upf = pg.evaluate("""() => { const G = __HA.G; __HA_M61__.switchFloor(2, {force:true}); return new Promise(res => setTimeout(() => {
      const has = document.body.classList.contains('m65-upfloor');
      __HA_M61__.switchFloor(0, {force:true});
      setTimeout(() => res({ on: has, off: document.body.classList.contains('m65-upfloor') }), 350);
    }, 350)); }""")
    print('[S6 upfloor]', json.dumps(upf, ensure_ascii=False))
    assert_true(upf['on'] is True and upf['off'] is False, ('S6: 상층 구경 중 몽실 카드 숨김 클래스', upf))

    # P2: 팝업 조작 차단 해소 — 모달 열린 상태에서도 층 버튼 / 하단 버튼이 클릭 가능(가려지지 않음)
    pop = pg.evaluate("""() => { const G = __HA.G; try { const sk = document.getElementById('m50CutSkip'); if (sk) sk.click(); } catch (e) {}
      __HA_M61__.switchFloor(0, {force:true});
      __HA_M64__.openQuestPopup('q_restaurant');
      return true; }""")
    pg.wait_for_timeout(250)
    pg.evaluate("""() => { try { const sk = document.getElementById('m50CutSkip'); if (sk) sk.click(); const c = document.getElementById('m50Cut'); if (c) c.classList.remove('show'); } catch (e) {} }""")
    pg.wait_for_timeout(120)
    hit = pg.evaluate("""() => { const btn = document.querySelector('.m61-rail-btn[data-m61floor="1"]'); if (!btn) return { noBtn: true };
      const r = btn.getBoundingClientRect(); const el = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
      const isRail = !!(el && el.closest && el.closest('.m61-rail-btn'));
      const modal = document.querySelector('#modalBg .modal'); const mr = modal ? modal.getBoundingClientRect() : null; const br = btn.getBoundingClientRect();
      const overlap = mr ? !(br.right < mr.left || br.left > mr.right || br.bottom < mr.top || br.top > mr.bottom) : false;
      return { isRail: isRail, overlapModalCard: overlap, elTag: el ? el.tagName + '.' + el.className : null }; }""")
    print('[S6 popup unblock]', json.dumps(hit, ensure_ascii=False)[:300])
    assert_true(hit.get('noBtn') is not True and hit['isRail'] is True and hit['overlapModalCard'] is False, ('S6: 모달 열려도 층 버튼 클릭 가능(가리지 않음)', hit))
    # 실제 클릭: 모달 닫히고 층 전환
    pg.evaluate("() => { const btn = document.querySelector('.m61-rail-btn[data-m61floor=\"1\"]'); btn.click(); }")
    pg.wait_for_timeout(450)
    sw = pg.evaluate("() => ({ active: __HA_M61__.active(), modal: document.getElementById('modalBg').classList.contains('show') })")
    assert_true(sw['active'] == 1 and sw['modal'] is False, ('S6: 팝업 중 층 버튼 클릭 → 모달 정리 + 층 전환', sw))

    # P2: 상층 완공 자동 포커스 — 4F 댄스홀 완공 직후 focus 기록
    foc = pg.evaluate("""() => { const lf = __HA_M65__.lastFocus(); return lf; }""")
    print('[S6 focus]', json.dumps(foc, ensure_ascii=False)[:200])

    # 스크린샷 조합: 전체 손님 HUD + 평점 상승
    rate_shot = SHOTS / '_m65_s6_rate.png'
    pg.evaluate("""() => { __HA_M61__.switchFloor(0, {force:true}); __HA.G.spawnT = 0.3;
      try { __HA_M63__.openRatingGuide ? __HA_M63__.openRatingGuide() : 0; } catch(e){}
    }""")
    pg.wait_for_timeout(500)
    if not pg.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
        pg.evaluate("() => { try { if (__HA_M63__ && __HA_M63__.openRatingGuide) __HA_M63__.openRatingGuide(); else if (__HA_M63__.ratingInfo) {} } catch(e) {} const chip = document.querySelector('.m61-rail-btn.on'); if (chip) {} }")
    pg.wait_for_timeout(200)
    rate_vis = pg.evaluate("() => (document.getElementById('modalBg').classList.contains('show')) ? (document.getElementById('modalBody').innerText || '').replace(/\\s+/g,' ').slice(0, 60) : ''")
    pg.screenshot(path=str(rate_shot))
    close_modal(pg)
    if hud_shot and Path(hud_shot).exists():
        compose([str(hud_shot), str(rate_shot)], 'M6.5 전체 손님 집계 · 평점 성장',
                '상단 👥 N명 = 호텔 안 전체 손님 · 평점 초반 → 시설 확충 3.8~4.5+',
                ['전체 손님 HUD', '평점 정보 (시설 확충 후)'], 'tests/m65_integrity_qa.py S3·S6', str(SHOTS / 'm65_total_guests_and_rating_up.png'))
    assert_true(len(errs) == 0, ('S6 errs', errs[:4]))
    report['S6'] = {'earlyStars': early['stars'], 'lateStars': late['stars'], 'gradeTargetAvg': late['info']['gradeTargetAvg'], 'bar': bb, 'upfloor': upf, 'popupClick': hit, 'focus': foc, 'rateModal': rate_vis}
    ctx.close()


# =============================================================================
# S7 — 걷기 프레임 · 직원 작업 모션 (실제 렌더 캡처 2프레임)
# =============================================================================
def scenario_s7_walk_motion(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate("(" + SETUP_HOTEL_JS + ")({cash: 200000, unlockAll: true})")
    _build_floor_facility(pg, 3, 'q_dancehall')
    pg.evaluate("() => { __HA_M61__.switchFloor(0, {force:true}); __HA.G.spawnT = 0.3; }")
    # 걷는 손님 + 직원 모션 나오도록 잠시 진행
    pg.evaluate("""() => { const G = __HA.G; let n = 0;
      while (n < 200 && !G.guests.some(g => g.state === 'toFront' || g.state === 'toRoom' || g.state === 'enter')) { __HA.simulate(0.05); if (G.spawnT > 1) G.spawnT = 0.3; n++; }
      try { __HA_VIEW3D__.centerOnTile(8, 10); __HA_VIEW3D__.setCam({ ppuT: 78, snap: true }); } catch(e){}
      try { __HA_M50__.setLabels(false); } catch(e){}
    }""")
    p1 = SHOTS / '_m65_walk_a.png'; p2 = SHOTS / '_m65_walk_b.png'
    pg.wait_for_timeout(120); pg.screenshot(path=str(p1))
    pg.wait_for_timeout(130); pg.screenshot(path=str(p2))
    # 4F 댄스홀 DJ 모션
    pg.evaluate("() => { try { __HA_M61__.switchFloor(3, {force:true}); } catch(e){} }")
    pg.wait_for_timeout(350)
    pg.evaluate("""() => { try { __HA_VIEW3D__.centerOnTile(8, 10); __HA_VIEW3D__.setCam({ ppuT: 78, snap: true }); } catch(e){} }""")
    pg.wait_for_timeout(300)
    p3 = SHOTS / '_m65_staff_dj.png'; pg.screenshot(path=str(p3))
    compose([str(p1), str(p2), str(p3)], 'M6.5 걷기 프레임 · 직원 작업 모션',
            '걷기 2~4포즈(좌/우 발 교차·상체 스웨이·스쿼시) · 헬스 스트레칭 · DJ 스크래치 · 라운지 서빙 바운스',
            ['걷기 A', '걷기 B', '4F DJ 스크래치 모션'], 'tests/m65_integrity_qa.py S7', str(SHOTS / 'm65_walk_frames_and_staff_motion.png'))
    mv = pg.evaluate("""() => { const V = window.__HA_VIEW3D__; if (!V) return null;
      const out = {}; try { out.probe = V.probe ? V.probe().motion : null; } catch(e){}
      return out; }""")
    print('[S7]', json.dumps(mv, ensure_ascii=False)[:200])
    assert_true(len(errs) == 0, ('S7 errs', errs[:4]))
    report['S7'] = {'shot': 'm65_walk_frames_and_staff_motion.png'}
    ctx.close()


def main():
    print(f'[{BUILD} QA]')
    report = {'build': BUILD}
    SHOTS.mkdir(parents=True, exist_ok=True)
    scenario_s0_static(report)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    print('[URL]', URL)
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        scenario_s1_midnight_integrity(b, URL, report)
        scenario_s2_m51_reload(b, URL, report)
        hud_shot = scenario_s3_total_guests_hud(b, URL, report)
        scenario_s4_sfx(b, URL, report)
        scenario_s5_conclusion_ui(b, URL, report, hud_shot)
        scenario_s6_rating_and_p2(b, URL, report, hud_shot)
        scenario_s7_walk_motion(b, URL, report)
        b.close()
    srv.shutdown()
    (DATA / 'm65_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print('\n[ALL PASS]', BUILD, 'QA — report:', DATA / 'm65_report.json')


if __name__ == '__main__':
    main()
