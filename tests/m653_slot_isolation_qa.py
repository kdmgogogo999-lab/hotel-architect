#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.5.5 QA — 「나홀로 호텔 키우기」 P0 복원 후보 출처·무결성 검증 · P1 슬롯별 immutable 최초 백업 · P2 UI 마감
  S0  정적 검사 (BUILD=M6.5.5 · P0/P1/P2 토큰 · 문서·노트)
  S1  [P0] 타 슬롯 차단 — 슬롯 A(활성, 오염) + 슬롯 B(정상 · 다른 호텔명) → 후보 0건(priorGood null) · 타 슬롯 B 덮어쓰기 불가
  S2  [P0] checksum 실패/변조 차단 + record.slotId 불일치 차단 → 후보 즉시 탈락(priorGood null)
  S3  [P0] 동일 슬롯 정상 이전본 복원 — 명시 확인 모달(호텔명·슬롯ID·백업 시각/일차·잔액·객실·해금 층·취소/복원 실행)
           → [취소] 무변화 → [복원 실행] → clean 복원 · 체크인 정상 · 스크린샷 m653_restore_confirm_and_ui.png
  S4  [P1] 슬롯별 immutable 최초 백업 — A 오염 2회 반복 로드 + B 오염 1회 → first_backup_A 불변 · latest_diag_A 갱신 · first_backup_B 독립
           · 스크린샷 m653_immutable_backup_and_names.png
  S5  [P2] 감사 경고 중 평점 자동 상향 드리프트 0 · 점검 카드 한글 가구명(SK 코드 대신) · 칩↔도크 0px · 점검 제목↔퀘스트 알약 0px
           · 재렌더 중 복원 버튼 이벤트 정상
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



def suppress_quests(pg):
    pg.evaluate("() => { try { if (__HA.G.m64) { __HA.G.m64.pendingPopup = null; for (const k in (__HA.G.m64.quests || {})) __HA.G.m64.quests[k].prompted = true; } } catch(e){} try { const mb=document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) { const b=document.getElementById('modalClose'); if (b) b.click(); } } catch(e){} }")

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
HELP653_JS = r"""
  function hash653(s){ let h=2166136261; for(let i=0;i<s.length;i++){ h^=s.charCodeAt(i); h=(h*16777619)>>>0; } return h.toString(16); }
  function idx653(){ return JSON.parse(localStorage.getItem('ha_v4_index') || 'null'); }
  function slotOf653(id){ const idx = idx653(); return (idx && idx.slots) ? idx.slots.find(x => x.id === id) : null; }
  function writeRec653(slotId, buf, rec){ localStorage.setItem('ha_v4_slot_' + slotId + '_' + buf, JSON.stringify(rec)); }
  function touchIdx653(slotId, rev, savedAt, buf){ const idx = idx653(); const s = idx.slots.find(x => x.id === slotId); s.revision = rev; s.updatedAt = savedAt; s.buf = buf; localStorage.setItem('ha_v4_index', JSON.stringify(idx)); }
  function makeRec653(slotId, rev, savedAt, snap, opt){ opt = opt || {};
    const body = JSON.stringify(snap);
    return { schema: 4, slotId: (opt.recSlotId !== undefined ? opt.recSlotId : slotId), revision: rev, savedAt: savedAt, state: body, checksum: (opt.checksum !== undefined ? opt.checksum : hash653(body)) };
  }
  function corruptSnap653(kind, extra){
    const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
    if (kind === 'bed_move') {
      for (let f = 0; f < 5; f++) for (const it of snap.m61.floors[f].instances) { delete it.floorId; delete it.floor; delete it.f; delete it.floorIdx; }
      const f0 = snap.m61.floors[0], f4 = snap.m61.floors[4];
      const bed5 = f4.instances.find(it => __HA.ITEM_BY_ID[it.itemId].zoneTags.indexOf('bed') !== -1);
      f4.instances = f4.instances.filter(it => it.uid !== bed5.uid);
      f0.instances.push(Object.assign({}, bed5));
      for (const z of f4.zones) if (z.type === 'room') z.status = 'valid';
      return { snap: snap, uid: bed5.uid };
    }
    if (kind === 'stray') {
      const bedId = Object.keys(__HA.ITEM_BY_ID).find(k => (__HA.ITEM_BY_ID[k].zoneTags || []).indexOf('bed') !== -1);
      const it = { uid: 'amb653_x_' + Math.floor(Math.random()*1e6), itemId: bedId, x: 20, y: 12, rot: 0, state: 'ready', paidPrice: 60, paidTxId: 'tx_amb653', paidCost: 60, source: 'paid', reserved: [], progress: 1, broken: 0 };
      snap.m61.floors[3].instances.push(it);
      return { snap: snap, uid: it.uid };
    }
    if (kind === 'stray5') {
      const bedId = Object.keys(__HA.ITEM_BY_ID).find(k => (__HA.ITEM_BY_ID[k].zoneTags || []).indexOf('bed') !== -1);
      const it = { uid: 'amb653_y_' + Math.floor(Math.random()*1e6), itemId: bedId, x: 20, y: 12, rot: 0, state: 'ready', paidPrice: 60, paidTxId: 'tx_amb653', paidCost: 60, source: 'paid', reserved: [], progress: 1, broken: 0 };
      snap.m61.floors[4].instances.push(it);
      return { snap: snap, uid: it.uid };
    }
    return { snap: snap };
  }
  function corruptActiveSlot653(slotId, kind, opt){ opt = opt || {};
    const slot = slotOf653(slotId);
    const curBuf = (slot.buf === 'A' || slot.buf === 'B') ? slot.buf : 'A';
    const rev = (slot.revision || 0) + 1;
    const now = Date.now();
    const c = corruptSnap653(kind);
    if (opt.mutate) { try { opt.mutate(c.snap); } catch(e){} }
    const rec = makeRec653(slotId, rev, now, c.snap, opt.recOpt || {});
    writeRec653(slotId, curBuf, rec);
    if (opt.both) writeRec653(slotId, curBuf === 'A' ? 'B' : 'A', makeRec653(slotId, rev, now, c.snap, opt.recOpt || {}));
    if (opt.writeOther) writeRec653(slotId, curBuf === 'A' ? 'B' : 'A', opt.writeOther);
    touchIdx653(slotId, rev, now, curBuf);
    return { buf: curBuf, rev: rev, savedAt: now, uid: c.uid || null };
  }
  function lockV4Writes653(){
    try {
      if (Storage.prototype.setItem && Storage.prototype.setItem.__m653Lock) return true;
      const _orig = Storage.prototype.setItem;
      Storage.prototype.__m653OrigSet = _orig;
      const w = function(k, v){ const ks = String(k); if (ks.indexOf('ha_v4_') === 0) return; return _orig.call(this, k, v); };
      w.__m653Lock = true;
      Storage.prototype.setItem = w;
      return true;
    } catch(e){ return false; }
  }
  function unlockV4Writes653(){
    try { if (Storage.prototype.__m653OrigSet) { Storage.prototype.setItem = Storage.prototype.__m653OrigSet; return true; } return false; } catch(e){ return false; }
  }
  function keys653(){
    const o = {};
    try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k && (k.indexOf('ha_m653_') === 0 || k.indexOf('ha_m651_corrupt_backup') === 0)) o[k] = (localStorage.getItem(k) || '').length; } } catch(e){}
    return o;
  }
"""

READ_STATE_JS = r"""
() => {
  const M = __HA_M61__.__M; const fl = M.floors;
  const where = {}; let dup = 0, floorBad = 0;
  for (let f = 0; f < 5; f++) for (const it of fl[f].instances) { if (where[it.uid] !== undefined) dup++; else where[it.uid] = f; if (it.floorId !== f) floorBad++; }
  let ci = null; try { ci = __HA_M61__.corruptionInfo(); } catch(e){}
  let bm = null; try { bm = __HA_M61__.backupMeta(); } catch(e){}
  let first = null; try { first = __HA_M61__.readBackup(); } catch(e){}
  let diag = null; try { diag = __HA_M61__.readDiag(); } catch(e){}
  let pre = null; try { pre = __HA_M61__.preRestore(); } catch(e){}
  let slotId = null, slotName = null; try { slotId = __HA_M34__.activeSlot().id; slotName = __HA_M34__.activeSlot().name; } catch(e){}
  const keys = {}; try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k && (k.indexOf('ha_m653_') === 0 || k.indexOf('ha_m651_corrupt_backup') === 0)) keys[k] = (localStorage.getItem(k) || '').length; } } catch(e){}
  return { counts: fl.map(x => x.instances.length), where, dup, floorBad,
    integrity: __HA_M61__.integrity(), audit: __HA_M61__.audit(), corruption: ci, backupMeta: bm,
    firstBackup: first ? { reason: first.reason || null, slotId: first.slotId || null, at: first.at || null, firstBackupAt: first.firstBackupAt || null, audit: first.audit ? { issueCount: first.audit.issueCount, summary: first.audit.summary } : null, hasSnapshot: !!(first.snapshot || first.m61Snapshot || first.floors) } : null,
    diag: diag, preRestore: pre ? { at: pre.at || null, slotId: pre.slotId || null, hasState: !!pre.state, checksum: pre.checksum || null } : null,
    keys: keys, slotId: slotId, slotName: slotName,
    toast: (document.getElementById('toast') || {}).textContent || '',
    chip: (function(){ const c = document.getElementById('m652AuditChip'); return c ? (c.textContent || '').split(/\s+/).join(' ').trim() : null; })(),
    chipRect: (function(){ const c = document.getElementById('m652AuditChip'); if (!c) return null; const r = c.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height, bottom: r.bottom, right: r.right }; })(),
    dockRect: (function(){ const d = document.querySelector('.dock'); if (!d) return null; const r = d.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height, bottom: r.bottom, right: r.right }; })(),
    errs: (window.__HA_DIAG__ && __HA_DIAG__.errors) ? __HA_DIAG__.errors.slice(0, 4) : [] };
}
"""

