#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.5.2 QA — 「나홀로 호텔 키우기」 P0 오염 저장 층별 소속 보존 마이그레이션 + P2 마감
  S0  정적 검사 (BUILD=M6.5.2 · m651/m61 토큰 · 문서/노트)
  S1  [P0] 좌표 겹침 1F↔5F 오염(소속 힌트 floorId 포함): 0 이관 · 0 유령/결손 객실 · dup 0 · 원본 백업 · 안내 토스트/진단
  S2  [P0] 1F~5F 다층 오염(소속 필드 누락 · 힌트 제거): 층별 소속 정확 복구 · 객실 유효성(침대 1개·valid) · dup 0
  S3  [P0] 애매 항목(소속 필드 누락): 원본 스냅샷 백업 키(ha_m651_corrupt_backup) + 안내 메시지('애매한 N개 … 백업')
  S4  [P0 회귀] 마이그레이션 후 정상 영업(체크인·청소·결제·퇴실) · 자정 저장→재로드 불변 · 중복 UID 재발 0
  S5  [P2 · 뮤즈 #547 / GPT #548] 평점 완만한 우상향 · 전시설 완공 토스트 숨김 · 방4 팝업 중복 제거 · 팁 5원 합산 표기
      · HUD 라벨/단위 · 시설 직원 idle 순찰/작업 모션 + 스크린샷 m651_rating_and_staff_motion.png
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
BUILD = 'M6.5.2'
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
        pg.wait_for_timeout(350)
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


def boot(b, URL, w=384, h=824, wait_notice=False):
    ctx, pg, errs = new_page(b, w, h)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1200 if not wait_notice else 850)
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
HASH_JS = """
  function hashStr651(s){ let h=2166136261; for(let i=0;i<s.length;i++){ h^=s.charCodeAt(i); h=(h*16777619)>>>0; } return h.toString(16); }
  function storeCorruptSnap651(snap){
    try { localStorage.removeItem('ha_m651_corrupt_backup'); localStorage.removeItem('ha_m651_corrupt_backup_meta'); } catch(e){}
    const body = JSON.stringify(snap);
    const sum = hashStr651(body);
    let used = 'legacy';
    /* M3.4+ v4 활성 슬롯 버퍼에 주입(실제 재로드가 읽는 저장소) */
    try {
      const idx = JSON.parse(localStorage.getItem('ha_v4_index') || 'null');
      if (idx && Array.isArray(idx.slots) && idx.slots.length) {
        let slot = null;
        for (const s of idx.slots) if (!s.deletedAt && s.id === idx.activeId) slot = s;
        if (!slot) for (const s of idx.slots) if (!s.deletedAt) { slot = s; break; }
        if (slot) {
          const targetBuf = slot.buf === 'A' ? 'A' : (slot.buf === 'B' ? 'B' : 'A');
          const rev = (slot.revision || 0) + 1;
          const rec = JSON.stringify({ schema: 4, slotId: slot.id, revision: rev, savedAt: Date.now(), state: body, checksum: sum });
          localStorage.setItem('ha_v4_slot_' + slot.id + '_' + targetBuf, rec);
          slot.revision = rev; slot.updatedAt = Date.now(); slot.buf = targetBuf;
          localStorage.setItem('ha_v4_index', JSON.stringify(idx));
          used = 'v4:' + slot.id + ':' + targetBuf;
        }
      }
    } catch(e){}
    try {
      const slotLegacy = JSON.stringify({ sum: sum, body: body });
      localStorage.setItem('ha_m1_saveA', slotLegacy);
      localStorage.setItem('ha_m1_saveB', slotLegacy);
      localStorage.setItem('ha_m1_save', JSON.stringify({ schemaVersion: (window.__HA && __HA.SCHEMA_VERSION) || 4, active: 'A', savedAt: Date.now() }));
    } catch(e){}
    /* 재로드 직전 pagehide/visibilitychange 자동저장이 주입본을 덮어쓰지 않게 저장 키 쓰기 차단(이 페이지 한정) */
    try {
      const _origSet = Storage.prototype.setItem;
      Storage.prototype.setItem = function(k, v) {
        const ks = String(k);
        if (ks.indexOf('ha_v4_') === 0 || ks.indexOf('ha_m1_save') === 0) return;
        return _origSet.call(this, k, v);
      };
    } catch(e){}
    return { bodyLen: body.length, sum: sum, used: used };
  }
"""

SETUP_S1_JS = """
() => {
  const G = __HA.G; G.cash = 300000; G.tutDone = true;
  try { __HA_M46__.guide && __HA_M46__.guide.skip && __HA_M46__.guide.skip(); } catch(e){}
  const cor = __HA_M63__.buildCorridorAt({x1:4,y1:7,x2:19,y2:8});
  const rooms = [];
  for (const rc of [[4,2,7,5],[9,2,12,5],[14,2,17,5],[19,2,22,5]]) {
    const r = __HA_M63__.buildKindAt('room', {x1:rc[0],y1:rc[1],x2:rc[2],y2:rc[3]});
    rooms.push(r && r.zone ? r.zone.status : null);
  }
  for (const role of ['reception','cleaner','cleaner','repair']) { __HA.hireStaff(role); }
  for (let f = 1; f <= 4; f++) { try { __HA_M61__.unlock(f, {force:true}); } catch(e){} }
  G.cash = 300000; __HA_M61__.switchFloor(4, {force:true});
  /* 5F 에 1F 첫 방과 '완전히 같은 좌표'의 방(4,2)-(7,5) 생성 → 침대·가구 좌표가 층 간 겹침 */
  const r5 = __HA_M63__.buildKindAt('room', {x1:4,y1:2,x2:7,y2:5});
  __HA_M61__.switchFloor(0, {force:true});
  return { cor: cor && cor.zone ? cor.zone.status : null, rooms, r5: r5 && r5.zone ? r5.zone.status : null };
}
"""

SNAP_BASE_JS = """
() => {
  const M = __HA_M61__.__M; const fl = M.floors;
  const origin = {}; const coords = {}; const counts = []; const rooms = [];
  for (let f = 0; f < 5; f++) {
    counts.push(fl[f].instances.length);
    for (const it of fl[f].instances) {
      origin[it.uid] = f;
      const k = it.x + ',' + it.y;
      (coords[k] = coords[k] || []).push(it.uid + '@' + f + ':' + it.itemId);
    }
    for (const z of fl[f].zones) if (z.type === 'room') {
      let beds = 0;
      for (const it of fl[f].instances) {
        if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
        const d = __HA.ITEM_BY_ID[it.itemId];
        if (d && d.zoneTags && d.zoneTags.indexOf('bed') !== -1) beds++;
      }
      rooms.push({ f: f, id: z.id, rect: [z.x1, z.y1, z.x2, z.y2], status: z.status, beds: beds });
    }
  }
  let overlap = 0;
  for (const k in coords) { const fs = new Set(coords[k].map(s => s.split('@')[1].split(':')[0])); if (fs.size > 1) overlap++; }
  return { counts, origin, rooms, overlapCoords: overlap, total: counts.reduce((a,b)=>a+b,0) };
}
"""

