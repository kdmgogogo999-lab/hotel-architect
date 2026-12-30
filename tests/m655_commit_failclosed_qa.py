#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.5.6 QA — 「나홀로 호텔 키우기」 복원 커밋 read-back·핀 유지 P0(fail-closed) + 모달 P2
  S0  정적 검사 (BUILD=M6.5.6 · 커밋/롤백/진단/UI 토큰 · 문서·노트)
  S1  [P0 · GPT #560] 슬롯 버퍼 저장 실패 주입: A/B 두 버퍼 모두 오염 + 정상 후보가 핀에만 남은 상태
      → ha_v4_slot_<slotId>_* setItem 실패 → [복원 실행] → {ok:false, reason:'commit_save_failed'} · 거짓 성공 0
      · 저장 미완료 안내 토스트 · 핀/pre_restore/A/B/인덱스 보존 · 모달 유지 → 모킹 해제 후 재시도 성공
      → reload 후 정상 복원 + 체크인 재개 · 스크린샷 m655_commit_failclosed_and_modal.png
  S2  [P0] 인덱스 쓰기 실패 주입: ha_v4_index setItem 실패 → {ok:false, reason:'commit_index_failed'} · 핀 보존
      · 버퍼/인덱스 롤백 · revision_future 미발생 · 재시도 성공 · m34Save 직접 롤백 확인
  S3  정상 복원 경로: 30초 대기 + reload → 확인 모달 → [복원 실행] 성공 → A/B 재저장·재로드 정상 영업
  S4  UI P2: 모달 제목 한 줄(외톨이 줄바꿈 0) · word-break keep-all · 버퍼/후보 태그 정렬 · 내부 키 이름 숨김(자세히)
  S5  [동명님 #14492·#14512·#14523] 전담 직원 4종 일반 고용: 시설 없으면 숨김 · 바/헬스/댄스홀/스카이라운지 존재 시
      고용 창에 노출(계약비 120/100/150/180원, 퀘스트 무료 합류 0원 유지) → DJ 호스트 직접 고용 → 인원+1·차감 150원·
      댄스홀 배치·순찰(moves>=1)·보너스 지급·재로드 유지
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
BUILD = 'M6.6.1'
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
HELP655_JS = r"""
  function hash655(s){ let h=2166136261; for(let i=0;i<s.length;i++){ h^=s.charCodeAt(i); h=(h*16777619)>>>0; } return h.toString(16); }
  function idx655(){ return JSON.parse(localStorage.getItem('ha_v4_index') || 'null'); }
  function slotOf655(id){ const idx = idx655(); return (idx && idx.slots) ? idx.slots.find(x => x.id === id) : null; }
  function writeRec655(slotId, buf, rec){ localStorage.setItem('ha_v4_slot_' + slotId + '_' + buf, JSON.stringify(rec)); }
  function makeRec655(slotId, rev, savedAt, snap){ const body = JSON.stringify(snap); return { schema: 4, slotId: slotId, revision: rev, savedAt: savedAt, state: body, checksum: hash655(body) }; }
  function corruptSnap655(kind){
    const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
    if (kind === 'stray') {
      const bedId = Object.keys(__HA.ITEM_BY_ID).find(k => (__HA.ITEM_BY_ID[k].zoneTags || []).indexOf('bed') !== -1);
      const it = { uid: 'amb655_x_' + Math.floor(Math.random()*1e6), itemId: bedId, x: 20, y: 12, rot: 0, state: 'ready', paidPrice: 60, paidTxId: 'tx_amb655', paidCost: 60, source: 'paid', reserved: [], progress: 1, broken: 0 };
      snap.m61.floors[3].instances.push(it);
      return { snap: snap, uid: it.uid };
    }
    return { snap: snap };
  }
  function corruptActiveSlot655(slotId, kind){
    const slot = slotOf655(slotId);
    const curBuf = (slot.buf === 'A' || slot.buf === 'B') ? slot.buf : 'A';
    const rev = (slot.revision || 0) + 1;
    const now = Date.now();
    const c = corruptSnap655(kind);
    writeRec655(slotId, curBuf, makeRec655(slotId, rev, now, c.snap));
    const idx = idx655(); const s = idx.slots.find(x => x.id === slotId); s.revision = rev; s.updatedAt = now; s.buf = curBuf; localStorage.setItem('ha_v4_index', JSON.stringify(idx));
    return { buf: curBuf, rev: rev, savedAt: now, uid: c.uid || null };
  }
  /* 정상 버퍼까지 오염본으로 덮어 '두 버퍼 모두 오염 + 정상 후보는 핀에만' 상태 만들기(인덱스 revision 은 그대로 → revision_future 아님) */
  function corruptOtherBuffer655(slotId){
    const slot = slotOf655(slotId);
    const curBuf = (slot.buf === 'A' || slot.buf === 'B') ? slot.buf : 'A';
    const other = curBuf === 'A' ? 'B' : 'A';
    const c = corruptSnap655('stray');
    writeRec655(slotId, other, makeRec655(slotId, slot.revision || 1, slot.updatedAt || Date.now(), c.snap));
    return { other: other, rev: slot.revision, savedAt: slot.updatedAt };
  }
  function lockV4Writes655(){
    try {
      if (Storage.prototype.setItem && Storage.prototype.setItem.__m655Lock) return true;
      const _orig = Storage.prototype.setItem;
      Storage.prototype.__m655OrigSet = _orig;
      const w = function(k, v){ const ks = String(k); if (ks.indexOf('ha_v4_') === 0) return; return _orig.call(this, k, v); };
      w.__m655Lock = true;
      Storage.prototype.setItem = w;
      return true;
    } catch(e){ return false; }
  }
  function unlockV4Writes655(){
    try { if (Storage.prototype.__m655OrigSet) { Storage.prototype.setItem = Storage.prototype.__m655OrigSet; return true; } return false; } catch(e){ return false; }
  }
  function mockSlotFail655(slotId){
    const _orig = Storage.prototype.setItem;
    Storage.prototype.__m655RealSet = _orig;
    const pref = 'ha_v4_slot_' + slotId + '_';
    Storage.prototype.setItem = function(k, v){ if (String(k).indexOf(pref) === 0) throw new DOMException('QuotaExceededError', 'QuotaExceededError'); return _orig.call(this, k, v); };
    return true;
  }
  function mockIndexFail655(){
    const _orig = Storage.prototype.setItem;
    Storage.prototype.__m655RealSet = _orig;
    Storage.prototype.setItem = function(k, v){ if (String(k) === 'ha_v4_index') throw new DOMException('QuotaExceededError', 'QuotaExceededError'); return _orig.call(this, k, v); };
    return true;
  }
  function unmock655(){ try { if (Storage.prototype.__m655RealSet) { Storage.prototype.setItem = Storage.prototype.__m655RealSet; delete Storage.prototype.__m655RealSet; return true; } return false; } catch(e){ return false; } }
  function pinKeys655(){
    const o = []; try { for (let i=0;i<localStorage.length;i++){ const k=localStorage.key(i); if (k && k.indexOf('ha_m654_restore_candidate_') === 0) o.push(k); } } catch(e){}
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
  const pinKeys = []; try { for (let i=0;i<localStorage.length;i++){ const k=localStorage.key(i); if (k && k.indexOf('ha_m654_restore_candidate_')===0) pinKeys.push(k); } } catch(e){}
  let idx = null; try { idx = JSON.parse(localStorage.getItem('ha_v4_index') || 'null'); } catch(e){}
  return { counts: fl.map(x => x.instances.length), corrupt: !!(__HA_M61__.audit() || {}).corrupt,
    audit: __HA_M61__.audit(), integrity: __HA_M61__.integrity(), corruption: ci,
    pin: pin ? { key: pin.key, slotId: pin.slotId, buf: pin.buf, revision: pin.revision, savedAt: pin.savedAt, checksum: pin.checksum, stateLen: (pin.state || '').length } : null,
    pinKeys: pinKeys, preRestore: pre, keys: keys, idxRaw: localStorage.getItem('ha_v4_index'), idx: idx,
    slotId: (function(){ try { return __HA_M34__.activeSlot().id; } catch(e){ return null; } })(),
    slotName: (function(){ try { return __HA_M34__.activeSlot().name; } catch(e){ return null; } })(),
    toast: (document.getElementById('toast') || {}).textContent || '',
    chip: (function(){ const c=document.getElementById('m652AuditChip'); return c ? (c.textContent||'').split(/\s+/).join(' ').trim() : null; })(),
    hasRestoreBtn: !!document.getElementById('m652RestoreBtn'),
    modalShow: !!(document.getElementById('modalBg') && document.getElementById('modalBg').classList.contains('show')),
    confirmBox: !!document.getElementById('m653Confirm'),
    errs: (window.__HA_DIAG__ && __HA_DIAG__.errors) ? __HA_DIAG__.errors.slice(0, 5) : [] };
}
"""


def install_toast_observer(pg):
    pg.evaluate("""() => {
      if (window.__m655ToastObs) return;
      window.__m655Toasts = [];
      const el = document.getElementById('toast');
      if (!el) return;
      window.__m655ToastObs = new MutationObserver(function(){
        const t = (el.textContent || '').trim();
        if (t && window.__m655Toasts[window.__m655Toasts.length - 1] !== t) { window.__m655Toasts.push(t); if (window.__m655Toasts.length > 30) window.__m655Toasts.shift(); }
      });
      window.__m655ToastObs.observe(el, { childList: true, characterData: true, subtree: true, attributes: true });
    }""")


def clear_toasts(pg):
    pg.evaluate("() => { window.__m655Toasts = []; }")


def get_toasts(pg):
    return pg.evaluate("() => (window.__m655Toasts || []).slice()")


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
      const titleEl = document.getElementById('modalTitle');
      const tcs = titleEl ? getComputedStyle(titleEl) : null;
      const tr = titleEl ? titleEl.getBoundingClientRect() : null;
      const tag = document.querySelector('#m653Confirm .m653-cf-tag');
      const tagR = tag ? tag.getBoundingClientRect() : null;
      const boxR = box ? box.getBoundingClientRect() : null;
      const rowSpan = document.querySelector('#m653Confirm .m653-cf-row span');
      const rowCs = rowSpan ? getComputedStyle(rowSpan) : null;
      const det = document.querySelector('#m653Confirm details.m653-det');
      return { show: !!(mb && mb.classList.contains('show')), hasBox: !!box, title: titleEl ? titleEl.textContent : '',
        body: body, cancel: btnC ? (btnC.textContent || '').trim() : null, confirm: btnO ? (btnO.textContent || '').trim() : null,
        titleRect: tr ? { w: Math.round(tr.width), h: Math.round(tr.height) } : null,
        titleFont: tcs ? parseFloat(tcs.fontSize) : null, titleLine: tcs ? tcs.lineHeight : null, titleWB: tcs ? tcs.wordBreak : null,
        tagText: tag ? (tag.textContent || '').trim() : null,
        tagRect: tagR ? { x: Math.round(tagR.x), y: Math.round(tagR.y), w: Math.round(tagR.width), h: Math.round(tagR.height), right: Math.round(tagR.right) } : null,
        boxRight: boxR ? Math.round(boxR.right) : null,
        rowWordBreak: rowCs ? rowCs.wordBreak : null,
        detExists: !!det, detText: det ? (det.textContent || '') : null, detOpen: det ? !!det.open : null,
        bodyHTML: (document.getElementById('modalBody') || {}).innerHTML || '' };
    }""")


def buffers_of(pg, slot):
    return pg.evaluate("(arg) => { const o={}; for (const bf of ['A','B']) o[bf]=localStorage.getItem('ha_v4_slot_'+arg.slot+'_'+bf); o.idx=localStorage.getItem('ha_v4_index'); o.pin=localStorage.getItem('ha_m654_restore_candidate_'+arg.slot); o.first=localStorage.getItem('ha_m653_first_backup_'+arg.slot); o.pre=localStorage.getItem('ha_m653_pre_restore_'+arg.slot); return o; }", {'slot': slot})


def prep_both_buffers_corrupt_with_pin(b, URL, hotel_name):
    """A/B 두 버퍼 모두 오염 + 정상 후보가 핀에만 남은 상태 준비 후 (ctx, pg, errs, slotA, base_counts, pin) 반환"""
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("(n) => { __HA_M34__.renameSlot(n); }", hotel_name)
    setup = pg.evaluate(SETUP_A_JS)
    slotA = setup['slotId']
    base_counts = setup['counts']
    assert_true(setup['rooms'] == ['valid'] * 4 and setup['r5'] == 'valid', ('준비 실패', setup))
    # 1단계: 활성 버퍼만 오염 → reload → 정상 반대 버퍼가 핀 고정
    pg.evaluate("(arg) => {" + HELP655_JS + r"""
      corruptActiveSlot655(arg.slotA, 'stray');
      lockV4Writes655();
    }""", {'slotA': slotA})
    pg.wait_for_timeout(100)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(300)
    st0 = pg.evaluate(READ_STATE_JS)
    assert_true(st0['corrupt'] is True and st0['pin'] is not None, ('S: 1단계 핀 후보 생성', st0['pin'], st0['corruption']))
    pin_buf = st0['pin']['buf']
    # 2단계: 핀에 남은 정상 버퍼까지 오염본으로 덮어 '핀에만 정상 후보' 상태
    pg.evaluate("(arg) => {" + HELP655_JS + r"""
      corruptOtherBuffer655(arg.slotA);
    }""", {'slotA': slotA})
    pg.wait_for_timeout(100)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(300)
    st1 = pg.evaluate(READ_STATE_JS)
    ci1 = st1['corruption'] or {}
    scan = ci1.get('lastScan') or {}
    rj = [r.get('reason') for r in (scan.get('rejected') or [])]
    print('[prep both]', json.dumps({'slotA': slotA, 'pinBuf': pin_buf, 'corrupt': st1['corrupt'], 'counts': st1['counts'], 'pin': st1['pin'] and st1['pin']['buf'], 'pinState': (scan.get('pin') or {}).get('state'), 'rejected': rj, 'priorGood': bool(ci1.get('priorGood'))}, ensure_ascii=False)[:600])
    assert_true(st1['corrupt'] is True and st1['counts'] != base_counts, ('prep: 두 버퍼 오염 상태', st1['counts'], base_counts))
    assert_true(st1['pin'] is not None and st1['pin']['buf'] == pin_buf, ('prep: 핀 후보 유지', st1['pin']))
    assert_true(bool(ci1.get('priorGood')) and ci1['priorGood'].get('pinned') is True, ('prep: priorGood 는 핀 고정본', ci1.get('priorGood')))
    assert_true((scan.get('pin') or {}).get('state') == 'valid', ('prep: 핀 상태 valid', scan.get('pin')))
    assert_true('revision_future' not in rj, ('prep: 버퍼 거절 사유에 revision_future 없음', rj))
    return ctx, pg, errs, slotA, base_counts, st1


# =============================================================================
# S0 — 정적 검사
# =============================================================================
def scenario_s0_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    bld = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    m651 = (PARTS / 'm651_fixes.js').read_text(encoding='utf-8')
    m61 = (PARTS / 'm61_floors.js').read_text(encoding='utf-8')
    m34 = (PARTS / 'm34_extras.js').read_text(encoding='utf-8')
    m64 = (PARTS / 'm64_quests_and_topfloors.js').read_text(encoding='utf-8')
    m40 = (PARTS / 'm40_extras.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes_p = PROJ / 'M6_5_5_NOTES.md'
    notes = notes_p.read_text(encoding='utf-8') if notes_p.exists() else ''
    chk = {
        'build_tag': f'BUILD={BUILD}' in html and f'data-build-end="{BUILD}"' in html,
        'diag_build': f"build: '{BUILD}'" in html,
        'm61_commit_tokens': all(s in m61 for s in ['m655VerifyCommittedSlot', 'commit_save_failed', 'commit_index_failed', 'commit_readback_failed', 'lastRestoreFail', 'pinPreserved', 'savedOk && commit && commit.ok', 'revBefore + 1']),
        'm34_commit_tokens': all(s in m34 for s in ['lastSaveFail', 'm34SaveMarkDiag', 'rollbackM34Save', "'index_write'", "'index_readback'", 'idxSlot.revision !== slot.revision']),
        'ui_tokens': all(s in m651 for s in ['복원 저장이 완료되지 않았어요', '후보와 백업은 안전해요', 'm653-cf-tag', 'm653-det', 'word-break:keep-all', '↩ 이전 정상 저장본으로 복원', 'commitFail']),
        'html_tokens': all(s in html for s in ['m655VerifyCommittedSlot', 'commit_index_failed', 'm653-cf-tag', 'lastSaveFail']),
        'm64_hire_tokens': all(s in m64 for s in ['M655_FAC_ROLE_ZONE', 'm655FacilityRoleVisible', 'm655HireRoles', 'hire: 120', 'hire: 100', 'hire: 150', 'hire: 180']),
        'm40_hire_tokens': 'hireRoles' in m40,
        'docs_readme': f'BUILD={BUILD}' in readme and 'tests/m655_commit_failclosed_qa.py' in readme and '나홀로 호텔 키우기' in readme,
        'docs_roadmap': f'BUILD={BUILD}' in roadmap and 'tests/m655_commit_failclosed_qa.py' in roadmap,
        'docs_notes': len(notes) > 500 and 'M6.5.6' in notes and 'tests/m655_commit_failclosed_qa.py' in notes,
        'readme_clean': ('@gmail' not in readme) and ('user_saved_values' not in readme),
    }
    bad = [k for k, v in chk.items() if not v]
    print('[S0]', json.dumps(chk, ensure_ascii=False))
    assert_true(not bad, ('S0 정적 검사 실패', bad))
    report['S0'] = chk


# =============================================================================
# S1 — 슬롯 버퍼 저장 실패 주입 (핀 유지·재시도 성공)
# =============================================================================
def scenario_s1_slot_save_fail(b, URL, report):
    ctx, pg, errs, slotA, base_counts, st1 = prep_both_buffers_corrupt_with_pin(b, URL, '커밋 실패 호텔')
    corrupt_counts = st1['counts']
    open_inspect_panel(pg)
    suppress_quests(pg)
    pg.wait_for_timeout(150)

    # 모달 열기 — P2 확인(제목·태그) 겸 모달 스크린샷
    assert_true(pg.evaluate("() => !!document.getElementById('m652RestoreBtn')"), ('S1: 복원 버튼 노출',))
    pg.click('#m652RestoreBtn')
    pg.wait_for_timeout(350)
    modal = read_modal(pg)
    print('[S1 modal]', json.dumps({k: (modal[k] if k != 'body' else modal[k][:360]) for k in ('show', 'hasBox', 'title', 'cancel', 'confirm', 'tagText', 'titleRect', 'titleFont', 'rowWordBreak')}, ensure_ascii=False))
    assert_true(modal['show'] and modal['hasBox'], ('S1: 확인 모달', modal['show']))
    body_t = modal['body'] or ''
    assert_true('대상 호텔' in body_t and '커밋 실패 호텔' in body_t, ('S1: ① 대상 호텔', body_t[:200]))
    assert_true('슬롯 ID' in body_t and slotA in body_t, ('S1: ② 슬롯 ID', body_t[:200]))
    assert_true('백업 시각' in body_t and re.search(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}', body_t) and '게임일차' in body_t, ('S1: ③ 백업 시각·일차', body_t[:260]))
    assert_true('후보 고정됨' in body_t, ('S1: 핀 후보 표시', body_t[:300]))
    assert_true('현재 상태는 별도 백업 후 복원됩니다' in body_t and '실패 시 복원 중단' in body_t, ('S1: 별도 백업·fail-closed 안내', body_t[:300]))
    p_modal = SHOTS / '_m655_s1_modal.png'
    pg.screenshot(path=str(p_modal))

    # 모킹: ha_v4_slot_<slotId>_* setItem 실패
    pg.evaluate("(arg) => {" + HELP655_JS + " mockSlotFail655(arg.slotA); }", {'slotA': slotA})
    before = buffers_of(pg, slotA)
    api1 = pg.evaluate("() => __HA_M61__.restorePriorGood()")
    print('[S1 api fail]', json.dumps(api1, ensure_ascii=False))
    assert_true(api1.get('ok') is False and api1.get('reason') == 'commit_save_failed', ('S1: API 반환 commit_save_failed', api1))
    assert_true(api1.get('pinPreserved') is True and api1.get('saveStage') == 'slot_write', ('S1: 핀 보존·실패 단계', api1))
    mid = buffers_of(pg, slotA)
    st_mid = pg.evaluate(READ_STATE_JS)
    print('[S1 after api fail]', json.dumps({'corrupt': st_mid['corrupt'], 'counts': st_mid['counts'], 'pinKeys': st_mid['pinKeys'], 'pre': st_mid['preRestore'] and st_mid['preRestore']['stateLen'], 'lastRestoreFail': (st_mid['integrity'] or {}).get('lastRestoreFail'), 'guard': pg.evaluate('() => __HA_M61__.autosaveGuard()')}, ensure_ascii=False)[:800])
    assert_true(st_mid['corrupt'] is True and st_mid['counts'] == corrupt_counts, ('S1: 실패 후 오염 상태 유지(성공 오표시 0)', st_mid['counts'], corrupt_counts))
    assert_true((PIN_PREFIX + slotA) in st_mid['pinKeys'] and mid['pin'] == before['pin'], ('S1: 핀 키 절대 삭제 금지(보존)', st_mid['pinKeys']))
    assert_true(mid['A'] == before['A'] and mid['B'] == before['B'] and mid['idx'] == before['idx'], ('S1: A/B/인덱스 바이트 동일(롤백)',))
    assert_true(st_mid['preRestore'] and st_mid['preRestore'].get('hasState'), ('S1: pre_restore 보존', st_mid['preRestore']))
    lrf = (st_mid['integrity'] or {}).get('lastRestoreFail')
    assert_true(lrf and lrf.get('reason') == 'commit_save_failed' and lrf.get('pinPreserved') is True, ('S1: lastRestoreFail 기록', lrf))
    guard = pg.evaluate("() => __HA_M61__.autosaveGuard()")
    assert_true(guard and guard.get('block') is True, ('S1: 자동저장 보호 유지', guard))

    # UI 경로 — [복원 실행] 클릭(모달은 api 호출 전에 열려 있었지만 상태 유지 중) → 실패 토스트·모달 유지
    suppress_quests(pg)
    pg.wait_for_timeout(100)
    if not read_modal(pg)['show']:
        pg.click('#m652RestoreBtn'); pg.wait_for_timeout(300)
    install_toast_observer(pg)
    clear_toasts(pg)
    pg.click('#m653RestoreConfirmBtn')
    pg.wait_for_timeout(700)
    toasts = get_toasts(pg)
    st_ui = pg.evaluate(READ_STATE_JS)
    print('[S1 ui fail]', json.dumps({'toasts': [t[:70] for t in toasts[-4:]], 'modalShow': st_ui['modalShow'], 'corrupt': st_ui['corrupt'], 'pinKeys': st_ui['pinKeys']}, ensure_ascii=False)[:600])
    assert_true(any('복원 저장이 완료되지 않았어요' in t and '후보와 백업은 안전해요' in t and '다시 시도' in t for t in toasts), ('S1: 저장 미완료 안내 토스트', toasts[-4:]))
    assert_true(not any('복원했어요' in t for t in toasts), ('S1: 거짓 성공 토스트 0', toasts[-4:]))
    assert_true(st_ui['modalShow'] is True and st_ui['hasRestoreBtn'] is True, ('S1: 재시도 모달·복원 버튼 유지', st_ui['modalShow'], st_ui['hasRestoreBtn']))
    assert_true((PIN_PREFIX + slotA) in st_ui['pinKeys'] and st_ui['corrupt'] is True, ('S1: UI 실패 후에도 핀·오염 유지', st_ui['pinKeys']))
    p_fail = SHOTS / '_m655_s1_fail.png'
    pg.screenshot(path=str(p_fail))

    # 모킹 해제 후 재시도 — 현재 열린 모달의 [복원 실행]
    pg.evaluate("() => {" + HELP655_JS + " unmock655(); }")
    clear_toasts(pg)
    pg.click('#m653RestoreConfirmBtn')
    pg.wait_for_timeout(1000)
    toasts_ok = get_toasts(pg)
    res = pg.evaluate(READ_STATE_JS)
    print('[S1 retry ok]', json.dumps({'toasts': [t[:60] for t in toasts_ok[-4:]], 'corrupt': res['corrupt'], 'counts': res['counts'], 'modalShow': res['modalShow'], 'pinKeys': res['pinKeys'], 'lastRestore': (res['integrity'] or {}).get('lastRestore')}, ensure_ascii=False)[:700])
    assert_true(any('복원했어요' in t for t in toasts_ok), ('S1: 재시도 성공 토스트', toasts_ok[-4:]))
    assert_true(res['confirmBox'] is False, ('S1: 성공 후 확인 모달 닫힘', res['confirmBox'], res['modalShow']))
    assert_true(res['corrupt'] is False and res['counts'] == base_counts, ('S1: 재시도 성공 — 정상 복원', res['counts'], base_counts, res['audit']))
    assert_true(len(res['pinKeys']) == 0 and res['pin'] is None, ('S1: 커밋 검증 후 핀 제거', res['pinKeys']))
    lr = (res['integrity'] or {}).get('lastRestore') or {}
    assert_true(lr.get('fromPin') is True and (lr.get('commit') or {}).get('verified') is True, ('S1: lastRestore fromPin·commit.verified', lr))
    assert_true(res['preRestore'] and res['preRestore'].get('hasState'), ('S1: pre_restore 유지', res['preRestore']))

    p_after = SHOTS / '_m655_s1_after.png'
    for _ in range(3):
        pg.evaluate("() => { try { if (__HA.G.m64) { __HA.G.m64.pendingPopup = null; for (const k in (__HA.G.m64.quests || {})) __HA.G.m64.quests[k].prompted = true; } } catch(e0){} try { if (typeof closeModal === 'function') closeModal(); } catch(e1){} try { const mb=document.getElementById('modalBg'); if (mb) mb.classList.remove('show'); } catch(e2){} try { const ip=document.getElementById('inspectPanel'); if (ip) ip.classList.remove('show'); } catch(e3){} try { __HA_M61__.switchFloor(0, {force:true}); } catch(e4){} }")
        pg.wait_for_timeout(250)
    pg.screenshot(path=str(p_after))

    # 양쪽(A/B) 재저장·재검증 → reload → 정상 영업·체크인 재개
    sav = pg.evaluate("(arg) => {" + HELP655_JS + r"""
      try { __HA.saveState(true); __HA.saveState(true); } catch(e){}
      return { a: __HA_M61__.verifySlotRecord(arg.slotA, 'A'), b: __HA_M61__.verifySlotRecord(arg.slotA, 'B'), lastSaveFail: (window.__HA_M34__.lastSaveFail ? window.__HA_M34__.lastSaveFail() : null) };
    }""", {'slotA': slotA})
    print('[S1 resave]', json.dumps({'a': sav['a'].get('ok'), 'b': sav['b'].get('ok'), 'era': sav['a'].get('reason'), 'erb': sav['b'].get('reason'), 'lastSave': sav['lastSaveFail']}, ensure_ascii=False))
    assert_true(sav['a'].get('ok') is True and sav['b'].get('ok') is True, ('S1: 복원 후 양쪽 A/B 버퍼 검증 통과', sav))
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(300)
    r2 = pg.evaluate(READ_STATE_JS)
    print('[S1 reload]', json.dumps({'counts': r2['counts'], 'corrupt': r2['corrupt'], 'chip': r2['chip'], 'slot': r2['slotName']}, ensure_ascii=False)[:300])
    assert_true(r2['corrupt'] is False and r2['counts'] == base_counts and r2['chip'] is None, ('S1: 재로드 후에도 정상', r2['counts'], base_counts, r2['audit']))
    cin = pg.evaluate(r"""() => {
      const G = __HA.G; G.spawnT = 0.2;
      const c0 = G.stats.checkins || 0, rev0 = G.stats.reviewsTotal || 0;
      for (let i = 0; i < 600; i++) { __HA.simulate(0.5); }
      return { before: c0, after: G.stats.checkins || 0, guests: G.guests.length, day: G.day, cash: Math.round(G.cash), reviews: (G.stats.reviewsTotal || 0) - rev0, errs: (window.__HA_DIAG__.errors || []).slice(0, 3) };
    }""")
    print('[S1 checkin]', json.dumps(cin, ensure_ascii=False)[:400])
    assert_true(cin['after'] > cin['before'], ('S1: 체크인 재개(실제 증가)', cin))
    assert_true(len(errs) == 0, ('S1 errs', errs[:4]))

    compose([str(p_modal), str(p_fail), str(p_after)],
            'M6.5.6 복원 커밋 read-back·핀 유지 — 저장 실패 주입에도 후보 보존·재시도 성공',
            '두 버퍼 오염 + 핀 후보만 남음 → 슬롯 저장 실패 주입 → commit_save_failed · 핀/pre_restore 보존 · 재시도 → 정상 복원(체크인 %d→%d)'
            % (cin['before'], cin['after']),
            ['확인 모달 (제목 한 줄·B버퍼 r42 후보 고정됨 태그)',
             '저장 실패 — 저장 미완료 안내·모달 유지·핀 보존',
             '모킹 해제 후 재시도 성공 — 정상 복원·체크인 재개'],
            'tests/m655_commit_failclosed_qa.py S1 · m655_commit_failclosed_and_modal.png',
            str(SHOTS / 'm655_commit_failclosed_and_modal.png'))

    report['S1'] = {'slotId': slotA, 'baseCounts': base_counts, 'corruptCounts': corrupt_counts,
                    'apiFail': api1, 'modal': {'title': modal['title'], 'tagText': modal['tagText'], 'body': modal['body'][:600]},
                    'toastsFail': [t[:80] for t in toasts[-3:]], 'pinPreserved': True, 'buffersUnchanged': True,
                    'retry': {'toasts': [t[:60] for t in toasts_ok[-3:]], 'counts': res['counts'], 'corrupt': False, 'pinCleared': True},
                    'resave': {'a': sav['a'].get('ok'), 'b': sav['b'].get('ok')}, 'checkin': cin,
                    'shot': 'm655_commit_failclosed_and_modal.png'}
    ctx.close()


# =============================================================================
# S2 — 인덱스 쓰기 실패 주입 · m34Save 직접 롤백
# =============================================================================
def scenario_s2_index_fail(b, URL, report):
    out = {}
    # (a) 클린 호텔에서 m34Save 직접 롤백 확인
    ctx, pg, errs = boot(b, URL)
    setup = pg.evaluate(SETUP_A_JS)
    slotA0 = setup['slotId']
    b0 = buffers_of(pg, slotA0)
    rr = pg.evaluate("(arg) => {" + HELP655_JS + r"""
      mockIndexFail655();
      let okSave = null;
      try { okSave = __HA.saveState(true); } catch(e){ okSave = 'threw:' + String(e); }
      const diag = (window.__HA_M34__.lastSaveFail ? window.__HA_M34__.lastSaveFail() : null);
      const between = { A: localStorage.getItem('ha_v4_slot_' + arg.slotA + '_A'), B: localStorage.getItem('ha_v4_slot_' + arg.slotA + '_B'), idx: localStorage.getItem('ha_v4_index') };
      unmock655();
      const va = __HA_M61__.verifySlotRecord(arg.slotA, 'A');
      const vb = __HA_M61__.verifySlotRecord(arg.slotA, 'B');
      return { okSave: okSave, diag: diag, between: between, va: va, vb: vb };
    }""", {'slotA': slotA0})
    print('[S2a m34Save rollback]', json.dumps({'okSave': rr['okSave'], 'diag': rr['diag'], 'va': rr['va'].get('ok'), 'vb': rr['vb'].get('ok'), 'sameA': rr['between']['A'] == b0['A'], 'sameB': rr['between']['B'] == b0['B'], 'sameIdx': rr['between']['idx'] == b0['idx']}, ensure_ascii=False)[:600])
    assert_true(rr['okSave'] is False, ('S2a: 인덱스 실패 시 saveState false', rr['okSave']))
    assert_true(rr['diag'] and rr['diag'].get('stage') == 'index_write', ('S2a: lastSaveFail stage=index_write', rr['diag']))
    assert_true(rr['between']['A'] == b0['A'] and rr['between']['B'] == b0['B'] and rr['between']['idx'] == b0['idx'], ('S2a: 버퍼·인덱스 롤백(바이트 동일)',))
    assert_true(rr['va'].get('ok') is True and rr['vb'].get('ok') is True, ('S2a: 롤백 후 양쪽 버퍼 검증 통과(revision_future 0)', rr['va'], rr['vb']))
    ok2 = pg.evaluate("() => { let r1 = null, r2 = null; try { r1 = __HA.saveState(true); r2 = __HA.saveState(true); } catch(e){} return { r1: r1, r2: r2, a: __HA_M61__.verifySlotRecord(arguments[0] || '', 'A') }; }".replace("arguments[0] || ''", json.dumps(slotA0)))
    print('[S2a retry save]', json.dumps({'r1': ok2.get('r1'), 'r2': ok2.get('r2'), 'a': (ok2.get('a') or {}).get('ok'), 'reason': (ok2.get('a') or {}).get('reason')}, ensure_ascii=False))
    assert_true(ok2.get('r1') is True and ok2.get('r2') is True, ('S2a: 모킹 해제 후 저장 성공', ok2))
    assert_true(len(errs) == 0, ('S2a errs', errs[:4]))
    out['a_m34Save_rollback'] = {'okSave': rr['okSave'], 'stage': rr['diag'].get('stage'), 'buffersRolledBack': True, 'verifyBothOk': True, 'retrySave': True}
    ctx.close()

    # (b) 복원 커밋 중 인덱스 쓰기 실패 → commit_index_failed · 핀 보존 · 재시도 성공
    ctx, pg, errs, slotA, base_counts, st1 = prep_both_buffers_corrupt_with_pin(b, URL, '인덱스 실패 호텔')
    corrupt_counts = st1['counts']
    pg.evaluate("(arg) => {" + HELP655_JS + " mockIndexFail655(); }", {'slotA': slotA})
    before = buffers_of(pg, slotA)
    api = pg.evaluate("() => __HA_M61__.restorePriorGood()")
    print('[S2b api index fail]', json.dumps(api, ensure_ascii=False))
    assert_true(api.get('ok') is False and api.get('reason') == 'commit_index_failed', ('S2b: API 반환 commit_index_failed', api))
    assert_true(api.get('pinPreserved') is True and api.get('saveStage') in ('index_write', 'index_readback'), ('S2b: 핀 보존·단계', api))
    after = buffers_of(pg, slotA)
    st = pg.evaluate(READ_STATE_JS)
    scan = (st['corruption'] or {}).get('lastScan') or {}
    rj = [r.get('reason') for r in (scan.get('rejected') or [])]
    print('[S2b after]', json.dumps({'corrupt': st['corrupt'], 'counts': st['counts'], 'pinKeys': st['pinKeys'], 'sameA': after['A'] == before['A'], 'sameB': after['B'] == before['B'], 'sameIdx': after['idx'] == before['idx'], 'samePin': after['pin'] == before['pin'], 'rejected': rj, 'pinState': (scan.get('pin') or {}).get('state'), 'lastRestoreFail': (st['integrity'] or {}).get('lastRestoreFail')}, ensure_ascii=False)[:800])
    assert_true(st['corrupt'] is True and st['counts'] == corrupt_counts, ('S2b: 실패 후 오염 유지', st['counts']))
    assert_true((PIN_PREFIX + slotA) in st['pinKeys'] and after['pin'] == before['pin'], ('S2b: 핀 보존', st['pinKeys']))
    assert_true(after['A'] == before['A'] and after['B'] == before['B'] and after['idx'] == before['idx'], ('S2b: 버퍼·인덱스 롤백(바이트 동일)',))
    assert_true('revision_future' not in rj, ('S2b: revision_future 미발생', rj))
    # 재스캔·버퍼 검증에도 revision_future 0
    rs = pg.evaluate("(arg) => {" + HELP655_JS + r"""
      const res = __HA_M61__.rescanPriorGood();
      const va = __HA_M61__.verifySlotRecord(arg.slotA, 'A');
      const vb = __HA_M61__.verifySlotRecord(arg.slotA, 'B');
      const scan = (res && res.lastScan) || {};
      return { priorGood: !!res.priorGood, pinState: (scan.pin || {}).state, rejected: (scan.rejected || []).map(r => r.reason), va: va.reason || 'ok', vb: vb.reason || 'ok' };
    }""", {'slotA': slotA})
    print('[S2b rescan]', json.dumps(rs, ensure_ascii=False))
    assert_true(rs['priorGood'] is True and rs['pinState'] == 'valid', ('S2b: 재스캔 후에도 핀 후보 유효', rs))
    assert_true('revision_future' not in rs['rejected'] and rs['va'] != 'revision_future' and rs['vb'] != 'revision_future', ('S2b: revision_future 미발생(버퍼 검증 포함)', rs))
    lrf = (st['integrity'] or {}).get('lastRestoreFail') or {}
    assert_true(lrf.get('reason') == 'commit_index_failed' and lrf.get('pinPreserved') is True, ('S2b: lastRestoreFail commit_index_failed', lrf))

    # 모킹 해제 후 UI 재시도 성공
    pg.evaluate("() => {" + HELP655_JS + " unmock655(); }")
    open_inspect_panel(pg)
    suppress_quests(pg)
    pg.wait_for_timeout(150)
    install_toast_observer(pg)
    clear_toasts(pg)
    pg.click('#m652RestoreBtn')
    pg.wait_for_timeout(350)
    md = read_modal(pg)
    assert_true(md['show'] and md['confirm'] == '복원 실행', ('S2b: 재시도 확인 모달', md['show']))
    pg.click('#m653RestoreConfirmBtn')
    pg.wait_for_timeout(1000)
    toasts = get_toasts(pg)
    res = pg.evaluate(READ_STATE_JS)
    print('[S2b retry]', json.dumps({'toasts': [t[:60] for t in toasts[-3:]], 'corrupt': res['corrupt'], 'counts': res['counts'], 'pinKeys': res['pinKeys'], 'lastRestore': (res['integrity'] or {}).get('lastRestore')}, ensure_ascii=False)[:600])
    assert_true(any('복원했어요' in t for t in toasts), ('S2b: 재시도 성공 토스트', toasts[-4:]))
    assert_true(res['corrupt'] is False and res['counts'] == base_counts, ('S2b: 재시도 성공 정상 복원', res['counts'], base_counts, res['audit']))
    assert_true(len(res['pinKeys']) == 0, ('S2b: 성공 후 핀 제거', res['pinKeys']))
    assert_true((res['integrity'] or {}).get('lastRestoreFail') is None, ('S2b: 성공 후 lastRestoreFail 해제',))
    sav = pg.evaluate("(arg) => {" + HELP655_JS + r"""
      try { __HA.saveState(true); __HA.saveState(true); } catch(e){}
      return { a: __HA_M61__.verifySlotRecord(arg.slotA, 'A').ok, b: __HA_M61__.verifySlotRecord(arg.slotA, 'B').ok };
    }""", {'slotA': slotA})
    assert_true(sav['a'] and sav['b'], ('S2b: 복원 후 양쪽 버퍼 검증 통과', sav))
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(300)
    r3 = pg.evaluate(READ_STATE_JS)
    assert_true(r3['corrupt'] is False and r3['counts'] == base_counts, ('S2b: 재로드 후 정상', r3['counts'], r3['audit']))
    assert_true(len(errs) == 0, ('S2b errs', errs[:4]))
    out['b_index_commit_fail'] = {'api': api, 'pinPreserved': True, 'buffersRolledBack': True, 'noRevisionFuture': True, 'retryOk': True, 'counts': res['counts']}
    report['S2'] = out
    ctx.close()


# =============================================================================
# S3 — 정상 복원 경로 (30초 대기 + reload)
# =============================================================================
def scenario_s3_normal_path(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("() => { __HA_M34__.renameSlot('정상 복원 호텔'); }")
    setup = pg.evaluate(SETUP_A_JS)
    slotA = setup['slotId']
    base_counts = setup['counts']
    pg.evaluate("(arg) => {" + HELP655_JS + r"""
      corruptActiveSlot655(arg.slotA, 'stray');
      lockV4Writes655();
    }""", {'slotA': slotA})
    pg.wait_for_timeout(120)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(300)
    st0 = pg.evaluate(READ_STATE_JS)
    assert_true(st0['corrupt'] is True and (st0['corruption'] or {}).get('priorGood') is not None and st0['pin'] is not None, ('S3: 오염·핀 후보 준비', st0['pin']))
    before = buffers_of(pg, slotA)
    blocked0 = (st0['integrity'] or {}).get('autosaveBlocked', 0)
    for i in range(30):
        pg.wait_for_timeout(1000)
        if i % 2 == 0:
            pg.evaluate("() => { try { __HA.saveState(false); } catch(e){} }")
        if i in (5, 15, 25):
            pg.evaluate("() => { try { __HA.saveState(true); } catch(e){} }")
    after_wait = buffers_of(pg, slotA)
    st1 = pg.evaluate(READ_STATE_JS)
    blocked1 = (st1['integrity'] or {}).get('autosaveBlocked', 0)
    print('[S3 30s]', json.dumps({'blocked0': blocked0, 'blocked1': blocked1, 'A_same': before['A'] == after_wait['A'], 'B_same': before['B'] == after_wait['B'], 'idx_same': before['idx'] == after_wait['idx'], 'pin_same': before['pin'] == after_wait['pin']}, ensure_ascii=False))
    assert_true(blocked1 >= blocked0 + 8, ('S3: 30초 자동저장 반복 차단', blocked0, blocked1))
    assert_true(before['A'] == after_wait['A'] and before['B'] == after_wait['B'] and before['idx'] == after_wait['idx'] and before['pin'] == after_wait['pin'], ('S3: 30초 후 버퍼·인덱스·핀 불변',))
    # reload → UI → 복원 실행
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(300)
    st2 = pg.evaluate(READ_STATE_JS)
    assert_true(st2['corrupt'] is True and st2['pin'] is not None and (st2['corruption'] or {}).get('priorGood') is not None, ('S3: reload 후 후보 유지', st2['pin']))
    open_inspect_panel(pg)
    suppress_quests(pg)
    pg.wait_for_timeout(150)
    install_toast_observer(pg)
    clear_toasts(pg)
    pg.click('#m652RestoreBtn')
    pg.wait_for_timeout(350)
    md = read_modal(pg)
    assert_true(md['show'] and md['hasBox'], ('S3: 확인 모달', md['show']))
    pg.click('#m653RestoreConfirmBtn')
    pg.wait_for_timeout(1000)
    toasts = get_toasts(pg)
    res = pg.evaluate(READ_STATE_JS)
    print('[S3 restore]', json.dumps({'toasts': [t[:60] for t in toasts[-3:]], 'corrupt': res['corrupt'], 'counts': res['counts'], 'pinKeys': res['pinKeys']}, ensure_ascii=False)[:500])
    assert_true(any('복원했어요' in t for t in toasts) and not any('복원할 수 없어요' in t for t in toasts), ('S3: 복원 성공 토스트', toasts[-4:]))
    assert_true(res['corrupt'] is False and res['counts'] == base_counts, ('S3: counts 정확 복원', res['counts'], base_counts, res['audit']))
    assert_true(len(res['pinKeys']) == 0, ('S3: 핀 정리', res['pinKeys']))
    assert_true(res['preRestore'] and res['preRestore'].get('hasState'), ('S3: pre_restore 생성', res['preRestore']))
    sav = pg.evaluate("(arg) => {" + HELP655_JS + r"""
      try { __HA.saveState(true); __HA.saveState(true); } catch(e){}
      return { a: __HA_M61__.verifySlotRecord(arg.slotA, 'A'), b: __HA_M61__.verifySlotRecord(arg.slotA, 'B') };
    }""", {'slotA': slotA})
    assert_true(sav['a'].get('ok') is True and sav['b'].get('ok') is True, ('S3: 복원 후 A/B 모두 검증 통과', sav))
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(300)
    r2 = pg.evaluate(READ_STATE_JS)
    assert_true(r2['corrupt'] is False and r2['counts'] == base_counts and r2['chip'] is None, ('S3: 재로드 후 정상', r2['counts'], r2['audit']))
    cin = pg.evaluate(r"""() => {
      const G = __HA.G; G.spawnT = 0.2;
      const c0 = G.stats.checkins || 0;
      for (let i = 0; i < 600; i++) { __HA.simulate(0.5); }
      return { before: c0, after: G.stats.checkins || 0, day: G.day, cash: Math.round(G.cash), errs: (window.__HA_DIAG__.errors || []).slice(0, 3) };
    }""")
    print('[S3 checkin]', json.dumps(cin, ensure_ascii=False)[:300])
    assert_true(cin['after'] > cin['before'], ('S3: 체크인 재개', cin))
    assert_true(len(errs) == 0, ('S3 errs', errs[:4]))
    report['S3'] = {'slotId': slotA, 'counts': res['counts'], 'blocked': [blocked0, blocked1], 'pinCleared': True, 'resaveBothOk': True, 'checkin': cin}
    ctx.close()


# =============================================================================
# S4 — UI P2 확인 (제목 한 줄·태그 정렬·내부 키 숨김)
# =============================================================================
def scenario_s4_ui_p2(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("() => { __HA_M34__.renameSlot('UI 점검 호텔'); }")
    setup = pg.evaluate(SETUP_A_JS)
    slotA = setup['slotId']
    pg.evaluate("(arg) => {" + HELP655_JS + r"""
      corruptActiveSlot655(arg.slotA, 'stray');
      lockV4Writes655();
    }""", {'slotA': slotA})
    pg.wait_for_timeout(100)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(300)
    # 점검 패널 카드 — 내부 키 이름은 접힌 '자세히' 로만
    open_inspect_panel(pg)
    card = pg.evaluate(r"""() => {
      const c = document.getElementById('m652AuditCard');
      const det = c ? c.querySelector('details.m652-det') : null;
      return { exists: !!c, inner: c ? (c.innerText || '').split(/\s+/).join(' ').trim() : null,
        text: c ? (c.textContent || '').split(/\s+/).join(' ').trim() : null,
        detExists: !!det, detOpen: det ? !!det.open : null, detSummary: det ? (det.querySelector('summary') || {}).textContent : null,
        hasRestoreBtn: !!document.getElementById('m652RestoreBtn') };
    }""")
    print('[S4 card]', json.dumps({'inner': (card['inner'] or '')[:260], 'detExists': card['detExists'], 'detOpen': card['detOpen'], 'detSummary': card['detSummary']}, ensure_ascii=False))
    assert_true(card['exists'] and card['hasRestoreBtn'], ('S4: 점검 카드·복원 버튼', card))
    ci = card['inner'] or ''
    assert_true('ha_m653_' not in ci and 'ha_m654_' not in ci and 'ha_m651_corrupt_backup' not in ci, ('S4: 카드 일반 영역에 내부 키 이름 0', ci[:300]))
    assert_true('최초 원본은 안전한 백업에 보관해 두었어요' in ci and '최초 원본 백업 시각' in ci, ('S4: 카드 한글 설명', ci[:300]))
    assert_true(card['detExists'] and card['detOpen'] is False and card['detSummary'] == '자세히', ('S4: 카드 자세히(접힘) 영역', card['detExists'], card['detOpen'], card['detSummary']))
    assert_true('ha_m653_first_backup_' in (card['text'] or '') and '이전 키 ha_m651_corrupt_backup 호환 저장' in (card['text'] or ''), ('S4: 키 이름은 자세히 영역(DOM)에만 보존', (card['text'] or '')[:200]))

    suppress_quests(pg)
    pg.wait_for_timeout(100)
    pg.click('#m652RestoreBtn')
    pg.wait_for_timeout(350)
    md = read_modal(pg)
    print('[S4 modal]', json.dumps({k: (md[k] if k not in ('body', 'bodyHTML', 'detText') else (md[k] or '')[:200]) for k in ('show', 'title', 'titleRect', 'titleFont', 'titleLine', 'titleWB', 'tagText', 'tagRect', 'boxRight', 'rowWordBreak', 'detExists', 'detOpen', 'body')}, ensure_ascii=False)[:1200])
    assert_true(md['show'] and md['hasBox'], ('S4: 모달 열림', md['show']))
    # ① 제목 한 줄 (외톨이 '확인' 줄바꿈 0) — 제목 높이가 한 줄(line-height) 이내
    title = md['title'] or ''
    assert_true(title == '↩ 이전 정상 저장본으로 복원', ('S4: 모달 제목', title))
    assert_true('확인' not in title, ('S4: 외톨이 확인 제거', title))
    tr = md['titleRect'] or {}
    tf = md['titleFont'] or 15
    single_bound = tf * 2.2
    assert_true(tr.get('h', 999) <= single_bound, ('S4: 제목 한 줄(줄바꿈 0)', tr, tf, md['titleLine']))
    assert_true(md['titleWB'] == 'keep-all', ('S4: 제목 word-break keep-all', md['titleWB']))
    # ② word-break keep-all + 태그 정렬
    assert_true(md['rowWordBreak'] == 'keep-all', ('S4: 행 값 word-break keep-all', md['rowWordBreak']))
    assert_true(md['tagText'] and '버퍼 r' in md['tagText'] and '후보 고정됨' in md['tagText'], ('S4: 버퍼·후보 태그', md['tagText']))
    tag = md['tagRect'] or {}
    assert_true(tag.get('w', 0) > 20 and tag.get('h', 0) > 0 and tag.get('right', 9999) <= (md['boxRight'] or 0) + 1, ('S4: 태그 정렬(모달 내부, 줄바꿈 0)', tag, md['boxRight']))
    # ③ 모달 일반 영역 내부 키 이름 0 + 한글 설명 + 자세히
    body_t = md['body'] or ''
    assert_true('ha_m653_' not in body_t and 'ha_m654_' not in body_t and 'ha_m651_corrupt_backup' not in body_t, ('S4: 모달 일반 영역에 내부 키 이름 0', body_t[:300]))
    assert_true('현재 상태는 별도 백업 후 복원됩니다' in body_t and '실패 시 복원 중단' in body_t, ('S4: 모달 한글 설명', body_t[:300]))
    assert_true(md['detExists'] and md['detOpen'] is False, ('S4: 모달 자세히(접힘) 영역', md['detExists'], md['detOpen']))
    assert_true('ha_m653_pre_restore_' in (md['detText'] or ''), ('S4: 복원 전 백업 키는 자세히 영역에 보존', (md['detText'] or '')[:160]))
    assert_true((md['bodyHTML'] or '').count('m653-det') >= 1 and 'summary' in (md['bodyHTML'] or ''), ('S4: 자세히 details 마크업',))
    p_ui = SHOTS / '_m655_s4_modal.png'
    pg.screenshot(path=str(p_ui))
    assert_true(len(errs) == 0, ('S4 errs', errs[:4]))
    report['S4'] = {'title': title, 'titleRect': tr, 'titleFont': tf, 'titleWB': md['titleWB'], 'rowWordBreak': md['rowWordBreak'],
                    'tagText': md['tagText'], 'tagRect': tag, 'bodyNoInternalKeys': True, 'detailsCollapsed': True,
                    'cardInner': ci[:240]}
    ctx.close()


def _force_prior_done(pg, upto):
    pg.evaluate("""(upto) => {
      const ids = ['q_restaurant', 'q_bar', 'q_gym', 'q_dancehall', 'q_skylounge'];
      const g = __HA.G;
      if (!g.m64) g.m64 = { v: 1, quests: {}, ledger: {} };
      for (const id of ids) {
        const i = ids.indexOf(id);
        if (i < upto) { g.m64.quests[id] = { state: 'done', doneAt: 0, legacyDone: true }; if (!g.m64.ledger[id]) g.m64.ledger[id] = { legacy: true, skippedAll: true }; }
      }
    }""", upto)


def _build_quest_facility(pg, upto, qid, floor_idx):
    _force_prior_done(pg, upto)
    pg.evaluate("""(f) => { try { __HA_M49__.suppressPending(); } catch(e){} __HA.G.cash = 200000;
      for (let k = 1; k <= f; k++) { try { __HA_M61__.unlock(k, { force: true }); } catch(e){} }
    }""", floor_idx)
    pg.wait_for_timeout(300)
    pg.evaluate("() => { try { closeModal(); } catch(e){} __HA.G.cash = 200000; __HA_M64__.tick(); }")
    pg.wait_for_timeout(200)
    pg.evaluate("(qid) => { try { closeModal(); } catch(e){} __HA.G.cash = 200000; __HA_M64__.openQuestPopup(qid); }", qid)
    pg.wait_for_timeout(200)
    r1 = pg.evaluate("() => { const b = document.querySelector('[data-m64qgo]'); return b ? (b.click(), true) : false; }")
    # M6.6 — 헤드리스 소프트웨어 렌더에서 층 전환+확정 모달이 ~850ms 까지 걸리는 경우가 있어 대기를 여유 있게(단언 동일)
    r2 = {'has': False, 'txt': None}
    for _w in range(18):
        pg.wait_for_timeout(100)
        r2 = pg.evaluate("() => { const b = document.querySelector('[data-m63facok]'); return { has: !!b, txt: b ? (b.textContent || '').trim() : null }; }")
        if r2['has']: break
    assert_true(r1 and r2['has'], ('S5: 시설 퀘스트 확정 모달', qid, r1, r2))
    pg.evaluate("() => { const b = document.querySelector('[data-m63facok]'); if (b) b.click(); }")
    pg.wait_for_timeout(450)
    return pg.evaluate("() => { const G = __HA.G; return { zones: G.zones.map(z => z.type + ':' + z.status), staff: G.staff.map(s => s.role), q: __HA_M64__.quests().quests }; }")


ALLZ_JS = r"""
  function allZones655(){ const out = []; try { const M = __HA_M61__.__M; for (let f = 0; f < 5; f++) { const fl = M.floors[f]; if (!fl) continue; for (const z of (fl.zones || [])) if (z) out.push({ z: z, f: f }); } } catch(e){} return out; }
  function zoneOfType655(t){ const a = allZones655(); for (const e of a) if (e.z.type === t && e.z.status === 'valid') return e; return null; }
