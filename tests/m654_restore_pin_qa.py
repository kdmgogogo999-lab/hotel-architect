#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.5.6 QA — 「나홀로 호텔 키우기」 P0 복원 후보 핀 고정(ha_m654_restore_candidate_<slotId>) · 자동저장 보호 · pre_restore fail-closed · P2 export 클립보드 Promise
  S0  정적 검사 (BUILD=M6.5.6 · 핀/가드/fail-closed/export 토큰 · 문서·노트)
  S1  [P0 · 뮤즈 #556 · GPT #557] 핵심 재현: 오염 최신 버퍼 + 정상 이전 버퍼 → 30초 대기(자동저장 반복 트리거) → 실제 reload
      → UI 점검 패널·확인 모달 → [복원 실행] → 복원 성공(에러 토스트 0) · pre_restore 실생성 · counts 정확 복원 · 칩 제거 · 체크인 재개
      → 양쪽(A/B) 버퍼 재저장·재로드 후 정상 영업 유지 · 스크린샷 m654_restore_pin_success.png
  S2  [P0] 모달 표시 중 후보 변조/부재: 핀 변조 → [복원 실행] 거부(reverify_*) + UI 문구 갱신·버튼 숨김, 재오픈 전 재스캔,
      핀 저장 실패(fail-closed): 핀 쓰기 차단 → priorGood null · 보호 중 안내 · 정상 버퍼 덮어쓰기 0
  S3  [P0] 타 슬롯 정상본 · checksum 변조 · slotId 불일치 · 미래 revision → 핀 키 절대 미생성(ha_m654_restore_candidate_*) · priorGood null
  S4  [P0] immutable 최초 백업(ha_m653_first_backup_<slotId>) 문자열·firstBackupAt 완전 불변 (오염 로드·30초·reload·복원 전/후)
  S5  복원 후 취소·재오염·다중 슬롯 전환 · pre_restore 쓰기 실패(setItem throw) 시 복원 중단(fail-closed) · P2 export 클립보드 Promise 정확 안내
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
PIN_PREFIX = 'ha_m654_restore_candidate_'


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
HELP654_JS = r"""
  function hash654(s){ let h=2166136261; for(let i=0;i<s.length;i++){ h^=s.charCodeAt(i); h=(h*16777619)>>>0; } return h.toString(16); }
  function idx654(){ return JSON.parse(localStorage.getItem('ha_v4_index') || 'null'); }
  function slotOf654(id){ const idx = idx654(); return (idx && idx.slots) ? idx.slots.find(x => x.id === id) : null; }
  function writeRec654(slotId, buf, rec){ localStorage.setItem('ha_v4_slot_' + slotId + '_' + buf, JSON.stringify(rec)); }
  function readRec654(slotId, buf){ try { return JSON.parse(localStorage.getItem('ha_v4_slot_' + slotId + '_' + buf) || 'null'); } catch(e){ return null; } }
  function touchIdx654(slotId, rev, savedAt, buf){ const idx = idx654(); const s = idx.slots.find(x => x.id === slotId); s.revision = rev; s.updatedAt = savedAt; s.buf = buf; localStorage.setItem('ha_v4_index', JSON.stringify(idx)); }
  function makeRec654(slotId, rev, savedAt, snap, opt){ opt = opt || {};
    const body = JSON.stringify(snap);
    return { schema: 4, slotId: (opt.recSlotId !== undefined ? opt.recSlotId : slotId), revision: rev, savedAt: savedAt, state: body, checksum: (opt.checksum !== undefined ? opt.checksum : hash654(body)) };
  }
  function corruptSnap654(kind, extra){
    const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
    if (kind === 'stray') {
      const bedId = Object.keys(__HA.ITEM_BY_ID).find(k => (__HA.ITEM_BY_ID[k].zoneTags || []).indexOf('bed') !== -1);
      const it = { uid: 'amb654_x_' + Math.floor(Math.random()*1e6), itemId: bedId, x: 20, y: 12, rot: 0, state: 'ready', paidPrice: 60, paidTxId: 'tx_amb654', paidCost: 60, source: 'paid', reserved: [], progress: 1, broken: 0 };
      snap.m61.floors[3].instances.push(it);
      if (extra && extra.cash) snap.cash = (snap.cash || 0) + extra.cash;
      return { snap: snap, uid: it.uid };
    }
    return { snap: snap };
  }
  function corruptActiveSlot654(slotId, kind, opt){ opt = opt || {};
    const slot = slotOf654(slotId);
    const curBuf = (slot.buf === 'A' || slot.buf === 'B') ? slot.buf : 'A';
    const rev = (slot.revision || 0) + 1;
    const now = Date.now();
    const c = corruptSnap654(kind, opt.extra);
    if (opt.mutate) { try { opt.mutate(c.snap); } catch(e){} }
    const rec = makeRec654(slotId, rev, now, c.snap, opt.recOpt || {});
    writeRec654(slotId, curBuf, rec);
    if (opt.both) writeRec654(slotId, curBuf === 'A' ? 'B' : 'A', makeRec654(slotId, rev, now, c.snap, opt.recOpt || {}));
    if (opt.writeOther) writeRec654(slotId, curBuf === 'A' ? 'B' : 'A', opt.writeOther);
    touchIdx654(slotId, rev, now, curBuf);
    return { buf: curBuf, rev: rev, savedAt: now, uid: c.uid || null };
  }
  function lockV4Writes654(){
    try {
      if (Storage.prototype.setItem && Storage.prototype.setItem.__m654Lock) return true;
      const _orig = Storage.prototype.setItem;
      Storage.prototype.__m654OrigSet = _orig;
      const w = function(k, v){ const ks = String(k); if (ks.indexOf('ha_v4_') === 0) return; return _orig.call(this, k, v); };
      w.__m654Lock = true;
      Storage.prototype.setItem = w;
      return true;
    } catch(e){ return false; }
  }
  function unlockV4Writes654(){
    try { if (Storage.prototype.__m654OrigSet) { Storage.prototype.setItem = Storage.prototype.__m654OrigSet; return true; } return false; } catch(e){ return false; }
  }
  function pinKeys654(){
    const o = [];
    try { for (let i=0;i<localStorage.length;i++){ const k=localStorage.key(i); if (k && k.indexOf('ha_m654_restore_candidate_') === 0) o.push(k); } } catch(e){}
    return o;
  }
"""

ENTER_JS = r"""() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} try { if (__HA.G.m64) { __HA.G.m64.pendingPopup = null; for (const k in (__HA.G.m64.quests || {})) __HA.G.m64.quests[k].prompted = true; } } catch(e){} try { const mb=document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) { const b=document.getElementById('modalClose'); if (b) b.click(); } } catch(e){} }"""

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
  return { cor: cor && cor.zone ? cor.zone.status : null, rooms, r5: r5 && r5.zone ? r5.zone.status : null, slotId: a.id, name: a.name, counts: __HA_M61__.integrity().counts, buf: a.buf, revision: a.revision };
}
"""

READ_STATE_JS = r"""
() => {
  const M = __HA_M61__.__M; const fl = M.floors;
  let ci = null; try { ci = __HA_M61__.corruptionInfo(); } catch(e){}
  let pin = null; try { pin = __HA_M61__.restoreCandidate(); } catch(e){}
  let pre = null; try { const p = __HA_M61__.preRestore(); pre = p ? { at: p.at || null, slotId: p.slotId || null, hasState: typeof p.state === 'string' && p.state.length > 0, stateLen: (p.state || '').length, checksum: p.checksum || null } : null; } catch(e){}
  const keys = {}; try { for (let i=0;i<localStorage.length;i++){ const k=localStorage.key(i); if (k && (k.indexOf('ha_m654_')===0 || k.indexOf('ha_m653_')===0 || k.indexOf('ha_m651_corrupt_backup')===0)) keys[k]=(localStorage.getItem(k)||'').length; } } catch(e){}
  let first = null; try { const f = __HA_M61__.readBackup(); first = f ? { firstBackupAt: f.firstBackupAt || null, slotId: f.slotId || null, at: f.at || null } : null; } catch(e){}
  return { counts: fl.map(x => x.instances.length), corrupt: !!(__HA_M61__.audit() || {}).corrupt,
    audit: __HA_M61__.audit(), integrity: __HA_M61__.integrity(), corruption: ci,
    pin: pin ? { key: pin.key, slotId: pin.slotId, buf: pin.buf, revision: pin.revision, savedAt: pin.savedAt, checksum: pin.checksum, stateLen: (pin.state || '').length, pinnedAt: pin.pinnedAt } : null,
    pinKeys: pinKeys654, preRestore: pre, firstBackup: first, keys: keys,
    slotId: (function(){ try { return __HA_M34__.activeSlot().id; } catch(e){ return null; } })(),
    slotName: (function(){ try { return __HA_M34__.activeSlot().name; } catch(e){ return null; } })(),
    toast: (document.getElementById('toast') || {}).textContent || '',
    chip: (function(){ const c=document.getElementById('m652AuditChip'); return c ? (c.textContent||'').split(/\s+/).join(' ').trim() : null; })(),
    card: (function(){ const c=document.getElementById('m652AuditCard'); return c ? (c.textContent||'').split(/\s+/).join(' ').trim() : null; })(),
    hasRestoreBtn: !!document.getElementById('m652RestoreBtn'),
    errs: (window.__HA_DIAG__ && __HA_DIAG__.errors) ? __HA_DIAG__.errors.slice(0, 5) : [] };
}
""".replace('pinKeys: pinKeys654', 'pinKeys: (function(){ const o=[]; try { for (let i=0;i<localStorage.length;i++){ const k=localStorage.key(i); if (k && k.indexOf("ha_m654_restore_candidate_")===0) o.push(k); } } catch(e){} return o; })()')


def install_toast_observer(pg):
    pg.evaluate("""() => {
      if (window.__m654ToastObs) return;
      window.__m654Toasts = [];
      const el = document.getElementById('toast');
      if (!el) return;
      window.__m654ToastObs = new MutationObserver(function(){
        const t = (el.textContent || '').trim();
        if (t && window.__m654Toasts[window.__m654Toasts.length - 1] !== t) { window.__m654Toasts.push(t); if (window.__m654Toasts.length > 30) window.__m654Toasts.shift(); }
      });
      window.__m654ToastObs.observe(el, { childList: true, characterData: true, subtree: true, attributes: true });
    }""")


def clear_toasts(pg):
    pg.evaluate("() => { window.__m654Toasts = []; }")


def get_toasts(pg):
    return pg.evaluate("() => (window.__m654Toasts || []).slice()")


def open_inspect_panel(pg):
    pg.evaluate("() => { try { __HA_M61__.switchFloor(0, {force:true}); const M = __HA_M61__.__M; const z = M.floors[0].zones.find(z => z.type === 'room') || M.floors[0].zones[0]; selected = { kind: 'zone', id: z.id }; inspectorOpen = true; const ip = document.getElementById('inspectPanel'); if (ip) ip.classList.add('show'); updateInspector(); __HA_M651__.refilterAuditUI(); } catch(e){} }")
    pg.wait_for_timeout(350)


def read_modal(pg):
    return pg.evaluate(r"""() => {
      const mb = document.getElementById('modalBg');
      const box = document.getElementById('m653Confirm');
      const body = ((document.getElementById('modalBody') || {}).innerText || '').split(/\s+/).join(' ').trim();
      const btnC = document.getElementById('m653RestoreCancel');
      const btnO = document.getElementById('m653RestoreConfirmBtn');
      return { show: !!(mb && mb.classList.contains('show')), hasBox: !!box, title: (document.getElementById('modalTitle') || {}).textContent || '',
        body: body, cancel: btnC ? (btnC.textContent || '').trim() : null, confirm: btnO ? (btnO.textContent || '').trim() : null };
    }""")


def buffers_of(pg, slot):
    return pg.evaluate("(arg) => { const o={}; for (const bf of ['A','B']) o[bf]=localStorage.getItem('ha_v4_slot_'+arg.slot+'_'+bf); o.idx=localStorage.getItem('ha_v4_index'); o.pin=localStorage.getItem('ha_m654_restore_candidate_'+arg.slot); o.first=localStorage.getItem('ha_m653_first_backup_'+arg.slot); return o; }", {'slot': slot})


# =============================================================================
# S0 — 정적 검사
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    m651 = (PARTS / 'm651_fixes.js').read_text(encoding='utf-8')
    m61 = (PARTS / 'm61_floors.js').read_text(encoding='utf-8')
    m34 = (PARTS / 'm34_extras.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_5_4_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in html,
        'pin_tokens': all(s in m61 for s in ['ha_m654_restore_candidate_', 'M654_PIN_PREFIX', 'm654PinCandidate', 'm654ReadPin', 'm653VerifyV4Record', 'pin_readback_mismatch', 'pin_write_fail', 'rescanPriorGood', 'restoreCandidate', 'm654AutosaveGuard', 'corrupt_candidate_protected', 'corrupt_buffer_protected', 'pre_restore_failed', 'lastPreRestoreFail']),
        'guard_in_save': 'm654AutosaveGuard()' in m34 and 'autosaveBlocked' in m34,
        'pre_restore_fail_closed': all(s in m61 for s in ['pre_restore_verify_fail', "reason: 'pre_restore_failed'", 'localStorage.getItem(preKey)']),
        'ui_tokens': all(s in m651 for s in ['m653OpenRestoreConfirm', 'rescanPriorGood', '복원 후보를 저장하지 못했어요', 'pinError', 'pre_restore_failed', '현재 상태를 백업하지 못해 복원을 멈췄어요', 'clipboardState', 'lastExport', '후보 고정됨']),
        'export_promise_tokens': all(s in m651 for s in ['typeof p.then === \'function\'', 'function (err)', 'clipboardState', '클립보드 복사 불가', '복사·내보내지 못했어요']),
        'html_tokens': all(s in html for s in ['ha_m654_restore_candidate_', 'm654AutosaveGuard', 'pre_restore_failed', 'clipboardState']),
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m654_restore_pin_qa.py' in readme and '나홀로 호텔 키우기' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m654_restore_pin_qa.py' in roadmap,
        'docs_notes': len(notes) > 500 and 'M6.5.6' in notes and 'tests/m654_restore_pin_qa.py' in notes,
        'readme_clean': ('@gmail' not in readme) and ('user_saved_values' not in readme),
    }
    bad = [k for k, v in chk.items() if not v]
    print('[S0]', json.dumps(chk, ensure_ascii=False))
    assert_true(not bad, ('S0 정적 검사 실패', bad))
    report['S0'] = chk


# =============================================================================
# S1 — 핵심 재현 (뮤즈 #556 · GPT #557): 30초 대기 + reload 후 UI 복원
# =============================================================================
def scenario_s1_core_repro(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("() => { __HA_M34__.renameSlot('뮤즈 검수 호텔'); }")
    setup = pg.evaluate(SETUP_A_JS)
    slotA = setup['slotId']
    base_counts = setup['counts']
    print('[S1 setup]', json.dumps({'slotA': slotA, 'counts': base_counts}, ensure_ascii=False))
    assert_true(setup['rooms'] == ['valid'] * 4 and setup['r5'] == 'valid', ('S1: 준비', setup))

    # 활성 버퍼만 오염(stray) — 반대 버퍼에 정상 이전본 유지 · 주입 직후 v4 쓰기 잠금(주입 보존용) 후 reload
    inj = pg.evaluate("(arg) => {" + HELP654_JS + r"""
      const info = corruptActiveSlot654(arg.slotA, 'stray', {});
      lockV4Writes654();
      return info;
    }""", {'slotA': slotA})
    print('[S1 inject]', json.dumps(inj, ensure_ascii=False))
    pg.wait_for_timeout(120)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)   # 실제 이어하기(enterGame) → 즉시 saveState(true) 포함
    pg.wait_for_timeout(300)

    st0 = pg.evaluate(READ_STATE_JS)
    ci0 = st0['corruption'] or {}
    pin0 = st0['pin']
    print('[S1 after load]', json.dumps({'corrupt': st0['corrupt'], 'counts': st0['counts'], 'priorGood': ci0.get('priorGood'), 'pin': pin0, 'keys': list((st0['keys'] or {}).keys()), 'autosaveBlocked': (st0['integrity'] or {}).get('autosaveBlocked')}, ensure_ascii=False)[:1400])
    assert_true(st0['slotId'] == slotA and st0['slotName'] == '뮤즈 검수 호텔', ('S1: 활성 슬롯', st0['slotId'], st0['slotName']))
    assert_true(st0['corrupt'] is True, ('S1: 오염 감지', st0['audit']))
    assert_true(ci0.get('priorGood') is not None, ('S1: priorGood 노출', ci0))
    pgd0 = ci0['priorGood']
    assert_true(pgd0.get('pinned') is True and pgd0.get('slotId') == slotA and pgd0.get('buf') in ('A', 'B'), ('S1: 핀 고정 후보', pgd0))
    assert_true(st0['counts'] != base_counts, ('S1: 오염 상태에서 counts 증가(stray)', base_counts, st0['counts']))
    # 핀 키 실생성 + 전체 레코드 보존 확인
    assert_true((PIN_PREFIX + slotA) in (st0['keys'] or {}), ('S1: 핀 키 생성', list((st0['keys'] or {}).keys())))
    assert_true(pin0 and pin0['slotId'] == slotA and pin0['checksum'] and pin0['stateLen'] > 1000 and pin0['revision'] >= 1 and pin0['savedAt'] > 0, ('S1: 핀 레코드 전체(checksum·slotId·revision·savedAt·state)', pin0))
    assert_true((st0['integrity'] or {}).get('autosaveBlocked', 0) >= 1, ('S1: enterGame 직후 저장 차단(autosaveBlocked >= 1)', (st0['integrity'] or {}).get('autosaveBlocked')))
    assert_true(st0['chip'] and '가구 점검 필요' in st0['chip'], ('S1: 점검 칩 노출', st0['chip']))

    # 30초 대기 — 자동저장 여러 차례 트리거 유도(강제 저장 포함)
    before = buffers_of(pg, slotA)
    fb_before = pg.evaluate("(arg) => { const r = localStorage.getItem('ha_m653_first_backup_' + arg.slotA); if (!r) return null; const o = JSON.parse(r); return { len: r.length, at: o.firstBackupAt || null, raw: r }; }", {'slotA': slotA})
    assert_true(fb_before is not None and fb_before['at'], ('S1: 최초 백업 생성', fb_before and fb_before.get('len')))
    blocked_before = (st0['integrity'] or {}).get('autosaveBlocked', 0)
    for i in range(30):
        pg.wait_for_timeout(1000)
        if i % 2 == 0:
            pg.evaluate("() => { try { __HA.saveState(false); } catch(e){} }")
        if i in (5, 15, 25):
            pg.evaluate("() => { try { __HA.saveState(true); } catch(e){} }")
    after_wait = buffers_of(pg, slotA)
    st1 = pg.evaluate(READ_STATE_JS)
    blocked_after = (st1['integrity'] or {}).get('autosaveBlocked', 0)
    print('[S1 30s]', json.dumps({'blockedBefore': blocked_before, 'blockedAfter': blocked_after,
                                   'A_same': before['A'] == after_wait['A'], 'B_same': before['B'] == after_wait['B'],
                                   'idx_same': before['idx'] == after_wait['idx'], 'pin_same': before['pin'] == after_wait['pin'],
                                   'first_same': before['first'] == after_wait['first']}, ensure_ascii=False))
    assert_true(blocked_after >= blocked_before + 8, ('S1: 30초 동안 자동저장 반복 차단', blocked_before, blocked_after))
    assert_true(before['A'] == after_wait['A'] and before['B'] == after_wait['B'], ('S1: 30초 후 양쪽 A/B 버퍼 바이트 동일(덮어쓰기 0)',))
    assert_true(before['idx'] == after_wait['idx'], ('S1: 30초 후 인덱스(revision·buf) 불변',))
    assert_true(before['pin'] == after_wait['pin'], ('S1: 30초 후 핀 고정 레코드 불변',))
    assert_true(before['first'] == after_wait['first'], ('S1: 30초 후 최초 백업 불변',))
    assert_true(st1['corrupt'] is True and (st1['corruption'] or {}).get('priorGood') is not None, ('S1: 30초 후에도 오염·후보 유지', st1['corrupt']))

    # 실제 reload (쓰기 잠금 없는 새 페이지) → 핀에서 후보 복원 확인
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(300)
    st2 = pg.evaluate(READ_STATE_JS)
    ci2 = st2['corruption'] or {}
    print('[S1 reload]', json.dumps({'corrupt': st2['corrupt'], 'counts': st2['counts'], 'priorGood': ci2.get('priorGood'),
                                     'lastScan': ci2.get('lastScan'), 'chip': st2['chip']}, ensure_ascii=False)[:1200])
    assert_true(st2['corrupt'] is True and ci2.get('priorGood') is not None, ('S1: reload 후 오염·후보 유지', st2['corrupt'], ci2.get('priorGood')))
    assert_true(ci2['priorGood'].get('pinned') is True, ('S1: reload 후 후보는 핀 고정본', ci2.get('priorGood')))
    assert_true(st2['pin'] and (PIN_PREFIX + slotA) in (st2['keys'] or {}), ('S1: reload 후 핀 키 유지', st2['pin']))
    assert_true(st2['chip'] and '가구 점검 필요' in st2['chip'], ('S1: reload 후 점검 칩', st2['chip']))

    # UI: 점검 패널 → 확인 모달
    open_inspect_panel(pg)
    card0 = pg.evaluate("() => { const c = document.getElementById('m652AuditCard'); return c ? (c.textContent || '').split(/\\s+/).join(' ').trim() : null; }")
    print('[S1 card]', (card0 or '')[:340])
    assert_true(card0 and '저장된 가구 점검' in card0 and '이전 정상 저장본' in card0, ('S1: 점검 패널 카드 + 복원 안내', (card0 or '')[:260]))
    assert_true(pg.evaluate("() => !!document.getElementById('m652RestoreBtn')"), ('S1: 복원 버튼 노출',))
    p_panel = SHOTS / '_m654_s1_panel.png'
    pg.screenshot(path=str(p_panel))

    suppress_quests(pg)
    pg.wait_for_timeout(100)
    pg.click('#m652RestoreBtn')
    pg.wait_for_timeout(350)
    modal = read_modal(pg)
    print('[S1 modal]', json.dumps({k: (modal[k] if k != 'body' else modal[k][:420]) for k in ('show', 'hasBox', 'title', 'cancel', 'confirm')}, ensure_ascii=False))
    assert_true(modal['show'] and modal['hasBox'], ('S1: 확인 모달', modal['show']))
    body_t = modal['body'] or ''
    assert_true('대상 호텔' in body_t and '뮤즈 검수 호텔' in body_t, ('S1: ① 대상 호텔', body_t[:200]))
    assert_true('슬롯 ID' in body_t and slotA in body_t, ('S1: ② 슬롯 ID', body_t[:200]))
    assert_true('백업 시각' in body_t and re.search(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}', body_t) and '게임일차' in body_t, ('S1: ③ 백업 시각·일차', body_t[:260]))
    assert_true('되돌아갈 진행' in body_t and '잔액' in body_t and '원' in body_t and '객실' in body_t and '해금 층' in body_t, ('S1: ④ 되돌아갈 진행', body_t[:260]))
    assert_true('현재 상태는 별도 백업 후 복원됩니다' in body_t and '실패 시 복원 중단' in body_t, ('S1: ⑤ 별도 백업·fail-closed 안내', body_t[:300]))
    assert_true('후보 고정됨' in body_t, ('S1: 핀 고정 후보 표시', body_t[:300]))
    assert_true(modal['cancel'] == '취소' and modal['confirm'] == '복원 실행', ('S1: [취소]/[복원 실행]', modal['cancel'], modal['confirm']))
    p_modal = SHOTS / '_m654_s1_modal.png'
    pg.screenshot(path=str(p_modal))

    # [복원 실행] — 토스트는 금방 다른 안내로 바뀔 수 있어 MutationObserver 로 수집
    install_toast_observer(pg)
    clear_toasts(pg)
    pg.click('#m653RestoreConfirmBtn')
    pg.wait_for_timeout(900)
    toasts = get_toasts(pg)
    toast_ok = any('복원했어요' in t for t in toasts)
    toast_err = any(('복원할 수 없어요' in t) or ('백업하지 못해' in t) for t in toasts)
    res = pg.evaluate(READ_STATE_JS)
    print('[S1 applied]', json.dumps({'counts': res['counts'], 'corrupt': res['corrupt'], 'chip': res['chip'], 'preRestore': res['preRestore'],
                                      'keys': list((res['keys'] or {}).keys()), 'toasts': [t[:50] for t in toasts[-4:]]}, ensure_ascii=False)[:600])
    assert_true(toast_ok, ('S1: 복원 성공 토스트', toasts[-4:]))
    assert_true(not toast_err, ('S1: 에러 토스트 0', toasts[-4:]))
    assert_true(res['corrupt'] is False, ('S1: 복원 후 감사 clean', res['audit']))
    assert_true(res['counts'] == base_counts, ('S1: 가구 counts 정상 이전본으로 정확히 복원', base_counts, res['counts']))
    assert_true(res['chip'] is None, ('S1: 감사 경고 칩 제거', res['chip']))
    assert_true(res['preRestore'] and res['preRestore'].get('hasState') and res['preRestore'].get('slotId') == slotA and res['preRestore'].get('checksum'), ('S1: ha_m653_pre_restore_<slotId> 실생성', res['preRestore']))
    assert_true((PIN_PREFIX + slotA) not in (res['keys'] or {}), ('S1: 정상 복원 후 핀 키 정리', list((res['keys'] or {}).keys())))
    assert_true((res['integrity'] or {}).get('lastRestore') and (res['integrity']['lastRestore'].get('fromPin') is True), ('S1: lastRestore fromPin 기록', (res['integrity'] or {}).get('lastRestore')))
    assert_true((res['integrity'] or {}).get('lastPreRestore') and (res['integrity']['lastPreRestore'].get('slotId') == slotA), ('S1: lastPreRestore 기록', (res['integrity'] or {}).get('lastPreRestore')))

    # 복원 직후 화면 — 달성/퀘스트 팝업 없이 칩 제거·정상 영업 HUD
    for _ in range(3):
        pg.evaluate("() => { try { if (__HA.G.m64) { __HA.G.m64.pendingPopup = null; for (const k in (__HA.G.m64.quests || {})) __HA.G.m64.quests[k].prompted = true; } } catch(e0){} try { if (typeof closeModal === 'function') closeModal(); } catch(e1){} try { const mb=document.getElementById('modalBg'); if (mb) mb.classList.remove('show'); } catch(e2){} try { const ip=document.getElementById('inspectPanel'); if (ip) ip.classList.remove('show'); } catch(e3){} try { __HA_M61__.switchFloor(0, {force:true}); } catch(e4){} }")
        pg.wait_for_timeout(300)
    p_after = SHOTS / '_m654_s1_after.png'
    pg.screenshot(path=str(p_after))

    # S4 — immutable 최초 백업 불변 (오염·30초·reload·복원 전/후)
    fb_after = pg.evaluate("(arg) => { const r = localStorage.getItem('ha_m653_first_backup_' + arg.slotA); if (!r) return null; const o = JSON.parse(r); return { len: r.length, at: o.firstBackupAt || null, raw: r }; }", {'slotA': slotA})
    assert_true(fb_after and fb_after['raw'] == fb_before['raw'] and fb_after['at'] == fb_before['at'], ('S4: 최초 백업 문자열·firstBackupAt 완전 불변', fb_before and fb_before['at'], fb_after and fb_after['at']))

    # 양쪽(A/B) 버퍼 재저장 → 재로드 → 정상 영업·체크인 재개
    sav = pg.evaluate("(arg) => {" + HELP654_JS + r"""
      unlockV4Writes654();
      try { __HA.saveState(true); __HA.saveState(true); } catch(e){}
      const a = __HA_M61__.verifySlotRecord(arg.slotA, 'A');
      const b = __HA_M61__.verifySlotRecord(arg.slotA, 'B');
      return { a: a, b: b };
    }""", {'slotA': slotA})
    print('[S1 resave]', json.dumps({'a': sav['a'].get('ok'), 'b': sav['b'].get('ok'), 'era': sav['a'].get('reason'), 'erb': sav['b'].get('reason')}, ensure_ascii=False))
    assert_true(sav['a'].get('ok') is True and sav['b'].get('ok') is True, ('S1: 복원 후 양쪽 A/B 버퍼 모두 검증 통과', sav))
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(300)
    r2 = pg.evaluate(READ_STATE_JS)
    print('[S1 reload2]', json.dumps({'counts': r2['counts'], 'corrupt': r2['corrupt'], 'chip': r2['chip'], 'slot': r2['slotName']}, ensure_ascii=False)[:300])
    assert_true(r2['corrupt'] is False and r2['counts'] == base_counts and r2['chip'] is None, ('S1: 재저장·재로드 후에도 정상', r2['audit'], r2['counts']))
    cin = pg.evaluate(r"""() => {
      const G = __HA.G; G.spawnT = 0.2;
      const c0 = G.stats.checkins || 0, rev0 = G.stats.reviewsTotal || 0;
      for (let i = 0; i < 600; i++) { __HA.simulate(0.5); }
      return { before: c0, after: G.stats.checkins || 0, guests: G.guests.length, day: G.day, cash: Math.round(G.cash), reviews: (G.stats.reviewsTotal || 0) - rev0, errs: (window.__HA_DIAG__.errors || []).slice(0, 3) };
    }""")
    print('[S1 checkin]', json.dumps(cin, ensure_ascii=False)[:400])
    assert_true(cin['after'] > cin['before'], ('S1: 복원 후 체크인 재개(체크인 카운트 실제 증가)', cin))
    assert_true(len(errs) == 0, ('S1 errs', errs[:4]))

    compose([str(p_modal), str(p_panel), str(p_after)],
            'M6.5.6 복원 후보 핀 고정 + 자동저장 보호 — 30초 대기·reload 후 복원 성공',
            '오염 최신 버퍼 + 정상 이전본(%s r%d) → 핀 고정 · 30초 자동저장 %d회 차단 · reload 후 [복원 실행] → 가구 %s 복원 · 체크인 %d→%d'
            % (pgd0.get('buf', 'B'), pgd0.get('revision', 0), blocked_after - blocked_before, '/'.join(str(c) for c in res['counts']), cin['before'], cin['after']),
            ['확인 모달 (핀 후보·슬롯ID·진행·[복원 실행])',
             '점검 카드 (복원 버튼·최초 백업)',
             '복원 후 — 칩 제거 · 체크인 %d→%d' % (cin['before'], cin['after'])],
            'tests/m654_restore_pin_qa.py S1 · m654_restore_pin_success.png',
            str(SHOTS / 'm654_restore_pin_success.png'))

    report['S1'] = {'slotId': slotA, 'baseCounts': base_counts, 'corruptCounts': st0['counts'], 'inject': inj,
                    'pin': pin0, 'priorGood0': {k: pgd0.get(k) for k in ('source', 'slotId', 'buf', 'revision', 'savedAt', 'checksum', 'pinned', 'pinKey')},
                    'autosave': {'blockedAfterEnter': blocked_before, 'blockedAfter30s': blocked_after, 'buffersUnchanged': True, 'indexUnchanged': True, 'pinUnchanged': True},
                    'modal': {'title': modal['title'], 'body': modal['body'][:700], 'cancel': modal['cancel'], 'confirm': modal['confirm']},
                    'restored': {'counts': res['counts'], 'corrupt': False, 'preRestore': res['preRestore'], 'pinCleared': True, 'fromPin': True},
                    'resave': {'a': sav['a'].get('ok'), 'b': sav['b'].get('ok')}, 'reload2': {'corrupt': False, 'counts': r2['counts']},
                    'checkin': cin, 'toastOk': toast_ok, 'shot': 'm654_restore_pin_success.png'}
    report['S4'] = {'firstBackupAt': fb_before['at'], 'firstBackupLen': fb_before['len'], 'rawUnchangedAcross30sReloadRestore': True}
    ctx.close()


# =============================================================================
# S2 — 모달 표시 중 후보 변조/부재 + 핀 저장 실패 fail-closed
# =============================================================================
def scenario_s2_tamper_and_pinfail(b, URL, report):
    # ---- (a) 모달 표시 중 핀 변조 + 정상 버퍼 소실 → 복원 거부(reverify_*) + UI 갱신/버튼 숨김 ----
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("() => { __HA_M34__.renameSlot('후보 변조 호텔'); }")
    setup = pg.evaluate(SETUP_A_JS)
    slotA = setup['slotId']
    base_counts = setup['counts']
    inj = pg.evaluate("(arg) => {" + HELP654_JS + r"""
      const info = corruptActiveSlot654(arg.slotA, 'stray', {});
      lockV4Writes654();
      return info;
    }""", {'slotA': slotA})
    pg.wait_for_timeout(100)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(300)
    st0 = pg.evaluate(READ_STATE_JS)
    assert_true(st0['corrupt'] is True and (st0['corruption'] or {}).get('priorGood') is not None and st0['pin'], ('S2a: 오염 + 핀 후보 준비', st0['corruption'] and st0['corruption'].get('priorGood')))
    pin_buf = st0['pin']['buf']
    counts_corrupt = st0['counts']
    open_inspect_panel(pg)
    suppress_quests(pg)
    pg.wait_for_timeout(100)
    pg.click('#m652RestoreBtn')
    pg.wait_for_timeout(300)
    modal = read_modal(pg)
    assert_true(modal['show'] and modal['hasBox'], ('S2a: 확인 모달 열림', modal['show']))

    # 모달 표시 중: 핀 고정본만 변조(checksum) — 정상 버퍼는 그대로(후보 복원 불가 상태를 먼저 확인)
    tamp = pg.evaluate("(arg) => {" + HELP654_JS + r"""
      const pk = 'ha_m654_restore_candidate_' + arg.slotA;
      const pin = JSON.parse(localStorage.getItem(pk) || 'null');
      if (pin) { pin.checksum = 'deadbeef'; localStorage.setItem(pk, JSON.stringify(pin)); }
      return { pin: JSON.parse(localStorage.getItem(pk) || 'null'), key: pk };
    }""", {'slotA': slotA})
    print('[S2a tamper]', json.dumps({'pinChecksum': (tamp['pin'] or {}).get('checksum')}, ensure_ascii=False))

    # 모달의 [복원 실행] 탭 → 핀 재검증 실패로 거부(reverify_*)
    install_toast_observer(pg)
    clear_toasts(pg)
    pg.click('#m653RestoreConfirmBtn')
    pg.wait_for_timeout(600)
    toasts2 = get_toasts(pg)
    r1 = pg.evaluate(READ_STATE_JS)
    print('[S2a after confirm]', json.dumps({'toasts': [t[:60] for t in toasts2[-4:]], 'corrupt': r1['corrupt'], 'counts': r1['counts'], 'pre': r1['preRestore'], 'chip': r1['chip'], 'btn': r1['hasRestoreBtn'], 'lastPreRestoreFail': (r1['integrity'] or {}).get('lastPreRestoreFail')}, ensure_ascii=False)[:800])
    assert_true(r1['corrupt'] is True, ('S2a: 복원 거부 — 오염 상태 유지', r1['audit']))
    assert_true(r1['counts'] == counts_corrupt, ('S2a: 가구 counts 무변화(복원 안 됨)', counts_corrupt, r1['counts']))
    assert_true(r1['preRestore'] is None, ('S2a: pre_restore 미생성(복원 중단)', r1['preRestore']))
    assert_true(any(('복원할 수 없어요' in t) or ('후보 검증' in t) for t in toasts2), ('S2a: 실패 안내 토스트', toasts2[-4:]))
    assert_true(pg.evaluate("() => !document.getElementById('modalBg').classList.contains('show')"), ('S2a: 실패 후 모달 닫힘',))

    # 핀만 다시 변조한 뒤 API 직접 호출 → reverify_* 거부 (재스캔/재핀 없이 핀 자체 재검증 경로)
    api_again = pg.evaluate("(arg) => {" + HELP654_JS + r"""
      const pk = 'ha_m654_restore_candidate_' + arg.slotA;
      const pin = JSON.parse(localStorage.getItem(pk) || 'null');
      if (!pin) return { ok: false, reason: 'no_pin_to_tamper' };
      pin.checksum = 'deadbeef';
      localStorage.setItem(pk, JSON.stringify(pin));
      const before = localStorage.getItem('ha_m653_pre_restore_' + arg.slotA);
      const r = __HA_M61__.restorePriorGood();
      const after = localStorage.getItem('ha_m653_pre_restore_' + arg.slotA);
      return { r: r, preCreated: !!after && !before };
    }""", {'slotA': slotA})
    print('[S2a api reverify]', json.dumps(api_again, ensure_ascii=False))
    assert_true(api_again['r'].get('ok') is False and str(api_again['r'].get('reason', '')).startswith('reverify_'), ('S2a: 핀 변조 시 API도 reverify_* 거부', api_again['r']))
    assert_true(api_again['preCreated'] is False, ('S2a: 거부 시 pre_restore 미생성', api_again))

    # 정상 버퍼까지 오염본으로 덮어 후보 완전 부재 상태 → 재스캔 후 버튼 숨김·모달 차단·약속 문구 제거
    gone = pg.evaluate("(arg) => {" + HELP654_JS + r"""
      const slot = slotOf654(arg.slotA);
      const rev = (slot.revision || 0) + 1; const now = Date.now();
      const c = corruptSnap654('stray');
      writeRec654(arg.slotA, arg.pinBuf, makeRec654(arg.slotA, rev, now, c.snap));
      touchIdx654(arg.slotA, rev, now, slot.buf);
      localStorage.removeItem('ha_m654_restore_candidate_' + arg.slotA);
      const res = __HA_M61__.rescanPriorGood();
      __HA_M651__.refilterAuditUI();
      return { res: res, pinKeys: pinKeys654(), btn: !!document.getElementById('m652RestoreBtn') };
    }""", {'slotA': slotA, 'pinBuf': pin_buf})
    print('[S2a gone]', json.dumps({'priorGood': (gone['res'] or {}).get('priorGood'), 'pinKeys': gone['pinKeys'], 'btn': gone['btn']}, ensure_ascii=False)[:400])
    assert_true(gone['res'].get('priorGood') is None and len(gone['pinKeys']) == 0 and gone['btn'] is False, ('S2a: 후보·핀 소실 후 버튼 숨김', gone))
    re_open = pg.evaluate("() => { const r = __HA_M651__.openRestoreConfirm(); return { r: !!r, show: document.getElementById('modalBg').classList.contains('show') }; }")
    assert_true(re_open['r'] is False, ('S2a: 후보 없으면 확인 모달이 열리지 않음', re_open))
    card_modal = pg.evaluate("() => { try { __HA_M651__.openAuditCard(); return { show: document.getElementById('modalBg').classList.contains('show'), btn: !!document.getElementById('m652RestoreBtn'), body: ((document.getElementById('modalBody')||{}).innerText||'').split(/\\s+/).join(' ').trim().slice(0,400) }; } catch(e) { return { err: String(e) }; } }")
    print('[S2a audit modal]', json.dumps(card_modal, ensure_ascii=False)[:600])
    assert_true(card_modal.get('show') and card_modal.get('btn') is False and '안전하게 복원할 수 있어요' not in (card_modal.get('body') or ''), ('S2a: 점검 모달 갱신 — 약속 문구 제거·복원 버튼 없음', card_modal))
    pg.evaluate("() => { try { const mb=document.getElementById('modalBg'); if (mb && mb.classList.contains('show')) { const b=document.getElementById('modalClose'); if (b) b.click(); } } catch(e){} }")
    assert_true(len(errs) == 0, ('S2a errs', errs[:4]))
    report['S2a'] = {'reverifyReason': api_again['r'].get('reason'), 'toasts': [t[:60] for t in toasts2[-3:]], 'priorGoodAfter': None, 'btnHidden': True, 'modalBlocked': True, 'auditModal': {'btn': False}}
    ctx.close()

    # ---- (b) 핀 저장 실패(용량 초과 등) fail-closed: 핀 쓰기 차단 → 후보 비노출 · 버퍼 보호 · 안내 ----
    ctx2 = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
    ctx2.add_init_script(r"""
      (function(){
        try {
          var _orig = Storage.prototype.setItem;
          Storage.prototype.setItem = function(k, v) {
            var ks = String(k);
            if (ks.indexOf('ha_m654_restore_candidate_') === 0) throw new DOMException('QuotaExceededError', 'QuotaExceededError');
            return _orig.call(this, k, v);
          };
        } catch(e){}
      })();
    """)
    pg2 = ctx2.new_page()
    errs2 = []
    pg2.on('console', lambda m: errs2.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg2.on('pageerror', lambda e: errs2.append('pageerror:' + str(e)[:400]))
    pg2.goto(URL, wait_until='load')
    pg2.wait_for_timeout(900)
    skip_opening(pg2)
    pg2.wait_for_timeout(200)
    pg2.evaluate("() => { __HA_M34__.renameSlot('핀 실패 호텔'); }")
    setup2 = pg2.evaluate(SETUP_A_JS)
    slotB2 = setup2['slotId']
    base2 = setup2['counts']
    pg2.evaluate("(arg) => {" + HELP654_JS + r"""
      corruptActiveSlot654(arg.slotA, 'stray', {});
      lockV4Writes654();
    }""", {'slotA': slotB2})
    pg2.wait_for_timeout(100)
    pg2.reload(wait_until='load')
    pg2.wait_for_timeout(1400)
    pg2.evaluate(ENTER_JS)
    pg2.wait_for_timeout(250)
    before2 = buffers_of(pg2, slotB2)
    st3 = pg2.evaluate(READ_STATE_JS)
    ci3 = st3['corruption'] or {}
    print('[S2b pin fail]', json.dumps({'corrupt': st3['corrupt'], 'priorGood': ci3.get('priorGood'), 'pinError': ci3.get('pinError'), 'pinKeys': st3['pinKeys'], 'blocked': (st3['integrity'] or {}).get('autosaveBlocked')}, ensure_ascii=False)[:700])
    assert_true(st3['corrupt'] is True, ('S2b: 오염 감지', st3['audit']))
    assert_true(ci3.get('priorGood') is None, ('S2b: 핀 저장 실패 → 복원 버튼 비활성(priorGood null)', ci3.get('priorGood')))
    assert_true(ci3.get('pinError') and ci3['pinError'].get('reason') == 'pin_write_fail', ('S2b: 핀 저장 실패 기록(pin_write_fail)', ci3.get('pinError')))
    assert_true(len(st3['pinKeys']) == 0, ('S2b: 핀 키 미생성', st3['pinKeys']))
    open_inspect_panel(pg2)
    card3 = pg2.evaluate("() => { const c = document.getElementById('m652AuditCard'); return c ? (c.textContent || '').split(/\\s+/).join(' ').trim() : null; }")
    print('[S2b card]', (card3 or '')[:300])
    assert_true(card3 and '복원 후보를 저장하지 못했어요' in card3 and '보호 중' in card3, ('S2b: 안전 안내 문구', (card3 or '')[:260]))
    assert_true(pg2.evaluate("() => !document.getElementById('m652RestoreBtn')"), ('S2b: 복원 버튼 없음',))
    # 자동저장 반복에도 정상 버퍼 보호(가드가 버퍼 후보 보호)
    for i in range(6):
        pg2.wait_for_timeout(600)
        pg2.evaluate("() => { try { __HA.saveState(false); __HA.saveState(true); } catch(e){} }")
    after2 = buffers_of(pg2, slotB2)
    print('[S2b protect]', json.dumps({'A_same': before2['A'] == after2['A'], 'B_same': before2['B'] == after2['B'], 'idx_same': before2['idx'] == after2['idx']}, ensure_ascii=False))
    assert_true(before2['A'] == after2['A'] and before2['B'] == after2['B'] and before2['idx'] == after2['idx'], ('S2b: 핀 실패 시에도 정상 버퍼 덮어쓰기 0(보호)',))
    guard = pg2.evaluate("() => __HA_M61__.autosaveGuard()")
    print('[S2b guard]', json.dumps(guard, ensure_ascii=False))
    assert_true(guard and guard.get('block') is True and guard.get('reason') == 'corrupt_buffer_protected', ('S2b: 가드가 정상 버퍼 보호 중', guard))
    assert_true(len(errs2) == 0, ('S2b errs', errs2[:4]))
    report['S2b'] = {'pinError': ci3.get('pinError'), 'priorGood': None, 'card': (card3 or '')[:200], 'guard': guard, 'buffersProtected': True}
    ctx2.close()


# =============================================================================
# S3 — 타 슬롯/변조/미래 revision 핀 차단
# =============================================================================
def scenario_s3_never_pin_invalid(b, URL, report):
    out = {}
    # (a) 타 슬롯 정상본만 존재 (활성 A 양 버퍼 오염)
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("() => { __HA_M34__.renameSlot('동명 호텔 A'); }")
    setup = pg.evaluate(SETUP_A_JS)
    slotA = setup['slotId']
    b2 = pg.evaluate("() => { const sB = __HA_M34__.createSlot('옆 호텔 B'); return { slotB: sB.id, slotName: sB.name }; }")
    slotB = b2['slotB']
    vb = pg.evaluate("(arg) => __HA_M61__.verifySlotRecord(arg.slotB, arg.bufB)", {'slotB': slotB, 'bufB': 'A'})
    print('[S3a verify B]', json.dumps(vb, ensure_ascii=False)[:200])
    inj = pg.evaluate("(arg) => {" + HELP654_JS + r"""
      __HA_M34__.switchSlot(arg.slotA);
      const beforeB = {};
      const idx = idx654();
      for (const s of idx.slots) { for (const bf of ['A','B']) { const k = 'ha_v4_slot_' + s.id + '_' + bf; if (s.id === arg.slotB) beforeB[k] = localStorage.getItem(k); } }
      corruptActiveSlot654(arg.slotA, 'stray', { both: true });
      lockV4Writes654();
      let afterB = {};
      for (const k of Object.keys(beforeB)) afterB[k] = localStorage.getItem(k);
      return { beforeB: beforeB, afterB: afterB };
    }""", {'slotA': slotA, 'slotB': slotB})
    pg.wait_for_timeout(100)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(250)
    st = pg.evaluate(READ_STATE_JS)
    ci = st['corruption'] or {}
    print('[S3a]', json.dumps({'priorgood': ci.get('priorGood'), 'pinKeys': st['pinKeys'], 'scan': ci.get('lastScan'), 'slot': st['slotId']}, ensure_ascii=False)[:800])
    assert_true(st['slotId'] == slotA and ci.get('priorGood') is None, ('S3a: 타 슬롯 정상본은 후보 아님(priorGood null)', ci.get('priorGood')))
    assert_true(len(st['pinKeys']) == 0, ('S3a: 타 슬롯 정상본은 핀 고정 0', st['pinKeys']))
    bafter = pg.evaluate("(arg) => { const o={}; for (const bf of ['A','B']) o[bf]=localStorage.getItem('ha_v4_slot_'+arg.slotB+'_'+bf); return o; }", {'slotB': slotB})
    assert_true(sorted(inj['beforeB'].values()) == sorted(bafter.values()), ('S3a: 슬롯 B 버퍼 무변경',))
    out['a_other_slot'] = {'priorGood': None, 'pinKeys': [], 'rejected': (ci.get('lastScan') or {}).get('rejected')}
    assert_true(len(errs) == 0, ('S3a errs', errs[:4]))
    ctx.close()

    # (b) checksum 변조 · (c) slotId 불일치 · (d) 미래 revision
    cases = [
        ('b_checksum', 'checksum', 'checksum_fail'),
        ('c_slot_mismatch', 'slot_mismatch', 'slot_mismatch'),
        ('d_future_rev', 'future_rev', 'revision_future'),
    ]
    for name, kind, want in cases:
        ctx, pg, errs = boot(b, URL)
        setup = pg.evaluate(SETUP_A_JS)
        slotA = setup['slotId']
        slotB = pg.evaluate("() => { const sB = __HA_M34__.createSlot('검증용 호텔 B'); return sB.id; }")
        pg.evaluate("(arg) => {" + HELP654_JS + r"""
          __HA_M34__.switchSlot(arg.slotA);
          const slot = slotOf654(arg.slotA);
          const curBuf = (slot.buf === 'A' || slot.buf === 'B') ? slot.buf : 'A';
          const otherBuf = curBuf === 'A' ? 'B' : 'A';
          const cleanSnap = JSON.parse(JSON.stringify(__HA.snapshot()));
          const rev0 = (slot.revision || 0) + 1; const now0 = Date.now();
          let recOther;
          if (arg.kind === 'checksum') recOther = makeRec654(arg.slotA, rev0, now0, cleanSnap, { checksum: 'deadbeef' });
          else if (arg.kind === 'slot_mismatch') recOther = makeRec654(arg.slotA, rev0, now0, cleanSnap, { recSlotId: arg.slotB });
          else recOther = makeRec654(arg.slotA, (slot.revision || 0) + 5, now0, cleanSnap, {});
          writeRec654(arg.slotA, otherBuf, recOther);
          const c = corruptSnap654('stray');
          const rev1 = rev0 + 1; const now1 = now0 + 1;
          writeRec654(arg.slotA, curBuf, makeRec654(arg.slotA, rev1, now1, c.snap));
          touchIdx654(arg.slotA, rev1, now1, curBuf);
          lockV4Writes654();
        }""", {'slotA': slotA, 'slotB': slotB, 'kind': kind})
        pg.wait_for_timeout(100)
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1400)
        pg.evaluate(ENTER_JS)
        pg.wait_for_timeout(250)
        st = pg.evaluate(READ_STATE_JS)
        ci = st['corruption'] or {}
        scan = ci.get('lastScan') or {}
        rj = {}
        for r in (scan.get('rejected') or []):
            rj[r.get('buf')] = r.get('reason')
        print('[S3 ' + name + ']', json.dumps({'priorGood': ci.get('priorGood'), 'pinKeys': st['pinKeys'], 'rejected': rj, 'scan': scan}, ensure_ascii=False)[:700])
        assert_true(st['corrupt'] is True, ('S3 ' + name + ': 오염 감지', st['audit']))
        assert_true(ci.get('priorGood') is None, ('S3 ' + name + ': priorGood null', ci.get('priorGood')))
        assert_true(len(st['pinKeys']) == 0, ('S3 ' + name + ': 핀 고정 0', st['pinKeys']))
        assert_true(want in rj.values(), ('S3 ' + name + ': 거절 사유 ' + want, rj, scan))
        assert_true(len(errs) == 0, ('S3 ' + name + ' errs', errs[:4]))
        out[name] = {'priorGood': None, 'pinKeys': [], 'rejected': rj}
        ctx.close()
    report['S3'] = out


# =============================================================================
# S4 — immutable 최초 백업 유지 (독립 실행용)
# =============================================================================
def scenario_s4_immutable(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate(SETUP_A_JS)
    slotA = setup['slotId']
    base_counts = setup['counts']
    pg.evaluate("(arg) => {" + HELP654_JS + r"""
      corruptActiveSlot654(arg.slotA, 'stray', {});
      lockV4Writes654();
    }""", {'slotA': slotA})
    pg.wait_for_timeout(100)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(250)
    fb1 = pg.evaluate("(arg) => { const r = localStorage.getItem('ha_m653_first_backup_' + arg.slotA); const o = r ? JSON.parse(r) : null; return { raw: r, at: o ? (o.firstBackupAt || null) : null, len: r ? r.length : 0 }; }", {'slotA': slotA})
    assert_true(fb1['raw'] and fb1['at'], ('S4: 최초 백업 생성', fb1 and fb1.get('len')))
    for i in range(6):
        pg.wait_for_timeout(600)
        pg.evaluate("() => { try { __HA.saveState(false); __HA.saveState(true); } catch(e){} }")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(250)
    fb2 = pg.evaluate("(arg) => { const r = localStorage.getItem('ha_m653_first_backup_' + arg.slotA); const o = r ? JSON.parse(r) : null; return { raw: r, at: o ? (o.firstBackupAt || null) : null, len: r ? r.length : 0 }; }", {'slotA': slotA})
    assert_true(fb2['raw'] == fb1['raw'] and fb2['at'] == fb1['at'], ('S4: 오염·대기·reload 후 최초 백업 불변',))
    rr = pg.evaluate("() => __HA_M61__.restorePriorGood()")
    pg.wait_for_timeout(300)
    fb3 = pg.evaluate("(arg) => { const r = localStorage.getItem('ha_m653_first_backup_' + arg.slotA); const o = r ? JSON.parse(r) : null; return { raw: r, at: o ? (o.firstBackupAt || null) : null, len: r ? r.length : 0 }; }", {'slotA': slotA})
    st = pg.evaluate(READ_STATE_JS)
    print('[S4]', json.dumps({'restore': rr, 'same1': fb2['raw'] == fb1['raw'], 'same2': fb3['raw'] == fb1['raw'], 'counts': st['counts']}, ensure_ascii=False)[:400])
    assert_true(rr.get('ok') is True and st['corrupt'] is False and st['counts'] == base_counts, ('S4: 복원 성공', rr, st['counts']))
    assert_true(fb3['raw'] == fb1['raw'] and fb3['at'] == fb1['at'], ('S4: 복원 후에도 최초 백업 불변',))
    assert_true(len(errs) == 0, ('S4 errs', errs[:4]))
    report['S4'] = {'firstBackupAt': fb1['at'], 'firstBackupLen': fb1['len'], 'unchangedAfterWaitReloadRestore': True}
    ctx.close()


# =============================================================================
# S5 — 복원 후 취소·재오염·다중 슬롯 전환 · pre_restore 실패 중단 · P2 export
# =============================================================================
def scenario_s5_followups(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("() => { __HA_M34__.renameSlot('후속 검증 호텔'); }")
    setup = pg.evaluate(SETUP_A_JS)
    slotA = setup['slotId']
    base_counts = setup['counts']
    pg.evaluate("(arg) => {" + HELP654_JS + r"""
      corruptActiveSlot654(arg.slotA, 'stray', {});
      lockV4Writes654();
    }""", {'slotA': slotA})
    pg.wait_for_timeout(100)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(300)

    # (1) [취소] → 상태 무변화 · 후보 유지 → 재오픈 가능
    open_inspect_panel(pg)
    suppress_quests(pg)
    pg.wait_for_timeout(100)
    pg.click('#m652RestoreBtn')
    pg.wait_for_timeout(300)
    assert_true(read_modal(pg)['show'], ('S5: 확인 모달 열림',))
    pg.click('#m653RestoreCancel')
    pg.wait_for_timeout(250)
    st_c = pg.evaluate(READ_STATE_JS)
    print('[S5 cancel]', json.dumps({'corrupt': st_c['corrupt'], 'priorGood': bool((st_c['corruption'] or {}).get('priorGood')), 'pin': bool(st_c['pin']), 'show': None}, ensure_ascii=False))
    assert_true(st_c['corrupt'] is True and (st_c['corruption'] or {}).get('priorGood') is not None and st_c['pin'] is not None, ('S5: [취소] → 상태 무변화·후보 유지', st_c['corruption'] and st_c['corruption'].get('priorGood')))
    assert_true(pg.evaluate("() => !document.getElementById('modalBg').classList.contains('show')"), ('S5: [취소] 모달 닫힘',))
    # 취소 후 재오픈 → 모달 정상 · [복원 실행] 성공
    suppress_quests(pg)
    pg.wait_for_timeout(100)
    pg.click('#m652RestoreBtn')
    pg.wait_for_timeout(300)
    md2 = read_modal(pg)
    assert_true(md2['show'] and '되돌아갈 진행' in (md2['body'] or ''), ('S5: 취소 후 재오픈 모달 정상', md2.get('show')))
    pg.click('#m653RestoreConfirmBtn')
    pg.wait_for_timeout(600)
    st_r = pg.evaluate(READ_STATE_JS)
    assert_true(st_r['corrupt'] is False and st_r['counts'] == base_counts and st_r['pin'] is None, ('S5: 첫 복원 성공·핀 정리', st_r['corrupt'], st_r['counts']))

    # (2) 재오염 → 새 핀 고정 → 다중 슬롯 전환(다른 호텔 B → A 복귀)에도 후보·버퍼 보존 → 복원 성공
    inj2 = pg.evaluate("(arg) => {" + HELP654_JS + r"""
      const info = corruptActiveSlot654(arg.slotA, 'stray', {});
      lockV4Writes654();
      return info;
    }""", {'slotA': slotA})
    pg.wait_for_timeout(100)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(300)
    st_rc = pg.evaluate(READ_STATE_JS)
    assert_true(st_rc['corrupt'] is True and (st_rc['corruption'] or {}).get('priorGood') is not None and st_rc['pin'] is not None, ('S5: 재오염 → 다시 핀 고정 후보', st_rc['corruption'] and st_rc['corruption'].get('priorGood')))
    a_before = buffers_of(pg, slotA)
    # 다른 호텔 B 생성(활성 전환) → 잠시 대기·저장(정상 저장허용) → A 후보·버퍼 무변화 확인
    sb = pg.evaluate("() => { const s = __HA_M34__.createSlot('다른 호텔 B'); return { id: s.id, name: s.name }; }")
    slotB = sb['id']
    pg.wait_for_timeout(250)
    pg.evaluate(ENTER_JS)   # 새 호텔 시작 오프닝/인트로 정리
    pg.wait_for_timeout(200)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(1200)
    pg.evaluate("() => { try { __HA.saveState(true); } catch(e){} }")
    pg.wait_for_timeout(300)
    inB = pg.evaluate(READ_STATE_JS)
    a_afterB = buffers_of(pg, slotA)
    print('[S5 slot B]', json.dumps({'slot': inB['slotId'], 'name': inB['slotName'], 'corruptB': inB['corrupt'], 'A_pin_same': a_before['pin'] == a_afterB['pin'], 'A_buf_same': a_before['A'] == a_afterB['A'] and a_before['B'] == a_afterB['B']}, ensure_ascii=False))
    assert_true(inB['slotId'] == slotB and inB['slotName'] == '다른 호텔 B', ('S5: 다른 호텔 B 활성', inB['slotId'], inB['slotName']))
    assert_true(inB['corrupt'] is False, ('S5: 다른 호텔 B 는 정상', inB['audit']))
    assert_true(a_before['pin'] == a_afterB['pin'] and a_before['A'] == a_afterB['A'] and a_before['B'] == a_afterB['B'], ('S5: 다른 호텔 전환 중에도 호텔 A 핀·버퍼 무변화',))
    # A 로 복귀 → 오염·후보 유지 확인
    pg.evaluate("(arg) => { __HA_M34__.switchSlot(arg.slotA); }", {'slotA': slotA})
    pg.wait_for_timeout(400)
    pg.evaluate(ENTER_JS)   # 슬롯 전환 시 뜨는 인트로/오프닝 정리
    pg.wait_for_timeout(250)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(200)
    st_back = pg.evaluate(READ_STATE_JS)
    print('[S5 back A]', json.dumps({'slot': st_back['slotId'], 'corrupt': st_back['corrupt'], 'priorGood': bool((st_back['corruption'] or {}).get('priorGood')), 'pin': bool(st_back['pin']), 'auditRaw': st_back['audit'] and {'corrupt': st_back['audit'].get('corrupt'), 'sig': st_back['audit'].get('signature')}, 'errs': st_back['errs']}, ensure_ascii=False)[:600])
    assert_true(st_back['slotId'] == slotA and st_back['corrupt'] is True and (st_back['corruption'] or {}).get('priorGood') is not None, ('S5: A 복귀 후 오염·후보 유지', st_back['corruption'] and st_back['corruption'].get('priorGood')))

    # (3) pre_restore 쓰기 실패(setItem throw) → 복원 즉시 중단(fail-closed) · 상태·핀 보존
    pre_raw_before = pg.evaluate("(arg) => localStorage.getItem('ha_m653_pre_restore_' + arg.slotA)", {'slotA': slotA})
    fail = pg.evaluate(r"""() => {
      const _orig = Storage.prototype.setItem;
      const w = function(k, v) {
        if (String(k).indexOf('ha_m653_pre_restore_') === 0) throw new DOMException('QuotaExceededError', 'QuotaExceededError');
        return _orig.call(this, k, v);
      };
      Storage.prototype.setItem = w;
      let r = null;
      try { r = __HA_M61__.restorePriorGood(); } finally { Storage.prototype.setItem = _orig; }
      return r;
    }""")
    print('[S5 pre_restore fail]', json.dumps(fail, ensure_ascii=False))
    st_f = pg.evaluate(READ_STATE_JS)
    print('[S5 after pre_restore fail]', json.dumps({'audit': st_f['audit'] and {'corrupt': st_f['audit'].get('corrupt'), 'sig': st_f['audit'].get('signature')}, 'integrityHealth': (st_f['integrity'] or {}).get('health'), 'errs': st_f['errs'], 'diagErrors': pg.evaluate('() => (window.__HA_DIAG__ && __HA_DIAG__.errors || []).slice(0,4)')}, ensure_ascii=False)[:700])
    assert_true(fail.get('ok') is False and fail.get('reason') == 'pre_restore_failed', ('S5: pre_restore 실패 → 복원 중단', fail))
    assert_true(st_f['corrupt'] is True and st_f['counts'] != base_counts, ('S5: pre_restore 실패 시 복원 안 됨(오염 유지)', st_f['corrupt'], st_f['counts']))
    pre_raw_after = pg.evaluate("(arg) => localStorage.getItem('ha_m653_pre_restore_' + arg.slotA)", {'slotA': slotA})
    assert_true(pre_raw_after == pre_raw_before, ('S5: pre_restore 백업은 덮어쓰지 않음(실패 시 기존 백업·내용 불변)', len(pre_raw_before or ''), len(pre_raw_after or '')))
    assert_true(st_f['pin'] is not None and (st_f['corruption'] or {}).get('priorGood') is not None, ('S5: 실패 후에도 핀·후보 보존', st_f['pin'] is not None))
    assert_true((st_f['integrity'] or {}).get('lastPreRestoreFail') is not None, ('S5: lastPreRestoreFail 기록', (st_f['integrity'] or {}).get('lastPreRestoreFail')))
    # UI 경로에서도 실패 안내 토스트 + 복원 중단
    open_inspect_panel(pg)
    suppress_quests(pg)
    pg.wait_for_timeout(150)
    diag_ui = pg.evaluate("() => { const b=document.getElementById('m652RestoreBtn'); const r=b?b.getBoundingClientRect():null; const ip=document.getElementById('inspectPanel'); return { btn: !!b, box: r?{x:r.x,y:r.y,w:r.width,h:r.height}:null, panel: ip?ip.classList.contains('show'):null, intro: (function(){const e=document.getElementById('m34Intro'); return e?e.hidden:null;})(), modal: document.getElementById('modalBg').classList.contains('show'), card: !!document.getElementById('m652AuditCard'), body: !!document.getElementById('inspectBody'), holder: !!document.getElementById('m653AuditCardHolder'), chip: !!document.getElementById('m652AuditChip'), panelHTML: ip ? ip.innerHTML.length : 0, auditUI: __HA_M651__.auditUI(), cardHtmlLen: (function(){ try { const h = __HA_M651__.auditCardHtml(false); return h ? h.length : null; } catch(e) { return 'ERR:'+String(e); } })(), stats: __HA_M651__.stats, holderHTML: (document.getElementById('m653AuditCardHolder')||{}).innerHTML ? 'has' : 'empty' }; }")
    print('[S5 ui diag]', json.dumps(diag_ui, ensure_ascii=False))
    assert_true(diag_ui['btn'] and diag_ui['modal'] is False, ('S5: 복원 버튼·모달 상태', diag_ui))
    pg.click('#m652RestoreBtn')
    pg.wait_for_timeout(350)
    assert_true(read_modal(pg)['show'], ('S5: pre_restore 실패 후 확인 모달',))
    assert_true(read_modal(pg)['show'], ('S5: pre_restore 실패 후 모달 정상 열림(후보 유지)',))
    pg.evaluate(r"""() => { const _orig = Storage.prototype.setItem; window.__m654pre_orig = _orig; Storage.prototype.setItem = function(k, v) { if (String(k).indexOf('ha_m653_pre_restore_') === 0) throw new DOMException('QuotaExceededError', 'QuotaExceededError'); return _orig.call(this, k, v); }; }""")
    install_toast_observer(pg)
    clear_toasts(pg)
    pg.click('#m653RestoreConfirmBtn')
    pg.wait_for_timeout(600)
    toasts_pre = get_toasts(pg)
    st_u = pg.evaluate(READ_STATE_JS)
    pg.evaluate("() => { if (window.__m654pre_orig) Storage.prototype.setItem = window.__m654pre_orig; }")
    print('[S5 pre_restore UI]', json.dumps({'toasts': [t[:70] for t in toasts_pre[-3:]], 'corrupt': st_u['corrupt'], 'pre': st_u['preRestore']}, ensure_ascii=False))
    assert_true(any(('백업하지 못해' in t and '복원을 멈췄어요' in t) for t in toasts_pre), ('S5: pre_restore 실패 안내 토스트', toasts_pre[-3:]))
    pre_raw_after2 = pg.evaluate("(arg) => localStorage.getItem('ha_m653_pre_restore_' + arg.slotA)", {'slotA': slotA})
    assert_true(st_u['corrupt'] is True and pre_raw_after2 == pre_raw_before, ('S5: UI 경로도 복원 중단·백업 불변', st_u['corrupt'], len(pre_raw_after2 or '')))

    # 모킹 해제 후 정상 복원 → 성공 · 양쪽 버퍼 재저장 · 재로드 정상
    ok = pg.evaluate("() => __HA_M61__.restorePriorGood()")
    pg.wait_for_timeout(400)
    st_ok = pg.evaluate(READ_STATE_JS)
    print('[S5 restore after unmock]', json.dumps({'ok': ok, 'corrupt': st_ok['corrupt'], 'counts': st_ok['counts'], 'pre': st_ok['preRestore']}, ensure_ascii=False)[:400])
    assert_true(ok.get('ok') is True and st_ok['corrupt'] is False and st_ok['counts'] == base_counts, ('S5: 모킹 해제 후 복원 성공', ok, st_ok['counts']))
    assert_true(st_ok['preRestore'] is not None and st_ok['preRestore'].get('hasState'), ('S5: 이번엔 pre_restore 실생성', st_ok['preRestore']))
    sav = pg.evaluate("(arg) => {" + HELP654_JS + r"""
      unlockV4Writes654();
      try { __HA.saveState(true); __HA.saveState(true); } catch(e){}
      return { a: __HA_M61__.verifySlotRecord(arg.slotA, 'A').ok, b: __HA_M61__.verifySlotRecord(arg.slotA, 'B').ok };
    }""", {'slotA': slotA})
    assert_true(sav['a'] and sav['b'], ('S5: 복원 후 양쪽 버퍼 검증 통과', sav))
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(300)
    r_rel = pg.evaluate(READ_STATE_JS)
    assert_true(r_rel['corrupt'] is False and r_rel['counts'] == base_counts, ('S5: 재저장·재로드 후 정상', r_rel['audit'], r_rel['counts']))

    # (4) P2 — m653ExportBackup 클립보드 Promise 정확 처리
    install_toast_observer(pg)
    p2 = pg.evaluate(r"""async () => {
      function toastNow(){ return (window.__m654Toasts || []).join(' | '); }
      function wait(ms){ return new Promise(r => setTimeout(r, ms)); }
      const out = {};
      // A. clipboard reject → 거짓 성공 금지 · 다운로드 성공 안내
      try { Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: function(){ return Promise.reject(new Error('NotAllowedError')); } } }); } catch(e){}
      window.__m654Toasts = []; __HA_M651__.exportBackup(); await wait(1400);
      out.reject = { t: toastNow(), last: __HA_M651__.lastExport() };
      // B. clipboard resolve → 복사+파일 안내
      try { Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: function(){ return Promise.resolve(); } } }); } catch(e){}
      window.__m654Toasts = []; __HA_M651__.exportBackup(); await wait(1400);
      out.resolve = { t: toastNow(), last: __HA_M651__.lastExport() };
      // C. clipboard throw sync → 거짓 성공 금지
      try { Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: function(){ throw new Error('boom'); } } }); } catch(e){}
      window.__m654Toasts = []; __HA_M651__.exportBackup(); await wait(1400);
      out.throw = { t: toastNow(), last: __HA_M651__.lastExport() };
      // D. 다운로드도 실패 + 클립보드 reject → 둘 다 실패 안내
      await wait(1500);
      const origCreate = URL.createObjectURL;
      try { URL.createObjectURL = function(){ throw new Error('dlfail'); }; } catch(e){}
      try { Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: function(){ return Promise.reject(new Error('denied')); } } }); } catch(e){}
      window.__m654Toasts = []; __HA_M651__.exportBackup(); await wait(1400);
      out.bothfail = { t: toastNow(), last: __HA_M651__.lastExport() };
      try { URL.createObjectURL = origCreate; } catch(e){}
      return out;
    }""")
    print('[S5 export]', json.dumps({k: {'t': p2[k]['t'][:80], 'clip': (p2[k]['last'] or {}).get('clipboard'), 'dl': (p2[k]['last'] or {}).get('download'), 'st': (p2[k]['last'] or {}).get('clipboardState')} for k in p2}, ensure_ascii=False))
    assert_true(p2['reject']['last'] and p2['reject']['last'].get('clipboard') is False and str(p2['reject']['last'].get('clipboardState', '')).startswith('reject'), ('S5: reject → clipboard false', p2['reject']['last']))
    assert_true('복사했어요' not in p2['reject']['t'] and '내보냈어요' in p2['reject']['t'] and '클립보드 복사 불가' in p2['reject']['t'], ('S5: reject → 거짓 성공 없이 다운로드 안내', p2['reject']['t'][:100]))
    assert_true(p2['resolve']['last'].get('clipboard') is True and '복사하고 파일로도' in p2['resolve']['t'], ('S5: resolve → 복사+파일 안내', p2['resolve']['t'][:100]))
    assert_true(p2['throw']['last'].get('clipboard') is False and '복사했어요' not in p2['throw']['t'], ('S5: throw → 거짓 성공 없음', p2['throw']['t'][:100]))
    assert_true(p2['bothfail']['last'].get('clipboard') is False and p2['bothfail']['last'].get('download') is False and '복사·내보내지 못했어요' in p2['bothfail']['t'], ('S5: 둘 다 실패 안내', p2['bothfail']['t'][:100]))

    assert_true(len(errs) == 0, ('S5 errs', errs[:4]))
    report['S5'] = {'cancelLeavesState': True, 'reCorruptRePin': True, 'multiSlot': {'slotB': slotB, 'A_pinBufferUntouched': True, 'backToACandidate': True},
                    'preRestoreFail': {'ok': False, 'reason': fail.get('reason'), 'toasts': [t[:70] for t in toasts_pre[-2:]], 'stateUnchanged': True, 'pinPreserved': True},
                    'afterUnmock': {'ok': True, 'counts': st_ok['counts'], 'preRestore': st_ok['preRestore']},
                    'exportP2': {k: {'toast': p2[k]['t'][:120], 'clipboard': (p2[k]['last'] or {}).get('clipboard'), 'download': (p2[k]['last'] or {}).get('download'), 'clipboardState': (p2[k]['last'] or {}).get('clipboardState')} for k in p2}}
    ctx.close()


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
            scenario_s1_core_repro(b, URL, report)
        if 'S2' in only:
            scenario_s2_tamper_and_pinfail(b, URL, report)
        if 'S3' in only:
            scenario_s3_never_pin_invalid(b, URL, report)
        if 'S4' in only:
            scenario_s4_immutable(b, URL, report)
        if 'S5' in only:
            scenario_s5_followups(b, URL, report)
        b.close()
    srv.shutdown()
    if len(only) == 6:
        (DATA / 'm654_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print('\n[ALL PASS]', BUILD, 'QA —', ','.join(only), 'report:', DATA / 'm654_report.json')


if __name__ == '__main__':
    main()