READ_RESTORE_JS = """
() => {
  const M = __HA_M61__.__M; const fl = M.floors;
  const where = {}; let dup = 0, floorBad = 0;
  for (let f = 0; f < 5; f++) for (const it of fl[f].instances) {
    if (where[it.uid] !== undefined) dup++; else where[it.uid] = f;
    if (it.floorId !== f) floorBad++;
  }
  const rooms = [];
  for (let f = 0; f < 5; f++) for (const z of fl[f].zones) if (z.type === 'room') {
    let beds = 0;
    for (const it of fl[f].instances) {
      if (it.x < z.x1 || it.x > z.x2 || it.y < z.y1 || it.y > z.y2) continue;
      const d = __HA.ITEM_BY_ID[it.itemId];
      if (d && d.zoneTags && d.zoneTags.indexOf('bed') !== -1) beds++;
    }
    rooms.push({ f: f, id: z.id, rect: [z.x1, z.y1, z.x2, z.y2], status: z.status, beds: beds });
  }
  let backup = null;
  try { const b = JSON.parse(localStorage.getItem('ha_m651_corrupt_backup') || 'null'); if (b) backup = { version: b.version, source: b.source, hasSnapshot: !!(b.snapshot || b.m61Snapshot || b.floors), summary: b.summary }; } catch(e){}
  return { counts: fl.map(x => x.instances.length), where, dup, floorBad, rooms,
    integrity: __HA_M61__.integrity(), mig: __HA_M61__.migrationInfo(), backup,
    notice: (window.__HA_M651__ && __HA_M651__.lastMigrationNotice) ? __HA_M651__.lastMigrationNotice() : null,
    toast: (document.getElementById('toast') || {}).textContent || '',
    diag: (window.__HA_M651__ && __HA_M651__.diagText) ? __HA_M651__.diagText() : '',
    errs: (window.__HA_DIAG__ && __HA_DIAG__.errors) ? __HA_DIAG__.errors.slice(0, 4) : [] };
}
"""


def _check_restore_accuracy(rep, base, label, allow_ambiguous=True):
    assert_true(rep['counts'] == base['counts'], (label + ': 층별 가구 수 원복', base['counts'], rep['counts']))
    assert_true(rep['dup'] == 0 and rep['floorBad'] == 0, (label + ': 중복 UID 0 · floorId 불변식', rep['dup'], rep['floorBad']))
    moved = [u for u, f in rep['where'].items() if base['origin'].get(u) != f]
    missing = [u for u in base['origin'] if u not in rep['where']]
    assert_true(not moved and not missing, (label + ': 다른 층 이관 0건 · 원본 UID 전부 보존', moved[:8], missing[:8]))
    assert_true([r['status'] for r in rep['rooms']] == ['valid'] * len(base['rooms']), (label + ': 모든 객실 valid (유령/결손 0)', [r for r in rep['rooms'] if r['status'] != 'valid']))
    assert_true([r['beds'] for r in rep['rooms']] == [r['beds'] for r in base['rooms']], (label + ': 객실별 침대 수 유지', [r['beds'] for r in rep['rooms']], [r['beds'] for r in base['rooms']]))
    assert_true(all(r['beds'] >= 1 for r in rep['rooms']), (label + ': 필수 가구(침대) 결손 0', rep['rooms']))


# =============================================================================
# S0 — 정적 검사
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    m651 = (PARTS / 'm651_fixes.js').read_text(encoding='utf-8')
    m61 = (PARTS / 'm61_floors.js').read_text(encoding='utf-8')
    m64 = (PARTS / 'm64_quests_and_topfloors.js').read_text(encoding='utf-8')
    m63 = (PARTS / 'm63_simple_ux.js').read_text(encoding='utf-8')
    m62 = (PARTS / 'm62_simplify_dopamine.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_5_1_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in html,
        'm651_part_in_html': 'window.__HA_M651__ = {' in html and 'm651_fixes.js' in bld and 'm651extras' in bld,
        'm651_tokens': all(s in m651 for s in ['window.__HA_M651__', 'm651MigrationNotice', 'M651_PATROL_ROLES', 'm651RatingDriftTick', 'm651-hud-lbl', 'm651PatrolTick']),
        'p0_tokens': all(s in m61 for s in ['m61DedupeFloors', 'm61ScoreOwner', 'm61HintFloorFromRaw', 'm61MigrationRecord', 'm61WriteCorruptBackup', 'M651_BACKUP_KEY', 'ha_m651_corrupt_backup', 'm61InstInZone', 'integrity: function']),
        'p2_tokens': ('rewardTxt || \'\').indexOf(r.label) === -1' in m64) and ('allFacBuilt' in m63) and ('단골 손님! 또 찾아와' in m62) and ('[No literal marker]' not in m651),
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m651_floor_migration_qa.py' in readme and '나홀로 호텔 키우기' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m651_floor_migration_qa.py' in roadmap,
        'docs_notes': len(notes) > 500 and 'M6.5.2' in notes and 'tests/m651_floor_migration_qa.py' in notes,
        'readme_clean': ('@gmail' not in readme) and ('user_saved_values' not in readme),
    }
    bad = [k for k, v in chk.items() if not v]
    print('[S0]', json.dumps(chk, ensure_ascii=False))
    assert_true(not bad, ('S0 정적 검사 실패', bad))
    report['S0'] = chk