"""


def _facility_hire_rows(pg):
    return pg.evaluate(r"""() => {
      const rows = Array.from(document.querySelectorAll('#modalBody [data-m40hire]')).map(b => ({
        role: b.getAttribute('data-m40hire'), cost: (b.textContent || '').trim(),
        row: (b.closest('.m40-sq-row') || {}).innerText ? (b.closest('.m40-sq-row').innerText || '').split(/\s+/).join(' ').trim() : '' }));
      return { title: (document.getElementById('modalTitle') || {}).textContent || '', show: document.getElementById('modalBg').classList.contains('show'), rows: rows };
    }""")


# =============================================================================
# S5 — 전담 직원 4종 일반 고용 (동명님 #14492 · #14512 · #14523)
# =============================================================================
def scenario_s5_facility_hire(b, URL, report):
    out = {}
    # (a) 시설 없는 새 호텔 — 4종은 고용 목록에 보이지 않는다
    ctx0, pg0, errs0 = boot(b, URL)
    pg0.evaluate("() => { try { closeModal(); } catch(e){} __HA_M40__.openStaff(); }")
    pg0.wait_for_timeout(250)
    rows0 = _facility_hire_rows(pg0)
    roles0 = [r['role'] for r in rows0['rows']]
    print('[S5a no-facility modal]', json.dumps({'title': rows0['title'], 'roles': roles0}, ensure_ascii=False))
    assert_true(rows0['show'] and 'reception' in roles0 and 'chef' in roles0, ('S5a: 직원 빠른 고용 모달 기본 목록', rows0))
    assert_true(all(r not in roles0 for r in ('bartender', 'gymkeeper', 'dj', 'loungemgr')), ('S5a: 시설 없으면 전담 직원 4종 숨김', roles0))
    assert_true(len(errs0) == 0, ('S5a errs', errs0[:4]))
    out['a_hidden_without_facility'] = {'roles': roles0}
    ctx0.close()

    # (b) 4개 시설(바·헬스·댄스홀·스카이라운지) 지어진 호텔 → 고용 창에 4종 노출 → DJ 직접 고용 → 인원·차감·순찰·보너스
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("() => { __HA_M34__.renameSlot('전담 직원 고용 호텔'); }")
    setup = pg.evaluate(SETUP_A_JS)
    slotA = setup['slotId']
    pg.evaluate("() => { try { closeModal(); } catch(e){} __HA.G.cash = 300000; __HA.G.goals.completed = 4; __HA.G.goals.achieved = [0, 1, 2, 3]; __HA_M61__.unlock(1, {force:true}); __HA_M61__.unlock(2, {force:true}); __HA_M61__.unlock(3, {force:true}); __HA_M61__.unlock(4, {force:true}); }")
    pg.wait_for_timeout(300)
    bld = {}
    bld['q_bar'] = _build_quest_facility(pg, 1, 'q_bar', 1)
    bld['q_gym'] = _build_quest_facility(pg, 2, 'q_gym', 2)
    bld['q_dancehall'] = _build_quest_facility(pg, 3, 'q_dancehall', 3)
    bld['q_skylounge'] = _build_quest_facility(pg, 4, 'q_skylounge', 4)
    print('[S5b built]', json.dumps({k: {'zones': [z for z in v['zones'] if any(t in z for t in ('bar:', 'gym:', 'dancehall:', 'skylounge:'))], 'staff': v['staff']} for k, v in bld.items()}, ensure_ascii=False)[:900])
    # 4개 시설 valid + 퀘스트 무료 합류 직원은 제거(직접 고용 테스트)
    fac_state = pg.evaluate(r"""() => {""" + ALLZ_JS + r"""
      const G = __HA.G; const roles = ['bartender', 'gymkeeper', 'dj', 'loungemgr'];
      const zs = {}; for (const e of allZones655()) { const z = e.z; if (['bar','gym','dancehall','skylounge'].indexOf(z.type) !== -1) zs[z.type] = { status: z.status, floor: e.f, r: [z.x1, z.y1, z.x2, z.y2] }; }
      const freeStaff = G.staff.filter(s => roles.indexOf(s.role) !== -1).map(s => s.role + ':' + (s.m64Reward || ''));
      G.staff = G.staff.filter(s => roles.indexOf(s.role) === -1);
      for (const r of roles) G.hireCounts[r] = 0;
      try { closeModal(); } catch(e) {}
      __HA.saveState(true);
      return { zs: zs, freeStaff: freeStaff, roles: roles.map(r => ({ r: r, hire: __HA.ROLE_INFO[r].hire, wage: __HA.ROLE_INFO[r].wage })) };
    }""")
    print('[S5b facilities]', json.dumps({'zs': fac_state['zs'], 'freeStaff': fac_state['freeStaff'], 'roles': fac_state['roles']}, ensure_ascii=False)[:800])
    for zt in ('bar', 'gym', 'dancehall', 'skylounge'):
        assert_true(zt in fac_state['zs'] and fac_state['zs'][zt]['status'] == 'valid', ('S5b: 시설 valid', zt, fac_state['zs']))
    assert_true(len(fac_state['freeStaff']) == 4, ('S5b: 퀘스트 무료 합류 4명 지급됐다가 제거(계약비 0원 검증)', fac_state['freeStaff']))
    info_map = {r['r']: r for r in fac_state['roles']}
    assert_true(info_map['bartender']['hire'] == 120 and info_map['bartender']['wage'] == 24, ('S5b: 바텐더 계약비 120·일당 24', info_map['bartender']))
    assert_true(info_map['gymkeeper']['hire'] == 100 and info_map['gymkeeper']['wage'] == 20, ('S5b: 헬스장 관리 100·20', info_map['gymkeeper']))
    assert_true(info_map['dj']['hire'] == 150 and info_map['dj']['wage'] == 24, ('S5b: DJ 호스트 150·24', info_map['dj']))
    assert_true(info_map['loungemgr']['hire'] == 180 and info_map['loungemgr']['wage'] == 26, ('S5b: 라운지 매니저 180·26', info_map['loungemgr']))

    # 고용 창([직원]) 노출 확인
    pg.evaluate("() => { try { closeModal(); } catch(e){} __HA.G.cash = 100000; __HA_M40__.openStaff(); }")
    pg.wait_for_timeout(300)
    rows = _facility_hire_rows(pg)
    role_costs = {r['role']: r['cost'] for r in rows['rows']}
    row_txts = {r['role']: r['row'] for r in rows['rows']}
    print('[S5b hire modal]', json.dumps({'title': rows['title'], 'rows': rows['rows']}, ensure_ascii=False)[:1100])
    assert_true(rows['show'] and rows['title'] and '직원' in rows['title'], ('S5b: 직원 빠른 고용 모달', rows['title']))
    for r in ('bartender', 'gymkeeper', 'dj', 'loungemgr'):
        assert_true(r in role_costs, ('S5b: 고용 창에 ' + r + ' 노출', list(role_costs.keys())))
    assert_true('120원' in role_costs['bartender'] and '100원' in role_costs['gymkeeper'] and '150원' in role_costs['dj'] and '180원' in role_costs['loungemgr'], ('S5b: 고용 카드 계약비 표기', role_costs))
    assert_true('바텐더' in row_txts['bartender'] and 'DJ 호스트' in row_txts['dj'] and '헬스장 관리' in row_txts['gymkeeper'] and '라운지 매니저' in row_txts['loungemgr'], ('S5b: 고용 카드 직군 이름', row_txts))

    # DJ 호스트 직접 고용 (카드 버튼 클릭) — M6.6.1: 계약비 차감 검증이 영업 수입에 흔들리지 않게 입실 정지·손님 0
    pg.evaluate("() => { try { const G = __HA.G; G.spawnT = 999999; G.guests.length = 0; } catch(e){} }")
    before = pg.evaluate("() => { const G = __HA.G; return { cash: Math.round(G.cash), recruit: G.daily.recruit || 0, dj: G.staff.filter(s => s.role === 'dj').length, total: G.staff.length, hireCounts: G.hireCounts.dj || 0 }; }")
    pg.click('#modalBody [data-m40hire="dj"]')
    pg.wait_for_timeout(400)
    hired = pg.evaluate(r"""() => {""" + ALLZ_JS + r"""
      const G = __HA.G; const dj = G.staff.filter(s => s.role === 'dj'); const ze = zoneOfType655('dancehall'); const z = ze ? ze.z : null; const zf = ze ? ze.f : -1;
      const s = dj[0] || null;
      const inZone = !!(s && z && (s.floor | 0) === zf && s.x >= z.x1 && s.x <= z.x2 + 1 && s.y >= z.y1 && s.y <= z.y2 + 1);
      return { cash: Math.round(G.cash), recruit: G.daily.recruit || 0, dj: dj.length, total: G.staff.length, hireCounts: G.hireCounts.dj || 0,
        staff: s ? { id: s.id, role: s.role, floor: s.floor | 0, x: Math.round(s.x * 10) / 10, y: Math.round(s.y * 10) / 10, wage: s.wagePerDay, skill: s.skill } : null,
        inZone: inZone, zone: z ? { floor: zf, r: [z.x1, z.y1, z.x2, z.y2] } : null,
        modalScore: (document.querySelector('#modalBody [data-m40hire="dj"]') || {}).textContent || null };
    }""")
    print('[S5b hired dj]', json.dumps({'before': before, 'after': hired}, ensure_ascii=False)[:800])
    assert_true(hired['dj'] == before['dj'] + 1 and hired['total'] == before['total'] + 1, ('S5b: DJ 호스트 인원 +1', before, hired))
    assert_true(before['cash'] - hired['cash'] == 150, ('S5b: DJ 호스트 계약비 150원 차감', before['cash'], hired['cash']))
    assert_true(hired['recruit'] - before['recruit'] == 150, ('S5b: 채용비(recruit) 150원 기록', before['recruit'], hired['recruit']))
    assert_true(hired['hireCounts'] == 1 and hired['staff'] and hired['staff']['role'] == 'dj', ('S5b: dj 직원 생성·hireCounts', hired))
    assert_true(hired['inZone'] is True, ('S5b: 고용 직원이 댄스홀 구역·층에 배치', hired['staff'], hired['zone']))
    assert_true('240원' in (hired['modalScore'] or ''), ('S5b: 재고용 계약비 1.6배(240원) 표기', hired['modalScore']))

    # 순찰: simulate 반복 → DJ 직원이 댄스홀 안에서 실제로 이동(/moves >= 1)
    patrol = pg.evaluate(r"""() => {""" + ALLZ_JS + r"""
      const G = __HA.G; G.spawnT = 999999;
      try { __HA_M61__.switchFloor(3, {force:true}); } catch(e){}
      const dj = G.staff.find(s => s.role === 'dj');
      const p0 = (__HA_M651__.patrol() || {})[dj.id] || null;
      const x0 = dj.x, y0 = dj.y;
      for (let i = 0; i < 120; i++) { __HA.simulate(0.25); }
      const p1 = (__HA_M651__.patrol() || {})[dj.id] || null;
      const ze = zoneOfType655('dancehall'); const z = ze ? ze.z : null; const zf = ze ? ze.f : -1;
      return { p0: p0 ? { moves: p0.moves } : null, p1: p1 ? { moves: p1.moves, snaps: p1.snaps } : null, moved: (Math.abs(dj.x - x0) + Math.abs(dj.y - y0)) > 0.01,
        floor: dj.floor | 0, inZone: !!(z && (dj.floor | 0) === zf && dj.x >= z.x1 - 0.01 && dj.x <= z.x2 + 1.01 && dj.y >= z.y1 - 0.01 && dj.y <= z.y2 + 1.01), x: dj.x, y: dj.y };
    }""")
    print('[S5b patrol]', json.dumps(patrol, ensure_ascii=False)[:400])
    assert_true(patrol['p1'] and (patrol['p1']['moves'] or 0) >= 1 and (patrol['moved'] or patrol['p1']['moves'] >= 1), ('S5b: DJ 직원 순찰 이동(moves >= 1)', patrol))
    assert_true(patrol['floor'] == 3 and patrol['inZone'] is True, ('S5b: 순찰 중에도 댄스홀 층·구역 유지', patrol))

    # 보너스: 댄스홀 이용 시 DJ 호스트 보너스 지급
    use = pg.evaluate(r"""() => {""" + ALLZ_JS + r"""
      const G = __HA.G; G.spawnT = 999999;
      const ze = zoneOfType655('dancehall'); const z = ze ? ze.z : null; const zf = ze ? ze.f : -1;
      if (!z) return { err: 'no zone' };
      const inst = G.instances.find(it => it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2 && __HA.itemAt(it.x, it.y));
      const roster = __HA.GUEST_ROSTER || []; const k = roster.find(k => k && k.ar && (k.ar.arch === 'music' || k.ar.arch === 'vip' || k.ar.arch === 'photo')) || roster[0];
      const g = { id: 'g_m655_dj_' + Math.floor(Math.random()*10000), kindId: k && k.id, kind: k, x: z.x1, y: z.y1, path: [], floor: zf, paid: 0, satisfaction: 70, triedZones: [], servicesCount: 0, svcOk: [], svcLate: 0 };
      G.guests.push(g);
      const before = { u: (G.stats.dancehallUsed || 0), bonus: __HA_M64__.stats().bonusPays };
      g.state = 'toService'; g.serviceType = 'dancehall'; g.serviceUid = inst.uid; g.serviceZoneId = z.id; g.path = [];
      for (let i = 0; i < 600; i++) { __HA.simulate(0.05); if ((G.stats.dancehallUsed || 0) > before.u) break; }
      for (let i = 0; i < 20; i++) __HA.simulate(0.05);
      return { used: (G.stats.dancehallUsed || 0) - before.u, bonusDelta: __HA_M64__.stats().bonusPays - before.bonus, lastBonus: __HA_M64__.lastBonus() };
    }""")
    print('[S5b bonus]', json.dumps(use, ensure_ascii=False)[:400])
    assert_true(use['used'] >= 1 and use['bonusDelta'] >= 1 and use['lastBonus'] and use['lastBonus']['role'] == 'dj' and use['lastBonus']['type'] == 'dancehall', ('S5b: DJ 호스트 보너스 지급', use))

    # 저장 → 재로드 후에도 직접 고용 직원 유지
    pg.evaluate("() => { try { closeModal(); } catch(e){} __HA.saveState(true); }")
    pg.wait_for_timeout(120)
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    pg.evaluate(ENTER_JS)
    pg.wait_for_timeout(300)
    re = pg.evaluate("() => { const G = __HA.G; return { dj: G.staff.filter(s => s.role === 'dj').length, roles: G.staff.map(s => s.role), corrupt: (__HA_M61__.audit() || {}).corrupt, errors: (window.__HA_DIAG__.errors || []).slice(0, 3) }; }")
    print('[S5b reload]', json.dumps(re, ensure_ascii=False)[:300])
    assert_true(re['dj'] == 1 and re['corrupt'] is False, ('S5b: 재로드 후 DJ 직원 유지·정상 저장', re))
    assert_true(len(errs) == 0, ('S5b errs', errs[:4]))
    out['b_direct_hire'] = {'facilities': fac_state['zs'], 'rolesInfo': fac_state['roles'], 'modalRows': {k: v for k, v in role_costs.items()},
                            'hireDj': {'before': before, 'after': hired}, 'patrol': patrol, 'bonus': use, 'reload': re}
    report['S5'] = out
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
            scenario_s1_slot_save_fail(b, URL, report)
        if 'S2' in only:
            scenario_s2_index_fail(b, URL, report)
        if 'S3' in only:
            scenario_s3_normal_path(b, URL, report)
        if 'S4' in only:
            scenario_s4_ui_p2(b, URL, report)
        if 'S5' in only:
            scenario_s5_facility_hire(b, URL, report)
        b.close()
    srv.shutdown()
    if len(only) == 6:
        (DATA / 'm655_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print('\n[ALL PASS]', BUILD, 'QA —', ','.join(only), 'report:', DATA / 'm655_report.json')


if __name__ == '__main__':
    main()