SETUP_A_JS = r"""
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
  const r5 = __HA_M63__.buildKindAt('room', {x1:4,y1:2,x2:7,y2:5});
  __HA_M61__.switchFloor(0, {force:true});
  try { __HA.saveState(true); __HA.saveState(true); } catch(e){}
  const a = __HA_M34__.activeSlot();
  return { cor: cor && cor.zone ? cor.zone.status : null, rooms, r5: r5 && r5.zone ? r5.zone.status : null, slotId: a.id, name: a.name, counts: __HA_M61__.integrity().counts };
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
    notes_p = PROJ / 'M6_5_3_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in html,
        'm651_part_in_html': 'window.__HA_M651__ = {' in html and 'm651_fixes.js' in bld and 'm651extras' in bld,
        'p0_slot_tokens': all(s in m61 for s in ['m653VerifyV4SlotRecord', 'm653ActiveSlot', 'slot_mismatch', 'checksum_fail', 'saved_at_future', 'revision_future', 'saved_at_after_index', 'audit_corrupt', 'hashStr(rec.state) !== rec.checksum', 'm61ScanPriorGoodSnapshots', 'reverify_', 'verifySlotRecord']),
        'p1_backup_tokens': all(s in m61 for s in ['ha_m653_first_backup_', 'ha_m653_latest_diag_', 'ha_m653_pre_restore_', 'M653_FIRST_PREFIX', 'M653_DIAG_PREFIX', 'firstBackupAt', 'preservedFirst', 'diagCount', 'exportBackupJson', 'm653LegacyUsable']),
        'p2_ui_tokens': all(s in m651 for s in ['m653OpenRestoreConfirm', 'm653RestoreConfirmBtn', 'm653RestoreCancel', 'm653ExportBtn', 'm652SyncGeometry', 'm653AuditCardHolder', 'm653-ip-open', 'm651DriftGuard', 'ratingDriftBlocked', 'm653Humanize', '최초 원본 백업 시각', '현재 상태는 별도 백업 후 복원됩니다', '복원 실행', '이전 키 ha_m651_corrupt_backup 호환 저장']),
        'html_tokens': all(s in html for s in ['ha_m653_first_backup_', 'm653Confirm', 'm653RestoreConfirmBtn', 'm652SyncGeometry', 'm651DriftGuard', 'm653Humanize']),
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m653_slot_isolation_qa.py' in readme and '나홀로 호텔 키우기' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m653_slot_isolation_qa.py' in roadmap,
        'docs_notes': len(notes) > 500 and 'M6.5.5' in notes and 'tests/m653_slot_isolation_qa.py' in notes,
        'readme_clean': ('@gmail' not in readme) and ('user_saved_values' not in readme),
    }
    bad = [k for k, v in chk.items() if not v]
    print('[S0]', json.dumps(chk, ensure_ascii=False))
    assert_true(not bad, ('S0 정적 검사 실패', bad))
    report['S0'] = chk


# =============================================================================
# S1 — 타 슬롯 차단 (P0): 슬롯 A(활성·오염) + 슬롯 B(정상·다른 호텔명)
# =============================================================================
def scenario_s1_cross_slot_blocked(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    a = pg.evaluate(r"""() => {
      __HA_M34__.renameSlot('동명 호텔 A');
      return null;
    }""")
    setup = pg.evaluate(SETUP_A_JS)
    print('[S1 setup A]', json.dumps({k: setup[k] for k in ('rooms', 'r5', 'slotId', 'name', 'counts')}, ensure_ascii=False))
    assert_true(setup['rooms'] == ['valid'] * 4 and setup['r5'] == 'valid', ('S1: 슬롯 A 1F 4실 + 5F 방', setup))
    slotA = setup['slotId']
    b2 = pg.evaluate(r"""() => { const sB = __HA_M34__.createSlot('옆 호텔 B'); const idx = JSON.parse(localStorage.getItem('ha_v4_index')); const sb = idx.slots.find(x => x.id === sB.id); return { slotB: sB.id, nameB: sB.name, bufB: sb.buf, revB: sb.revision }; }""")
    slotB = b2['slotB']
    print('[S1 slot B]', json.dumps(b2, ensure_ascii=False))
    assert_true(b2['nameB'] == '옆 호텔 B' and slotB != slotA, ('S1: 슬롯 B(다른 호텔명) 생성', b2))
    # B 의 정상 저장본이 후보 검증을 통과하는 '정상본'임을 확인 (옛 스캔이면 후보로 집혔을 것)
    vb = pg.evaluate("(arg) => __HA_M61__.verifySlotRecord(arg.slotB, arg.bufB)", {'slotB': slotB, 'bufB': b2['bufB'] or 'A'})
    print('[S1 verify B]', json.dumps(vb, ensure_ascii=False))
    assert_true(vb.get('ok') is True, ('S1: 슬롯 B 정상본은 후보 검증 통과(타 슬롯이라 스캔 대상에서는 제외돼야 함)', vb))

    # A 로 복귀 → A 를 양 버퍼 모두 오염(유일 UID bed_move) · 쓰기 잠금 후 재로드
    inj = pg.evaluate("(arg) => {" + HELP653_JS + r"""
      __HA_M34__.switchSlot(arg.slotA);
      const before = {};
      const idx = idx653();
      for (const s of idx.slots) { for (const bf of ['A', 'B']) { const k = 'ha_v4_slot_' + s.id + '_' + bf; before[k] = localStorage.getItem(k); } }
      const info = corruptActiveSlot653(arg.slotA, 'bed_move', { both: true });
      const after = {};
      for (const k of Object.keys(before)) if (k.indexOf('ha_v4_slot_' + arg.slotB) === 0) after[k] = localStorage.getItem(k);
      lockV4Writes653();
      return { info, beforeB: Object.fromEntries(Object.entries(before).filter(([k]) => k.indexOf('ha_v4_slot_' + arg.slotB) === 0)), afterB: after };
    }""", {'slotA': slotA, 'slotB': slotB})
    print('[S1 inject]', json.dumps({'buf': inj['info']['buf'], 'rev': inj['info']['rev'], 'uid': inj['info']['uid']}, ensure_ascii=False))

    pg.wait_for_timeout(150)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} try { if (__HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} try { if (__HA.G.m64) { __HA.G.m64.pendingPopup = null; for (const k in (__HA.G.m64.quests || {})) __HA.G.m64.quests[k].prompted = true; } } catch(e){} try { const mb=document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) { const b=document.getElementById('modalClose'); if (b) b.click(); } } catch(e){} }")
    pg.wait_for_timeout(250)
    rep = pg.evaluate(READ_STATE_JS)
    ci = rep['corruption'] or {}
    print('[S1 restore]', json.dumps({'slot': rep['slotId'], 'name': rep['slotName'], 'counts': rep['counts'],
                                      'audit': {k: (rep['audit'] or {}).get(k) for k in ('corrupt', 'summary', 'signature')},
                                      'priorGood': ci.get('priorGood'), 'lastScan': ci.get('lastScan'),
                                      'keys': list((rep['keys'] or {}).keys())}, ensure_ascii=False)[:1400])
    assert_true(rep['slotId'] == slotA and rep['slotName'] == '동명 호텔 A', ('S1: 활성 슬롯 A 로드', rep['slotId'], rep['slotName']))
    assert_true((rep['audit'] or {}).get('corrupt') is True, ('S1: 슬롯 A 오염 감지', rep['audit']))
    assert_true(ci.get('priorGood') is None, ('S1: 타 슬롯 B 정상본은 후보에서 제외 — priorGood null', ci.get('priorGood')))
    scan = ci.get('lastScan') or {}
    assert_true(scan.get('slotId') == slotA, ('S1: 스캔은 활성 slotId A 만', scan))
    scan_txt = json.dumps(scan, ensure_ascii=False)
    assert_true(slotB not in scan_txt, ('S1: 스캔 기록에 타 슬롯 B 키가 등장하지 않음', scan))
    assert_true(scan.get('checked') == 0 and all(r.get('reason') == 'audit_corrupt' for r in (scan.get('rejected') or [])), ('S1: A 의 두 버퍼 모두 검증 탈락(audit_corrupt)', scan))
    # A 최초 백업은 생겼고 B 의 백업 키는 없다
    keys = rep['keys'] or {}
    assert_true(('ha_m653_first_backup_' + slotA) in keys and ('ha_m653_latest_diag_' + slotA) in keys, ('S1: 슬롯 A 백업·진단 생성', list(keys.keys())))
    assert_true(('ha_m653_first_backup_' + slotB) not in keys and ('ha_m653_latest_diag_' + slotB) not in keys, ('S1: 슬롯 B 백업·진단에는 손대지 않음', list(keys.keys())))
    # 복원 시도 → 후보 없음
    rr = pg.evaluate("() => __HA_M61__.restorePriorGood()")
    print('[S1 restore try]', json.dumps(rr, ensure_ascii=False))
    assert_true(rr.get('ok') is False and rr.get('reason') == 'no_prior_good', ('S1: 복원 대상 없음', rr))
    # 슬롯 B 버퍼 무변경 확인
    bafter = pg.evaluate("(arg) => { const o = {}; for (const bf of ['A','B']) { const k = 'ha_v4_slot_' + arg.slotB + '_' + bf; o[k] = localStorage.getItem(k); } return o; }", {'slotB': slotB})
    assert_true(before_eq(inj['beforeB'], bafter), ('S1: 타 슬롯 B 버퍼 무변경(덮어쓰기 불가)', list(bafter.keys())))
    # B 슬롯으로 전환해도 여전히 정상 · A 가 B 로 복원 시도한 흔적 0
    assert_true(len(errs) == 0, ('S1 errs', errs[:4]))
    report['S1'] = {'slotA': slotA, 'slotB': slotB, 'audit': {'corrupt': True, 'summary': (rep['audit'] or {}).get('summary')},
                    'priorGood': None, 'scan': scan, 'restoreTry': rr, 'slotBUntouched': True, 'keys': list(keys.keys())}
    ctx.close()


def before_eq(a, b):
    return sorted((a or {}).items()) == sorted((b or {}).items())


# =============================================================================
# S2 — checksum 실패/변조 차단 · record.slotId 불일치 차단 (P0)
# =============================================================================
def scenario_s2_tamper_blocked(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate(SETUP_A_JS)
    slotA = setup['slotId']
    assert_true(setup['rooms'] == ['valid'] * 4, ('S2: 준비', setup))
    # 다른 슬롯 id 하나 확보(존재하는 타 슬롯) — record.slotId 불일치 픽스처용
    b2 = pg.evaluate(r"""() => { const sB = __HA_M34__.createSlot('검증용 호텔 B'); return { slotB: sB.id }; }""")
    slotB = b2['slotB']

    # (a) A 활성 버퍼 = 오염(체크섬 정상) · 반대 버퍼 = 정상 상태이지만 checksum 변조
    inj = pg.evaluate("(arg) => {" + HELP653_JS + r"""
      __HA_M34__.switchSlot(arg.slotA);
      /* 정상 상태 스냅샷을 먼저 반대 버퍼에 변조 체크섬으로 심는다 */
      const slot = slotOf653(arg.slotA);
      const curBuf = (slot.buf === 'A' || slot.buf === 'B') ? slot.buf : 'A';
      const otherBuf = curBuf === 'A' ? 'B' : 'A';
      const cleanSnap = JSON.parse(JSON.stringify(__HA.snapshot()));
      const rev0 = (slot.revision || 0) + 1;
      const now0 = Date.now();
      writeRec653(arg.slotA, otherBuf, makeRec653(arg.slotA, rev0, now0, cleanSnap, { checksum: 'deadbeef' }));
      /* 활성 버퍼에는 오염 스냅샷(체크섬 정상) */
      const slot2 = slotOf653(arg.slotA);
      const rev1 = rev0 + 1;
      const now1 = now0 + 1;
      const c = corruptSnap653('stray');
      writeRec653(arg.slotA, curBuf, makeRec653(arg.slotA, rev1, now1, c.snap));
      touchIdx653(arg.slotA, rev1, now1, curBuf);
      lockV4Writes653();
      return { curBuf: curBuf, otherBuf: otherBuf, rev: rev1, slotB: arg.slotB };
    }""", {'slotA': slotA, 'slotB': slotB})
    pg.wait_for_timeout(150)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    rep = pg.evaluate(READ_STATE_JS)
    ci = rep['corruption'] or {}
    scan = ci.get('lastScan') or {}
    print('[S2a]', json.dumps({'audit': (rep['audit'] or {}).get('corrupt'), 'priorGood': ci.get('priorGood'), 'scan': scan}, ensure_ascii=False)[:900])
    assert_true((rep['audit'] or {}).get('corrupt') is True, ('S2a: A 오염 감지', rep['audit']))
    assert_true(ci.get('priorGood') is None, ('S2a: checksum 변조 버퍼 즉시 탈락 — priorGood null', ci.get('priorGood')))
    rj = {r.get('buf'): r.get('reason') for r in (scan.get('rejected') or [])}
    assert_true(rj.get(inj['otherBuf']) == 'checksum_fail', ('S2a: 반대 버퍼 거절 사유 checksum_fail', rj, scan))
    assert_true(scan.get('checked') == 0, ('S2a: 통과 후보 0', scan))
    # verifySlotRecord API 도 같은 결론 (자동저장 전 원본 버퍼 기준)
    v_bad = pg.evaluate("(arg) => __HA_M61__.verifySlotRecord(arg.slotA, arg.buf)", {'slotA': slotA, 'buf': inj['otherBuf']})
    assert_true(v_bad.get('ok') is False and v_bad.get('reason') == 'checksum_fail', ('S2a: API verifySlotRecord checksum_fail', v_bad))
    assert_true(len(errs) == 0, ('S2a errs', errs[:4]))

    # (b) 반대 버퍼 = 체크섬은 정상이지만 record.slotId 가 타 슬롯(B) id → 즉시 탈락
    pg.evaluate("(arg) => {" + HELP653_JS + r"""
      const slot = slotOf653(arg.slotA);
      const curBuf = (slot.buf === 'A' || slot.buf === 'B') ? slot.buf : 'A';
      const otherBuf = curBuf === 'A' ? 'B' : 'A';
      const cleanSnap = JSON.parse(JSON.stringify(__HA.snapshot()));
      /* 반대 버퍼에 정상 상태 + 정상 체크섬이지만 record.slotId 를 타 슬롯 B id 로 변조 */
      const rev = (slot.revision || 0) + 1; const now = Date.now();
      const recBad = makeRec653(arg.slotA, rev, now, cleanSnap, { recSlotId: arg.slotB });
      writeRec653(arg.slotA, otherBuf, recBad);
      /* 활성 버퍼는 여전히 오염 상태(검증 시 재생성) */
      const s2 = slotOf653(arg.slotA);
      const rev2 = rev + 1; const now2 = now + 1;
      const c = corruptSnap653('stray5');
      writeRec653(arg.slotA, curBuf, makeRec653(arg.slotA, rev2, now2, c.snap));
      touchIdx653(arg.slotA, rev2, now2, curBuf);
      lockV4Writes653();
      return { curBuf: curBuf, otherBuf: otherBuf, recSlotB: arg.slotB };
    }""", {'slotA': slotA, 'slotB': slotB})
    pg.wait_for_timeout(150)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    rep2 = pg.evaluate(READ_STATE_JS)
    ci2 = rep2['corruption'] or {}
    scan2 = ci2.get('lastScan') or {}
    print('[S2b]', json.dumps({'audit': (rep2['audit'] or {}).get('corrupt'), 'priorGood': ci2.get('priorGood'), 'scan': scan2}, ensure_ascii=False)[:900])
    assert_true((rep2['audit'] or {}).get('corrupt') is True, ('S2b: A 오염 감지', rep2['audit']))
    assert_true(ci2.get('priorGood') is None, ('S2b: record.slotId 불일치 버퍼 즉시 탈락 — priorGood null', ci2.get('priorGood')))
    rj2 = {r.get('buf'): r.get('reason') for r in (scan2.get('rejected') or [])}
    assert_true(rj2.get(inj['otherBuf']) == 'slot_mismatch', ('S2b: 반대 버퍼 거절 사유 slot_mismatch', rj2, scan2))
    v_bad2 = pg.evaluate("(arg) => __HA_M61__.verifySlotRecord(arg.slotA, arg.buf)", {'slotA': slotA, 'buf': inj['otherBuf']})
    assert_true(v_bad2.get('ok') is False and v_bad2.get('reason') == 'slot_mismatch', ('S2b: API verifySlotRecord slot_mismatch', v_bad2))
    # 진단 횟수는 2회로 누적(오염 2회), 최초 백업은 불변
    assert_true((rep2['backupMeta'] or {}).get('diagCount') == 2, ('S2b: 오염 2회 진단 누적', rep2['backupMeta']))
    assert_true(len(errs) == 0, ('S2b errs', errs[:4]))
    report['S2'] = {'a': {'rejected': rj, 'priorGood': None}, 'b': {'rejected': rj2, 'priorGood': None}, 'diagCount': (rep2['backupMeta'] or {}).get('diagCount')}
    ctx.close()


# =============================================================================
# S3 — 동일 슬롯 정상 이전본 복원 (명시 확인 모달) + 체크인 정상 (P0)
# =============================================================================
def scenario_s3_restore_confirm(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("() => { __HA_M34__.renameSlot('새벽 호텔 A'); }")
    setup = pg.evaluate(SETUP_A_JS)
    slotA = setup['slotId']
    base_counts = setup['counts']
    print('[S3 setup]', json.dumps({'slotA': slotA, 'counts': base_counts}, ensure_ascii=False))
    assert_true(setup['rooms'] == ['valid'] * 4 and setup['r5'] == 'valid', ('S3: 준비', setup))
    # 활성 버퍼만 오염(stray) — 반대 버퍼에 정상 이전본(체크섬 OK · 이전 revision) 유지
    inj = pg.evaluate("(arg) => {" + HELP653_JS + r"""
      const info = corruptActiveSlot653(arg.slotA, 'stray', {});
      lockV4Writes653();
      return info;
    }""", {'slotA': slotA})
    pg.wait_for_timeout(150)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    # 재로드 직후: 자동저장이 후보 버퍼를 덮지 않도록 쓰기 잠금 + 오프닝 정리
    pg.evaluate("() => {" + HELP653_JS + r"""
      lockV4Writes653();
      try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){}
      try { if (__HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){}
      try { __HA_M49__.suppressPending(); } catch(e){}
      try { if (__HA.G.m64) { __HA.G.m64.pendingPopup = null; for (const k in (__HA.G.m64.quests || {})) __HA.G.m64.quests[k].prompted = true; } } catch(e){}
      try { const mb=document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) { const b=document.getElementById('modalClose'); if (b) b.click(); } } catch(e){}
    }""")
    pg.wait_for_timeout(250)
    rep = pg.evaluate(READ_STATE_JS)
    ci = rep['corruption'] or {}
    pgd = ci.get('priorGood') or {}
    print('[S3 restore]', json.dumps({'audit': {k: (rep['audit'] or {}).get(k) for k in ('corrupt', 'summary')}, 'priorGood': pgd, 'scan': ci.get('lastScan')}, ensure_ascii=False)[:1200])
    assert_true((rep['audit'] or {}).get('corrupt') is True, ('S3: 동일 슬롯 오염 감지', rep['audit']))
    assert_true(pgd.get('slotId') == slotA and pgd.get('source') == 'v4' and pgd.get('buf') in ('A', 'B'), ('S3: 후보는 활성 슬롯 A 의 이전 정상본', pgd))
    assert_true((pgd.get('day') or 0) >= 1 and (pgd.get('cash') or 0) > 0 and (pgd.get('rooms') or 0) >= 4 and (pgd.get('unlocked') or 0) >= 5, ('S3: 후보 진행 요약(일차·잔액·객실·해금)', pgd))
    assert_true(rep['chip'] and '가구 점검 필요' in rep['chip'], ('S3: 점검 칩 노출', rep['chip']))

    # 점검 패널 열고 카드 표시 (복원 버튼 존재)
    pg.evaluate("() => { try { __HA_M61__.switchFloor(0, {force:true}); const M = __HA_M61__.__M; const z = M.floors[0].zones.find(z => z.type === 'room'); selected = { kind: 'zone', id: z.id }; inspectorOpen = true; const ip = document.getElementById('inspectPanel'); if (ip) ip.classList.add('show'); updateInspector(); __HA_M651__.refilterAuditUI(); } catch(e){} }")
    pg.wait_for_timeout(350)
    card = pg.evaluate("() => { const c = document.getElementById('m652AuditCard'); return c ? (c.textContent || '').split(/\\s+/).join(' ').trim() : null; }")
    print('[S3 card]', (card or '')[:340])
    assert_true(card and '저장된 가구 점검' in card and '이전 정상 저장본' in card, ('S3: 점검 패널 카드 + 복원 버튼 안내', (card or '')[:200]))
    has_btn = pg.evaluate("() => !!document.getElementById('m652RestoreBtn')")
    assert_true(has_btn, ('S3: 복원 버튼 존재',))
    # 카드/패널 스크린샷용 상태 준비 (5F 객실 선택 + 줌)
    pg.evaluate("() => { try { const M = __HA_M61__.__M; const z = M.floors[4].zones.find(z => z.type === 'room'); __HA_M61__.switchFloor(4, {force:true}); selected = { kind: 'zone', id: z.id }; inspectorOpen = true; document.getElementById('inspectPanel').classList.add('show'); updateInspector(); __HA_M651__.refilterAuditUI(); __HA_VIEW3D__.centerOnTile(5, 3); __HA_VIEW3D__.setCam({ ppuT: 78, snap: true }); } catch(e){} }")
    pg.wait_for_timeout(350)
    p_panel = SHOTS / '_m653_s3_panel.png'
    pg.screenshot(path=str(p_panel))

    # 복원 버튼 클릭 → 명시 확인 모달
    suppress_quests(pg)
    pg.click('#m652RestoreBtn')
    pg.wait_for_timeout(350)
    modal = pg.evaluate(r"""() => {
      const mb = document.getElementById('modalBg');
      const box = document.getElementById('m653Confirm');
      const body = ((document.getElementById('modalBody') || {}).innerText || '').split(/\s+/).join(' ').trim();
      const btnC = document.getElementById('m653RestoreCancel');
      const btnO = document.getElementById('m653RestoreConfirmBtn');
      const cr = btnC ? btnC.getBoundingClientRect() : null; const or = btnO ? btnO.getBoundingClientRect() : null;
      return { show: !!(mb && mb.classList.contains('show')), hasBox: !!box, title: (document.getElementById('modalTitle') || {}).textContent || '', body: body,
        cancel: btnC ? (btnC.textContent || '').trim() : null, confirm: btnO ? (btnO.textContent || '').trim() : null,
        cancelH: cr ? cr.height : 0, confirmH: or ? or.height : 0 };
    }""")
    print('[S3 modal]', json.dumps({k: (modal[k] if k != 'body' else modal[k][:420]) for k in ('show', 'hasBox', 'title', 'cancel', 'confirm', 'cancelH', 'confirmH')}, ensure_ascii=False))
    assert_true(modal['show'] and modal['hasBox'], ('S3: 복원 버튼 → 명시 확인 모달', modal['show']))
    body_t = modal['body'] or ''
    assert_true('대상 호텔' in body_t and '새벽 호텔 A' in body_t, ('S3: 확인 모달 ① 대상 호텔명', body_t[:200]))
    assert_true('슬롯 ID' in body_t and slotA in body_t, ('S3: 확인 모달 ② 슬롯 ID', body_t[:200]))
    assert_true('백업 시각' in body_t and re.search(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}', body_t) and '게임일차' in body_t, ('S3: 확인 모달 ③ 백업 날짜/게임 일차', body_t[:260]))
    assert_true('되돌아갈 진행' in body_t and '잔액' in body_t and '원' in body_t and '객실' in body_t and '해금 층' in body_t and 'F' in body_t, ('S3: 확인 모달 ④ 되돌아갈 진행 요약(잔액·객실 수·해금 층)', body_t[:260]))
    assert_true('현재 상태는 별도 백업 후 복원됩니다' in body_t, ('S3: 확인 모달 ⑤ 현재 상태 별도 백업 문구', body_t[:300]))
    assert_true(modal['cancel'] == '취소' and modal['confirm'] == '복원 실행' and modal['cancelH'] > 0 and modal['confirmH'] > 0, ('S3: [취소]/[복원 실행] 버튼', modal['cancel'], modal['confirm']))
    p_modal = SHOTS / '_m653_s3_modal.png'
    pg.screenshot(path=str(p_modal))

    # [취소] → 모달 닫힘 · 상태 무변화
    pg.click('#m653RestoreCancel')
    pg.wait_for_timeout(250)
    after_cancel = pg.evaluate("() => ({ show: document.getElementById('modalBg').classList.contains('show'), corrupt: (__HA_M61__.audit() || {}).corrupt, pg: (__HA_M61__.corruptionInfo() || {}).priorGood })")
    assert_true(after_cancel['show'] is False and after_cancel['corrupt'] is True and after_cancel['pg'] is not None, ('S3: [취소] → 복원 안 함(상태 무변화)', after_cancel))

    # 다시 복원 버튼 → [복원 실행] (점검 패널의 복원 버튼 — 확인 모달 닫힌 상태)
    suppress_quests(pg)
    pg.wait_for_timeout(150)
    pg.click('#m652RestoreBtn')
    pg.wait_for_timeout(250)
    assert_true(pg.evaluate("() => !!document.getElementById('m653RestoreConfirmBtn')"), ('S3: 재확인 모달',))
    # M6.5.5 — 복원 커밋(slot+index read-back 검증)이 실제 저장을 필요로 하므로 쓰기 잠금 해제 후 실행
    pg.evaluate("() => {" + HELP653_JS + " unlockV4Writes653(); }")
    pg.click('#m653RestoreConfirmBtn')
    pg.wait_for_timeout(700)
    res = pg.evaluate(READ_STATE_JS)
    print('[S3 applied]', json.dumps({'counts': res['counts'], 'audit': (res['audit'] or {}).get('corrupt'), 'chip': res['chip'],
                                      'preRestore': res['preRestore'], 'diag': res['diag'], 'modalShow': None}, ensure_ascii=False)[:500])
    assert_true((res['audit'] or {}).get('corrupt') is False, ('S3: 복원 후 clean', res['audit']))
    assert_true(res['counts'] == base_counts, ('S3: 복원 후 원래 정상 구성', base_counts, res['counts']))
    assert_true(res['dup'] == 0 and res['floorBad'] == 0, ('S3: 복원 후 UID 중복 0 · floorId 불변식', res['dup'], res['floorBad']))
    assert_true(res['chip'] is None, ('S3: 복원 후 점검 칩 제거', res['chip']))
    assert_true(res['preRestore'] and res['preRestore'].get('hasState') and res['preRestore'].get('slotId') == slotA, ('S3: 복원 전 현재 상태 별도 백업(ha_m653_pre_restore)', res['preRestore']))
    assert_true((res['diag'] or {}).get('lastRestoreAt'), ('S3: 최신 진단에 복원 기록', res['diag']))

    # 저장 쓰기 잠금 해제 → 복원 상태 영속 저장 → 재로드로 영속 확인 → 체크인 정상
    pg.evaluate("() => {" + HELP653_JS + r"""
      unlockV4Writes653();
      try { __HA.saveState(true); } catch(e){}
      return true;
    }""")
    pg.wait_for_timeout(200)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} try { if (__HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} try { if (__HA.G.m64) { __HA.G.m64.pendingPopup = null; for (const k in (__HA.G.m64.quests || {})) __HA.G.m64.quests[k].prompted = true; } } catch(e){} try { const mb=document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) { const b=document.getElementById('modalClose'); if (b) b.click(); } } catch(e){} }")
    pg.wait_for_timeout(250)
    r2 = pg.evaluate(READ_STATE_JS)
    print('[S3 reload]', json.dumps({'counts': r2['counts'], 'corrupt': (r2['audit'] or {}).get('corrupt'), 'chip': r2['chip'], 'slot': r2['slotName']}, ensure_ascii=False)[:300])
    assert_true((r2['audit'] or {}).get('corrupt') is False and r2['counts'] == base_counts, ('S3: 복원 상태 재로드 후에도 clean', r2['audit'], r2['counts']))
    assert_true(r2['chip'] is None, ('S3: 재로드 후 칩 없음', r2['chip']))

    # 체크인 정상 — 손님 유입 후 일정 게임시간 진행
    cin = pg.evaluate(r"""() => {
      const G = __HA.G; G.spawnT = 0.2;
      const c0 = G.stats.checkins || 0, rev0 = G.stats.reviewsTotal || 0;
      for (let i = 0; i < 600; i++) { __HA.simulate(0.5); }
      return { before: c0, after: G.stats.checkins || 0, guests: G.guests.length, day: G.day, cash: Math.round(G.cash), stays: G.guests.filter(g => g.hadRoom || g.state === 'stay' || g.state === 'toRoom').length, reviews: (G.stats.reviewsTotal || 0) - rev0, errs: (window.__HA_DIAG__.errors || []).slice(0, 3) };
    }""")
    print('[S3 checkin]', json.dumps(cin, ensure_ascii=False)[:400])
    assert_true(cin['after'] > cin['before'], ('S3: 복원 후 체크인 정상 진행', cin))
    assert_true(len(errs) == 0, ('S3 errs', errs[:4]))

    compose([str(p_modal), str(p_panel)], 'M6.5.5 복원 전 명시 확인 모달 · 출처·무결성 검증 후 복원',
            '활성 slotId A 이전 정상본만 후보 · checksum·slotId·스키마·감사 전수 검증 · 취소/복원 실행 · 복원 전 상태 별도 백업 · 복원 후 체크인 증가 %d→%d' % (cin['before'], cin['after']),
            ['복원 확인 모달 (대상 호텔·슬롯ID·시각/일차·잔액·객실·해금 층·별도 백업 안내)', '점검 패널 — 최초 백업 시각·진단 건수·복원 버튼(안정 컨테이너)'],
            'tests/m653_slot_isolation_qa.py S3 · m653_restore_confirm_and_ui.png',
            str(SHOTS / 'm653_restore_confirm_and_ui.png'))
    report['S3'] = {'slotId': slotA, 'priorGood': {k: pgd.get(k) for k in ('source', 'slotId', 'buf', 'revision', 'savedAt', 'day', 'cash', 'rooms', 'unlocked', 'unlockedFloors')},
                    'modal': {'title': modal['title'], 'cancel': modal['cancel'], 'confirm': modal['confirm'], 'body': modal['body'][:600]},
                    'cancelLeavesState': after_cancel, 'restored': {'counts': res['counts'], 'corrupt': False, 'preRestore': res['preRestore']},
                    'checkin': cin, 'shot': 'm653_restore_confirm_and_ui.png'}
    ctx.close()


# =============================================================================
# S4 — 슬롯별 immutable 최초 백업 + 최신 진단 분리 (P1)
# =============================================================================
def scenario_s4_immutable_backup(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("() => { __HA_M34__.renameSlot('호텔 A'); }")
    setup = pg.evaluate(SETUP_A_JS)
    slotA = setup['slotId']
    b2 = pg.evaluate(r"""() => { const sB = __HA_M34__.createSlot('호텔 B'); return { slotB: sB.id }; }""")
    slotB = b2['slotB']
    print('[S4] slots', slotA, slotB)

    # A 1차 오염(양 버퍼) → 재로드
    pg.evaluate("(arg) => {" + HELP653_JS + r"""
      __HA_M34__.switchSlot(arg.slotA);
      const info = corruptActiveSlot653(arg.slotA, 'bed_move', { both: true });
      lockV4Writes653();
      return info;
    }""", {'slotA': slotA})
    pg.wait_for_timeout(150)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} try { if (__HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} try { if (__HA.G.m64) { __HA.G.m64.pendingPopup = null; for (const k in (__HA.G.m64.quests || {})) __HA.G.m64.quests[k].prompted = true; } } catch(e){} try { const mb=document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) { const b=document.getElementById('modalClose'); if (b) b.click(); } } catch(e){} }")
    pg.wait_for_timeout(150)
    st1 = pg.evaluate(r"""(arg) => {
      const fb = localStorage.getItem('ha_m653_first_backup_' + arg.slotA);
      const dg = localStorage.getItem('ha_m653_latest_diag_' + arg.slotA);
      const leg = localStorage.getItem('ha_m651_corrupt_backup');
      return { fb: fb, fbLen: fb ? fb.length : 0, fbAt: fb ? (JSON.parse(fb).firstBackupAt || null) : null, diag: dg ? JSON.parse(dg) : null, diagRaw: dg,
        legLen: leg ? leg.length : 0, legSlot: leg ? (JSON.parse(leg).slotId || null) : null, keys: keys653b() };
      function keys653b(){ const o = {}; for (let i=0;i<localStorage.length;i++){ const k = localStorage.key(i); if (k && (k.indexOf('ha_m653_')===0 || k.indexOf('ha_m651_corrupt_backup')===0)) o[k] = (localStorage.getItem(k)||'').length; } return o; }
    }""", {'slotA': slotA})
    print('[S4 A#1]', json.dumps({'fbLen': st1['fbLen'], 'fbAt': st1['fbAt'], 'diagCount': (st1['diag'] or {}).get('diagCount'), 'legSlot': st1['legSlot'], 'keys': st1['keys']}, ensure_ascii=False)[:500])
    assert_true(st1['fb'] and st1['fbAt'], ('S4: 슬롯 A 최초 백업 생성', st1['fbLen']))
    assert_true((st1['diag'] or {}).get('diagCount') == 1 and (st1['diag'] or {}).get('slotId') == slotA, ('S4: 슬롯 A 최신 진단 1회', st1['diag']))
    assert_true(st1['keys'].get('ha_m653_first_backup_' + slotB) is None, ('S4: 슬롯 B 백업은 아직 없음', st1['keys']))

    # A 2차 오염(다른 내용 — 캐시 변조) → 재로드
    pg.evaluate("(arg) => {" + HELP653_JS + r"""
      __HA.saveState(true);
      const slot = slotOf653(arg.slotA);
      const curBuf = (slot.buf === 'A' || slot.buf === 'B') ? slot.buf : 'A';
      const rev = (slot.revision || 0) + 1; const now = Date.now();
      const c = corruptSnap653('stray');
      c.snap.cash = (c.snap.cash || 0) + 777;
      const rec = makeRec653(arg.slotA, rev, now, c.snap);
      writeRec653(arg.slotA, curBuf, rec);
      writeRec653(arg.slotA, curBuf === 'A' ? 'B' : 'A', makeRec653(arg.slotA, rev, now, c.snap));
      touchIdx653(arg.slotA, rev, now, curBuf);
      lockV4Writes653();
      return { rev: rev };
    }""", {'slotA': slotA})
    pg.wait_for_timeout(150)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} try { if (__HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} try { if (__HA.G.m64) { __HA.G.m64.pendingPopup = null; for (const k in (__HA.G.m64.quests || {})) __HA.G.m64.quests[k].prompted = true; } } catch(e){} try { const mb=document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) { const b=document.getElementById('modalClose'); if (b) b.click(); } } catch(e){} }")
    pg.wait_for_timeout(150)
    st2 = pg.evaluate(r"""(arg) => {
      const fb = localStorage.getItem('ha_m653_first_backup_' + arg.slotA);
      const dg = JSON.parse(localStorage.getItem('ha_m653_latest_diag_' + arg.slotA) || 'null');
      const leg = localStorage.getItem('ha_m651_corrupt_backup');
      return { fb: fb, fbAt: fb ? (JSON.parse(fb).firstBackupAt || null) : null, diag: dg, diagRaw: localStorage.getItem('ha_m653_latest_diag_' + arg.slotA), legLen: leg ? leg.length : 0,
        diagRawAt: dg ? dg.at : null, diagIssues: dg && dg.audit ? dg.audit.issueCount : null, meta: __HA_M61__.backupMeta() };
    }""", {'slotA': slotA})
    print('[S4 A#2]', json.dumps({'sameFb': st2['fb'] == st1['fb'], 'fbAt': st2['fbAt'], 'diagCount': (st2['diag'] or {}).get('diagCount'), 'diagIssues': st2['diagIssues']}, ensure_ascii=False)[:500])
    assert_true(st2['fb'] == st1['fb'] and st2['fbAt'] == st1['fbAt'], ('S4: A 최초 백업은 2차 오염에도 불변(내용·firstBackupAt 동일)', st1['fbAt'], st2['fbAt']))
    assert_true((st2['diag'] or {}).get('diagCount') == 2, ('S4: A 최신 진단은 2회로 갱신', st2['diag']))
    assert_true((st2['diag'] or {}).get('at', 0) >= (st1['diag'] or {}).get('at', 0), ('S4: A 최신 진단 시각 갱신', st2['diag']))
    assert_true((st2['diag'] or {}).get('firstBackupAt') == st1['fbAt'], ('S4: 진단의 firstBackupAt 보존', st2['diag']))
    assert_true(st2['legLen'] == st1['legLen'], ('S4: 하위 호환 단일 키도 덮어쓰지 않음', st1['legLen'], st2['legLen']))
    assert_true((st2['meta'] or {}).get('firstBackupAt') == st1['fbAt'] and (st2['meta'] or {}).get('diagCount') == 2, ('S4: backupMeta — 최초 백업 시각·진단 횟수', st2['meta']))

    # 슬롯 B 로 전환 → B 오염 1회 → 재로드
    pg.evaluate("(arg) => {" + HELP653_JS + r"""
      __HA_M34__.switchSlot(arg.slotB);
      try { __HA_M49__.suppressPending(); } catch(e){}
      const info = corruptActiveSlot653(arg.slotB, 'stray', { both: true });
      lockV4Writes653();
      return info;
    }""", {'slotA': slotA, 'slotB': slotB})
    pg.wait_for_timeout(150)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} try { if (__HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} try { if (__HA.G.m64) { __HA.G.m64.pendingPopup = null; for (const k in (__HA.G.m64.quests || {})) __HA.G.m64.quests[k].prompted = true; } } catch(e){} try { const mb=document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) { const b=document.getElementById('modalClose'); if (b) b.click(); } } catch(e){} }")
    pg.wait_for_timeout(150)
    st3 = pg.evaluate(r"""(arg) => {
      const fA = localStorage.getItem('ha_m653_first_backup_' + arg.slotA);
      const dgA = localStorage.getItem('ha_m653_latest_diag_' + arg.slotA);
      const fB = localStorage.getItem('ha_m653_first_backup_' + arg.slotB);
      const dgB = JSON.parse(localStorage.getItem('ha_m653_latest_diag_' + arg.slotB) || 'null');
      return { slot: __HA_M34__.activeSlot().id, name: __HA_M34__.activeSlot().name,
        fA_same: fA === arg.st1fb, dgA_same: dgA === arg.st2diag, fB: fB, fBAt: fB ? (JSON.parse(fB).firstBackupAt || null) : null,
        fBSlot: fB ? (JSON.parse(fB).slotId || null) : null, dgB: dgB === arg.dgB, dgBCount: dgB ? dgB.diagCount : null, dgBSlot: dgB ? dgB.slotId : null,
        readBackupSlot: (function(){ try { const r = __HA_M61__.readBackup(); return r ? r.slotId : null; } catch(e) { return null; } })(),
        metaB: __HA_M61__.backupMeta(), audit: (__HA_M61__.audit() || {}).corrupt };
    }""", {'slotA': slotA, 'slotB': slotB, 'st1fb': st1['fb'], 'st2diag': st2['diagRaw'], 'dgB': None})
    print('[S4 B]', json.dumps({k: st3[k] for k in ('slot', 'name', 'fA_same', 'dgA_same', 'fBAt', 'fBSlot', 'dgBCount', 'dgBSlot', 'readBackupSlot', 'audit')}, ensure_ascii=False)[:600])
    # dgA_same 비교용: st2 diag 원문 문자열 확보가 필요하므로 다시 비교 (직렬화 이슈 회피)
    dgAnow = pg.evaluate("(arg) => localStorage.getItem('ha_m653_latest_diag_' + arg.slotA)", {'slotA': slotA})
    assert_true(st3['slot'] == slotB and st3['name'] == '호텔 B', ('S4: 슬롯 B 로드', st3['slot'], st3['name']))
    assert_true((st3['audit'] is True), ('S4: 슬롯 B 오염 감지', st3['audit']))
    assert_true(st3['fA_same'] is True, ('S4: 슬롯 B 로드가 A 최초 백업을 건드리지 않음',))
    assert_true(st3['dgA_same'] is True, ('S4: 슬롯 B 로드가 A 최신 진단을 건드리지 않음(A 진단 원문 동일)',))
    assert_true(st3['fB'] and st3['fBSlot'] == slotB and st3['fBAt'], ('S4: 슬롯 B 독립 최초 백업', st3['fBSlot'], st3['fBAt']))
    assert_true(st3['dgBCount'] == 1 and st3['dgBSlot'] == slotB, ('S4: 슬롯 B 최신 진단 1회', st3['dgBCount'], st3['dgBSlot']))
    assert_true(st3['readBackupSlot'] == slotB, ('S4: 활성 슬롯 B 의 최초 백업만 읽힘', st3['readBackupSlot']))
    assert_true((st3['metaB'] or {}).get('slotId') == slotB and (st3['metaB'] or {}).get('diagCount') == 1, ('S4: backupMeta 는 슬롯 B 기준', st3['metaB']))
    # A 최신 진단은 B 로드로 변하지 않음(슬롯 분리)
    dgA_after = pg.evaluate("(arg) => { const d = JSON.parse(localStorage.getItem('ha_m653_latest_diag_' + arg.slotA) || 'null'); return d ? { diagCount: d.diagCount, at: d.at, lastCleanAt: d.lastCleanAt || null } : null; }", {'slotA': slotA})
    print('[S4 A diag after B]', json.dumps(dgA_after, ensure_ascii=False))
    assert_true(dgA_after and dgA_after['diagCount'] == 2, ('S4: B 로드가 A 진단을 건드리지 않음(A 진단 2회 유지)', dgA_after))
    # 하위 호환 읽기: B 슬롯의 first_backup 을 지우면 구 단일 키(slotId A)는 B 에 노출되지 않는다
    legacy_leak = pg.evaluate(r"""(arg) => {
      const fbKey = 'ha_m653_first_backup_' + arg.slotB;
      const saved = localStorage.getItem(fbKey);
      localStorage.removeItem(fbKey);
      const rb = __HA_M61__.readBackup();
      localStorage.setItem(fbKey, saved);
      return { readSlotId: rb ? rb.slotId : null, readAfter: __HA_M61__.readBackup() ? __HA_M61__.readBackup().slotId : null, restored: localStorage.getItem(fbKey) === saved };
    }""", {'slotB': slotB})
    print('[S4 legacy isolation]', json.dumps(legacy_leak, ensure_ascii=False))
    assert_true(legacy_leak['readAfter'] == slotB and legacy_leak['restored'], ('S4: 슬롯별 최초 백업 복원 확인', legacy_leak))
    assert_true(legacy_leak['readSlotId'] is None, ('S4: 구 단일 키(타 슬롯 slotId)는 활성 슬롯 B 에서 읽히지 않음(누출 0)', legacy_leak))

    # JSON 내보내기 API — 슬롯 B 기준 · 파싱 가능 · 최초 백업/진단 포함
    exp = pg.evaluate("() => { const s = __HA_M61__.exportBackupJson(); if (!s) return null; const o = JSON.parse(s); return { len: s.length, slotId: o.slotId, firstBackupAt: o.firstBackupAt, hasFirst: !!o.firstBackup, diagCount: o.latestDiag ? o.latestDiag.diagCount : 0, legacy: o.legacyCompatibleKey }; }")
    print('[S4 export]', json.dumps(exp, ensure_ascii=False)[:400])
    assert_true(exp and exp['slotId'] == slotB and exp['hasFirst'] and exp['firstBackupAt'] and exp['diagCount'] == 1, ('S4: JSON 내보내기 — 슬롯 B 최초 백업·진단 포함', exp))

    # 스크린샷: 점검 패널 카드(최초 원본 백업 시각·진단 건수·한글 가구명·내보내기·복원 버튼) + 안내 모달
    pg.evaluate("() => { try { for (let i=0;i<5;i++) __HA_M49__.openingTap(); } catch(e){} try { __HA_M61__.switchFloor(0, {force:true}); const M = __HA_M61__.__M; const z = M.floors[0].zones.find(z => z.type === 'room') || M.floors[0].zones[0]; selected = { kind: 'zone', id: z.id }; inspectorOpen = true; const ip = document.getElementById('inspectPanel'); if (ip) ip.classList.add('show'); updateInspector(); __HA_M651__.refilterAuditUI(); } catch(e){} }")
    pg.wait_for_timeout(400)
    c1 = pg.evaluate("() => { const c = document.getElementById('m652AuditCard'); return c ? (c.textContent || '').split(/\\s+/).join(' ').trim() : null; }")
    print('[S4 card]', (c1 or '')[:400])
    assert_true(c1 and '최초 원본 백업 시각' in c1 and '진단 1건' in c1 and '백업 JSON' in c1 and ('이전 정상 저장본' in c1), ('S4: 카드 — 최초 백업 시각·진단 건수·내보내기·복원', (c1 or '')[:260]))
    p1 = SHOTS / '_m653_s4_panel.png'
    pg.screenshot(path=str(p1))
    pg.evaluate("() => { try { __HA_M651__.openAuditCard(); } catch(e){} }")
    pg.wait_for_timeout(350)
    p2 = SHOTS / '_m653_s4_modal.png'
    pg.screenshot(path=str(p2))
    compose([str(p1), str(p2)], 'M6.5.5 슬롯별 immutable 최초 백업 · 최신 진단 분리 · 한글 가구명',
            'A 오염 2회 → 최초 백업 A 불변 · 진단 A 2회 · B 오염 1회 → 최초 백업 B 독립 · 한글 가구명',
            ['점검 패널 카드 (최초 백업 시각·진단 1건·가구 한글명·JSON 내보내기)', '복구 안내 모달 (같은 카드 + 복원 버튼)'],
            'tests/m653_slot_isolation_qa.py S4 · m653_immutable_backup_and_names.png',
            str(SHOTS / 'm653_immutable_backup_and_names.png'))
    assert_true(len(errs) == 0, ('S4 errs', errs[:4]))
    report['S4'] = {'slotA': slotA, 'slotB': slotB, 'firstA': {'firstBackupAt': st1['fbAt'], 'len': st1['fbLen']}, 'afterSecondLoad': {'sameFirst': True, 'diagCount': (st2['diag'] or {}).get('diagCount')},
                    'slotB': {'firstBackupAt': st3['fBAt'], 'diagCount': st3['dgBCount'], 'independent': True}, 'legacyIsolation': legacy_leak,
                    'export': exp, 'shot': 'm653_immutable_backup_and_names.png'}
    ctx.close()


# =============================================================================
# S5 — P2: 드리프트 차단 · 한글 가구명 · 겹침 0px · 복원 버튼 안정 (재렌더)
# =============================================================================
FULL_SETUP_JS = r"""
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
    pg.evaluate("() => { try { const mb=document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) { const b=document.getElementById('modalClose'); if (b) b.click(); } } catch(e){} }")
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
    pg.evaluate("() => { try { const mb=document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) { const b=document.getElementById('modalClose'); if (b) b.click(); } } catch(e){} }")
    pg.wait_for_timeout(100)
    built = pg.evaluate("(kind) => { const M=__HA_M61__.__M; let n=0; for (const f of M.floors) for (const z of f.zones) if (z.type===kind && z.status==='valid') n++; return n; }", kind)
    if built == 0:
        pg.evaluate("(qid) => { try { __HA.G.cash = 3000000; __HA_M64__.startBuild(qid); } catch(e){} }", qid)
        try:
            pg.wait_for_selector('[data-m63facok]', timeout=2500, state='visible')
        except Exception:
            pass
        pg.evaluate("() => { const k=document.querySelector('[data-m63facok]'); if (k) k.click(); }")
        pg.wait_for_timeout(450)
        pg.evaluate("() => { try { const mb=document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) { const b=document.getElementById('modalClose'); if (b) b.click(); } } catch(e){} }")
        pg.wait_for_timeout(100)
        built = pg.evaluate("(kind) => { const M=__HA_M61__.__M; let n=0; for (const f of M.floors) for (const z of f.zones) if (z.type===kind && z.status==='valid') n++; return n; }", kind)
    return built