# =============================================================================
# S1 — 좌표 겹침 1F↔5F 오염(소속 힌트 있음) 실제 재로드 마이그레이션
# =============================================================================
def scenario_s1_overlap_hints(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate(SETUP_S1_JS)
    print('[S1 setup]', json.dumps(setup, ensure_ascii=False)[:300])
    assert_true(setup['cor'] == 'valid' and setup['rooms'] == ['valid'] * 4 and setup['r5'] == 'valid', ('S1: 1F 4실 + 5F 동일 좌표 방 준비', setup))
    pg.wait_for_timeout(300)
    base = pg.evaluate(SNAP_BASE_JS)
    print('[S1 base]', json.dumps({'counts': base['counts'], 'overlapCoords': base['overlapCoords'], 'rooms': len(base['rooms'])}, ensure_ascii=False))
    assert_true(base['overlapCoords'] >= 5 and base['counts'][0] > 10 and base['counts'][4] > 0, ('S1: 층 간 좌표 겹침 존재', base['overlapCoords'], base['counts']))

    inj = pg.evaluate("() => {" + HASH_JS + """
      const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
      const f0 = snap.m61.floors[0], f4 = snap.m61.floors[4];
      const c0 = f0.instances.map(i => Object.assign({}, i));
      const c4 = f4.instances.map(i => Object.assign({}, i));
      /* 대칭 교차 오염: 1F 사본 → 5F, 5F 사본 → 1F (원본 floorId 힌트는 그대로 유지) */
      f4.instances = f4.instances.concat(c0);
      f0.instances = f0.instances.concat(c4);
      const polluted = { c0: snap.m61.floors[0].instances.length, c4: snap.m61.floors[4].instances.length };
      const st = storeCorruptSnap651(snap);
      return { polluted, st };
    }""")
    print('[S1 inject]', json.dumps(inj, ensure_ascii=False)[:200])

    # 실제 페이지 재로드 → loadState → restoreSnap 마이그레이션 실행
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1100)   # 마이그레이션 안내 토스트(복원 후 ~500ms)까지 대기
    rep = pg.evaluate(READ_RESTORE_JS)
    print('[S1 restore]', json.dumps({'counts': rep['counts'], 'dup': rep['dup'], 'floorBad': rep['floorBad'], 'mig': (rep['mig']['lastMigration'] or {}).get('ambiguousCount') if rep['mig'] else None,
                                      'notice': rep['notice'], 'toast': rep['toast'][:80], 'backup': (rep['backup'] or {}).get('summary')}, ensure_ascii=False)[:600])
    _check_restore_accuracy(rep, base, 'S1')
    lm = rep['mig']['lastMigration']
    assert_true(lm and lm['from'] == 'restore' and lm['crossRemoved'] > 0 and lm['ambiguousCount'] == 0, ('S1: 소속 힌트 복구 — 애매 0', lm and {k: lm[k] for k in ('from', 'crossRemoved', 'ambiguousCount', 'removed')}))
    assert_true(rep['backup'] and rep['backup']['hasSnapshot'] and rep['backup']['summary']['removed'] > 0, ('S1: 원본 스냅샷 백업 키 보존', rep['backup']))
    assert_true(rep['notice'] and ('가구' in rep['notice']['msg'] and ('백업' in rep['notice']['msg'] or '정리' in rep['notice']['msg'])), ('S1: 복구/보존 안내 메시지', rep['notice']))
    assert_true('M6.5.2 가구 소속 마이그레이션' in (rep['diag'] or ''), ('S1: 진단 텍스트에 마이그레이션 기록', (rep['diag'] or '')[-200:]))
    skip_opening(pg)
    pg.wait_for_timeout(200)
    assert_true(len(errs) == 0, ('S1 errs', errs[:4]))
    close_modal(pg)
    pg.evaluate("() => { try { const S = __HA_M64__.quests(); S.pendingPopup = null; if (S.quests && S.quests.q_restaurant) S.quests.q_restaurant.prompted = true; } catch(e){} }")
    pg.wait_for_timeout(120)

    # 스크린샷용: 1F·5F 복구 후 모습
    p1 = SHOTS / '_m651_s1_1f.png'; p2 = SHOTS / '_m651_s1_5f.png'
    pg.evaluate("() => { try{ __HA_M61__.switchFloor(0,{force:true}); __HA_G_FORCE__=1; }catch(e){} }")
    pg.wait_for_timeout(450)
    pg.screenshot(path=str(p1))
    pg.evaluate("() => { try{ __HA_M61__.switchFloor(4,{force:true}); }catch(e){} }")
    pg.wait_for_timeout(450)
    pg.evaluate("() => { try { __HA_VIEW3D__.centerOnTile(6, 4); } catch(e){} }")
    pg.wait_for_timeout(250)
    pg.screenshot(path=str(p2))
    compose([str(p1), str(p2)], 'M6.5.2 P0 오염 저장 층별 소속 보존 복구', '1F↔5F 좌표 겹침 오염 → 1F 가구는 1F · 5F 가구는 5F · 이관 0 · 객실 valid · 원본 백업',
            ['1F 복구 후', '5F 복구 후'], 'tests/m651_floor_migration_qa.py S1 · m651_floor_migration_ok.png', str(SHOTS / 'm651_floor_migration_ok.png'))
    report['S1'] = {'counts': rep['counts'], 'dup': rep['dup'], 'floorBad': rep['floorBad'], 'crossRemoved': lm['crossRemoved'], 'ambiguous': lm['ambiguousCount'],
                    'backupRemoved': rep['backup']['summary']['removed'], 'notice': rep['notice']['msg'], 'shot': 'm651_floor_migration_ok.png'}
    ctx.close()


