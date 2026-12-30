#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.5.5 QA — 「나홀로 호텔 키우기」 P0 유일 UID 오염 상태 검출·원본 보존·복구 안내 + P2 장기 평점·순찰
  S0  정적 검사 (BUILD=M6.5.5 · 감사/안내/장기평점/순찰 토큰 · 문서·노트)
  S1  [P0] 유일 UID 기-오염(스냅샷 없음): v6.5.0 잘못 중복제거 픽스처(5F 침대→1F, 5F 객실 결손, UID 중복 0)
           → 중복 0건임에도 검출 · 억지 추정 이동 0건(층별 수 불변) · 원본 백업(ha_m651_corrupt_backup, reason=unique_uid_corruption)
           · 토스트 + 점검 패널 카드 + 칩 + 진단 노출 · 스크린샷 m652_unique_uid_warning_and_backup.png
  S2  [P0] floorId 불일치 유일 UID — item.floorId(원본 5F) ≠ 실제 배열 층(1F) 검출·보존·안내 · 이동 0
  S3  [P0 · 뮤즈 #550 재현] floorId 없는 애매 항목 주입 → ha_m651_corrupt_backup 보존 + 안내 토스트 실제 노출
           (a) 중복 UID(floorId 없는 사본) 4F 주입 → 정리 마이그레이션 백업·토스트
           (b) 유일 UID(floorId 없는 떠돌이) 4F 주입 → 감사 검출·백업·토스트 + 검증된 이전 정상 저장본 복원 제안/적용
  S4  [오탐 0] 정상 신/구 세이브(1~5F 전 시설 완공 · M6.5.5/M6.5.0 형식) → corrupt 경고 0 · 불필요 백업 0 · 칩 0
  S5  [뮤즈 #550 · GPT #551 P2] 전 시설 완공 후 160게임일 장기 운영 평점 4.0+ 유지
           · 바텐더·헬스·DJ·라운지 순찰 벽/가구 충돌 0 + 서비스 아이콘 · 스크린샷 m652_longterm_rating_and_patrol.png
"""
import os, sys, json, threading, http.server, socketserver, functools, re, time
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
BUILD = 'M6.5.5'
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


def boot(b, URL, w=384, h=824):
    ctx, pg, errs = new_page(b, w, h)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(900)
    skip_opening(pg)
    pg.wait_for_timeout(200)
    return ctx, pg, errs


def close_modal(pg):
    pg.evaluate("() => { try { const mb=document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) { const b=document.getElementById('modalClose'); if (b) b.click(); } } catch(e){} }")


_EMOJI_RE = re.compile('[\\U0001F000-\\U0001FAFF\\u2600-\\u27BF\\u2190-\\u21FF\\u2460-\\u24FF\\uFE0F\\u2B00-\\u2BFF\\u25A0-\\u25FF]')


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
STORE_JS = """
  function hashStr652(s){ let h=2166136261; for(let i=0;i<s.length;i++){ h^=s.charCodeAt(i); h=(h*16777619)>>>0; } return h.toString(16); }
  function storeSnap652(snap, both){
    try { localStorage.removeItem('ha_m651_corrupt_backup'); localStorage.removeItem('ha_m651_corrupt_backup_meta'); } catch(e){}
    const body = JSON.stringify(snap);
    const sum = hashStr652(body);
    let used = 'legacy';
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
          if (both) localStorage.setItem('ha_v4_slot_' + slot.id + '_' + (targetBuf === 'A' ? 'B' : 'A'), rec);
          slot.revision = rev; slot.updatedAt = Date.now(); slot.buf = targetBuf;
          localStorage.setItem('ha_v4_index', JSON.stringify(idx));
          used = 'v4:' + slot.id + ':' + targetBuf + (both ? ':both' : '');
        }
      }
    } catch(e){}
    try {
      const slotLegacy = JSON.stringify({ sum: sum, body: body });
      localStorage.setItem('ha_m1_saveA', slotLegacy);
      localStorage.setItem('ha_m1_saveB', slotLegacy);
      localStorage.setItem('ha_m1_save', JSON.stringify({ schemaVersion: (window.__HA && __HA.SCHEMA_VERSION) || 4, active: 'A', savedAt: Date.now() }));
    } catch(e){}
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
  return { counts, origin, rooms, total: counts.reduce((a,b)=>a+b,0) };
}
"""

READ_STATE_JS = """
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
  try { const b = JSON.parse(localStorage.getItem('ha_m651_corrupt_backup') || 'null'); if (b) backup = { version: b.version, source: b.source, reason: b.reason || (b.summary && b.summary.reason) || null, hasSnapshot: !!(b.snapshot || b.m61Snapshot || b.floors), summary: b.summary, audit: b.audit ? { issueCount: b.audit.issueCount, summary: b.audit.summary } : null }; } catch(e){}
  let backupMeta = null;
  try { backupMeta = JSON.parse(localStorage.getItem('ha_m651_corrupt_backup_meta') || 'null'); } catch(e){}
  return { counts: fl.map(x => x.instances.length), where, dup, floorBad, rooms,
    integrity: __HA_M61__.integrity(), audit: __HA_M61__.audit(), corruption: __HA_M61__.corruptionInfo(),
    mig: __HA_M61__.migrationInfo(), backup, backupMeta,
    notice: (window.__HA_M651__ && __HA_M651__.lastMigrationNotice) ? __HA_M651__.lastMigrationNotice() : null,
    toast: (document.getElementById('toast') || {}).textContent || '',
    chip: (function(){ const c = document.getElementById('m652AuditChip'); return c ? (c.textContent || '').replace(/\\s+/g,' ').trim() : null; })(),
    diag: (window.__HA_M651__ && __HA_M651__.diagText) ? __HA_M651__.diagText() : '',
    errs: (window.__HA_DIAG__ && __HA_DIAG__.errors) ? __HA_DIAG__.errors.slice(0, 4) : [] };
}
"""


# =============================================================================
# S0 — 정적 검사
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    m651 = (PARTS / 'm651_fixes.js').read_text(encoding='utf-8')
    m61 = (PARTS / 'm61_floors.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_5_2_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in html,
        'm651_part_in_html': 'window.__HA_M651__ = {' in html and 'm651_fixes.js' in bld and 'm651extras' in bld,
        'p0_audit_tokens': all(s in m61 for s in ['m61AuditFloorHealth', 'm61HintMapOf', 'm61AuditRecord', 'm61ScanPriorGoodSnapshots', 'unique_uid_corruption', 'm61AuditGuidance', 'm61ParseSnapState', 'savedStatus', 'auditNow', 'restorePriorGood']),
        'p0_ui_tokens': all(s in m651 for s in ['m652AuditCardHtml', 'm652RenderAuditUI', 'm652OpenAuditModal', 'm652InjectInspectorCard', 'm651AuditParts']),
        'p2_rating_tokens': all(s in m651 for s in ['cleanFloor', 'priceFloor', 'priceFloorV', 'gradeFloorV', 'facCount * 6']),
        'p2_patrol_tokens': all(s in m651 for s in ['M651_PATROL_EMOTE', 'm652Walkable', 'm652ZoneWalkCells', 'm652BfsPath', 'patrolEmotes']),
        'html_tokens': all(s in html for s in ['m652AuditChip', 'm652AuditCard', 'ha_m651_corrupt_backup', 'm61AuditFloorHealth']),
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m652_unique_uid_audit_qa.py' in readme and '나홀로 호텔 키우기' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m652_unique_uid_audit_qa.py' in roadmap,
        'docs_notes': len(notes) > 500 and 'M6.5.5' in notes and 'tests/m652_unique_uid_audit_qa.py' in notes,
        'readme_clean': ('@gmail' not in readme) and ('user_saved_values' not in readme),
    }
    bad = [k for k, v in chk.items() if not v]
    print('[S0]', json.dumps(chk, ensure_ascii=False))
    assert_true(not bad, ('S0 정적 검사 실패', bad))
    report['S0'] = chk


# =============================================================================
# S1 — 유일 UID 기-오염 상태(스냅샷 없음): 중복 0건인데 5F 침대가 1F에, 5F 객실 결손
# =============================================================================
def scenario_s1_unique_uid(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate(SETUP_S1_JS)
    print('[S1 setup]', json.dumps(setup, ensure_ascii=False)[:250])
    assert_true(setup['cor'] == 'valid' and setup['rooms'] == ['valid'] * 4 and setup['r5'] == 'valid', ('S1: 1F 4실 + 5F 동일 좌표 방 준비', setup))
    pg.wait_for_timeout(300)
    base = pg.evaluate(SNAP_BASE_JS)
    print('[S1 base]', base['counts'])

    inj = pg.evaluate("() => {" + STORE_JS + """
      const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
      /* v6.5.0 저장 형태: 인스턴스 floorId 없음 */
      for (let f = 0; f < 5; f++) for (const it of snap.m61.floors[f].instances) { delete it.floorId; delete it.floor; delete it.f; delete it.floorIdx; }
      const f0 = snap.m61.floors[0], f4 = snap.m61.floors[4];
      const bed5 = f4.instances.find(it => __HA.ITEM_BY_ID[it.itemId].zoneTags.indexOf('bed') !== -1);
      /* v6.5.0 잘못 중복제거 결과: 5F 침대가 1F 에 귀속(UID 유일) · 5F 객실 필수 가구 결손 */
      f4.instances = f4.instances.filter(it => it.uid !== bed5.uid);
      f0.instances.push(Object.assign({}, bed5));
      /* 저장상 5F 객실은 valid 로 남아 있었다고 가정 */
      for (const z of f4.zones) if (z.type === 'room') z.status = 'valid';
      const countsBefore = snap.m61.floors.map(f => f.instances.length);
      const st = storeSnap652(snap, true);   /* 양 슬롯 모두 오염본 → 이전 정상 스냅샷 없음 */
      return { countsBefore, uid: bed5.uid, bed5: {x:bed5.x, y:bed5.y}, st };
    }""")
    print('[S1 inject]', json.dumps(inj, ensure_ascii=False)[:300])

    pg.reload(wait_until='load')
    pg.wait_for_timeout(1300)
    rep = pg.evaluate(READ_STATE_JS)
    aud = rep['audit'] or {}
    print('[S1 restore]', json.dumps({'counts': rep['counts'], 'dup': rep['dup'], 'floorBad': rep['floorBad'],
                                      'audit': {k: aud.get(k) for k in ('corrupt', 'summary', 'signature')},
                                      'notice': rep['notice'] and rep['notice'].get('msg'), 'toast': rep['toast'][:90],
                                      'backup': rep['backup'] and rep['backup'].get('reason'), 'chip': rep['chip'][:80]}, ensure_ascii=False)[:700])
    # 중복 0건임에도 검출 성공
    assert_true(rep['dup'] == 0 and rep['floorBad'] == 0, ('S1: UID 중복 0 · floorId 불변식 (기-오염 상태)', rep['dup'], rep['floorBad']))
    assert_true(aud.get('corrupt') is True, ('S1: 중복 0건임에도 유일 UID 오염 검출', aud))
    sm = aud.get('summary') or {}
    assert_true(sm.get('missingRequired', 0) >= 1 and sm.get('ghostZone', 0) >= 1, ('S1: 필수 구성 결손·유령 구역 검출', sm))
    iss = aud.get('issues') or []
    assert_true(any(i.get('type') == 'missing_required' and i.get('floor') == 4 and 'bed' in (i.get('missing') or []) for i in iss), ('S1: 5F 객실 침대 결손 이슈', iss))
    assert_true(any(e.get('kind') == 'surplus' and e.get('floor') == 0 for i in iss for e in (i.get('evidence') or [])), ('S1: 1F 객실 여분 침대 증거', iss))
    # 억지 추정 이동 0건 — 층별 가구 수·uid 소속 그대로
    assert_true(rep['counts'] == inj['countsBefore'], ('S1: 억지 추정 이동/삭제 0건 (층별 가구 수 불변)', inj['countsBefore'], rep['counts']))
    assert_true(rep['where'].get(inj['uid']) == 0, ('S1: 옮겨진 5F 침대가 임의로 되돌아가지 않음', rep['where'].get(inj['uid'])))
    rooms4 = [r for r in rep['rooms'] if r['f'] == 4]
    assert_true(len(rooms4) == 1 and rooms4[0]['beds'] == 0 and rooms4[0]['status'] != 'valid', ('S1: 5F 객실은 결손 상태 그대로(임의 복구 안 함)', rooms4))
    # 원본 백업 키 보존
    bk = rep['backup'] or {}
    assert_true(bk and bk.get('hasSnapshot') and bk.get('reason') == 'unique_uid_corruption', ('S1: 원본 스냅샷 백업 키 보존(reason=unique_uid_corruption)', bk and {k: bk.get(k) for k in ('version', 'source', 'reason', 'hasSnapshot')}))
    assert_true(rep['backupMeta'] and rep['backupMeta'].get('reason') == 'unique_uid_corruption', ('S1: 백업 메타 reason', rep['backupMeta']))
    assert_true(rep['corruption'] and rep['corruption'].get('priorGood') is None, ('S1: 이전 정상 스냅샷 없음 → 자동 복원 제안 없음', rep['corruption'] and rep['corruption'].get('priorGood')))
    # 안내 — 토스트 + 점검 패널 카드 + 칩 + 진단
    nt = rep['notice'] or {}
    assert_true(nt.get('kind') == 'audit' and '점검' in (nt.get('msg') or '') and '백업' in (nt.get('msg') or ''), ('S1: 감사 안내 메시지', nt))
    assert_true('점검' in (rep['toast'] or '') and '백업' in (rep['toast'] or ''), ('S1: 안내 토스트 실제 노출', rep['toast']))
    assert_true(rep['chip'] and '가구 점검 필요' in rep['chip'] and '백업' in rep['chip'], ('S1: 상시 점검 칩 노출', rep['chip']))
    assert_true('M6.5.5 유일 UID 무결성 감사' in (rep['diag'] or '') and 'unique_uid_corruption' in (rep['diag'] or ''), ('S1: __HA_DIAG_TEXT__ 감사 기록', (rep['diag'] or '')[-260:]))

    # 타이틀/오프닝 건너뛰고 인게임 화면으로
    skip_opening(pg)
    pg.wait_for_timeout(300)
    try:
        close_modal(pg)
    except Exception:
        pass
    pg.evaluate("() => { try { __HA_M61__.switchFloor(4, {force:true}); __HA_VIEW3D__.centerOnTile(5, 3); __HA_VIEW3D__.setCam({ ppuT: 78, snap: true }); } catch(e){} }")
    pg.wait_for_timeout(350)

    # 점검 패널 카드 + 모달 복구 안내
    card = pg.evaluate("""() => { const M = __HA_M61__.__M; const z = M.floors[4].zones.find(z => z.type === 'room');
      try { selected = { kind: 'zone', id: z.id }; inspectorOpen = true; const ip = document.getElementById('inspectPanel'); if (ip) ip.classList.add('show'); updateInspector(); } catch(e) {}
      const c = document.getElementById('m652AuditCard'); return c ? (c.textContent || '').replace(/\\s+/g, ' ').trim() : null; }""")
    print('[S1 card]', (card or '')[:300])
    assert_true(card and '저장된 가구 점검' in card and 'ha_m651_corrupt_backup' in card and '복구 안내' in card and '5F 객실 1' in card, ('S1: 점검 패널 경고/복구 안내 카드', card))
    assert_true('자동으로 가구를 옮기거나 지우지 않았어요' in card and '이전 정상 저장본이 없어' in card, ('S1: 억지 추정 금지·원본 보존 안내 문구', card))
    modal = pg.evaluate("() => { try { const ok = __HA_M651__.openAuditCard(); return { ok: ok, show: document.getElementById('modalBg').classList.contains('show'), title: (document.getElementById('modalTitle')||{}).textContent, body: ((document.getElementById('modalBody')||{}).innerText || '').replace(/\\s+/g,' ') }; } catch(e) { return { err: String(e) }; } }")
    print('[S1 modal]', json.dumps({'ok': modal.get('ok'), 'show': modal.get('show'), 'title': modal.get('title')}, ensure_ascii=False))
    assert_true(modal.get('ok') and modal.get('show') and '가구 점검' in (modal.get('title') or '') and '복구 안내' in (modal.get('body') or ''), ('S1: 복구 안내 모달', modal.get('title'), (modal.get('body') or '')[:160]))

    # 스크린샷 — 모달(안내 카드) + 점검 패널 카드
    p1 = SHOTS / '_m652_s1_modal.png'
    pg.wait_for_timeout(250)
    pg.screenshot(path=str(p1))
    close_modal(pg)
    pg.wait_for_timeout(150)
    pg.evaluate("""() => { const M = __HA_M61__.__M; const z = M.floors[4].zones.find(z => z.type === 'room');
      try { __HA_M61__.switchFloor(4, {force:true}); selected = { kind: 'zone', id: z.id }; inspectorOpen = true; const ip = document.getElementById('inspectPanel'); if (ip) ip.classList.add('show'); updateInspector(); } catch(e) {} }""")
    pg.wait_for_timeout(400)
    pg.evaluate("() => { try { __HA_VIEW3D__.centerOnTile(5, 3); __HA_VIEW3D__.setCam({ ppuT: 78, snap: true }); } catch(e){} }")
    pg.wait_for_timeout(250)
    p2 = SHOTS / '_m652_s1_card.png'
    pg.screenshot(path=str(p2))
    compose([str(p1), str(p2)], 'M6.5.5 유일 UID 오염 검출 · 원본 보존 · 복구 안내',
            'UID 중복 0건 · 5F 침대 부재·1F 여분 검출 · 자동 이동 0 · ha_m651_corrupt_backup 보존 · 점검 패널 카드/모달',
            ['복구 안내 모달 (토스트·칩)', '5F 객실 점검 패널 카드'], 'tests/m652_unique_uid_audit_qa.py S1 · m652_unique_uid_warning_and_backup.png',
            str(SHOTS / 'm652_unique_uid_warning_and_backup.png'))
    assert_true(len(errs) == 0, ('S1 errs', errs[:4]))
    report['S1'] = {'counts': rep['counts'], 'dup': rep['dup'], 'audit': {'corrupt': aud.get('corrupt'), 'summary': sm, 'signature': aud.get('signature')},
                    'moved': 0, 'backupReason': bk.get('reason'), 'backupHasSnapshot': bk.get('hasSnapshot'),
                    'priorGood': None, 'notice': nt.get('msg'), 'chip': rep['chip'], 'shot': 'm652_unique_uid_warning_and_backup.png'}
    ctx.close()


# =============================================================================
# S2 — floorId 불일치 유일 UID
# =============================================================================
def scenario_s2_floor_mismatch(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate(SETUP_S1_JS)
    assert_true(setup['rooms'] == ['valid'] * 4 and setup['r5'] == 'valid', ('S2: 준비', setup))
    pg.wait_for_timeout(300)
    base = pg.evaluate(SNAP_BASE_JS)

    inj = pg.evaluate("() => {" + STORE_JS + """
      const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
      const f0 = snap.m61.floors[0];
      const it = f0.instances.find(i => __HA.ITEM_BY_ID[i.itemId].zoneTags.indexOf('bed') !== -1);
      it.floorId = 4;   /* 실제 배열은 1F(0) 인데 floorId=4 — 유일 UID */
      const countsBefore = snap.m61.floors.map(f => f.instances.length);
      const st = storeSnap652(snap, true);
      return { uid: it.uid, countsBefore, st };
    }""")
    print('[S2 inject]', json.dumps(inj, ensure_ascii=False)[:200])

    pg.reload(wait_until='load')
    pg.wait_for_timeout(1300)
    rep = pg.evaluate(READ_STATE_JS)
    aud = rep['audit'] or {}
    lm = (rep['mig'] or {}).get('lastMigration')
    print('[S2 restore]', json.dumps({'counts': rep['counts'], 'dup': rep['dup'], 'floorBad': rep['floorBad'],
                                      'summary': aud.get('summary'), 'issues': [(i.get('type'), i.get('floor'), i.get('hintFloor'), i.get('uid')) for i in (aud.get('issues') or [])],
                                      'notice': rep['notice'] and rep['notice'].get('msg'), 'backup': rep['backup'] and rep['backup'].get('reason'), 'chip': bool(rep['chip'])}, ensure_ascii=False)[:700])
    assert_true(rep['dup'] == 0 and rep['floorBad'] == 0, ('S2: UID 중복 0 · floorId 불변식', rep['dup'], rep['floorBad']))
    assert_true(aud.get('corrupt') is True and (aud.get('summary') or {}).get('floorMismatch') == 1, ('S2: floorId 불일치 검출', aud.get('summary'), aud.get('issues')))
    iss = aud.get('issues') or []
    assert_true(any(i.get('type') == 'floor_mismatch' and i.get('floor') == 0 and i.get('hintFloor') == 4 and i.get('uid') == inj['uid'] for i in iss), ('S2: floor_mismatch 이슈(1F 실제 · 원래 5F)', iss))
    # 이동 0 — 그대로 1F, 층별 수 불변
    assert_true(rep['counts'] == inj['countsBefore'] and rep['where'].get(inj['uid']) == 0, ('S2: 억지 이동 0건', inj['countsBefore'], rep['counts'], rep['where'].get(inj['uid'])))
    assert_true((rep['backup'] or {}).get('reason') == 'unique_uid_corruption' and (rep['backup'] or {}).get('hasSnapshot'), ('S2: 원본 백업 보존', rep['backup']))
    nt = rep['notice'] or {}
    assert_true('점검' in (nt.get('msg') or '') and '백업' in (nt.get('msg') or '') and '소속' in (nt.get('msg') or ''), ('S2: 복구 안내 메시지', nt))
    assert_true(rep['chip'] and '가구 점검 필요' in rep['chip'], ('S2: 점검 칩', rep['chip']))
    skip_opening(pg)
    pg.wait_for_timeout(150)
    assert_true(len(errs) == 0, ('S2 errs', errs[:4]))
    report['S2'] = {'counts': rep['counts'], 'uidFloor': rep['where'].get(inj['uid']), 'moved': 0, 'summary': aud.get('summary'), 'notice': nt.get('msg'),
                    'backupReason': (rep['backup'] or {}).get('reason')}
    ctx.close()


# =============================================================================
# S3 — 애매 항목(floorId 없는 4F 주입 · 뮤즈 #550 재현): 백업 키 + 안내 토스트
# =============================================================================
def scenario_s3_ambiguous_inject(b, URL, report):
    # (a) 중복 UID(floorId 없는 사본) 4F 주입 — 뮤즈 #550 재현
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate(SETUP_S1_JS)
    assert_true(setup['rooms'] == ['valid'] * 4, ('S3a: 준비', setup))
    pg.wait_for_timeout(300)
    base = pg.evaluate(SNAP_BASE_JS)
    inj = pg.evaluate("() => {" + STORE_JS + """
      const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
      const f0 = snap.m61.floors[0], f3 = snap.m61.floors[3];
      const bed = f0.instances.find(it => __HA.ITEM_BY_ID[it.itemId].zoneTags.indexOf('bed') !== -1);
      const cp = Object.assign({}, bed); delete cp.floorId; delete cp.floor; delete cp.f; delete cp.floorIdx; delete cp.zoneId; delete cp.roomId;
      f3.instances.push(cp);
      const countsBefore = snap.m61.floors.map(f => f.instances.length);
      const st = storeSnap652(snap, true);
      return { countsBefore, uid: cp.uid, st };
    }""")
    print('[S3a inject]', json.dumps(inj, ensure_ascii=False)[:200])
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1300)
    rep = pg.evaluate(READ_STATE_JS)
    print('[S3a restore]', json.dumps({'counts': rep['counts'], 'dup': rep['dup'], 'notice': rep['notice'] and rep['notice'].get('msg'), 'toast': rep['toast'][:90],
                                       'backup': rep['backup'] and {k: rep['backup'].get(k) for k in ('reason', 'hasSnapshot')}, 'audit': rep['audit'] and rep['audit'].get('corrupt')}, ensure_ascii=False)[:600])
    assert_true(rep['dup'] == 0 and rep['floorBad'] == 0, ('S3a: 중복 UID 0', rep['dup'], rep['floorBad']))
    assert_true(rep['counts'] == base['counts'], ('S3a: 4F 사본 정리 후 원상 복귀', base['counts'], rep['counts']))
    assert_true(rep['backup'] and rep['backup'].get('hasSnapshot'), ('S3a: ha_m651_corrupt_backup 보존', rep['backup']))
    nt = rep['notice'] or {}
    assert_true(nt and ('백업' in (nt.get('msg') or '') or '정리' in (nt.get('msg') or '')), ('S3a: 안내 메시지 (백업/정리)', nt))
    assert_true('백업' in (rep['toast'] or ''), ('S3a: 안내 토스트 실제 노출', rep['toast']))
    assert_true(len(errs) == 0, ('S3a errs', errs[:4]))
    report['S3a'] = {'counts': rep['counts'], 'notice': nt.get('msg'), 'toast': rep['toast'][:90], 'backupHasSnapshot': bool((rep['backup'] or {}).get('hasSnapshot')),
                     'backupReason': (rep['backup'] or {}).get('reason')}
    ctx.close()

    # (b) 유일 UID(floorId 없는 떠돌이) 4F 주입 + 검증된 이전 정상 저장본 복원 제안/적용
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate(SETUP_S1_JS)
    assert_true(setup['rooms'] == ['valid'] * 4, ('S3b: 준비', setup))
    pg.wait_for_timeout(300)
    pg.evaluate("() => { try { __HA.saveState(true); } catch(e){} }")   # 정상 저장 1회 → 다른 버퍼에 정상 저장본
    pg.wait_for_timeout(250)
    base = pg.evaluate(SNAP_BASE_JS)
    inj = pg.evaluate("() => {" + STORE_JS + """
      const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
      const bedId = Object.keys(__HA.ITEM_BY_ID).find(k => (__HA.ITEM_BY_ID[k].zoneTags || []).indexOf('bed') !== -1);
      /* floorId 없는 떠돌이 항목 1개를 4F(허용 구역 밖)에 주입 — 유일 UID */
      const it = { uid: 'amb652_x', itemId: bedId, x: 20, y: 12, rot: 0, state: 'ready', paidPrice: 60, paidTxId: 'tx_amb652', paidCost: 60, source: 'paid', reserved: [], progress: 1, broken: 0 };
      snap.m61.floors[3].instances.push(it);
      const countsBefore = snap.m61.floors.map(f => f.instances.length);
      const st = storeSnap652(snap, false);   /* 활성 버퍼만 오염 · 반대 버퍼에 정상 저장본 유지 */
      return { countsBefore, uid: it.uid, st };
    }""")
    print('[S3b inject]', json.dumps(inj, ensure_ascii=False)[:200])
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    rep = pg.evaluate(READ_STATE_JS)
    aud = rep['audit'] or {}
    pgd = (rep['corruption'] or {}).get('priorGood')
    print('[S3b restore]', json.dumps({'counts': rep['counts'], 'audit': {k: aud.get(k) for k in ('corrupt', 'summary')}, 'notice': rep['notice'] and rep['notice'].get('msg'),
                                       'toast': rep['toast'][:80], 'backup': rep['backup'] and rep['backup'].get('reason'), 'priorGood': pgd}, ensure_ascii=False)[:800])
    assert_true(aud.get('corrupt') is True and (aud.get('summary') or {}).get('orphanNoHint', 0) >= 1 and (aud.get('summary') or {}).get('zoneViolation', 0) >= 1, ('S3b: floorId 없는 떠돌이 항목 검출', aud.get('summary'), aud.get('issues')))
    assert_true(rep['where'].get('amb652_x') == 3 and rep['counts'] == inj['countsBefore'], ('S3b: 임의 이동/삭제 0', rep['counts'], rep['where'].get('amb652_x')))
    assert_true((rep['backup'] or {}).get('reason') == 'unique_uid_corruption' and (rep['backup'] or {}).get('hasSnapshot'), ('S3b: ha_m651_corrupt_backup 보존', rep['backup'] and rep['backup'].get('reason')))
    nt = rep['notice'] or {}
    assert_true('점검' in (nt.get('msg') or '') and '백업' in (nt.get('msg') or ''), ('S3b: 안내 메시지', nt))
    assert_true('점검' in (rep['toast'] or '') and '백업' in (rep['toast'] or ''), ('S3b: 안내 토스트 실제 노출', rep['toast']))
    assert_true(pgd is not None, ('S3b: 검증된 이전 정상 저장본 후보 발견', rep['corruption']))
    modal = pg.evaluate("() => { try { __HA_M651__.openAuditCard(); const m = document.getElementById('modalBg'); const b = (document.getElementById('modalBody')||{}).innerText || ''; return { show: m.classList.contains('show'), hasRestore: !!document.getElementById('m652RestoreBtn'), body: b.replace(/\\s+/g,' ').slice(0,300) }; } catch(e) { return { err: String(e) }; } }")
    print('[S3b modal]', json.dumps({'show': modal.get('show'), 'hasRestore': modal.get('hasRestore')}, ensure_ascii=False))
    assert_true(modal.get('show') and modal.get('hasRestore') and '이전 정상 저장본' in (modal.get('body') or ''), ('S3b: 이전 정상 저장본 복원 제안', modal))
    # 복원 적용(검증된 후보만) → 감사 정상 · 원래 구성 복귀
    res = pg.evaluate("() => { const r = __HA_M61__.restorePriorGood(); try { __HA_M651__.refilterAuditUI(); } catch(e){} return { ok: r && r.ok, audit: (__HA_M61__.audit() || {}).corrupt, counts: __HA_M61__.integrity().counts, chip: !!document.getElementById('m652AuditChip') }; }")
    print('[S3b restore-apply]', json.dumps(res, ensure_ascii=False)[:300])
    assert_true(res.get('ok') and res.get('audit') is False and res.get('counts') == base['counts'] and res.get('chip') is False, ('S3b: 검증된 정상 저장본 복원 적용 후 감사 정상·칩 제거', res, base['counts']))
    assert_true(len(errs) == 0, ('S3b errs', errs[:4]))
    report['S3b'] = {'auditSummary': aud.get('summary'), 'backupReason': (rep['backup'] or {}).get('reason'), 'notice': nt.get('msg'),
                     'priorGood': pgd, 'restoreApplied': res}
    ctx.close()


# =============================================================================
# S4 — 정상 신/구 세이브 오탐 0건
# =============================================================================
FULL_SETUP_JS = """
() => {
  const G = __HA.G; G.cash = 3000000; G.tutDone = true; G.goals = G.goals || {}; G.goals.completed = 4;
  try { __HA_M46__.guide && __HA_M46__.guide.skip && __HA_M46__.guide.skip(); } catch(e){}
  __HA_M63__.buildCorridorAt({x1:4,y1:7,x2:19,y2:8});
  const rooms = [];
  for (const rc of [[4,2,7,5],[9,2,12,5],[14,2,17,5],[19,2,22,5]]) { const r = __HA_M63__.buildKindAt('room', {x1:rc[0],y1:rc[1],x2:rc[2],y2:rc[3]}); rooms.push(r && r.zone ? r.zone.status : null); }
  for (const role of ['reception','cleaner','cleaner','repair']) { __HA.hireStaff(role); }
  return { rooms: rooms };
}
"""


def _build_all_facilities(pg):
    close_modal(pg)
    pg.evaluate("() => { __HA.G.cash = 3000000; for (let i = 0; i < 4; i++) { try { __HA_M64__.tick(); } catch(e){} } }")
    pg.wait_for_timeout(200)
    # 레스토랑 (2F)
    n_rest = _build_floor_facility(pg, 1, 'q_restaurant'); close_modal(pg)
    assert_true(n_rest >= 1, ('레스토랑 건설', n_rest))
    _mark_done(pg, ['q_restaurant'])
    pg.evaluate("() => { __HA.G.cash = 3000000; __HA_M61__.unlock(2,{force:true}); __HA_M61__.unlock(3,{force:true}); __HA_M61__.unlock(4,{force:true}); }")
    pg.wait_for_timeout(250)
    bar = pg.evaluate("""() => { __HA.G.cash = 3000000;
      const cands = [[5,10,8,12],[2,10,5,12],[20,10,23,12],[9,10,12,12],[13,10,16,12],[24,10,27,12]];
      __HA_M61__.switchFloor(2, {force:true});
      for (const c of cands) { const rc = { x1: c[0], y1: c[1], x2: c[2], y2: c[3] };
        const q = __HA_M63__.quoteKindAt('bar', rc); if (q && q.ok) { const r = __HA_M63__.buildKindAt('bar', rc); if (r && r.zone && r.zone.status === 'valid') return r.zone.status; } }
      return null; }""")
    assert_true(bar == 'valid', ('S4: 바 건설', bar))
    pg.wait_for_timeout(200)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) { try { __HA_M64__.tick(); } catch(e){} } }")
    pg.wait_for_timeout(180)
    _mark_done(pg, ['q_bar'])
    assert_true(_build_floor_facility(pg, 2, 'q_gym') >= 1, ('헬스장 건설',)); close_modal(pg); _mark_done(pg, ['q_gym'])
    assert_true(_build_floor_facility(pg, 3, 'q_dancehall') >= 1, ('댄스홀 건설',)); close_modal(pg); _mark_done(pg, ['q_dancehall'])
    assert_true(_build_floor_facility(pg, 4, 'q_skylounge') >= 1, ('스카이라운지 건설',)); close_modal(pg)
    pg.wait_for_timeout(350)


def scenario_s4_no_false_positive(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate(FULL_SETUP_JS)
    assert_true(setup['rooms'] == ['valid'] * 4, ('S4: 1F 방 4실', setup))
    pg.wait_for_timeout(300)
    _build_all_facilities(pg)
    fs = pg.evaluate("() => { const fs = __HA_M65__.facilityState(); return { facCount: fs.facCount, unlocked: fs.unlocked, counts: __HA_M61__.integrity().counts, zones: __HA_M61__.__M.floors.map(f => f.zones.filter(z => z.status === 'valid').map(z => z.type)) }; }")
    print('[S4 facilities]', json.dumps(fs, ensure_ascii=False)[:500])
    assert_true(fs['facCount'] >= 5 and fs['unlocked'] == 5, ('S4: 전 시설 5종 + 5층 완공', fs))
    # 정상 저장 → 실제 재로드 (M6.5.5 형식)
    pg.evaluate("() => { try { __HA.saveState(true); } catch(e){} }")
    pg.wait_for_timeout(300)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1300)
    r1 = pg.evaluate(READ_STATE_JS)
    print('[S4 new reload]', json.dumps({'counts': r1['counts'], 'corrupt': r1['audit'] and r1['audit'].get('corrupt'), 'issues': r1['audit'] and r1['audit'].get('issues'),
                                         'notice': r1['notice'], 'backup': bool(r1['backup']), 'chip': r1['chip'], 'priorGood': (r1['corruption'] or {}).get('priorGood')}, ensure_ascii=False)[:500])
    assert_true(r1['audit'] and r1['audit'].get('corrupt') is False and not (r1['audit'].get('issues') or []), ('S4: 정상 신 세이브 오탐 0 (corrupt false · 이슈 0)', r1['audit']))
    assert_true(r1['backup'] is None and r1['notice'] is None, ('S4: 정상 신 세이브 불필요 백업·안내 0', r1['backup'], r1['notice']))
    assert_true(r1['chip'] is None, ('S4: 정상 세이브 경고 칩 0', r1['chip']))
    assert_true(r1['dup'] == 0 and r1['floorBad'] == 0 and r1['counts'] == fs['counts'], ('S4: 정상 재로드 층별 가구 수 불변', fs['counts'], r1['counts']))
    skip_opening(pg)
    pg.wait_for_timeout(200)

    # 구 형식(v6.5.0: 인스턴스 floorId 없음) 세이브도 오탐 0
    pg.evaluate("() => {" + STORE_JS + """
      const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
      for (let f = 0; f < 5; f++) for (const it of snap.m61.floors[f].instances) { delete it.floorId; }
      const st = storeSnap652(snap, true);
      return st;
    }""")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1300)
    r2 = pg.evaluate(READ_STATE_JS)
    print('[S4 old reload]', json.dumps({'counts': r2['counts'], 'corrupt': r2['audit'] and r2['audit'].get('corrupt'), 'issues': r2['audit'] and r2['audit'].get('issues'),
                                         'notice': r2['notice'], 'backup': bool(r2['backup']), 'chip': r2['chip']}, ensure_ascii=False)[:500])
    assert_true(r2['audit'] and r2['audit'].get('corrupt') is False and not (r2['audit'].get('issues') or []), ('S4: 정상 구 세이브 오탐 0', r2['audit']))
    assert_true(r2['backup'] is None and r2['notice'] is None and r2['chip'] is None, ('S4: 정상 구 세이브 불필요 백업·안내·칩 0', r2['backup'], r2['notice'], r2['chip']))
    assert_true(r2['counts'] == fs['counts'] and r2['dup'] == 0 and r2['floorBad'] == 0, ('S4: 구 세이브 재로드 불변', fs['counts'], r2['counts']))
    assert_true(len(errs) == 0, ('S4 errs', errs[:4]))
    report['S4'] = {'newSave': {'corrupt': False, 'issues': 0, 'backup': False, 'chip': None, 'counts': r1['counts']},
                    'oldSave': {'corrupt': False, 'issues': 0, 'backup': False, 'chip': None, 'counts': r2['counts']}}
    ctx.close()


# =============================================================================
# S5 — 160게임일 장기 평점 4.0+ 유지 & 순찰(통과 가능 셀 · 서비스 아이콘)
# =============================================================================
def _mark_done(pg, ids):
    pg.evaluate("""(ids) => { const g = __HA.G;
      if (!g.m64) g.m64 = { v: 1, quests: {}, ledger: {} };
      for (const id of ids) { g.m64.quests[id] = { state: 'done', doneAt: 0, legacyDone: true }; g.m64.ledger[id] = g.m64.ledger[id] || { legacy: true, skippedAll: true }; }
      __HA_M64__.tick(); }""", list(ids))
    pg.wait_for_timeout(120)


def _build_floor_facility(pg, floor_idx, qid):
    kind = {'q_restaurant': 'restaurant', 'q_bar': 'bar', 'q_gym': 'gym', 'q_dancehall': 'dancehall', 'q_skylounge': 'skylounge'}[qid]
    pg.evaluate("""(arg) => { try { __HA_M49__.suppressPending(); } catch(e){} __HA.G.cash = 3000000; __HA.G.tutDone = true;
      for (let k = 1; k <= arg.f; k++) { try { __HA_M61__.unlock(k, { force: true }); } catch(e){} }
      try { __HA_M61__.switchFloor(arg.f, {force:true}); } catch(e){}
      for (let i = 0; i < 4; i++) { try { __HA_M64__.tick(); } catch(e){} }
    }""", {'f': floor_idx})
    pg.wait_for_timeout(180)
    pg.evaluate("() => { try { closeModal(); } catch(e){} }")
    pg.wait_for_timeout(80)
    opened = pg.evaluate("(qid) => { try { return __HA_M64__.openQuestPopup(qid); } catch(e) { return false; } }", qid)
    if not opened:
        pg.evaluate("(qid) => { for (let i = 0; i < 5; i++) { try { __HA_M64__.tick(); } catch(e){} } try { return __HA_M64__.openQuestPopup(qid); } catch(e) { return false; } }", qid)
    try:
        pg.wait_for_selector('[data-m64qgo]', timeout=2500, state='visible')
    except Exception:
        pass
    pg.evaluate("() => { const g=document.querySelector('[data-m64qgo]'); if (g) g.click(); }")
    try:
        pg.wait_for_selector('[data-m63facok]', timeout=2500, state='visible')
    except Exception:
        pass
    pg.evaluate("() => { const k=document.querySelector('[data-m63facok]'); if (k) k.click(); }")
    pg.wait_for_timeout(420)
    pg.evaluate("() => { try { closeModal(); } catch(e){} }")
    pg.wait_for_timeout(100)
    built = pg.evaluate("(kind) => { const M=__HA_M61__.__M; let n=0; for (const f of M.floors) for (const z of f.zones) if (z.type===kind && z.status==='valid') n++; return n; }", kind)
    if built == 0:
        # fallback: 직접 startBuild → 시설 확정 모달 → 짓기
        pg.evaluate("(qid) => { try { __HA.G.cash = 3000000; __HA_M64__.startBuild(qid); } catch(e){} }", qid)
        try:
            pg.wait_for_selector('[data-m63facok]', timeout=2500, state='visible')
        except Exception:
            pass
        pg.evaluate("() => { const k=document.querySelector('[data-m63facok]'); if (k) k.click(); }")
        pg.wait_for_timeout(450)
        pg.evaluate("() => { try { closeModal(); } catch(e){} }")
        pg.wait_for_timeout(100)
        built = pg.evaluate("(kind) => { const M=__HA_M61__.__M; let n=0; for (const f of M.floors) for (const z of f.zones) if (z.type===kind && z.status==='valid') n++; return n; }", kind)
    return built


def scenario_s5_longterm_rating_patrol(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate(FULL_SETUP_JS)
    assert_true(setup['rooms'] == ['valid'] * 4, ('S5: 1F 방 4실', setup))
    pg.wait_for_timeout(300)
    _build_all_facilities(pg)
    fs = pg.evaluate("() => { const fs = __HA_M65__.facilityState(); return { facCount: fs.facCount, unlocked: fs.unlocked, rooms: fs.rooms, staff: __HA.G.staff.map(s=>s.role) }; }")
    print('[S5 facilities]', json.dumps(fs, ensure_ascii=False)[:400])
    assert_true(fs['facCount'] >= 5 and fs['unlocked'] == 5 and fs['rooms'] >= 4, ('S5: 객실 4개 + 전 시설 5종 + 5층', fs))
    # 시설 전담 직원 4역할 보장 (퀘스트 보상 자동 합류 확인 · 누락 시 고용)
    pg.evaluate("""() => { const need = ['bartender','gymkeeper','dj','loungemgr'];
      for (const r of need) { if (!__HA.G.staff.some(s => s.role === r)) { try { __HA.G.cash = 3000000; __HA.hireStaff(r); } catch(e){} } } }""")
    pg.wait_for_timeout(150)

    # (1) 160게임일 장기 운영 — 게임일마다 평점 샘플
    t0 = time.time()
    days = []
    for chunk in range(8):
        r = pg.evaluate("""() => {
          const G = __HA.G; G.spawnT = 0.2;
          const out = [];
          for (let d = 0; d < 20; d++) {
            for (let s = 0; s < 240; s++) __HA.simulate(0.5);   /* 120게임초 = 1게임일 */
            out.push({ day: G.day, stars: Math.round(__HA.repStars()*100)/100,
              rep: { clean: Math.round(G.rep.clean), wait: Math.round(G.rep.wait), grade: Math.round(G.rep.grade), kind: Math.round(G.rep.kind), price: Math.round(G.rep.price) },
              guests: G.guests.length, reviews: G.stats.reviewsTotal || 0 });
          }
          return out;
        }""")
        days.extend(r)
        print('[S5 rating chunk]', chunk, json.dumps(r[-1], ensure_ascii=False), 't=%.1fs' % (time.time() - t0))
    print('[S5 days summary]', json.dumps({'n': len(days), 'first': days[0], 'min': min(d['stars'] for d in days), 'max': max(d['stars'] for d in days), 'last': days[-1]}, ensure_ascii=False)[:400])
    assert_true(len(days) >= 160 and days[-1]['day'] >= 160, ('S5: 160게임일 이상 시뮬레이션', len(days), days[-1]['day']))
    assert_true(days[-1]['reviews'] > 20, ('S5: 장기 운영 중 실제 체크아웃 리뷰 누적', days[-1]['reviews']))
    min_stars = min(d['stars'] for d in days)
    assert_true(min_stars >= 4.0, ('S5: 장기 160게임일 평점 4.0 이상 유지', min_stars, [(d['day'], d['stars'], d['rep']) for d in days if d['stars'] < 4.0][:5], days[-1]))
    assert_true(days[-1]['stars'] >= 4.0, ('S5: 161일차 평점 4.0+', days[-1]))
    # 마지막 구간 가격·청결 요인도 시설 연동으로 유지(3.66 내려앉음 원인 제거)
    tail = days[-30:]
    assert_true(min(d['rep']['price'] for d in tail) >= 50 and min(d['rep']['clean'] for d in tail) >= 55, ('S5: 장기 가격·청결 요인 하한 유지', tail[-1]))

    # (2) 순찰 — 통과 가능 셀만 + 벽/가구 충돌 0 + 서비스 아이콘
    pat = pg.evaluate("""() => {
      const G = __HA.G; G.spawnT = 99999; G.guests = [];
      const roles = ['dj','gymkeeper','loungemgr','bartender'];
      __HA_M651__.resetStats();
      const staffs = G.staff.filter(s => roles.includes(s.role));
      let samples = 0, bad = 0, badList = [], bubbles = {};
      for (let i = 0; i < 1500; i++) {
        __HA.simulate(0.05);
        samples++;
        for (const s of staffs) {
          const f = s.floor | 0; const cx = Math.floor(s.x), cy = Math.floor(s.y);
          if (!__HA_M61__.canWalkAt(f, cx, cy, null)) { bad++; if (badList.length < 8) badList.push({ role: s.role, x: s.x, y: s.y, f: f }); }
          if (s.bubble && s.bubbleT > 0) bubbles[s.role] = s.bubble;
        }
      }
      const pstate = __HA_M651__.patrol();
      for (const s of staffs) { const st = pstate[s.id]; if (!bubbles[s.role] && st && st.lastEmote) bubbles[s.role] = st.lastEmote; }
      return { staff: staffs.map(s => ({ role: s.role, state: s.state, x: s.x, y: s.y, bubble: s.bubble, bubbleT: s.bubbleT })), samples: samples, bad: bad, badList: badList, bubbles: bubbles,
        stats: __HA_M651__.patrolStats(), pstate: pstate, errs: (window.__HA_DIAG__.errors || []).slice(0, 3) };
    }""")
    print('[S5 patrol]', json.dumps({k: pat[k] for k in ('samples', 'bad', 'badList', 'bubbles', 'stats', 'errs')}, ensure_ascii=False)[:800])
    assert_true(pat['samples'] == 1500 and pat['bad'] == 0, ('S5: 순찰 중 벽/가구 충돌 0 (전 샘플 통과 가능 셀)', pat['bad'], pat['badList']))
    assert_true(pat['stats']['moves'] > 0 and pat['stats']['stops'] > 0 and pat['stats']['emotes'] > 0, ('S5: 순찰 이동·정지·아이콘 동작', pat['stats']))
    for role in ['dj', 'gymkeeper', 'loungemgr', 'bartender']:
        assert_true(role in pat['bubbles'], ('S5: 서비스 아이콘 표시 — ' + role, pat['bubbles']))
    assert_true(any(s['state'] == 'idle' for s in pat['staff']), ('S5: 시설 직원 idle 순찰 유지', pat['staff']))

    # (3) 스크린샷 — 4F 댄스홀 DJ · 5F 스카이라운지 줌인 (직원 아이콘 잘 보이게)
    pg.evaluate("() => { try { const S = __HA_M64__.quests(); S.pendingPopup = null; for (const k in (S.quests || {})) S.quests[k].prompted = true; } catch(e){} try { closeModal(); } catch(e){} }")
    pg.wait_for_timeout(200)
    shots = []
    for fi, role, fname in [(3, 'dj', '_m652_s5_4f.png'), (4, 'loungemgr', '_m652_s5_5f.png')]:
        pos = pg.evaluate("""(arg) => {
          const G = __HA.G; G.spawnT = 99999;
          let s = G.staff.find(x => x.role === arg.role);
          if (!s) return null;
          try { __HA_M61__.switchFloor(arg.fi, { force: true }); } catch(e){}
          try { const S = __HA_M64__.quests(); S.pendingPopup = null; for (const k in (S.quests || {})) S.quests[k].prompted = true; } catch(e){}
          try { closeModal(); } catch(e){}
          /* 순찰 도착 아이콘이 뜰 때까지 진행 */
          let guard = 0;
          while (guard < 500 && !(s.bubble && s.bubbleT > 0)) { __HA.simulate(0.05); guard++; }
          /* 스크린샷에는 대상 직원의 서비스 아이콘만 보이게 정리 */
          for (const o of G.staff) if (o !== s) { o.bubble = ''; o.bubbleT = 0; o.m64Essential = false; }
          s.m64Essential = true;
          try { const gc = document.getElementById('m62GoalChip'); if (gc) gc.style.visibility = 'hidden'; } catch(e){}
          try { __HA_VIEW3D__.centerOnTile(s.x, s.y); __HA_VIEW3D__.setCam({ ppuT: 126, snap: true }); } catch(e){}
          return { role: s.role, x: s.x, y: s.y, bubble: s.bubble, bubbleT: s.bubbleT };
        }""", {'role': role, 'fi': fi})
        print('[S5 shot prep]', fi, json.dumps(pos, ensure_ascii=False))
        assert_true(pos and pos['bubble'], ('S5: 스크린샷 직원 아이콘 준비', role, pos))
        pg.wait_for_timeout(90)
        dbg = pg.evaluate("() => { try { const d = __HA_VIEW3D__.debug(); return { bubbles: d.bubbles || [], emotions: d.emotions || [] }; } catch(e) { return { err: String(e) }; } }")
        print('[S5 shot bubbles]', fi, json.dumps(dbg, ensure_ascii=False)[:300])
        assert_true(any(b.get('kind') == 'staff' and b.get('text') == pos['bubble'] for b in dbg.get('bubbles', [])), ('S5: 서비스 아이콘 말풍선 실제 렌더', role, pos['bubble'], dbg))
        sp = SHOTS / fname
        pg.screenshot(path=str(sp))
        shots.append(str(sp))
    compose(shots, 'M6.5.5 장기 평점 4.0+ 유지 · 직원 순찰(통과 셀·서비스 아이콘)',
            '전 시설 완공 후 160게임일 평점 최저 %.2f★ · 바텐더/헬스/DJ/라운지 충돌 0 · 도착 서비스 아이콘' % min_stars,
            ['4F 몽글 댄스홀 DJ 줌인', '5F 스카이라운지 매니저 줌인'], 'tests/m652_unique_uid_audit_qa.py S5 · m652_longterm_rating_and_patrol.png',
            str(SHOTS / 'm652_longterm_rating_and_patrol.png'))
    assert_true(len(errs) == 0, ('S5 errs', errs[:4]))
    report['S5'] = {'days': len(days), 'minStars': min_stars, 'maxStars': max(d['stars'] for d in days), 'last': days[-1],
                    'patrol': {'samples': pat['samples'], 'bad': pat['bad'], 'stats': pat['stats'], 'bubbles': pat['bubbles']},
                    'shot': 'm652_longterm_rating_and_patrol.png'}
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
        scenario_s1_unique_uid(b, URL, report)
        scenario_s2_floor_mismatch(b, URL, report)
        scenario_s3_ambiguous_inject(b, URL, report)
        scenario_s4_no_false_positive(b, URL, report)
        scenario_s5_longterm_rating_patrol(b, URL, report)
        b.close()
    srv.shutdown()
    (DATA / 'm652_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print('\n[ALL PASS]', BUILD, 'QA — report:', DATA / 'm652_report.json')


if __name__ == '__main__':
    main()