def _build_all_facilities(pg):
    close_modal(pg)
    pg.evaluate("() => { __HA.G.cash = 3000000; for (let i = 0; i < 4; i++) { try { __HA_M64__.tick(); } catch(e){} } }")
    pg.wait_for_timeout(200)
    n_rest = _build_floor_facility(pg, 1, 'q_restaurant'); close_modal(pg)
    assert_true(n_rest >= 1, ('레스토랑 건설', n_rest))
    _mark_done(pg, ['q_restaurant'])
    pg.evaluate("() => { __HA.G.cash = 3000000; __HA_M61__.unlock(2,{force:true}); __HA_M61__.unlock(3,{force:true}); __HA_M61__.unlock(4,{force:true}); }")
    pg.wait_for_timeout(250)
    bar = pg.evaluate(r"""() => { __HA.G.cash = 3000000;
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


def _rect_overlap(a, b):
    if not a or not b:
        return 0, 0
    w = min(a['right'], b['right']) - max(a['x'], b['x'])
    h = min(a['bottom'], b['bottom']) - max(a['y'], b['y'])
    return max(0, w), max(0, h)


def scenario_s5_p2(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate(FULL_SETUP_JS)
    assert_true(setup['rooms'] == ['valid'] * 4, ('S5: 1F 방 4실', setup))
    pg.wait_for_timeout(300)
    _build_all_facilities(pg)
    fs = pg.evaluate("() => { const fs = __HA_M65__.facilityState(); return { facCount: fs.facCount, unlocked: fs.unlocked, counts: __HA_M61__.integrity().counts }; }")
    print('[S5 facilities]', json.dumps(fs, ensure_ascii=False)[:300])
    assert_true(fs['facCount'] >= 5 and fs['unlocked'] == 5, ('S5: 전 시설 5종 + 5층', fs))
    pg.evaluate("() => { try { __HA.saveState(true); __HA.saveState(true); } catch(e){} }")
    pg.wait_for_timeout(200)
    slotA = pg.evaluate("() => __HA_M34__.activeSlot().id")

    # 오염 주입(활성 버퍼) → 안정 이전본 후보 존재 상태로 재로드
    pg.evaluate("(arg) => {" + HELP653_JS + r"""
      const info = corruptActiveSlot653(arg.slotA, 'stray', {});
      lockV4Writes653();
      return info;
    }""", {'slotA': slotA})
    pg.wait_for_timeout(150)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate("() => {" + HELP653_JS + r"""
      lockV4Writes653();
      try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){}
      try { if (__HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){}
      try { __HA_M49__.suppressPending(); } catch(e){}
      try { if (__HA.G.m64) { __HA.G.m64.pendingPopup = null; for (const k in (__HA.G.m64.quests || {})) __HA.G.m64.quests[k].prompted = true; } } catch(e){}
      try { const mb=document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) { const b=document.getElementById('modalClose'); if (b) b.click(); } } catch(e){}
    }""")
    pg.wait_for_timeout(250)
    st = pg.evaluate(READ_STATE_JS)
    ci = (st['corruption'] or {})
    print('[S5 restore]', json.dumps({'corrupt': (st['audit'] or {}).get('corrupt'), 'priorGood': bool(ci.get('priorGood')), 'chip': st['chip']}, ensure_ascii=False)[:300])
    assert_true((st['audit'] or {}).get('corrupt') is True and ci.get('priorGood') is not None, ('S5: 오염 + 검증된 후보 존재', st['audit'], ci.get('priorGood')))

    # (1) 한글 가구명 — 실제 오염(층 소속 불일치 hint)에 SK 코드·bed 코드 대신 한글명 노출
    nm = pg.evaluate(r"""() => {
      const M = __HA_M61__.__M;
      /* 1F 침대 hintFloor=4, 5F 스카이라운지 가구(SK*) hintFloor=0 으로 층 소속 불일치 이슈 생성 */
      const f0 = M.floors[0], f4 = M.floors[4];
      let bedItem = null, skItem = null;
      for (const it of f0.instances) { const d = __HA.ITEM_BY_ID[it.itemId]; if (!bedItem && d && d.zoneTags && d.zoneTags.indexOf('bed') !== -1) { bedItem = it; it.hintFloor = 4; } }
      for (const it of f4.instances) { if (String(it.itemId).indexOf('SK') === 0) { skItem = it; it.hintFloor = 0; break; } }
      const a = __HA_M61__.auditNow();
      const iss = (a.issues || []).map(x => x.text || '');
      return { corrupt: a.corrupt, summary: a.summary, iss: iss.slice(0, 6), bed: bedItem ? { id: bedItem.itemId, name: __HA.ITEM_BY_ID[bedItem.itemId].name } : null, sk: skItem ? { id: skItem.itemId, name: __HA.ITEM_BY_ID[skItem.itemId].name } : null };
    }""")
    print('[S5 names]', json.dumps(nm, ensure_ascii=False)[:700])
    assert_true(nm['corrupt'] is True and (nm['summary'] or {}).get('floorMismatch', 0) >= 1, ('S5: 층 소속 불일치 감사 이슈', nm['summary']))
    assert_true(nm['bed'] and nm['sk'], ('S5: 1F 침대·5F SK 가구 확보', nm['bed'], nm['sk']))
    assert_true(any(nm['bed']['name'] in x for x in nm['iss']), ('S5: 감사 이슈 텍스트에 침대 한글명', nm['bed'], nm['iss']))
    assert_true(any(nm['sk']['name'] in x for x in nm['iss']), ('S5: 감사 이슈 텍스트에 SK 가구 한글명', nm['sk'], nm['iss']))
    assert_true(not any((nm['bed']['id'] in x) or (nm['sk']['id'] in x) for x in nm['iss']), ('S5: 감사 이슈 텍스트에 내부 코드 노출 0', nm['iss']))

    # (2) 점검 패널 카드 + 겹침 0px + 재렌더 버튼 안정
    pg.evaluate("() => { try { __HA_M61__.switchFloor(0, {force:true}); const M = __HA_M61__.__M; const z = M.floors[0].zones.find(z => z.type === 'room'); selected = { kind: 'zone', id: z.id }; inspectorOpen = true; const ip = document.getElementById('inspectPanel'); if (ip) ip.classList.add('show'); updateInspector(); __HA_M651__.refilterAuditUI(); __HA_M651__.syncGeometry(); } catch(e){} }")
    pg.wait_for_timeout(500)
    geo = pg.evaluate(r"""() => {
      const card = document.getElementById('m652AuditCard');
      const cardTxt = card ? (card.textContent || '').split(/\s+/).join(' ').trim() : null;
      const chip = document.getElementById('m652AuditChip'); const dock = document.querySelector('.dock');
      const cr = chip ? chip.getBoundingClientRect() : null; const dr = dock ? dock.getBoundingClientRect() : null;
      const ip = document.getElementById('inspectPanel'); const head = ip ? (ip.querySelector('.ip-head') || ip) : null;
      const gc = document.getElementById('m62GoalChip');
      const hr = head ? head.getBoundingClientRect() : null; const gr = gc ? gc.getBoundingClientRect() : null;
      const gcVis = gc ? (getComputedStyle(gc).display !== 'none' && gr.width > 0 && gr.height > 0) : false;
      const btn = document.getElementById('m652RestoreBtn');
      const btnInBody = !!(btn && btn.closest('#inspectBody'));
      const holder = document.getElementById('m653AuditCardHolder');
      return { cardTxt: cardTxt, chipRect: cr ? { x: cr.left, y: cr.top, w: cr.width, h: cr.height, bottom: cr.bottom, right: cr.right } : null,
        dockRect: dr ? { x: dr.left, y: dr.top, w: dr.width, h: dr.height, bottom: dr.bottom, right: dr.right } : null,
        headRect: hr ? { x: hr.left, y: hr.top, w: hr.width, h: hr.height, bottom: hr.bottom, right: hr.right } : null,
        gcVisible: gcVis, gcRect: gcVis ? { x: gr.left, y: gr.top, w: gr.width, h: gr.height, bottom: gr.bottom, right: gr.right } : null,
        bodyClass: document.body.className, btn: !!btn, btnInBody: btnInBody, holderInPanel: !!(holder && holder.parentNode === ip), hasExport: !!document.getElementById('m653ExportBtn') };
    }""")
    print('[S5 geo]', json.dumps({k: geo[k] for k in ('gcVisible', 'bodyClass', 'btn', 'btnInBody', 'holderInPanel', 'hasExport')}, ensure_ascii=False))
    assert_true(geo['cardTxt'] and nm['bed']['name'] in geo['cardTxt'] and nm['sk']['name'] in geo['cardTxt'], ('S5: 점검 카드에 한글 가구명 노출', nm['bed']['name'], nm['sk']['name'], (geo['cardTxt'] or '')[:300]))
    assert_true((nm['bed']['id'] not in (geo['cardTxt'] or '')) and (nm['sk']['id'] not in (geo['cardTxt'] or '')), ('S5: 점검 카드에 내부 코드(SKxx/bed_xxx) 미노출', (geo['cardTxt'] or '')[:300]))
    # 칩 ↔ 하단 도크 겹침 0
    cw, ch = _rect_overlap(geo['chipRect'], geo['dockRect'])
    print('[S5 overlap chip/dock]', cw, ch, geo['chipRect'], geo['dockRect'])
    assert_true(geo['chipRect'] and geo['dockRect'] and (cw * ch) <= 0.01 and ch <= 0.01, ('S5: 상시 칩 ↔ 하단 도크 겹침 0px', cw, ch, geo['chipRect'], geo['dockRect']))
    assert_true(geo['chipRect']['bottom'] <= geo['dockRect']['y'] + 0.01, ('S5: 칩이 도크 위에 위치', geo['chipRect']['bottom'], geo['dockRect']['y']))
    # 점검 패널 제목 ↔ 퀘스트 알약 겹침 0 (알약은 패널 열림 중 겹치면 숨김)
    gw, gh = _rect_overlap(geo['headRect'], geo['gcRect']) if geo['gcVisible'] else (0, 0)
    print('[S5 overlap head/goal]', gw, gh, 'gcVisible', geo['gcVisible'])
    assert_true((gw * gh) <= 0.01 and (gw <= 0.01 or gh <= 0.01), ('S5: 점검 패널 제목 ↔ 퀘스트 알약 겹침 0px', gw, gh, geo['gcVisible'], geo['headRect'], geo['gcRect']))
    assert_true(geo['btn'] and geo['holderInPanel'] and not geo['btnInBody'], ('S5: 복원 버튼은 안정 컨테이너(#inspectPanel 직속) 안', geo['btnInBody'], geo['holderInPanel']))
    assert_true(geo['hasExport'], ('S5: JSON 내보내기 버튼 존재',))
    # 재렌더에도 버튼 DOM 노드 유지(갈리지 않음) 확인
    stable = pg.evaluate(r"""() => {
      const b0 = document.getElementById('m652RestoreBtn');
      if (!b0) return { ok: false };
      b0.__m653mark = 'same-node';
      for (let i = 0; i < 4; i++) { try { updateInspector(); } catch(e){} }
      const b1 = document.getElementById('m652RestoreBtn');
      return { ok: !!b1 && b1 === b0 && b1.__m653mark === 'same-node', same: b1 === b0 };
    }""")
    print('[S5 stable]', json.dumps(stable, ensure_ascii=False))
    assert_true(stable.get('ok') is True, ('S5: 재렌더 중 복원 버튼 DOM 노드 유지(이벤트 위임·안정 컨테이너)', stable))
    # 재렌더 후 클릭 → 확인 모달 정상 열림
    suppress_quests(pg)
    pg.click('#m652RestoreBtn')
    pg.wait_for_timeout(300)
    opened = pg.evaluate("() => ({ show: document.getElementById('modalBg').classList.contains('show'), confirm: !!document.getElementById('m653RestoreConfirmBtn') })")
    print('[S5 click after rerender]', json.dumps(opened, ensure_ascii=False))
    assert_true(opened['show'] and opened['confirm'], ('S5: 재렌더 후 복원 버튼 클릭 → 확인 모달 정상', opened))
    pg.click('#m653RestoreCancel')
    pg.wait_for_timeout(200)

    # (3) 평점 자동 상향 드리프트 차단 — 감사 경고 활성 상태
    dr = pg.evaluate(r"""() => {
      const G = __HA.G; G.rep.clean = 60; G.rep.kind = 60; G.rep.wait = 60; G.rep.price = 50; G.rep.grade = 50;
      __HA_M651__.resetStats();
      const guard = __HA_M651__.driftGuard();
      for (let i = 0; i < 6; i++) { __HA_M651__.driftTick(); }
      const d = __HA_M651__.driftState();
      return { guard: guard, stats: d.stats, rep: { clean: G.rep.clean, kind: G.rep.kind, wait: G.rep.wait, price: G.rep.price, grade: G.rep.grade }, blocked: d.lastDriftBlocked };
    }""")
    print('[S5 drift blocked]', json.dumps(dr, ensure_ascii=False)[:500])
    assert_true(dr['guard'] and dr['guard'].get('blocked') is True, ('S5: 감사 경고 상태 드리프트 가드 활성', dr['guard']))
    assert_true(dr['stats']['ratingDrift'] == 0 and dr['stats']['ratingDriftBlocked'] >= 6, ('S5: 감사 경고 중 자동 상향 드리프트 0 · 차단 6회', dr['stats']))
    assert_true(dr['rep'] == {'clean': 60, 'kind': 60, 'wait': 60, 'price': 50, 'grade': 50}, ('S5: 평점 값 상향 변동 0', dr['rep']))
    assert_true(dr['blocked'] and dr['blocked'].get('reason') in ('audit_corrupt', 'ghost_zone', 'missing_required', 'no_valid_room'), ('S5: 차단 사유 기록', dr['blocked']))

    # (4) 정상(clean) 상태에서는 드리프트 정상 동작 확인용 — 힌트 되돌리고 감사 clean → 드리프트 1회 발생
    dr2 = pg.evaluate(r"""() => {
      const M = __HA_M61__.__M;
      for (let f = 0; f < 5; f++) for (const it of M.floors[f].instances) { try { delete it.hintFloor; } catch(e){} }
      /* 재로드 전 오염 stray 항목이 남아 있을 수 있어 제거 후 감사 */
      for (let f = 0; f < 5; f++) M.floors[f].instances = M.floors[f].instances.filter(it => String(it.uid).indexOf('amb653_x_') !== 0);
      const a = __HA_M61__.auditNow();
      const G = __HA.G; G.rep.clean = 60; G.rep.kind = 60; G.rep.wait = 60; G.rep.price = 50; G.rep.grade = 50;
      __HA_M651__.resetStats();
      const guard = __HA_M651__.driftGuard();
      for (let i = 0; i < 6; i++) { __HA_M651__.driftTick(); }
      const d = __HA_M651__.driftState();
      return { corrupt: a.corrupt, guard: guard, stats: d.stats, rep: { clean: Math.round(G.rep.clean * 100) / 100, kind: Math.round(G.rep.kind * 100) / 100, wait: Math.round(G.rep.wait * 100) / 100, price: Math.round(G.rep.price * 100) / 100, grade: Math.round(G.rep.grade * 100) / 100 } };
    }""")
    print('[S5 drift clean]', json.dumps(dr2, ensure_ascii=False)[:500])
    assert_true(dr2['corrupt'] is False and dr2['guard'].get('blocked') is False and dr2['stats']['ratingDrift'] >= 1, ('S5: clean 상태에서는 드리프트 정상 동작', dr2))
    assert_true(dr2['rep']['clean'] > 60, ('S5: clean 상태 평점 상향', dr2['rep']))

    # 스크린샷: 점검 패널 카드(한글 가구명) + 칩/도크·패널/알약 겹침 0 (오염 UI 재렌더)
    pg.evaluate("""() => { try {
      const M = __HA_M61__.__M;
      for (const it of M.floors[0].instances) { const d = __HA.ITEM_BY_ID[it.itemId]; if (d && d.zoneTags && d.zoneTags.indexOf('bed') !== -1) { it.hintFloor = 4; break; } }
      for (const it of M.floors[4].instances) { if (String(it.itemId).indexOf('SK') === 0) { it.hintFloor = 0; break; } }
      __HA_M61__.auditNow(); __HA_M651__.refilterAuditUI();
      const z = M.floors[4].zones.find(z => z.type === 'skylounge') || M.floors[4].zones.find(z => z.type === 'room') || M.floors[4].zones[0];
      __HA_M61__.switchFloor(4, {force:true});
      selected = { kind: 'zone', id: z.id }; inspectorOpen = true;
      document.getElementById('inspectPanel').classList.add('show'); updateInspector(); __HA_M651__.refilterAuditUI(); __HA_M651__.syncGeometry();
      try { __HA_VIEW3D__.centerOnTile(5, 3); __HA_VIEW3D__.setCam({ ppuT: 78, snap: true }); } catch(e0){}
    } catch(e){} }""")
    pg.wait_for_timeout(500)
    p_shot = SHOTS / '_m653_s5_card.png'
    pg.screenshot(path=str(p_shot))
    geom2 = pg.evaluate(r"""() => {
      const chip = document.getElementById('m652AuditChip'); const dock = document.querySelector('.dock');
      const cr = chip ? chip.getBoundingClientRect() : null; const dr = dock ? dock.getBoundingClientRect() : null;
      const ip = document.getElementById('inspectPanel'); const head = ip ? (ip.querySelector('.ip-head') || ip) : null;
      const gc = document.getElementById('m62GoalChip');
      const hr = head ? head.getBoundingClientRect() : null;
      const gcVis = gc ? (getComputedStyle(gc).display !== 'none' && gc.getBoundingClientRect().width > 0) : false;
      const gr = gcVis ? gc.getBoundingClientRect() : null;
      return { chip: cr ? { x: cr.left, y: cr.top, w: cr.width, h: cr.height, bottom: cr.bottom, right: cr.right } : null,
        dock: dr ? { x: dr.left, y: dr.top, w: dr.width, h: dr.height, bottom: dr.bottom, right: dr.right } : null,
        head: hr ? { x: hr.left, y: hr.top, w: hr.width, h: hr.height, bottom: hr.bottom, right: hr.right } : null,
        gcVis: gcVis, gc: gr ? { x: gr.left, y: gr.top, w: gr.width, h: gr.height, bottom: gr.bottom, right: gr.right } : null,
        card: (function(){ const c = document.getElementById('m652AuditCard'); return c ? (c.textContent || '').split(/\s+/).join(' ').trim() : null; })() };
    }""")
    cw2, ch2 = _rect_overlap(geom2['chip'], geom2['dock'])
    gw2, gh2 = _rect_overlap(geom2['head'], geom2['gc']) if geom2['gcVis'] else (0, 0)
    print('[S5 shot geo]', cw2, ch2, gw2, gh2, 'gcVis', geom2['gcVis'])
    assert_true(ch2 <= 0.01 and (cw2 * ch2) <= 0.01 and (gw2 * gh2) <= 0.01 and (gw2 <= 0.01 or gh2 <= 0.01), ('S5: 스크린샷 시점에도 겹침 0px', cw2, ch2, gw2, gh2, geom2['gcVis']))
    assert_true(geom2['card'] and nm['sk']['name'] in geom2['card'], ('S5: 스크린샷 카드에 한글 가구명', (geom2['card'] or '')[:200]))
    compose([str(p_shot)], 'M6.5.5 P2 마감 — 한글 가구명 · 칩↔도크 0px · 패널 제목↔퀘스트 알약 0px · 복원 버튼 안정',
            '점검 카드 SK/bed 코드 → 한글 가구명 · 감사 경고 중 평점 자동 상향 0 · 재렌더에도 복원 버튼 유지(이벤트 위임)',
            ['점검 패널 카드 + 상시 칩(하단 도크 위) — 퀘스트 알약은 패널 열림 중 숨김'],
            'tests/m653_slot_isolation_qa.py S5', str(SHOTS / '_m653_s5_card_composed.png'))
    assert_true(len(errs) == 0, ('S5 errs', errs[:4]))
    report['S5'] = {'names': {'bed': nm['bed'], 'sk': nm['sk'], 'issues': nm['iss'][:4]},
                    'geometry': {'chipDockOverlap': [cw, ch], 'headGoalOverlap': [gw, gh], 'goalHiddenWhilePanelOpen': not geo['gcVisible'], 'chipDockOverlapShot': [cw2, ch2], 'headGoalOverlapShot': [gw2, gh2]},
                    'stableButton': stable, 'clickAfterRerender': opened,
                    'driftBlocked': {'guard': dr['guard'], 'stats': dr['stats'], 'rep': dr['rep'], 'lastBlocked': dr['blocked']},
                    'driftClean': {'guard': dr2['guard'], 'stats': dr2['stats'], 'rep': dr2['rep']}, 'shot': 'm653_immutable_backup_and_names.png'}
    ctx.close()

    # (5) 유효 객실 0 (clean 상태) → no_valid_room 차단 별도 확인
    ctx2, pg2, errs2 = boot(b, URL)
    r0 = pg2.evaluate(r"""() => {
      const M = __HA_M61__.__M;
      for (const fl of M.floors) { fl.zones = []; fl.instances = []; }
      const a = __HA_M61__.auditNow();
      const G = __HA.G; G.rep.clean = 60; G.rep.kind = 60; G.rep.wait = 60; G.rep.price = 50; G.rep.grade = 50;
      __HA_M651__.resetStats();
      const g = __HA_M651__.driftGuard();
      for (let i = 0; i < 4; i++) __HA_M651__.driftTick();
      const d = __HA_M651__.driftState();
      return { corrupt: a.corrupt, guard: g, stats: d.stats, rep: { clean: G.rep.clean, kind: G.rep.kind } };
    }""")
    print('[S5 no room]', json.dumps(r0, ensure_ascii=False)[:400])
    assert_true(r0['corrupt'] is False and r0['guard'].get('blocked') is True and r0['guard'].get('reason') == 'no_valid_room', ('S5: 유효 객실 0 → 드리프트 차단(no_valid_room)', r0['guard'], r0['corrupt']))
    assert_true(r0['stats']['ratingDrift'] == 0 and r0['stats']['ratingDriftBlocked'] >= 4, ('S5: 유효 객실 0 드리프트 0', r0['stats']))
    report['S5']['noValidRoom'] = {'guard': r0['guard'], 'stats': r0['stats'], 'corrupt': r0['corrupt']}
    assert_true(len(errs2) == 0, ('S5b errs', errs2[:4]))
    ctx2.close()


def main():
    print(f'[{BUILD} QA]')
    report = {'build': BUILD}
    SHOTS.mkdir(parents=True, exist_ok=True)
    only = [a for a in sys.argv[1:] if a.upper().startswith('S')]
    only = [o.upper() for o in only] or ['S0', 'S1', 'S2', 'S3', 'S4', 'S5']
    if 'S0' in only:
        scenario_s0_static(report)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    print('[URL]', URL)
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        if 'S1' in only:
            scenario_s1_cross_slot_blocked(b, URL, report)
        if 'S2' in only:
            scenario_s2_tamper_blocked(b, URL, report)
        if 'S3' in only:
            scenario_s3_restore_confirm(b, URL, report)
        if 'S4' in only:
            scenario_s4_immutable_backup(b, URL, report)
        if 'S5' in only:
            scenario_s5_p2(b, URL, report)
        b.close()
    srv.shutdown()
    if len(only) == 6:
        (DATA / 'm653_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print('\n[ALL PASS]', BUILD, 'QA —', ','.join(only), 'report:', DATA / 'm653_report.json')


if __name__ == '__main__':
    main()