# =============================================================================
# S2 — 1F~5F 다층 오염 (소속 필드 누락 · 힌트 제거) 정확 복구
# =============================================================================
def scenario_s2_multifloor_nohint(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 400000; G.tutDone = true;
      try { __HA_M46__.guide && __HA_M46__.guide.skip && __HA_M46__.guide.skip(); } catch(e){}
      __HA_M63__.buildCorridorAt({x1:4,y1:7,x2:19,y2:8});
      const rooms0 = [];
      for (const rc of [[4,2,7,5],[9,2,12,5],[14,2,17,5],[19,2,22,5]]) {
        const r = __HA_M63__.buildKindAt('room', {x1:rc[0],y1:rc[1],x2:rc[2],y2:rc[3]});
        rooms0.push(r && r.zone ? r.zone.status : null);
      }
      for (const role of ['reception','cleaner','cleaner','repair']) { __HA.hireStaff(role); }
      for (let f = 1; f <= 4; f++) { try { __HA_M61__.unlock(f, {force:true}); } catch(e){} }
      /* 2F~5F: 각 층에 1F 방과 같은 좌표의 방 생성 (좌표 겹침 최대) */
      const rects = { 1: [4,2,7,5], 2: [9,2,12,5], 3: [14,2,17,5], 4: [19,2,22,5] };
      const roomsU = {};
      for (let f = 1; f <= 4; f++) {
        G.cash = 400000; __HA_M61__.switchFloor(f, {force:true});
        const r = __HA_M63__.buildKindAt('room', {x1:rects[f][0],y1:rects[f][1],x2:rects[f][2],y2:rects[f][3]});
        roomsU[f] = r && r.zone ? r.zone.status : null;
      }
      __HA_M61__.switchFloor(0, {force:true});
      return { rooms0, roomsU };
    }""")
    print('[S2 setup]', json.dumps(setup, ensure_ascii=False)[:300])
    assert_true(setup['rooms0'] == ['valid'] * 4 and all(v == 'valid' for v in setup['roomsU'].values()), ('S2: 1F~5F 방 5층 유효', setup))
    pg.wait_for_timeout(300)
    base = pg.evaluate(SNAP_BASE_JS)
    print('[S2 base]', json.dumps({'counts': base['counts'], 'overlapCoords': base['overlapCoords'], 'rooms': len(base['rooms'])}, ensure_ascii=False))
    assert_true(all(c > 0 for c in base['counts']), ('S2: 1F~5F 모두 가구 보유', base['counts']))

    inj = pg.evaluate("() => {" + HASH_JS + """
      const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
      /* 소속 필드 누락(구 M6.5.0 세이브 형태) — 모든 인스턴스 floorId 제거 */
      for (let f = 0; f < 5; f++) for (const it of snap.m61.floors[f].instances) { delete it.floorId; delete it.floor; delete it.f; delete it.floorIdx; delete it.zoneId; delete it.roomId; }
      const f4 = snap.m61.floors[4];
      const all = [];
      for (let f = 0; f < 4; f++) for (const it of snap.m61.floors[f].instances) all.push(Object.assign({}, it));
      /* 실제 자정 오염과 같은 형태: 5F 배열에 1~4F 가구 사본이 섞여 중복 */
      f4.instances = all.concat(f4.instances);
      const polluted = { f4: f4.instances.length, total: snap.m61.floors.reduce((a, fl) => a + fl.instances.length, 0) };
      const st = storeCorruptSnap651(snap);
      return { polluted, st };
    }""")
    print('[S2 inject]', json.dumps(inj, ensure_ascii=False)[:200])

    pg.reload(wait_until='load')
    pg.wait_for_timeout(1100)
    rep = pg.evaluate(READ_RESTORE_JS)
    print('[S2 restore]', json.dumps({'counts': rep['counts'], 'dup': rep['dup'], 'floorBad': rep['floorBad'], 'notice': rep['notice'], 'mig': rep['mig'] and rep['mig']['lastMigration'] and {k: rep['mig']['lastMigration'][k] for k in ('crossRemoved', 'ambiguousCount', 'removed')}, 'backup': (rep['backup'] or {}).get('hasSnapshot')}, ensure_ascii=False)[:600])
    _check_restore_accuracy(rep, base, 'S2')
    lm = rep['mig']['lastMigration']
    assert_true(lm and lm['from'] == 'restore' and lm['crossRemoved'] > 0, ('S2: 다층 오염 복구 실행', lm and {k: lm[k] for k in ('from', 'crossRemoved', 'removed')}))
    assert_true(rep['backup'] and rep['backup']['hasSnapshot'], ('S2: 원본 백업 보존', rep['backup']))
    assert_true(rep['notice'] and '가구' in rep['notice']['msg'], ('S2: 복구 안내', rep['notice']))
    skip_opening(pg)
    pg.wait_for_timeout(200)
    assert_true(len(errs) == 0, ('S2 errs', errs[:4]))
    report['S2'] = {'counts': rep['counts'], 'dup': rep['dup'], 'floorBad': rep['floorBad'], 'crossRemoved': lm['crossRemoved'], 'ambiguous': lm['ambiguousCount'], 'notice': rep['notice']['msg']}
    ctx.close()


# =============================================================================
# S3 — 애매 항목(소속 필드 누락) 원본 백업 키 + 안내 메시지
# =============================================================================
def scenario_s3_ambiguous_backup(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate(SETUP_S1_JS)
    assert_true(setup['rooms'] == ['valid'] * 4 and setup['r5'] == 'valid', ('S3: 준비', setup))
    pg.wait_for_timeout(250)
    base = pg.evaluate(SNAP_BASE_JS)

    inj = pg.evaluate("() => {" + HASH_JS + """
      const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
      /* 소속 힌트 제거(소속 필드 누락) + 같은 UID 자판기를 1F·5F 동일 방 좌표(5,3)에 중복 배치 → 어느 층이 원래 소속인지 근거 없음 */
      for (let f = 0; f < 5; f++) for (const it of snap.m61.floors[f].instances) { delete it.floorId; delete it.floor; delete it.f; delete it.floorIdx; delete it.zoneId; delete it.roomId; }
      const mk = () => ({ uid: 'amb651_z1', itemId: 'COM04', x: 5, y: 3, rot: 0, state: 'ready', paidPrice: 150, paidTxId: 'tx_amb_651', paidCost: 150, source: 'paid', reserved: [], progress: 1, broken: 0 });
      snap.m61.floors[0].instances.push(mk());
      snap.m61.floors[4].instances.push(mk());
      const polluted = { f0: snap.m61.floors[0].instances.length, f4: snap.m61.floors[4].instances.length };
      const st = storeCorruptSnap651(snap);
      return { polluted, st };
    }""")
    print('[S3 inject]', json.dumps(inj, ensure_ascii=False)[:200])

    pg.reload(wait_until='load')
    pg.wait_for_timeout(1150)
    rep = pg.evaluate(READ_RESTORE_JS)
    lm = rep['mig']['lastMigration']
    print('[S3 restore]', json.dumps({'counts': rep['counts'], 'dup': rep['dup'], 'floorBad': rep['floorBad'], 'amb': lm and lm['ambiguousCount'], 'ambList': lm and lm['ambiguous'], 'notice': rep['notice'], 'toast': rep['toast'][:90], 'backup': (rep['backup'] or {}).get('summary')}, ensure_ascii=False)[:700])
    assert_true(rep['dup'] == 0 and rep['floorBad'] == 0, ('S3: 중복 UID 0 · floorId 불변식', rep['dup'], rep['floorBad']))
    assert_true(rep['where'].get('amb651_z1') is not None, ('S3: 애매 항목 유지(임의 삭제 0)', rep['where'].get('amb651_z1')))
    assert_true(lm and lm['ambiguousCount'] >= 1 and any(a['uid'] == 'amb651_z1' for a in lm['ambiguous']), ('S3: 애매 항목 판정 기록', lm and lm['ambiguous']))
    assert_true(rep['backup'] and rep['backup']['hasSnapshot'] and rep['backup']['summary']['ambiguousCount'] >= 1, ('S3: 원본 스냅샷 백업 키 보존', rep['backup']))
    assert_true(rep['notice'] and '애매한' in rep['notice']['msg'] and '백업' in rep['notice']['msg'], ('S3: 애매 항목 보존 안내 메시지', rep['notice']))
    assert_true(rep['backup']['summary']['ambiguous'] and any(a.get('uid') == 'amb651_z1' for a in rep['backup']['summary']['ambiguous']), ('S3: 백업 메타에 애매 uid 목록', rep['backup']['summary'].get('ambiguous')))
    # 백업 본문에 실제 원본 스냅샷(오염 당시 UID 중복 2건) 보존 확인
    bk = pg.evaluate("() => { const b = JSON.parse(localStorage.getItem('ha_m651_corrupt_backup') || 'null'); if (!b) return null; const s = b.snapshot || b.m61Snapshot; const fl = s && s.m61 ? s.m61.floors : (s && s.floors); let dup = 0; if (fl) { const seen = {}; for (const f of fl) for (const it of (f.instances||[])) { if (seen[it.uid] !== undefined) dup++; else seen[it.uid]=1; } } return { hasB: !!b, dupInBackup: dup, keys: Object.keys(b) }; }")
    print('[S3 backup body]', json.dumps(bk, ensure_ascii=False)[:200])
    assert_true(bk and bk['hasB'] and bk['dupInBackup'] >= 1, ('S3: 백업 키에 오염 원본(중복 포함) 보존', bk))
    # 복구/보존 상태 칩(진단) 확인
    skip_opening(pg)
    assert_true(len(errs) == 0, ('S3 errs', errs[:4]))
    report['S3'] = {'ambiguousCount': lm['ambiguousCount'], 'ambiguousUids': [a['uid'] for a in lm['ambiguous']], 'backupKey': 'ha_m651_corrupt_backup', 'backupDup': bk['dupInBackup'], 'notice': rep['notice']['msg']}
    ctx.close()


# =============================================================================
# S4 — 마이그레이션 후 정상 영업 회귀 + 자정 저장→재로드 불변
# =============================================================================
def scenario_s4_operations(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate(SETUP_S1_JS)
    assert_true(setup['rooms'] == ['valid'] * 4, ('S4: 준비', setup))
    pg.wait_for_timeout(250)
    # 소형 오염(1F 침대 1개를 5F 동일 좌표 사본으로 주입) → 마이그레이션 복구 후 영업 시작
    rep0 = pg.evaluate("""() => {
      const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
      const M = __HA_M61__.__M;
      /* 1F 침대 1개를 5F 방과 같은 좌표 사본으로 5F 에 중복 주입(힌트 유지) */
      const f0 = snap.m61.floors[0], f4 = snap.m61.floors[4];
      const bed0 = f0.instances.find(it => __HA.ITEM_BY_ID[it.itemId].zoneTags.indexOf('bed') !== -1);
      f4.instances.push(Object.assign({}, bed0));
      const ok = __HA.restoreSnap(snap);
      return { ok: ok, dup: __HA_M61__.integrity().dupAcrossFloors, counts: M.floors.map(f => f.instances.length) };
    }""")
    assert_true(rep0['ok'] and rep0['dup'] == 0, ('S4: 마이그레이션 복구 후 시작', rep0))
    pg.wait_for_timeout(250)

    # 정상 영업: 체크인 → 투숙 → 결제(체크인 결제) → 리뷰 → 퇴실 → 청소 → 객실 ready
    ops = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 50000; G.spawnT = 0.2; G.gameTime = G.day * __HA.DAY_SECONDS + 1;
      try { __HA_M61__.switchFloor(0, {force:true}); } catch(e){}
      const bedBefore = G.instances.filter(i => __HA.ITEM_BY_ID[i.itemId].zoneTags.indexOf('bed') !== -1).map(i => i.uid + ':' + i.state);
      let checkins = G.stats.checkins || 0, rev = G.stats.reviewsTotal || 0, revBefore = rev;
      let sawDirty = false, sawClean = false, paidIncome = 0;
      const t0 = G.gameTime;
      for (let i = 0; i < 6000; i++) {
        if (i % 10 === 0) G.spawnT = 0.3;
        __HA.simulate(0.1);
        const beds = G.instances.filter(x => __HA.ITEM_BY_ID[x.itemId].zoneTags.indexOf('bed') !== -1);
        if (beds.some(x => x.state === 'dirty')) sawDirty = true;
        if (sawDirty && beds.some(x => x.state === 'ready')) sawClean = true;
        if ((G.stats.reviewsTotal || 0) > revBefore && sawClean) break;
      }
      const beds = G.instances.filter(x => __HA.ITEM_BY_ID[x.itemId].zoneTags.indexOf('bed') !== -1).map(x => x.uid + ':' + x.state);
      return { checkinsDelta: (G.stats.checkins || 0) - checkins, reviews: (G.stats.reviewsTotal || 0), revBefore: revBefore, totalRevenue: Math.round(G.stats.totalRevenue || 0),
        sawDirty: sawDirty, sawClean: sawClean, beds: beds, bedBefore: bedBefore, gameTimeAdv: Math.round((G.gameTime - t0) * 10) / 10,
        guests: G.guests.length, dup: __HA_M61__.integrity().dupAcrossFloors, counts: (__HA_M61__.__M.floors).map(f => f.instances.length),
        staffN: G.staff.length, errs: (window.__HA_DIAG__.errors || []).slice(0,3) };
    }""")
    print('[S4 ops]', json.dumps(ops, ensure_ascii=False)[:700])
    assert_true(ops['checkinsDelta'] >= 1, ('S4: 정상 영업 — 체크인 발생', ops))
    assert_true(ops['reviews'] >= 1, ('S4: 정상 영업 — 체크아웃 리뷰/결제', ops))
    assert_true(ops['sawDirty'] and ops['sawClean'], ('S4: 정상 영업 — 청소 job 후 객실 ready 복귀', ops))
    assert_true(ops['totalRevenue'] > 0, ('S4: 정상 영업 — 매출 반영', ops))
    assert_true(ops['dup'] == 0, ('S4: 영업 중 중복 UID 재발 0', ops['dup']))

    # 자정 경계 저장 → 스냅샷 → 실제 재로드 불변
    mid = pg.evaluate("""() => {
      const G = __HA.G; const M = __HA_M61__.__M;
      G.gameTime = (G.day + 1) * __HA.DAY_SECONDS - 0.2;
      __HA.simulate(0.5);
      __HA.saveState(true);
      const snap = __HA.snapshot();
      const counts = M.floors.map(f => f.instances.length);
      let dup = 0; const seen = {};
      for (const f of snap.m61.floors) for (const it of f.instances) { if (seen[it.uid] !== undefined) dup++; else seen[it.uid] = 1; }
      return { day: G.day, counts: counts, snapCounts: snap.m61.floors.map(f => f.instances.length), dup: dup };
    }""")
    print('[S4 midnight]', json.dumps(mid, ensure_ascii=False)[:300])
    assert_true(mid['dup'] == 0 and mid['snapCounts'] == mid['counts'], ('S4: 자정 저장 스냅샷 중복 0 · 층별 수 보존', mid))
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1200)
    skip_opening(pg)
    after = pg.evaluate("""() => {
      const M = __HA_M61__.__M; const fl = M.floors; const seen = {}; let dup = 0, floorBad = 0;
      for (let f = 0; f < 5; f++) for (const it of fl[f].instances) { if (seen[it.uid] !== undefined) dup++; else seen[it.uid] = f; if (it.floorId !== f) floorBad++; }
      const mig = __HA_M651__.migrationInfo();
      return { counts: fl.map(x => x.instances.length), dup: dup, floorBad: floorBad, migr: mig.migrations, lastMig: mig.lastMigration, active: __HA_M61__.active() };
    }""")
    print('[S4 reload]', json.dumps(after, ensure_ascii=False)[:300])
    assert_true(after['counts'] == mid['counts'], ('S4: 자정 저장→재로드 후 층별 가구 수 불변', mid['counts'], after['counts']))
    assert_true(after['dup'] == 0 and after['floorBad'] == 0, ('S4: 재로드 후 중복 UID 0', after))
    assert_true(after['lastMig'] is None, ('S4: 정상 세이브 재로드에서는 마이그레이션 미발생', after['lastMig']))
    assert_true(len(errs) == 0, ('S4 errs', errs[:4]))
    report['S4'] = {'ops': {k: ops[k] for k in ('checkinsDelta', 'reviews', 'totalRevenue', 'sawDirty', 'sawClean', 'gameTimeAdv')}, 'midnight': mid, 'after': after}
    ctx.close()


# =============================================================================
# S5 — 평점 우상향 · 토스트 게이트 · 방4 팝업 · 팁 합산 · HUD 라벨 · 직원 순찰 모션
# =============================================================================
def _mark_done(pg, ids):
    pg.evaluate("""(ids) => { const g = __HA.G;
      if (!g.m64) g.m64 = { v: 1, quests: {}, ledger: {} };
      for (const id of ids) { g.m64.quests[id] = { state: 'done', doneAt: 0, legacyDone: true }; g.m64.ledger[id] = g.m64.ledger[id] || { legacy: true, skippedAll: true }; }
      __HA_M64__.tick(); }""", list(ids))
    pg.wait_for_timeout(120)


def _build_floor_facility(pg, floor_idx, qid):
    pg.evaluate("""(f) => { try { __HA_M49__.suppressPending(); } catch(e){} __HA.G.cash = 300000;
      for (let k = 1; k <= f; k++) { try { __HA_M61__.unlock(k, { force: true }); } catch(e){} }
      return __HA_M61__.floor(f); }""", floor_idx)
    pg.wait_for_timeout(250)
    pg.evaluate("() => { const b=document.getElementById('modalClose'); if (b) b.click(); __HA_M64__.tick(); }")
    pg.wait_for_timeout(150)
    pg.evaluate("(qid) => { const b=document.getElementById('modalClose'); if (b) b.click(); __HA.G.cash = 300000; __HA_M64__.openQuestPopup(qid); }", qid)
    pg.wait_for_timeout(180)
    pg.evaluate("() => { const g=document.querySelector('[data-m64qgo]'); if (g) g.click(); }")
    pg.wait_for_timeout(320)
    pg.evaluate("() => { const k=document.querySelector('[data-m63facok]'); if (k) k.click(); }")
    pg.wait_for_timeout(380)
    pg.evaluate("() => { const b=document.getElementById('modalClose'); if (b) b.click(); }")
    pg.wait_for_timeout(120)


def scenario_s5_rating_p2_motion(b, URL, report, mig_shot=None):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 300000; G.tutDone = true; G.goals = G.goals || {}; G.goals.completed = 4; /* 시설 단계(바 3단계) 해금 상태 */
      try { __HA_M46__.guide && __HA_M46__.guide.skip && __HA_M46__.guide.skip(); } catch(e){}
      __HA_M63__.buildCorridorAt({x1:4,y1:7,x2:19,y2:8});
      const rooms = [];
      for (const rc of [[4,2,7,5],[9,2,12,5],[14,2,17,5],[19,2,22,5]]) { const r = __HA_M63__.buildKindAt('room', {x1:rc[0],y1:rc[1],x2:rc[2],y2:rc[3]}); rooms.push(r && r.zone ? r.zone.status : null); }
      for (const role of ['reception','cleaner','cleaner','repair']) { __HA.hireStaff(role); }
      return { rooms: rooms };
    }""")
    assert_true(setup['rooms'] == ['valid'] * 4, ('S5: 1F 방 4실', setup))
    pg.wait_for_timeout(300)
    qst = pg.evaluate("() => { try { __HA_M64__.tick(); } catch(e){} try { __HA_M64__.tick(); } catch(e){} return __HA_M64__.quests(); }")
    pg.wait_for_timeout(250)
    if not (qst.get('quests') or {}).get('q_restaurant'):
        # 방 4개 완성 판정 보조: 1F 유효 객실 4실 확보 후 tick
        pg.evaluate("() => { __HA.G.cash = 300000; try { __HA.paintTile(4,7,'wood'); } catch(e){} try { __HA_M64__.tick(); } catch(e){} }")
        pg.wait_for_timeout(250)
        qst = pg.evaluate("() => __HA_M64__.quests()")
    print('[S5 quest state]', json.dumps(qst.get('quests', {}).get('q_restaurant'), ensure_ascii=False)[:200])

    # 방4 완성 → 레스토랑 퀘스트 팝업(중복 보상 표기 없음) 확인
    pg.evaluate("() => { const b=document.getElementById('modalClose'); if (b) b.click(); __HA.G.cash = 300000; __HA_M64__.openQuestPopup('q_restaurant'); }")
    pg.wait_for_timeout(300)
    pop = pg.evaluate("() => { const b = document.getElementById('modalBody'); const t = b ? (b.innerText || '').replace(/\\s+/g,' ') : ''; return { show: document.getElementById('modalBg').classList.contains('show'), txt: t, all: b ? (b.textContent||'') : '' }; }")
    print('[S5 room4 popup]', json.dumps(pop, ensure_ascii=False)[:300])
    cnt_chef = pop['txt'].count('요리사 1명')
    cnt_server = pop['txt'].count('서빙 직원 1명')
    assert_true(pop['show'] and '완공 보상' in pop['txt'] and cnt_chef == 1 and cnt_server == 1, ('S5: 방4 퀘스트 팝업 보상 중복 표기 0', cnt_chef, cnt_server, pop['txt'][:200]))
    close_modal(pg)

    # 전 시설 완공: 식당 → 바 → 헬스 → 댄스홀 → 스카이라운지 (S6 흐름)
    _build_floor_facility(pg, 1, 'q_restaurant'); close_modal(pg)
    _mark_done(pg, ['q_restaurant'])
    pg.evaluate("() => { __HA.G.cash = 300000; __HA_M61__.unlock(2,{force:true}); __HA_M61__.unlock(3,{force:true}); __HA_M61__.unlock(4,{force:true}); }")
    pg.wait_for_timeout(250)
    # 바 정식 건설: 3F(2) 복도에 인접한 빈 사각형에 bar 프리셋
    bar = pg.evaluate("""() => { const M = __HA_M61__.__M; __HA.G.cash = 300000;
      const cands = [[5,10,8,12],[2,10,5,12],[20,10,23,12],[9,10,12,12],[13,10,16,12],[24,10,27,12]];
      const tried = [];
      __HA_M61__.switchFloor(2, {force:true});
      for (const c of cands) {
        const rc = { x1: c[0], y1: c[1], x2: c[2], y2: c[3] };
        const q = __HA_M63__.quoteKindAt('bar', rc);
        const r = (q && q.ok) ? __HA_M63__.buildKindAt('bar', rc) : null;
        tried.push({ rc: rc, ok: !!(q && q.ok), reason: q && q.reason, built: !!(r && r.zone), st: r && r.zone ? r.zone.status : null });
        if (r && r.zone && r.zone.status === 'valid') break;
      }
      const zb = M.floors.map((f, fi) => f.zones.filter(z => z.type === 'bar').map(z => fi + ':' + z.id + ':' + z.status + ':' + (z.reasonCodes || []).join('+'))).flat();
      return { tried: tried, zones: zb }; }""")
    print('[S5 bar]', json.dumps(bar, ensure_ascii=False)[:400])
    pg.wait_for_timeout(300)
    _mark_done(pg, ['q_bar'])
    _build_floor_facility(pg, 2, 'q_gym'); close_modal(pg); _mark_done(pg, ['q_gym'])
    _build_floor_facility(pg, 3, 'q_dancehall'); close_modal(pg); _mark_done(pg, ['q_dancehall'])
    _build_floor_facility(pg, 4, 'q_skylounge'); close_modal(pg)
    pg.wait_for_timeout(350)
    fs = pg.evaluate("() => { const fs = __HA_M65__.facilityState(); return { facCount: fs.facCount, open: fs.open, unlocked: fs.unlocked, staff: __HA.G.staff.map(s => s.role), zones: __HA_M61__.__M.floors.map(f => f.zones.filter(z => z.status === 'valid').map(z => z.type)) }; }")
    print('[S5 facilities]', json.dumps(fs, ensure_ascii=False)[:500])
    assert_true(fs['facCount'] >= 5 and fs['unlocked'] == 5, ('S5: 전 시설 5종 + 5개 층', fs))

    # (1) 전 시설 완공 후 '새 시설을 열면…' 토스트 숨김 / 미완공 시설 있으면 노출
    toast_all = pg.evaluate("""() => { const G = __HA.G; const t = document.getElementById('toast'); t.textContent = '';
      G.rep = { clean: 30, wait: 30, grade: 20, kind: 30, price: 30 }; G.stats.reviewsTotal = 10; G.spawnT = 99999;
      for (let k = 0; k < 3; k++) { __HA.simulate(0.05); G.gameTime += 60; __HA.simulate(0.05); }
      return { text: (t.textContent || '').replace(/\\s+/g,' ').trim(), stars: Math.round(__HA.repStars()*100)/100, fac: __HA_M65__.facilityState().facCount }; }""")
    print('[S5 toast all-built]', json.dumps(toast_all, ensure_ascii=False)[:200])
    assert_true('새 시설을 열면' not in (toast_all['text'] or ''), ('S5: 전 시설 완공 후 새 시설 토스트 숨김', toast_all))

    toast_partial = pg.evaluate("""() => { const G = __HA.G; const M = __HA_M61__.__M; const t = document.getElementById('toast'); t.textContent = '';
      const zs = []; for (const f of M.floors) for (const z of f.zones) if (z.type === 'dancehall' && z.status === 'valid') { z.status = 'invalid'; zs.push(z); }
      G.rep = { clean: 30, wait: 30, grade: 20, kind: 30, price: 30 }; G.stats.reviewsTotal = 10; G.spawnT = 99999;
      for (let k = 0; k < 3; k++) { __HA.simulate(0.05); G.gameTime += 60; __HA.simulate(0.05); }
      const txt = (t.textContent || '').replace(/\\s+/g,' ').trim();
      const facWhile = __HA_M65__.facilityState().facCount;
      for (const z of zs) { z.status = 'valid'; }
      return { text: txt, fac: facWhile, has: txt.indexOf('새 시설을 열면 별점이 쑥 올라가요!') !== -1 }; }""")
    print('[S5 toast unfinished]', json.dumps(toast_partial, ensure_ascii=False)[:200])
    assert_true(toast_partial['fac'] < 5 and toast_partial['has'], ('S5: 미완공 시설 있으면 새 시설 안내 토스트 노출', toast_partial))

    # (2) 평점 완만한 우상향 — 시설 확충 후 리뷰 반복에도 하락하지 않고 상승
    rating = pg.evaluate("""() => { const G = __HA.G; G.spawnT = 99999;
      G.rep = { clean: 45, wait: 45, grade: 20, kind: 45, price: 60 };
      const R = __HA.GUEST_ROSTER; const k = R[2]; const seq = [];
      function review(i) {
        const g = { id: 'g651_' + i, kindId: k.id, kind: k, state: 'toExit', roomTier: 1, comfort: 24, cleanAtCheckout: 72, waitSec: 2, patience: 10, paid: 45, hadRoom: true,
          svcOk: ['restaurant','bar','gym','dancehall','skylounge'], svcLate: 0, stayZoneId: null, zoneId: null, x: 5, y: 10, floor: 0 };
        __HA_M65__._finalizeGuest(g);
        seq.push(Math.round(__HA.repStars() * 100) / 100);
      }
      for (let i = 0; i < 16; i++) review(i);
      /* 장기 운영: 기존 손님 정리 후 120게임초 진행하며 유지/상승 확인 */
      G.guests = []; G.spawnT = 99999;
      const beforeLong = Math.round(__HA.repStars() * 100) / 100;
      const longSeq = [];
      for (let j = 0; j < 24; j++) { __HA.simulateSeconds(5); longSeq.push(Math.round(__HA.repStars() * 100) / 100); }
      const dv = __HA_M651__.driftState();
      return { seq: seq, beforeLong: beforeLong, longSeq: longSeq, end: longSeq[longSeq.length - 1], rep: G.rep, drift: dv, stats: __HA_M651__.stats() }; }""")
    print('[S5 rating]', json.dumps({'seq': rating['seq'], 'beforeLong': rating['beforeLong'], 'end': rating['end'], 'driftStats': rating['stats'], 'rep': {k: round(v,1) for k,v in rating['rep'].items()}}, ensure_ascii=False)[:500])
    seq = rating['seq']
    assert_true(seq[-1] >= seq[0] + 0.4 and seq[-1] >= 3.8, ('S5: 평점 상승 폭 (초반 대비 +0.4 · 3.8+)', seq[0], seq[-1]))
    drops = [i for i in range(1, len(seq)) if seq[i] < seq[i-1] - 0.10]
    assert_true(len(drops) == 0, ('S5: 리뷰 반복 중 큰 하락 0 (완만한 우상향 · 자연 변동만 허용)', drops, seq))
    assert_true(seq[-1] >= seq[len(seq)//2] - 0.05, ('S5: 후반부에도 하향 추세 아님', seq[len(seq)//2], seq[-1], seq))
    assert_true(rating['end'] >= rating['beforeLong'] - 0.05 and rating['end'] >= 3.8, ('S5: 장기 운영에도 상승/유지', rating['beforeLong'], rating['end']))
    assert_true(rating['stats']['ratingDrift'] > 0 and rating['stats']['ratingLift'] > 0, ('S5: 평점 lift·drift 동작', rating['stats']))

    # (3) 미세 팁 최소 표기 — 1원 팁 5회가 5원 단위로 합산 표기
    tips = pg.evaluate("""() => {
      try { __HA_M612__.resetStats(); } catch(e){}
      __HA_M651__.clearTipJar();
      const fl0 = __HA_M612__.floats().length;
      const w = { id: 'w651_tip', role: 'cleaner', x: 2, y: 2, tips: 0, xp: 0, lv: 1, stats: { cook: 10, kind: 30, clean: 30, repair: 10, manage: 10 } };
      window.__HA_M34_H__.staffWorkReward(w, { kind: 'clean' });
      const after1 = { floats: __HA_M612__.floats().map(f => f.text), fl0: fl0, nNow: __HA_M612__.floats().length, jar: __HA_M651__.tipJar() };
      for (let i = 0; i < 4; i++) window.__HA_M34_H__.staffWorkReward(w, { kind: 'clean' });
      const after5 = { floats: __HA_M612__.floats().map(f => f.text), jar: __HA_M651__.tipJar(), stats: __HA_M651__.stats() };
      return { fl0, after1, after5, tipsPaid: w.tips }; }""")
    print('[S5 tips]', json.dumps({'after1': tips['after1'], 'floats5': tips['after5']['floats'][-3:], 'jar5': tips['after5']['jar'], 'stats': {k: tips['after5']['stats'][k] for k in ('tipMerged',)}}, ensure_ascii=False)[:500])
    assert_true(tips['after1']['nNow'] == tips['after1']['fl0'] and sum(v['sum'] for v in tips['after1']['jar'].values()) >= 1, ('S5: 1원 팁은 바로 표기하지 않고 합산 대기', {'fl0': tips['after1']['fl0'], 'nNow': tips['after1']['nNow'], 'jar': tips['after1']['jar']}))
    assert_true(any(re.match(r'^팁 \+\d+원$', t) and int(re.match(r'^팁 \+(\d+)원$', t).group(1)) >= 5 for t in tips['after5']['floats']), ('S5: 5원 미만 팁 → 최소 5원 합산 표기', tips['after5']['floats']))
    assert_true(not any(t == '팁 +1원' for t in tips['after5']['floats']), ('S5: 미세 "+1원" 표기 0', tips['after5']['floats']))

    # (4) HUD 라벨/단위
    pg.wait_for_timeout(500)
    hud = pg.evaluate("() => { __HA_M651__.ensureHudLabels(); return __HA_M651__.hudLabels(); }")
    print('[S5 hud]', json.dumps(hud, ensure_ascii=False)[:300])
    assert_true(hud and hud['feverLbl'] and hud['albumLbl'] and hud['regLbl'] and hud['regUnit'], ('S5: HUD 라벨/단위 존재', hud))
    assert_true('몽글' in (hud['fever'] or '') and '앨범' in (hud['album'] or '') and '단골' in (hud['reg'] or '') and '명' in (hud['reg'] or ''), ('S5: HUD 무설명 숫자 라벨/단위 표기', hud))

    # (5) 시설 직원 idle 순찰/작업 모션 — 직원 실제 위치 이동
    patrol = pg.evaluate("""() => { const G = __HA.G; G.spawnT = 99999;
      const M = __HA_M61__.__M;
      const roles = ['dj','gymkeeper','loungemgr','bartender'];
      const st = G.staff.filter(s => roles.indexOf(s.role) !== -1).map(s => ({ id: s.id, role: s.role, floor: s.floor | 0, x: s.x, y: s.y, state: s.state, jobId: s.jobId }));
      if (!st.length) return { none: true, roles: G.staff.map(s => s.role) };
      const snap0 = {}; for (const s of st) snap0[s.id] = { x: s.x, y: s.y };
      __HA_M651__.resetStats();
      /* 8게임초 진행 (0.1초 × 80) — 순찰 이동 관찰 */
      for (let i = 0; i < 80; i++) __HA.simulate(0.1);
      const moved = []; const outOfZone = [];
      for (const s0 of st) {
        const s = G.staff.find(x => x.id === s0.id); if (!s) continue;
        const d = Math.round((Math.abs(s.x - snap0[s.id].x) + Math.abs(s.y - snap0[s.id].y)) * 100) / 100;
        if (d > 0.15) moved.push({ role: s.role, dist: d, state: s.state });
        /* 시설 구역 안 유지 확인 */
        const fl = M.floors[s.floor | 0]; const ztype = s.role === 'dj' ? 'dancehall' : s.role === 'gymkeeper' ? 'gym' : s.role === 'loungemgr' ? 'skylounge' : 'bar';
        const z = fl && fl.zones.find(z => z.type === ztype && z.status === 'valid');
        if (z && (s.x < z.x1 - 0.05 || s.x > z.x2 + 1.05 || s.y < z.y1 - 0.05 || s.y > z.y2 + 1.05)) outOfZone.push({ role: s.role, x: s.x, y: s.y, z: [z.x1, z.y1, z.x2, z.y2] });
      }
      const ps = __HA_M651__.patrolStats();
      const pstate = __HA_M651__.patrol();
      return { st: st, moved: moved, outOfZone: outOfZone, ps: ps, pstate: pstate, errs: (window.__HA_DIAG__.errors || []).slice(0,3) }; }""")
    print('[S5 patrol]', json.dumps({'n': len(patrol.get('st', [])), 'moved': patrol.get('moved'), 'outOfZone': patrol.get('outOfZone'), 'ps': patrol.get('ps')}, ensure_ascii=False)[:500])
    assert_true(not patrol.get('none'), ('S5: 시설 전담 직원 존재', patrol.get('roles')))
    assert_true(patrol['ps']['moves'] > 0 and len(patrol['moved']) >= 1, ('S5: 직원 idle 순찰 이동 실제 발생', patrol.get('ps'), patrol.get('moved')))
    assert_true(len(patrol['outOfZone']) == 0, ('S5: 순찰 중 시설 구역 이탈 0', patrol['outOfZone']))

    # (6) 스크린샷 — HUD/평점 + 댄스홀 DJ + 스카이라운지 순찰
    shots = []
    pg.evaluate("() => { try { __HA_M61__.switchFloor(0, {force:true}); __HA.G.spawnT = 0.3; } catch(e){} }")
    pg.wait_for_timeout(500)
    s_hud = SHOTS / '_m651_s5_hud.png'; pg.screenshot(path=str(s_hud)); shots.append(str(s_hud))
    pg.evaluate("() => { try { __HA_M61__.switchFloor(3, {force:true}); } catch(e){} }")
    pg.wait_for_timeout(450)
    pg.evaluate("() => { try { __HA_VIEW3D__.centerOnTile(10, 8); __HA_VIEW3D__.setCam({ ppuT: 78, snap: true }); } catch(e){} }")
    pg.wait_for_timeout(250)
    s_dj = SHOTS / '_m651_s5_dj.png'; pg.screenshot(path=str(s_dj)); shots.append(str(s_dj))
    pg.evaluate("() => { try { __HA_M61__.switchFloor(4, {force:true}); } catch(e){} }")
    pg.wait_for_timeout(450)
    pg.evaluate("() => { try { __HA_VIEW3D__.centerOnTile(10, 8); __HA_VIEW3D__.setCam({ ppuT: 78, snap: true }); } catch(e){} }")
    pg.wait_for_timeout(250)
    s_lg = SHOTS / '_m651_s5_lounge.png'; pg.screenshot(path=str(s_lg)); shots.append(str(s_lg))
    compose(shots, 'M6.5.2 평점 우상향 · HUD 라벨 · 직원 순찰 모션', 'HUD ✨몽글 · 📸앨범 · 👑단골 N명 · 평점 완만한 우상향 · DJ·라운지 직원 시설 내 순찰/작업',
            ['1F HUD·평점', '4F 댄스홀 DJ', '5F 스카이라운지'], 'tests/m651_floor_migration_qa.py S5 · m651_rating_and_staff_motion.png', str(SHOTS / 'm651_rating_and_staff_motion.png'))
    assert_true(len(errs) == 0, ('S5 errs', errs[:4]))
    report['S5'] = {'rating': {'start': seq[0], 'end': seq[-1], 'longEnd': rating['end'], 'drift': rating['stats']['ratingDrift'], 'lift': rating['stats']['ratingLift']},
                    'toastAllBuilt': toast_all['text'][:60], 'toastUnfinished': toast_partial['text'][:80],
                    'tipFloats': tips['after5']['floats'][-2:], 'hud': hud, 'patrol': {'moves': patrol['ps']['moves'], 'stops': patrol['ps']['stops'], 'moved': patrol['moved']},
                    'shots': ['m651_rating_and_staff_motion.png']}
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
        scenario_s1_overlap_hints(b, URL, report)
        scenario_s2_multifloor_nohint(b, URL, report)
        scenario_s3_ambiguous_backup(b, URL, report)
        scenario_s4_operations(b, URL, report)
        scenario_s5_rating_p2_motion(b, URL, report)
        b.close()
    srv.shutdown()
    (DATA / 'm651_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print('\n[ALL PASS]', BUILD, 'QA — report:', DATA / 'm651_report.json')


if __name__ == '__main__':
    main()
