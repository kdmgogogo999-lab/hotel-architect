#!/usr/bin/env python3
"""M5.2 QA — 착좌·와상 6종 액션 모션 · 넓어진 객실 세트(1★4×4·2★4×4·3★5×4) ·
          반투명 원탭 스탬프 · 세트 구역 2갈래 바(구역 통째로/가구 하나씩 · 중복 환급 0) ·
          경제 리밸런싱(새 호텔 전용) · 플로팅 팁 Y 스태거 · 5★ LEGENDARY 배지 비겹침.

검증 (WebGL 완전 차단 헤드리스 Chromium)
 A  정적: BUILD=M5.2 · __HA_M52__ · 새 가격표/방 세트 · 외부 에셋 0
 B  384×824
   B1 새 호텔: 초기 3,000코인 · 26×16 · m52econ · 고시원 방 4×3(12칸) 2칸 · 세트 가격 9종 · 숙박료 150/300/650
   B2 기존 저장(m52econ 없음) 호환: 가격·숙박료 원래 공식 그대로 · 새 저장값만 m52econ 기록
   B3 반투명 원탭 스탬프: 미리보기 안을 한 번 탭 → 즉시 설치 · 차감 == 고정가(400) · 기록 · 회전 공식
   B4 2갈래 바: 구역 탭 → 🏠 구역 통째로 / 🪑 가구 하나씩 · 전체 삭제 환급 == 고정가 · ↩ 되돌리기 복원
      · 가구 1개 삭제 + 전체 삭제 합 == 고정가 (중복 환급 0) · 가구 회전/옮기기 · 자리 옮기기(취소 복원)
   B5 업그레이드 차액(1→2★ 800 · 2→3★ 2,300) · 숙박료 등급 연동
   B6 플로팅 팁 Y 스태거(겹침 0) · 5★ LEGENDARY 배지 비겹침 → 스크린샷 m52_rarity_badge_fix.png
 C  384×824 포즈 씬(방·식당·바·스파·헬스·수영장·댄스·로비 + 손님 강제 배치)
   C1 6종(침대 와상·식탁 착좌·소파·바 스툴·헬스·스파/수영장) + 댄스: 좌석 좌표·시선·앵커·대사·charSkip·진입 단계
   C2 실제 시뮬레이션에서도 침대/식탁 포즈 자연 발생
   C3 스크린샷: m52_poses_bed_table.png · m52_poses_lounge_bar_gym_pool.png · (보너스 m52_poses_spa_dance.png)
 D  384×824 스크린샷: m52_stamp_and_split_bar.png (원탭 스탬프 미리보기 + 2갈래 바)
 E  384×369 미니: 2갈래 바 뷰포트 안·터치 가능 · 5★ 배지 비겹침 · 가로 넘침 0
 F  튜토리얼 1/5→5/5 E2E (새 경제: 3,000 시작 → 1★ 400 → 복도 확장 → 레스토랑 부족 시 3x 모으기 안내 → 4,500 → 업그레이드 800 → 완료)
출력: data/m52_qa_report.json
"""
import os
import sys
import re
import json
import time
import base64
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

PRICES = {'room1': 400, 'room2': 1200, 'room3': 3500, 'restaurant': 4500, 'bar': 8000, 'spa': 12000,
          'gym': 15000, 'pool': 25000, 'dance': 35000}
QUOTES = {
    'bed': '아… 이불이 나를 놓아주질 않네', 'sofa': '여기가 내 자리다, 아무도 뺏지 마',
    'table': '한 입만 더… 아니, 두 입만 더', 'bar': '오늘 하루, 이 한 잔으로 정리 완료',
    'gym': '힘들지만… 몸이 가벼워지는 기분이야!', 'spa': '물 위에 둥둥… 세상 근심이 녹는다',
    'pool': '물 위에 둥둥… 세상 근심이 녹는다', 'dance': '이 리듬, 멈출 수가 없어!'
}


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


def rect_of(pg, sel):
    return pg.evaluate("""(s) => { const e = document.querySelector(s); if (!e) return null;
        const cs = getComputedStyle(e); if (e.hidden || cs.display === 'none' || cs.visibility === 'hidden') return null;
        const b = e.getBoundingClientRect(); if (b.width < 1.5 || b.height < 1.5) return null;
        return { x0: b.left, y0: b.top, x1: b.right, y1: b.bottom, w: b.width, h: b.height }; }""", sel)


def wait_js(pg, js, pred=None, timeout_ms=4000, step=100):
    n = int(timeout_ms / step)
    v = None
    for _ in range(n):
        v = pg.evaluate(js)
        if (pred is None and bool(v)) or (pred is not None and pred(v)):
            return v
        pg.wait_for_timeout(step)
    return v


def shot_pw(pg, path):
    pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(r, 30))))")
    pg.screenshot(path=path)


def tap_world(pg, x, z, y=0.0, wait=260):
    pt = pg.evaluate("([x,y,z])=>{ const v=document.getElementById('viewport').getBoundingClientRect(); const p=__HA_VIEW3D__.projectToScreen(x, y, z); return [v.left+p.x, v.top+p.y]; }", [x, y, z])
    pg.mouse.click(pt[0], pt[1])
    pg.wait_for_timeout(wait)
    return pt


def click_setbar(pg, act):
    pg.evaluate("(a)=>{ const b=document.querySelector('#m52SetBar [data-m52a=\"'+a+'\"]'); if(b) b.click(); }", act)
    pg.wait_for_timeout(220)


def enter_game(pg, viewport_wait=1400, mini=False):
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(viewport_wait)
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if r:
        pg.mouse.dblclick(r[0], r[1])
        pg.wait_for_timeout(850)
    for _ in range(2):
        pg.evaluate("() => __HA_M49__.openingTap()")
        pg.wait_for_timeout(340)
    rr = pg.evaluate("() => { const e=document.getElementById('m49StartBtn'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if rr:
        pg.mouse.click(rr[0], rr[1])
        pg.wait_for_timeout(800)


def fresh_hotel(pg, cash=50000, goals=5, tut_done=True):
    pg.evaluate("""([cash, goals, tutDone]) => {
        try { __HA_M49__.suppressPending(); } catch (e) {}
        __HA_M50__.setLabels(false);
        __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch (e) {}
        const G = __HA.G; G.cash = cash; G.tutDone = tutDone;
        if (goals >= 5) { G.goals.completed = 5; G.goals.achieved = [0,1,2,3,4]; }
        __HA.refreshZones();
        try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch (e) {}
        try { __HA_M49__.clearReactions(); __HA_M49__.clearReactionDom(); } catch (e) {}
        try { __HA_M40__.setEasy(false); } catch (e) {}
    }""", [cash, goals, tut_done])
    pg.wait_for_timeout(60)
    pg.evaluate("()=>{ try{ if(__HA_M51__.isShowcasing()) __HA_M51__.skipShowcase(); }catch(e){} try{ __HA_M46__.guide.ok(); __HA_M46__.cancelPreset(); }catch(e){} }")
    pg.wait_for_timeout(60)


PLACE_JS = """(keys) => {
  const G = __HA.G; const out = {};
  for (const key of keys) {
    const p = __HA_M43__.presets().find(x=>x.key===key); const w=p.w, h=p.h; let done=null;
    for (let y=1; y+h <= G.rows-1 && !done; y++) for (let x=1; x+w <= G.cols-1 && !done; x++) {
      let gapOk = true;
      for (const z of G.zones) { if (x <= z.x2 + 3 && x + w - 1 >= z.x1 - 4 && y <= z.y2 + 3 && y + h - 1 >= z.y1 - 4) { gapOk = false; break; } }
      if (!gapOk) continue;
      if (y <= 1 && x <= 1) continue;
      __HA_M43__.startPreset(key); __HA_M43__.pickPresetTile(x + Math.floor((w-1)/2), y + Math.floor((h-1)/2));
      const st = __HA_M43__.presetState();
      if (st && st.ok) {
        const r = __HA_M43__.buildPreset();
        if (r && r.zone && r.zone.status === 'valid') { done = { rect: st.rect, total: r.quote.total, zoneId: r.zone.id, w: w, h: h }; try { __HA_M51__.skipShowcase(); } catch(e){} try{__HA_M46__.cancelPreset();}catch(e){} }
        else try { __HA_M43__.cancelPreset(); } catch(e){}
      } else try { __HA_M43__.cancelPreset(); } catch(e){}
    }
    out[key] = done;
  }
  return out;
}"""


def composite_side(images, out_path, labels=None):
    """PIL 없이도 실패하지 않도록: 가로/모자이크 합성 (PIL 있으면 사용)."""
    try:
        from PIL import Image, ImageDraw
    except Exception:
        import shutil
        shutil.copyfile(images[0], out_path)
        return False
    ims = [Image.open(p).convert('RGB') for p in images]
    if len(ims) == 2:
        w = sum(i.width for i in ims); h = max(i.height for i in ims)
        canvas = Image.new('RGB', (w, h), '#1c1a17'); x = 0
        for i in ims:
            canvas.paste(i, (x, 0)); x += i.width
    else:  # 2x2
        cw = max(i.width for i in ims); ch = max(i.height for i in ims)
        canvas = Image.new('RGB', (cw * 2, ch * 2), '#1c1a17')
        for idx, i in enumerate(ims[:4]):
            canvas.paste(i.resize((cw, ch)) if (i.width, i.height) != (cw, ch) else i, ((idx % 2) * cw, (idx // 2) * ch))
    if labels:
        d = ImageDraw.Draw(canvas)
        for idx, lb in enumerate(labels):
            if idx >= len(images):
                break
            cx = (idx % 2) * (canvas.width // 2) + 18 if len(images) > 2 else (0 if idx == 0 else ims[0].width) + 18
            cy = ((idx // 2) * (canvas.height // 2) if len(images) > 2 else 0) + 16
            d.rectangle([cx - 10, cy - 6, cx + 10 + d.textlength(lb, font=None), cy + 22], fill='#1c1a17')
            d.text((cx, cy), lb, fill='#ffe9a8')
    canvas.save(out_path)
    return True


# =============================================================================
# A — 정적
# =============================================================================
def run_static(report):
    html = (PROJ / '..' / 'mini-apps' / 'hotel-tycoon' / 'index.html').resolve().read_text(encoding='utf-8')
    i0 = html.find('M5.2 — 착좌·와상 6종 액션 모션')
    chunk = html[i0:i0 + 60000] if i0 >= 0 else ''
    st = {
        'build_tag': 'BUILD=M5.2' in html and 'data-build-end="M5.2"' in html,
        'diag_build': "__HA_DIAG__ = { build: 'M5.2'" in html,
        'has_api': 'window.__HA_M52__' in html and "__m52M51Draw" in html or 'window.__HA_M51_DRAW__ = {' in html,
        'has_m52_chunk': i0 >= 0,
        'has_prices': all(s in html for s in ('M52_PRICES = { room1: 400', '25000', '35000', 'M52_ROOM_RATE = [150, 300, 650]')),
        'has_room_sets': "room1: { w: 4, h: 4" in html and "room3: { w: 5, h: 4" in html,
        'has_stamp': 'function m52PresetBuildNow' in html and 'm43PresetPick = function' in html,
        'has_setbar': 'm52SetBar' in html and 'data-m52a="whole"' in html and 'data-m52a="each"' in html,
        'has_batch': 'function m44Batch' in html and 'batch: m44Batch' in html,
        'has_poses': all(s in html for s in ('m52DrawLying', 'm52DrawSeated', 'M52_QUOTES', 'm52Steel') ) or all(s in html for s in ('m52DrawLying', 'm52DrawSeated', 'M52_QUOTES')),
        'has_float_stagger': '__HA_M52_FLOATS__' in html,
        'has_badge_fix': 'm52FixLegendaryBadge' in html,
        'has_starter_new': 'putFloor(2, 3, 5, 5' in html and 'cols: 26, rows: 16' in html and 'START_CASH = 3000; /* M5.2' in html,
        'external_asset_refs': 0,
    }
    if chunk:
        st['external_asset_refs'] = len(re.findall(r'(?:src|href)\s*=\s*["\']https?://', chunk)) + len(re.findall(r'url\(\s*["\']?https?://', chunk))
    print('[A static]', json.dumps(st, ensure_ascii=False))
    assert_true(st['build_tag'] and st['diag_build'] and st['has_m52_chunk'], st)
    assert_true(st['has_prices'] and st['has_room_sets'] and st['has_stamp'] and st['has_setbar'] and st['has_batch'], st)
    assert_true(st['has_poses'] and st['has_float_stagger'] and st['has_badge_fix'] and st['has_starter_new'], st)
    assert_true(st['external_asset_refs'] == 0, ('external assets in M5.2 chunk', st['external_asset_refs']))
    report['A_static'] = st


# =============================================================================
# B — 384×824 : 경제 · 스탬프 · 2갈래 바 · 스태거 · 배지
# =============================================================================
def run_economy_and_bars(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    enter_game(pg)
    out = {}

    # ---- B1 새 호텔 기준 ----
    b1 = pg.evaluate("""() => {
        try { __HA_M49__.suppressPending(); } catch (e) {}
        __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch (e) {}
        const G = __HA.G;
        const rooms = G.zones.filter(z => z.type === 'room').map(z => ({ n: z.name, w: z.x2 - z.x1 + 1, h: z.y2 - z.y1 + 1, area: z.area, st: z.status }));
        const p = __HA_M52__.prices();
        G.goals.completed = 5; G.goals.achieved = [0,1,2,3,4];
        G.repRev = (G.repRev || 0) + 1;   /* m46 자리 캐시 시그니처 갱신 */
        const q = {};
        for (const k of ['room1','room2','room3','restaurant','bar','spa','gym','pool','dance']) {
            let bs = null;
            try { bs = __HA_M46__.bestSpot(k, false); } catch(e) {}
            if (!bs) { try { bs = __HA_M46__.bestSpot(k, true); } catch(e) {} }
            q[k] = bs ? { total: bs.total, rect: bs.rect } : null;
        }
        return { cash: Math.round(G.cash), startCash: __HA.START_CASH, cols: G.cols, rows: G.rows, entry: G.entry, econ: G.m52econ, startMode: G.startMode,
            rooms, prices: p, quotes: q, api: __HA_M52__.build, seedTut: G.tutDone,
            roomSets: __HA_M52__.roomSets() };
    }""")
    out['B1_new_hotel'] = b1
    assert_true(b1['api'] == 'M5.2', b1['api'])
    assert_true(b1['cash'] == 3000 and b1['startCash'] == 3000, ('start cash 3000', b1['cash'], b1['startCash']))
    assert_true(b1['cols'] == 26 and b1['rows'] == 16, ('lot 26x16', b1['cols'], b1['rows']))
    assert_true(b1['econ'] is True and b1['startMode'] == 'goshiwon' and b1['seedTut'] is False, 'econ flag / startMode')
    assert_true(len(b1['rooms']) == 2 and all(r['w'] == 4 and r['h'] == 3 and r['area'] == 12 for r in b1['rooms']), ('starter rooms 4x3', b1['rooms']))
    assert_true(b1['prices']['sets'] == PRICES and b1['prices']['roomRate'] == [150, 300, 650], b1['prices'])
    for k, v in PRICES.items():
        assert_true(b1['quotes'].get(k) and b1['quotes'][k]['total'] == v, ('quote price ' + k, b1['quotes'].get(k), v))
    assert_true(b1['roomSets']['room1']['w'] == 4 and b1['roomSets']['room1']['h'] == 4 and b1['roomSets']['room3']['w'] == 5, b1['roomSets'])
    print('[B1 new hotel] cash', b1['cash'], 'rooms', b1['rooms'], 'quotes', {k: (v and v['total']) for k, v in b1['quotes'].items()})

    # ---- B2 기존 저장 호환(옛 경제) ----
    b2 = pg.evaluate("""() => {
        const snap = __HA.snapshot();
        const econRate = __HA.roomRate({ type: 'room', grade: 1 });
        // 옛 저장: m52econ 필드 없음 + m52sets 없음
        delete snap.m52econ; delete snap.m52sets;
        __HA.restoreSnap(snap);
        const oldEcon = !!__HA.G.m52econ;
        const oldRate1 = __HA.roomRate({ type: 'room', grade: 1 });
        const oldRate2 = __HA.roomRate({ type: 'room', grade: 2 });
        const p = __HA_M46__.presets().find(x => x.key === 'room1');
        const qOld = __HA_M46__.quote('room1', 16, 2);
        // 다시 새 호텔 스냅샷 복원
        snap.m52econ = true; snap.m52sets = {};
        __HA.restoreSnap(snap);
        const backEcon = !!__HA.G.m52econ;
        return { econRate, oldEcon, oldRate1, oldRate2, oldQuote: qOld ? qOld.total : null, oldQuoteOk: qOld ? qOld.ok : null, backEcon, snapHasField: ('m52econ' in __HA.snapshot()) };
    }""")
    out['B2_old_save'] = b2
    print('[B2 old save]', json.dumps(b2, ensure_ascii=False))
    assert_true(b2['econRate'] == 150, ('new roomRate g1', b2['econRate']))
    assert_true(b2['oldEcon'] is False, 'old save should not be econ')
    assert_true(b2['oldRate1'] != 150 and b2['oldRate1'] > 0, ('old roomRate unchanged', b2['oldRate1']))
    if b2['oldQuoteOk']:
        assert_true(b2['oldQuote'] != 400, ('old quote natural (not fixed 400)', b2['oldQuote']))
    assert_true(b2['backEcon'] is True and b2['snapHasField'] is True, 'econ flag persists in snapshot')
    # 숙박료 2★/3★ (새 경제)
    rr = pg.evaluate("()=>[__HA.roomRate({type:'room',grade:1}), __HA.roomRate({type:'room',grade:2}), __HA.roomRate({type:'room',grade:3})]")
    assert_true(rr == [150, 300, 650], ('roomRate 150/300/650', rr))

    # ---- B3 원탭 스탬프 ----
    fresh_hotel(pg, cash=50000)
    st = pg.evaluate("()=>{ try { __HA_M52__._best('room1'); __HA_M46__.cancelPreset(); } catch(e) {} __HA_M46__.startPreset('room1'); return __HA_M46__.presetState(); }")
    assert_true(st and st['ok'] and st['total'] == 400 and st['rect'], st)
    rect = st['rect']
    tw, th = rect['x2'] - rect['x1'] + 1, rect['y2'] - rect['y1'] + 1
    # 프리셋 pick이 같은 rect를 유지하는 타일 (x1 + (w-1)//2)
    tx_tap, ty_tap = rect['x1'] + (tw - 1) // 2, rect['y1'] + (th - 1) // 2
    cx, cz = tx_tap + 0.5, ty_tap + 0.5
    pg.evaluate("([cx,cz])=>{ __HA_VIEW3D__.centerOnTile(cx, cz); __HA_VIEW3D__.setCam({ ppuT: 80, snap: true }); }", [cx, cz])
    pg.wait_for_timeout(650)
    # 원탭 스탬프 미리보기 스크린샷 (D 용도로 저장)
    shot_pw(pg, '/workspace/tmp/m52_shot_stamp.png')
    c0 = pg.evaluate("()=>Math.round(__HA.G.cash)")
    tap_world(pg, cx, cz, wait=500)
    b3 = pg.evaluate("""() => { const G = __HA.G;
        const z = G.zones.find(z => z.type === 'room' && z.id.startsWith('z_2'));
        return { cash: Math.round(G.cash), preset: __HA_M46__.presetState(), zoneId: z && z.id, zst: z && z.status,
          rec: z ? G.m52sets[z.id] : null, sel: __HA_M44__.sel(), sets: Object.keys(G.m52sets || {}),
          refund: z ? __HA_M52__.setRefund(z.id) : null, rotFormula: [__HA_M52__.rotateXY(0,0,4), __HA_M52__.rotateXY(1,2,4), __HA_M52__.rotateXY(2,1,4)],
          insts: z ? G.instances.filter(i => i.x >= z.x1 && i.x <= z.x2 && i.y >= z.y1 && i.y <= z.y2).map(i => [i.itemId, i.paidCost]) : [] }; }""")
    out['B3_stamp'] = b3
    print('[B3 stamp]', json.dumps(b3, ensure_ascii=False)[:600])
    assert_true(b3['preset'] is None and b3['zoneId'] and b3['zst'] == 'valid', ('stamp one-tap build', b3['preset'], b3['zoneId'], b3['zst']))
    assert_true(b3['cash'] == c0 - 400, ('stamp cash delta -400', c0, b3['cash']))
    assert_true(b3['rec'] and b3['rec']['total'] == 400 and len(b3['rec']['itemUids']) == 6, ('set record', b3['rec']))
    assert_true(b3['refund'] == 400, ('set refund == 400', b3['refund']))
    assert_true(sum(i[1] for i in b3['insts']) == 400, ('paidCost sum == 400', b3['insts']))
    assert_true(b3['sel'] and b3['sel']['kind'] == 'zone', ('zone auto-selected', b3['sel']))
    assert_true(b3['rotFormula'] == [[3, 0], [1, 1], [2, 2]], ('rotateXY (x,y)->(H-1-y,x)', b3['rotFormula']))

    # ---- B4 2갈래 바 ----
    pg.wait_for_timeout(250)
    bar0 = pg.evaluate("()=>__HA_M52__.setBar()")
    assert_true(bar0['exists'] and not bar0['hidden'] and len(bar0['btns']) == 2, ('set bar root', bar0))
    assert_true('구역 통째로' in bar0['text'] and '가구 하나씩' in bar0['text'], bar0['text'])
    click_setbar(pg, 'whole')
    bar1 = pg.evaluate("()=>__HA_M52__.setBar()")
    assert_true('전체 삭제' in bar1['text'] and '+400원' in bar1['text'] and '자리 옮기기' in bar1['text'], ('bar whole', bar1['text']))
    shot_pw(pg, '/workspace/tmp/m52_shot_bar.png')
    # 전체 삭제 → 환급 400 → ↩ 되돌리기 복원
    zid = b3['zoneId']
    cash_before_del = pg.evaluate("()=>Math.round(__HA.G.cash)")
    click_setbar(pg, 'delall')
    pg.wait_for_timeout(300)
    b4a = pg.evaluate("""() => { const G=__HA.G; return { cash: Math.round(G.cash), last: __HA_M52__.last().del, zones: G.zones.filter(z=>z.status==='valid').map(z=>z.type), undo: __HA_M44__.undoState(), sets: Object.keys(G.m52sets||{}) }; }""")
    assert_true(b4a['last'] and b4a['last']['refund'] == 400 and b4a['last']['removed'] == 6, ('delall refund 400/6', b4a['last']))
    assert_true(b4a['cash'] == cash_before_del + 400, ('cash +400', b4a['cash'], cash_before_del))
    assert_true(zid not in [z['id'] for z in pg.evaluate("()=>__HA.G.zones.map(z=>({id:z.id}))")], 'zone removed')
    assert_true(b4a['sets'].count(zid) == 1, ('record kept for undo', b4a['sets']))
    pg.evaluate("()=>{ __HA_M44__.undo(); }")
    pg.wait_for_timeout(450)
    b4b = pg.evaluate("""(zid) => { const G=__HA.G; const z = __HA.G.zones.find(x=>x.id===zid);
        return { cash: Math.round(G.cash), zoneBack: !!z, zst: z && z.status, refund: __HA_M52__.setRefund(zid), insts: z ? G.instances.filter(i => i.x >= z.x1 && i.x <= z.x2 && i.y >= z.y1 && i.y <= z.y2).length : 0 }; }""", zid)
    assert_true(b4b['zoneBack'] and b4b['zst'] == 'valid' and b4b['cash'] == cash_before_del and b4b['refund'] == 400 and b4b['insts'] == 6, ('undo restores set', b4b))
    # 가구 하나씩: 구역 다시 선택 → 🪑 가구 하나씩 → 가구 탭 → 회전/옮기기/삭제
    pg.evaluate("([cx,cz])=>{ __HA_VIEW3D__.centerOnTile(cx, cz); __HA_VIEW3D__.setCam({ ppuT: 80, snap: true }); }", [cx, cz])
    pg.wait_for_timeout(500)
    free = pg.evaluate("""(zid)=>{ const G=__HA.G; const z=G.zones.find(x=>x.id===zid); for(let y=z.y1;y<=z.y2;y++)for(let x=z.x1;x<=z.x2;x++){ if(__HA.itemAt(x,y)) continue; const t=G.tiles[y][x]; if(t.wall||t.door) continue; return [x+0.5,y+0.5]; } return null; }""", zid)
    tap_world(pg, free[0], free[1], wait=350)
    assert_true(pg.evaluate("()=>__HA_M44__.sel()") == {'kind': 'zone', 'id': zid}, ('zone selected by tap', pg.evaluate("()=>__HA_M44__.sel()")))
    click_setbar(pg, 'each')
    b4c = pg.evaluate("()=>[__HA_M52__.mode(), __HA_M52__.instEdit(), __HA_M52__.setBar().text]")
    assert_true(b4c[0] == 'each' and b4c[1] == zid, ('each mode', b4c))
    # 가구 하나 탭 (bed_001)
    bed = pg.evaluate("""(zid)=>{ const G=__HA.G; const z=G.zones.find(x=>x.id===zid); const it=G.instances.find(i=>i.itemId==='bed_001' && i.x>=z.x1&&i.x<=z.x2&&i.y>=z.y1&&i.y<=z.y2); return it? {uid:it.uid, x:it.x, y:it.y, rot:it.rot, cost:it.paidCost} : null; }""", zid)
    assert_true(bed is not None, 'bed in set')
    pg.evaluate("([x,y])=>{ __HA_VIEW3D__.centerOnTile(x, y); __HA_VIEW3D__.setCam({ ppuT: 80, snap: true }); }", [bed['x'] + 0.5, bed['y'] + 0.5])
    pg.wait_for_timeout(500)
    tap_world(pg, bed['x'] + 0.5, bed['y'] + 0.5, wait=350)
    b4d = pg.evaluate("()=>[__HA_M44__.sel(), __HA_M52__.setBar().text]")
    assert_true(b4d[0] and b4d[0]['kind'] == 'inst' and b4d[0]['id'] == bed['uid'], ('inst selected in each', b4d))
    assert_true('옮기기' in b4d[1] and '회전' in b4d[1] and ('+' + str(int(bed['cost'])) + '원') in b4d[1], ('inst bar', b4d[1]))
    # 회전
    click_setbar(pg, 'irot')
    rot_after = pg.evaluate("(u)=>__HA.instByUid(u).rot", bed['uid'])
    assert_true(rot_after != bed['rot'], ('rotate changed', bed['rot'], rot_after))
    # 옮기기 (API 커밋)
    free2 = pg.evaluate("""(a)=>{ const G=__HA.G; const zid=a[0], u=a[1]; const z=G.zones.find(x=>x.id===zid); const it=__HA.instByUid(u); const def=__HA.ITEM_BY_ID[it.itemId];
        for(let y=z.y2;y>=z.y1;y--)for(let x=z.x2;x>=z.x1;x--){
          const fp=__HA.footprintWorld(def, it.rot||0, x, y); let ok=true;
          for(const c of fp){ if(c[0]<z.x1||c[0]>z.x2||c[1]<z.y1||c[1]>z.y2){ ok=false; break; } const t=G.tiles[c[1]][c[0]]; if(t.wall||t.door) { ok=false; break; } const occ=__HA.itemAt(c[0],c[1]); if(occ && occ.uid !== u) { ok=false; break; } }
          if(ok) return [x,y];
        } return null; }""", [zid, bed['uid']])
    assert_true(free2 is not None, 'move target found')
    mv0 = pg.evaluate("()=>{ const b=document.querySelector('#m52SetBar [data-m52a=\"imove\"]'); if(b) b.click(); return __HA_M52__.moveItem(); }")
    pg.wait_for_timeout(250)
    assert_true(mv0 and mv0['uid'] == bed['uid'], ('move started', mv0))
    mvres = pg.evaluate("([x,y])=>__HA_M52__.moveCommit(x,y)", free2)
    moved = pg.evaluate("(u)=>{ const i=__HA.instByUid(u); return i? {x:i.x,y:i.y}:null; }", bed['uid'])
    assert_true(mvres is True and moved == {'x': free2[0], 'y': free2[1]}, ('item moved', mvres, moved, free2))
    # 가구 1개 삭제 환급 + 나머지 전체 삭제 환급 합 == 400 (중복 환급 0)
    pg.evaluate("([x,y])=>{ __HA_VIEW3D__.centerOnTile(x+0.5, y+0.5); __HA_VIEW3D__.setCam({ ppuT: 80, snap: true }); }", free2)
    pg.wait_for_timeout(450)
    tap_world(pg, free2[0] + 0.5, free2[1] + 0.5, wait=300)
    cash_pre_instdel = pg.evaluate("()=>Math.round(__HA.G.cash)")
    click_setbar(pg, 'idel')
    pg.wait_for_timeout(300)
    b4e = pg.evaluate("()=>({ cash: Math.round(__HA.G.cash), gone: !__HA.instByUid('"+bed['uid']+"'), refund: __HA_M52__.setRefund('"+zid+"') })")
    part_refund = b4e['cash'] - cash_pre_instdel
    assert_true(b4e['gone'] and part_refund > 0 and part_refund < 400, ('partial item delete refund', b4e, part_refund))
    assert_true(b4e['refund'] == 400 - part_refund, ('remaining refund = 400 - part', b4e['refund'], part_refund))
    # 남은 세트 전체 삭제
    pg.evaluate("([cx,cz])=>{ __HA_VIEW3D__.centerOnTile(cx, cz); __HA_VIEW3D__.setCam({ ppuT: 80, snap: true }); }", [cx, cz])
    pg.wait_for_timeout(450)
    free3 = pg.evaluate("""(zid)=>{ const G=__HA.G; const z=G.zones.find(x=>x.id===zid); for(let y=z.y1;y<=z.y2;y++)for(let x=z.x1;x<=z.x2;x++){ if(__HA.itemAt(x,y)) continue; const t=G.tiles[y][x]; if(t.wall||t.door) continue; return [x+0.5,y+0.5]; } return null; }""", zid)
    tap_world(pg, free3[0], free3[1], wait=300)
    click_setbar(pg, 'back')     # 🪑 가구 하나씩 → 루트
    click_setbar(pg, 'whole')
    click_setbar(pg, 'delall')
    pg.wait_for_timeout(350)
    b4f = pg.evaluate("()=>({ cash: Math.round(__HA.G.cash), last: __HA_M52__.last().del, zst: (__HA.G.zones.find(z=>z.id==='"+zid+"')||{}).status || null })")
    assert_true(b4f['last'] and b4f['last']['refund'] == 400 - part_refund, ('whole delete refund = remainder', b4f['last'], part_refund))
    assert_true(part_refund + b4f['last']['refund'] == 400, ('no double refund total 400', part_refund, b4f['last']['refund']))
    out['B4_setbar'] = {'root': bar0['text'], 'whole': bar1['text'], 'delall': b4a['last'], 'undo': b4b, 'each': b4c, 'instbar': b4d[1],
                        'rot': rot_after, 'moved': moved, 'partRefund': part_refund, 'remainingRefund': b4f['last']['refund']}

    # ---- B5 업그레이드 차액 800 / 2300 & 자리 옮기기 ----
    fresh_hotel(pg, cash=60000)
    u = pg.evaluate("""() => {
        const G = __HA.G;
        __HA_M46__.startPreset('room1'); __HA_M43__.pickPresetTile(18, 8); const r = __HA_M43__.buildPreset();
        try { __HA_M51__.skipShowcase(); } catch(e) {} try { __HA_M46__.cancelPreset(); } catch(e) {}
        if (!r) return { zid: null, err: 'build failed', rect: null, cash: Math.round(__HA.G.cash), diff1: null, inst: null };
        const z = r.zone;
        for (const it of G.instances.slice()) { if (it.itemId === 'bed_001' && !(it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2)) __HA.demolishInstance(it); }
        __HA.refreshZones();
        const st1 = __HA_M40__.upgradeState ? __HA_M40__.upgradeState() : null;
        return { zid: z.id, rect: [z.x1,z.y1,z.x2,z.y2], cash: Math.round(__HA.G.cash), diff1: st1 ? st1.priceDiff : null, inst: st1 && st1.inst ? st1.inst.uid : null,
                 terr: z.grade };
    }""")
    out['B5_upgrade'] = {'first': u}
    assert_true(u['diff1'] == 800, ('1->2 star upgrade diff 800', u))
    # 업그레이드 실행 → 다음 차액 2300·등급 상승
    up = pg.evaluate("""() => {
        try { __HA_M40__.setEasy(true); const r = __HA_M40__.upgrade ? __HA_M40__.upgrade() : null; __HA_M40__.setEasy(false); return r ? { ok: true } : null; } catch(e) { return 'err:' + e; }
    }""")
    print('[B5 upgrade]', json.dumps(up, ensure_ascii=False)[:200])
    assert_true(up and up.get('ok'), ('upgrade ran', up))
    pg.wait_for_timeout(350)
    pg.evaluate("()=>{ try{__HA_M51__.skipShowcase();}catch(e){} }")
    u2 = pg.evaluate("""() => { const G=__HA.G; const z=G.zones.find(z=>z.id.startsWith('z_2') && z.type==='room');
        let next = null; try { next = __HA_M40__.upgradeState(); } catch(e) {}
        const bed = G.instances.find(i=>i.itemId==='bed_007' && i.x>=z.x1&&i.x<=z.x2&&i.y>=z.y1&&i.y<=z.y2);
        return { zgrade: z.grade, rate: __HA.roomRate(z), nextDiff: next ? next.priceDiff : null, bedTier: bed ? __HA.ITEM_BY_ID[bed.itemId].tier : null, cash: Math.round(G.cash) }; }""")
    out['B5_upgrade']['after'] = u2
    assert_true(u2['bedTier'] == 2 and u2['zgrade'] == 2 and u2['rate'] == 300, ('room upgraded to 2★ & rate 300', u2))
    assert_true(u2['nextDiff'] == 2300, ('2->3 star upgrade diff 2300', u2))

    # 자리 옮기기: 시작 → 취소 복원 / 시작 → 스탬프 완성
    rel = pg.evaluate("""() => { const G=__HA.G; const z=G.zones.find(z=>z.id.startsWith('z_2') && z.type==='room');
        const c0 = Math.round(G.cash); const r0 = [z.x1,z.y1,z.x2,z.y2];
        const res = __HA_M52__.reloc(z.id);
        const rs = __HA_M52__.relocState(); const ps = __HA_M46__.presetState();
        return { c0, r0, res: res && res.refund, rs, ps: ps && { ok: ps.ok, rect: ps.rect }, cashNow: Math.round(G.cash), zoneGone: !G.zones.find(x=>x.id===z.id) }; }""")
    out['B5_reloc_start'] = rel
    assert_true(rel['res'] == 1200 and rel['zoneGone'] and rel['cashNow'] == rel['c0'] + 1200, ('reloc refund = 1200', rel))
    assert_true(rel['ps'] and rel['ps']['ok'] and rel['rs'], ('reloc preview ok', rel))
    # 취소 → 원복
    pg.evaluate("()=>{ __HA_M52__.relocCancel(); }")
    pg.wait_for_timeout(450)
    relc = pg.evaluate("""() => { const G=__HA.G; const z=G.zones.find(z=>z.id.startsWith('z_2') && z.type==='room');
        return { zoneBack: !!z, zst: z && z.status, rec: z ? __HA_M52__.setRefund(z.id) : null, cash: Math.round(G.cash), reloc: __HA_M52__.relocState() }; }""")
    out['B5_reloc_cancel'] = relc
    assert_true(relc['zoneBack'] and relc['zst'] == 'valid' and relc['rec'] == 1200 and relc['reloc'] is None, ('reloc cancel restore', relc))
    # 다시 시작 → 스탬프 확정
    pg.evaluate("""() => { const G=__HA.G; const z=G.zones.find(z=>z.id.startsWith('z_2') && z.type==='room'); __HA_M52__.reloc(z.id); }""")
    pg.wait_for_timeout(400)
    rel2 = pg.evaluate("""() => { const p = __HA_M46__.presetState(); const r = __HA_M52__.stampBuild(); try{__HA_M51__.skipShowcase();}catch(e){}
        const G=__HA.G; const z = r ? r.zone : null;
        return { newZid: z && z.id, nrect: z ? [z.x1,z.y1,z.x2,z.y2] : null, sets: Object.keys(G.m52sets||{}), oldGone: !G.zones.find(x => x.id !== (z&&z.id) && x.type==='room' && x.id.startsWith('z_2')), rec: z ? __HA_M52__.setRefund(z.id) : null, cash: Math.round(G.cash), ps: p && { ok: p.ok, reason: p.reason, rect: p.rect, total: p.total }, toast: document.getElementById('toast').textContent }; }""")
    out['B5_reloc_commit'] = rel2
    assert_true(rel2['newZid'] and rel2['rec'] == 400 and len(rel2['sets']) == 1 and rel2['sets'][0] == rel2['newZid'], ('reloc commit', rel2))

    # ---- B6 플로팅 팁 스태거 ----
    pg.evaluate("()=>{ __HA_M52__.addFloat(8, 12, '팁 +38원', '#d9931c'); __HA_M52__.addFloat(8, 12, '팁 +42원', '#d9931c'); }")
    pg.wait_for_timeout(260)
    fls = pg.evaluate("()=>window.__HA_M52_FLOATS__ || []")
    assert_true(len(fls) >= 2, ('floats rendered', fls))
    a, b2 = fls[0], fls[1]
    overlap = not (a['x1'] <= b2['x0'] or b2['x1'] <= a['x0'] or a['y1'] <= b2['y0'] or b2['y1'] <= a['y0'])
    out['B6_floats'] = {'n': len(fls), 'a': a, 'b': b2, 'overlap': overlap, 'dy': round(abs(a['y'] - b2['y']), 1)}
    assert_true(not overlap and abs(a['y'] - b2['y']) >= 19, ('float stagger non-overlap', a, b2))
    print('[B6 floats]', json.dumps(out['B6_floats'])[:300])

    # ---- B7 5★ LEGENDARY 배지 비겹침 ----
    pg.evaluate("""() => { try { __HA_M50__.openBell(); } catch(e) {} }""")
    pg.wait_for_timeout(350)
    pg.evaluate("()=>{ __HA_M50__.rarityFx(5, { noChime: true }); }")
    pg.wait_for_timeout(420)
    bd = pg.evaluate("""() => {
      const fx=document.getElementById('m50RarFx'); const badge=fx&&fx.querySelector('.m50-rf-badge'); const odds=document.getElementById('m50BellOdds');
      const R=e=>{ if(!e) return null; const r=e.getBoundingClientRect(); return {x0:Math.round(r.left),y0:Math.round(r.top),x1:Math.round(r.right),y1:Math.round(r.bottom)}; };
      const ov=(a,b)=> a&&b ? !(a.x1<=b.x0||b.x1<=a.x0||a.y1<=b.y0||b.y1<=a.y0) : null;
      const br=R(badge), orr=R(odds);
      return { badge: br, odds: orr, overlap: ov(br,orr), text: badge ? badge.textContent : null, pos: __HA_M52__.badgePos() };
    }""")
    out['B7_badge'] = bd
    assert_true(bd['text'] and 'LEGENDARY' in bd['text'], ('badge text', bd))
    assert_true(bd['overlap'] is False, ('badge x odds non-overlap', bd))
    assert_true(bd['badge']['y0'] >= bd['odds']['y1'] - 1, ('badge below odds box', bd['badge'], bd['odds']))
    shot_pw(pg, SHOTS + '/m52_rarity_badge_fix.png')
    print('[B7 badge]', json.dumps(bd, ensure_ascii=False))
    pg.evaluate("()=>{ try{ __HA_M50__.rarityHide(); }catch(e){} }")

    out['errors'] = errs[:8]
    assert_true(len(errs) == 0, ('console/page errors B', errs[:5]))
    report['B_economy_bars'] = out
    ctx.close()


# =============================================================================
# C — 포즈 씬 (384×824)
# =============================================================================
FORCE_JS = """() => {
  const G = __HA.G; const out = {};
  const ROSTER = __HA.GUEST_ROSTER;
  function mkGuest(kindId, extra) {
    const id = extra.id || ('gf_' + (++G.seq));
    const kind = ROSTER.find(k => k.id === kindId) || ROSTER.find(k => !k.isCritic);
    const g = { id, kindId: kind.id, kind: kind, x: 8, y: 14, path: [], state: 'using', timer: 20, timerMax: 20,
      waitSec: 0, patience: 12, satisfaction: 80, paid: 0, roomUid: null, zoneId: null, stayZoneId: null,
      roomTier: 1, comfort: 0, cleanAtCheckout: 100, serviceUid: null, serviceZoneId: null, serviceType: null,
      triedZones: [], servicesCount: 1, svcOk: [], svcLate: 0, hadRoom: false, svcPaid: false,
      bubble: '', bubbleT: 0, isGuest: true };
    Object.assign(g, extra); G.guests.push(g); return g;
  }
  function firstInst(zoneType, pred) {
    for (const z of G.zones) { if (z.type !== zoneType || z.status !== 'valid') continue;
      for (const it of G.instances) { if (it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2 && pred(it)) return it; } }
    return null;
  }
  let it = firstInst('room', i => i.itemId === 'bed_001');
  if (it) { it.reserved.push('gf_bed'); it.state = 'in_use'; mkGuest(0, {id:'gf_bed', state:'inRoom', roomUid: it.uid}); out.bed = it.uid; }
  it = firstInst('restaurant', i => i.itemId === 'RES01');
  if (it) { it.reserved.push('gf_table'); it.state = 'in_use'; mkGuest(1, {id:'gf_table', state:'m51', serviceType:'restaurant', m51:{phase:'eat', tableUid: it.uid, seat:0, cap:2, orders:[], quality:'super', eatT:1, eatMax:5}}); out.table = it.uid; }
  it = firstInst('bar', i => i.itemId === 'BAR02');
  if (it) { it.reserved.push('gf_bar'); it.state = 'in_use'; mkGuest(2, {id:'gf_bar', state:'using', serviceType:'bar', serviceUid: it.uid, serviceZoneId: null}); out.bar = it.uid; }
  let lob = null;
  for (const z of G.zones) { if (z.type !== 'lobby' || z.status !== 'valid') continue;
    for (const i2 of G.instances) { if (i2.itemId === 'LOB03' && i2.x >= z.x1 && i2.x <= z.x2 && i2.y >= z.y1 && i2.y <= z.y2) { lob = i2; break; } }
    if (lob) break; }
  if (lob) { mkGuest(3, {id:'gf_sofa', state:'waitFront'}); out.sofa = lob.uid; }
  it = firstInst('gym', i => i.itemId === 'GYM02');
  if (it) { it.reserved.push('gf_gym'); it.state = 'in_use'; mkGuest(4, {id:'gf_gym', state:'using', serviceType:'gym', serviceUid: it.uid, serviceZoneId: null}); out.gym = it.uid; }
  it = firstInst('gym', i => i.itemId === 'GYM04');
  if (it) { it.reserved.push('gf_yoga'); it.state = 'in_use'; mkGuest(5, {id:'gf_yoga', state:'using', serviceType:'gym', serviceUid: it.uid, serviceZoneId: null}); out.yoga = it.uid; }
  it = firstInst('spa', i => i.itemId === 'SPA02');
  if (it) { it.reserved.push('gf_spa'); it.state = 'in_use'; mkGuest(6, {id:'gf_spa', state:'using', serviceType:'spa', serviceUid: it.uid, serviceZoneId: null}); out.spa = it.uid; }
  it = firstInst('pool', i => i.itemId === 'POL01' || i.itemId === 'POL03' || i.itemId === 'POL02');
  if (it) { it.reserved.push('gf_pool'); it.state = 'in_use'; mkGuest(7, {id:'gf_pool', state:'using', serviceType:'pool', serviceUid: it.uid, serviceZoneId: null}); out.pool = it.uid; }
  it = firstInst('dance', i => i.itemId === 'DAN01' || i.itemId === 'DAN02');
  if (it) { it.reserved.push('gf_dance'); it.state = 'in_use'; mkGuest(8, {id:'gf_dance', state:'using', serviceType:'dance', serviceUid: it.uid, serviceZoneId: null}); out.dance = it.uid; }
  // 즉시 프레임 빌드 → 진입 단계(enter) 확인
  const pl = __HA_M52__.poseList();
  out.enterPhase = pl.map(p => [p.gid, p.phase]);
  return out;
}"""


def run_poses(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    enter_game(pg)
    fresh_hotel(pg, cash=999999)
    pg.evaluate("() => { const G=__HA.G; for (let i=0;i<5;i++) __HA.expandLand('east'); G.cash=999999; __HA.refreshZones(); }")
    pg.wait_for_timeout(400)
    placed = pg.evaluate(PLACE_JS, ['room1', 'restaurant', 'bar', 'spa', 'gym', 'pool', 'dance', 'lobby'])
    print('[C placed]', json.dumps({k: (v and v['rect']) for k, v in placed.items()}))
    for k in ['room1', 'restaurant', 'bar', 'spa', 'gym', 'pool', 'dance', 'lobby']:
        assert_true(placed.get(k) is not None, ('facility placed', k, placed))
    pg.evaluate("()=>{ try{__HA_M51__.skipShowcase();}catch(e){} try{__HA_M49__.clearReactions(); __HA_M49__.clearReactionDom();}catch(e){} }")
    pg.wait_for_timeout(400)
    # 게임 일시정지(속도 0) 후 손님 강제 배치
    pg.evaluate("()=>{ const b=document.querySelector('.spd-btn[data-spd=\"0\"]'); if(b) b.click(); }")
    pg.wait_for_timeout(120)
    forced = pg.evaluate(FORCE_JS)
    out = {'forced': forced}
    assert_true(all(forced.get(k) for k in ['bed', 'table', 'bar', 'sofa', 'gym', 'yoga', 'spa', 'pool', 'dance']), ('all forced', forced))
    enter_map = dict(forced['enterPhase'])
    assert_true(all(v == 'enter' for v in enter_map.values()), ('pose enter phase', enter_map))
    pg.wait_for_timeout(700)
    pl = pg.evaluate("()=>__HA_M52__.poseList()")
    by = {p['gid']: p for p in pl}
    for gid in ['gf_bed', 'gf_table', 'gf_bar', 'gf_sofa', 'gf_gym', 'gf_yoga', 'gf_spa', 'gf_pool', 'gf_dance']:
        assert_true(gid in by, ('pose present ' + gid, list(by.keys())))
    kinds = sorted(set(p['kind'] for p in pl))
    out['kinds'] = kinds
    assert_true(set(['bed', 'table', 'bar', 'sofa', 'gym', 'spa', 'pool', 'dance']).issubset(set(kinds)), ('6 pose kinds + dance', kinds))
    # 각 포즈 세부 검증 (독립 기하: 거리·방향·앵커·대사·charSkip)
    geo = pg.evaluate("""() => {
      const G = __HA.G; const out = {};
      const instOf = uid => __HA.instByUid(uid);
      const center = it => { const d=__HA.ITEM_BY_ID[it.itemId]; let w=0,h=0; for(const c of d.footprint){ if(c[0]+1>w) w=c[0]+1; if(c[1]+1>h) h=c[1]+1; }
        const rw = (it.rot % 2 === 1) ? h : w, rh = (it.rot % 2 === 1) ? w : h;
        return { x: it.x + rw / 2, z: it.y + rh / 2, w: rw, h: rh }; };
      for (const p of __HA_M52__.poseList()) {
        const it = instOf(p.instUid); const c = center(it);
        const fx = Math.sin((p.dir || 0) * Math.PI / 4), fz = Math.cos((p.dir || 0) * Math.PI / 4);
        const dx = c.x - p.wx, dz = c.z - p.wz; const dl = Math.hypot(dx, dz) || 1;
        const dot = dl > 0.05 ? (fx * dx + fz * dz) / dl : null;
        const fi = __HA.itemAt(Math.floor(c.x + fx * 0.76), Math.floor(c.z + fz * 0.76));
        out[p.gid] = { kind: p.kind, variant: p.variant, wx: p.wx, wz: p.wz, wy: p.wy, dir: p.dir, state: p.state, phase: p.phase, frontItem: fi ? fi.itemId : null,
          bubble: p.bubble, distToCenter: Math.round(Math.hypot(dx, dz) * 1000) / 1000, dot: dot === null ? null : Math.round(dot * 100) / 100,
          H: p.H, F: p.F, itemId: it.itemId, instRect: [it.x, it.y, c.w, c.h], anchor: p.anchor,
          skip: (function(){ try { return __HA_M52__.charSkip({ kind: 'guest', id: p.gid }, performance.now() / 1000); } catch(e) { return 'err'; } })() };
      }
      return out;
    }""")
    out['geo'] = geo
    quotes = set(QUOTES.values())
    for gid, g in geo.items():
        assert_true(g['skip'] is True, ('charSkip hides standing sprite ' + gid, g))
        assert_true(g['bubble'] in quotes, ('pose quote set ' + gid, g['bubble']))
        assert_true(g['anchor'] is not None, ('anchor ' + gid, g))
    # 침대: H/F 가 침대 발자국 안 · H != F · 와이(0.47)
    bed = geo['gf_bed']
    assert_true(bed['kind'] == 'bed' and abs(bed['H']['x'] - bed['F']['x']) + abs(bed['H']['z'] - bed['F']['z']) > 1.0, ('bed lying H-F span', bed))
    ix, iy, iw, ih = bed['instRect']
    for pt in (bed['H'], bed['F']):
        assert_true(ix - 0.25 <= pt['x'] <= ix + iw + 0.25 and iy - 0.25 <= pt['z'] <= iy + ih + 0.25, ('bed H/F inside bed', bed, pt))
    assert_true(abs(bed['wy'] - 0.47) < 0.001 and abs(bed['anchor']['x'] - bed['H']['x']) < 0.001, ('bed height/anchor', bed))
    # 식탁: 의자 좌석(중심에서 0.42) · 테이블 방향 응시(dot>0.98) · RES01
    tb = geo['gf_table']
    assert_true(tb['kind'] == 'table' and tb['variant'] == 'RES01', tb)
    assert_true(abs(tb['distToCenter'] - 0.42) < 0.03, ('table seat distance 0.42', tb))
    assert_true(tb['dot'] is not None and tb['dot'] > 0.98, ('table faces table center', tb))
    # 바 스툴: 스툴 중심에서 0.15 · 바 카운터 방향 응시
    br = geo['gf_bar']
    assert_true(br['kind'] == 'bar' and br['variant'] == 'stool', br)
    assert_true(abs(br['distToCenter'] - 0.15) < 0.03, ('bar stool seat distance 0.15', br))
    assert_true(br['frontItem'] and br['frontItem'].startswith('BAR01'), ('bar stool faces counter (BAR01 in front)', br))
    assert_true(abs(br['wy'] - 0.70) < 0.001, ('bar stool height 0.70', br))
    # 소파(로비 라운지): LOB03 쿠션 위 (x ±0.42, z +0.06) · 남쪽 응시(dir 0)
    sf = geo['gf_sofa']
    assert_true(sf['kind'] == 'sofa' and sf['variant'] == 'lounge', sf)
    assert_true(abs(abs(sf['wx'] - (sf['instRect'][0] + 1)) - 0.42) < 0.03 and abs(sf['wz'] - (sf['instRect'][1] + 0.56)) < 0.03, ('sofa cushion seat', sf))
    assert_true(sf['dir'] == 0, ('sofa faces south dir 0', sf))
    # 헬스: 사이클 좌석(중심에서 0.22, 높이 .66, 북쪽 dir4) · 요가(1x2 매트, 높이 .12)
    gy = geo['gf_gym']
    assert_true(gy['kind'] == 'gym' and gy['variant'] == 'cycle', gy)
    assert_true(abs(gy['distToCenter'] - 0.22) < 0.03 and abs(gy['wy'] - 0.66) < 0.001 and gy['dir'] == 4, ('gym cycle seat', gy))
    yo = geo['gf_yoga']
    assert_true(yo['kind'] == 'gym' and yo['variant'] == 'yoga' and abs(yo['wy'] - 0.12) < 0.02, ('gym yoga', yo))
    # 스파/수영장: SPA02 큰 통(로컬 0.60,0.50 → 중심에서 0.40) · 물높이 .34 · POL01 동일 기하
    sp = geo['gf_spa']
    assert_true(sp['kind'] == 'spa' and sp['variant'] == 'soak', sp)
    assert_true(abs(sp['distToCenter'] - 0.40) < 0.03 and abs(sp['wy'] - 0.34) < 0.001, ('spa tub seat', sp))
    po = geo['gf_pool']
    assert_true(po['kind'] == 'pool' and po['variant'] == 'pool', po)
    assert_true(abs(po['distToCenter'] - 0.40) < 0.03 and abs(po['wy'] - 0.34) < 0.001, ('pool tub seat', po))
    # 댄스 스테이지: 2x2 중앙 (중심에서 0)
    dn = geo['gf_dance']
    assert_true(dn['kind'] == 'dance' and dn['distToCenter'] < 0.02, ('dance stage center', dn))
    # 대사 쿨다운 20~30초
    ps = pg.evaluate("()=>{ const G=__HA.G; const s=__HA_M52__.poseState(); const o={}; for (const k in s) o[k] = Math.round((s[k].nextAt - s[k].gtime)*10)/10; return o; }")
    out['cooldown'] = ps
    for gid in ['gf_bed', 'gf_table', 'gf_bar', 'gf_sofa', 'gf_gym', 'gf_spa', 'gf_pool', 'gf_dance']:
        assert_true(20 <= ps.get(gid, 0) <= 30, ('quote cooldown 20~30s', gid, ps.get(gid)))
    print('[C poses] kinds', kinds, 'geo ok', {k: (g['kind'] + '/' + g['variant']) for k, g in geo.items()})

    # ---- C3 포즈 스크린샷 ----
    shot_map = {}
    order = ['gf_bed', 'gf_table', 'gf_sofa', 'gf_bar', 'gf_gym', 'gf_pool', 'gf_spa', 'gf_dance']
    for gid in order:
        g = geo[gid]
        cx = ((g['H']['x'] + g['F']['x']) / 2) if g['H'] else g['wx']
        cz = ((g['H']['z'] + g['F']['z']) / 2) if g['H'] else g['wz']
        pg.evaluate("([cx,cz])=>{ __HA_VIEW3D__.centerOnTile(cx, cz); __HA_VIEW3D__.setCam({ ppuT: 132, snap: true }); }", [cx, cz])
        pg.evaluate("(keep)=>{ try{ __HA_M52__.deselect(); }catch(e){} try{__HA_M51__.skipShowcase();}catch(e){} try{__HA_M49__.clearReactionDom();}catch(e){} const G=__HA.G; for (const gg of G.guests) { if (gg.id !== keep) { gg.bubble=''; gg.bubbleT=0; } } }", gid)
        pg.wait_for_timeout(650)
        p = f'/workspace/tmp/m52_pose_{gid}.png'
        shot_pw(pg, p)
        shot_map[gid] = p
    composite_side([shot_map['gf_bed'], shot_map['gf_table']], SHOTS + '/m52_poses_bed_table.png', ['🛏️ 침대 와상(이불+베개+💤)', '🍽️ 식탁 착좌(의자에 앉아 식사)'])
    composite_side([shot_map['gf_sofa'], shot_map['gf_bar'], shot_map['gf_gym'], shot_map['gf_pool']],
                   SHOTS + '/m52_poses_lounge_bar_gym_pool.png', ['🛋️ 소파 라운지', '🥂 바 스툴', '🏋️ 헬스 사이클/요가', '🫧 수영장'])
    composite_side([shot_map['gf_spa'], shot_map['gf_dance']], SHOTS + '/m52_poses_spa_dance.png', ['♨️ 스파 입욕', '🕺 댄스 스테이지'])
    out['screenshots'] = ['m52_poses_bed_table.png', 'm52_poses_lounge_bar_gym_pool.png', 'm52_poses_spa_dance.png']

    # ---- C2 실제 시뮬레이션 자연 발생 ----
    pg.evaluate("()=>{ __HA_M52__.disposeAll(); const G=__HA.G; G.guests.length = 0; for (const i of G.instances) { i.reserved.length = 0; if (i.state === 'in_use') i.state = 'ready'; } }".replace("__HA_M52__.disposeAll(); ", ""))
    pg.evaluate("()=>{ __HA_M52__.disposeAll(); }")
    pg.evaluate("()=>{ const b=document.querySelector('.spd-btn[data-spd=\"1\"]'); if(b) b.click(); }")
    seen = {}
    for step in range(45):
        pg.evaluate("()=>{ __HA.simulateSeconds(3); }")
        pg.wait_for_timeout(20)
        pl2 = pg.evaluate("()=>__HA_M52__.poseList()")
        for p in pl2:
            kk = p['kind'] + '/' + p['variant']
            if kk not in seen:
                seen[kk] = {'step': step, 'gid': p['gid'], 'state': p['state']}
        if any(k.startswith('bed') for k in seen) and any(k.startswith('table') for k in seen) and len(seen) >= 3:
            break
    out['natural'] = seen
    print('[C2 natural]', json.dumps(seen, ensure_ascii=False)[:500])
    assert_true(any(k.startswith('bed') for k in seen), ('natural bed pose', seen))
    assert_true(any(k.startswith('table') for k in seen), ('natural table pose', seen))
    pg.evaluate("()=>{ try{__HA_M51__.skipShowcase();}catch(e){} }")
    out['errors'] = errs[:8]
    assert_true(len(errs) == 0, ('console/page errors C', errs[:5]))
    report['C_poses'] = out
    ctx.close()


# =============================================================================
# D — 스탬프 & 2갈래 바 스크린샷 합성
# =============================================================================
def run_stamp_shot(report):
    try:
        from PIL import Image
        a = Image.open('/workspace/tmp/m52_shot_stamp.png').convert('RGB')
        b = Image.open('/workspace/tmp/m52_shot_bar.png').convert('RGB')
        canvas = Image.new('RGB', (a.width + b.width, max(a.height, b.height)), '#1c1a17')
        canvas.paste(a, (0, 0)); canvas.paste(b, (a.width, 0))
        canvas.save(SHOTS + '/m52_stamp_and_split_bar.png')
        report['D_stamp_shot'] = {'ok': True}
    except Exception as e:
        report['D_stamp_shot'] = {'ok': False, 'err': str(e)}
        assert_true(False, ('stamp shot composite', e))


# =============================================================================
# E — 미니 384×369
# =============================================================================
def run_mini(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 369}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    enter_game(pg)
    fresh_hotel(pg, cash=50000)
    pg.evaluate("""() => {
        try { __HA_M52__._best('room1'); } catch(e) {}
        __HA_M46__.startPreset('room1'); const st = __HA_M46__.presetState(); const r = st.rect;
        __HA_M43__.pickPresetTile(r.x1 + Math.floor((st.w - 1) / 2), r.y1 + Math.floor((st.h - 1) / 2));
        __HA_M43__.buildPreset(); try{__HA_M51__.skipShowcase();}catch(e){} try{__HA_M46__.cancelPreset();}catch(e){}
    }""")
    pg.wait_for_timeout(350)
    z = pg.evaluate("()=>{ const G=__HA.G; const z=G.zones.find(z=>z.type==='room' && z.id.startsWith('z_2')); return z? {id:z.id, rect:[z.x1,z.y1,z.x2,z.y2]} : null; }")
    assert_true(z, 'mini room built')
    free = pg.evaluate("""(zid)=>{ const G=__HA.G; const z=G.zones.find(x=>x.id===zid); for(let y=z.y1;y<=z.y2;y++)for(let x=z.x1;x<=z.x2;x++){ if(__HA.itemAt(x,y)) continue; const t=G.tiles[y][x]; if(t.wall||t.door) continue; return [x+0.5,y+0.5]; } return null; }""", z['id'])
    pg.evaluate("([cx,cz])=>{ __HA_VIEW3D__.centerOnTile(cx, cz); __HA_VIEW3D__.setCam({ ppuT: 70, snap: true }); }", free)
    pg.wait_for_timeout(500)
    tap_world(pg, free[0], free[1], wait=300)
    bar = pg.evaluate("()=>__HA_M52__.setBar()")
    assert_true(bar['exists'] and not bar['hidden'] and bar['rect'], ('mini bar visible', bar))
    br = bar['rect']
    assert_true(br['x0'] >= 0 and br['x1'] <= 384 and br['y0'] >= 0 and br['y1'] <= 369 + 1, ('mini bar within viewport', br))
    assert_true(all(bt['rect']['h'] >= 28 for bt in bar['btns']), ('mini bar buttons tappable height', bar['btns']))
    # 터치 hit-test (버튼 중앙에 실제로 버튼이 있는지)
    hits = pg.evaluate("""() => { const out = []; const bs = document.querySelectorAll('#m52SetBar [data-m52a]');
        for (const b of bs) { const r = b.getBoundingClientRect(); const el = document.elementFromPoint((r.left+r.right)/2, (r.top+r.bottom)/2);
            out.push({ act: b.getAttribute('data-m52a'), hit: !!(el && (el === b || b.contains(el) || el.closest('[data-m52a]') === b)) }); } return out; }""")
    assert_true(all(h['hit'] for h in hits), ('mini bar btns hit-test', hits))
    overflow = pg.evaluate("()=>({ sw: document.documentElement.scrollWidth, iw: window.innerWidth })")
    assert_true(overflow['sw'] <= overflow['iw'] + 1, ('mini horizontal overflow', overflow))
    # 미니 5★ 배지 비겹침
    pg.evaluate("()=>{ try{ __HA_M50__.openBell(); }catch(e){} }")
    pg.wait_for_timeout(300)
    pg.evaluate("()=>{ __HA_M50__.rarityFx(5, { noChime: true }); }")
    pg.wait_for_timeout(420)
    bd = pg.evaluate("""() => { const fx=document.getElementById('m50RarFx'); const badge=fx&&fx.querySelector('.m50-rf-badge'); const odds=document.getElementById('m50BellOdds');
      const R=e=>{ if(!e) return null; const r=e.getBoundingClientRect(); return {x0:Math.round(r.left),y0:Math.round(r.top),x1:Math.round(r.right),y1:Math.round(r.bottom)}; };
      const a=R(badge), o=R(odds); const ov = a&&o ? !(a.x1<=o.x0||o.x1<=a.x0||a.y1<=o.y0||o.y1<=a.y0) : null; return { badge:a, odds:o, overlap:ov }; }""")
    assert_true(bd['overlap'] is False and bd['badge']['y0'] >= bd['odds']['y1'] - 1, ('mini badge non-overlap', bd))
    assert_true(len(errs) == 0, ('mini errors', errs[:5]))
    report['E_mini'] = {'bar': bar, 'hits': hits, 'overflow': overflow, 'badge': bd}
    print('[E mini] bar', json.dumps(bar['rect']), 'badge', json.dumps(bd))
    ctx.close()



# =============================================================================
# F — 튜토리얼 1/5 → 5/5 E2E (새 경제: 시작 3,000 · 1★ 400 · 레스토랑 4,500 · 업그레이드 800)
# =============================================================================
TUT_JS = r"""() => {
  const G0 = () => __HA.G;
  const out = { log: [] };
  const skip = () => { try { if (__HA_M51__.isShowcasing()) __HA_M51__.skipShowcase(); } catch (e) {} };
  const snap = () => { const gs = __HA_M46__.guideState() || {}; const G = G0();
    return { step: gs.step, key: gs.key, done: !!gs.done, tut: !!G.tutDone, cash: Math.round(G.cash), day: G.day,
      rooms: G.zones.filter(z => z.type === 'room').map(z => z.status), zones: G.zones.filter(z => z.status === 'valid').map(z => z.type).join(','),
      corW: (G.zones.find(z => z.type === 'corridor') || {}).x2 - (G.zones.find(z => z.type === 'corridor') || {}).x1 + 1 }; };
  const auto = () => { try { __HA_M46__.guide.refresh(); } catch (e) {} const b = document.getElementById('m46AutoBtn');
    if (b && !b.hidden) { b.click(); try { __HA_M46__.guide.refresh(); } catch (e) {} return { clicked: true, toast: (document.getElementById('toast').textContent || '') }; }
    return { clicked: false }; };

  out.start = snap();
  out.auto1 = auto();                                  // 1/5 환영 → 2x
  let it = 0; for (; it < 80; it++) { __HA.simulateSeconds(2); skip(); if (snap().step === 2) break; }
  out.afterWelcome = Object.assign({ it }, snap());

  out.auto2 = auto();                                  // 2/5 객실 1★ 4×4 세트 원탭
  out.afterRoom = snap();
  const rz = G0().zones.filter(z => z.type === 'room' && z.id.startsWith('z_2'))[0] || null;
  out.roomRect = rz ? [rz.x1, rz.y1, rz.x2, rz.y2] : null;
  out.roomRec = rz ? { total: G0().m52sets[rz.id] && G0().m52sets[rz.id].total, key: G0().m52sets[rz.id] && G0().m52sets[rz.id].key } : null;

  out.auto3 = auto();                                  // 3/5 복도 확장
  out.afterCorridor = snap();

  out.auto4low = auto();                               // 4/5 레스토랑 — 자금 부족 안내(3x 모으기)
  out.afterLowCash = Object.assign({ spd: (document.querySelector('.spd-btn.active') || {}).dataset ? document.querySelector('.spd-btn.active').dataset.spd : null }, snap());
  it = 0; for (; it < 400; it++) { __HA.simulateSeconds(6); skip();
    const s = snap(); if (s.cash >= 4500 && s.step === 4 && s.rooms.every(st => st === 'valid')) break; }
  out.afterBank4 = Object.assign({ it }, snap());

  out.auto4 = auto();                                  // 4/5 레스토랑 설치 (4,500원)
  out.afterRestaurant = snap();
  const rest = G0().zones.filter(z => z.type === 'restaurant' && z.status === 'valid')[0];
  out.restRec = rest ? { total: G0().m52sets[rest.id] && G0().m52sets[rest.id].total, key: G0().m52sets[rest.id] && G0().m52sets[rest.id].key } : null;

  it = 0; for (; it < 120 && snap().step !== 5; it++) { __HA.simulateSeconds(3); skip(); }
  out.reachStep5 = Object.assign({ it }, snap());

  out.auto5low = auto();                               // 5/5 업그레이드 — 자금 부족이면 안내
  out.afterLow5 = Object.assign({ spd: (document.querySelector('.spd-btn.active') || {}).dataset ? document.querySelector('.spd-btn.active').dataset.spd : null }, snap());
  it = 0; for (; it < 400; it++) { __HA.simulateSeconds(4); skip();
    const s = snap(); if (s.cash >= 800 && s.step === 5) break; }
  out.afterBank5 = Object.assign({ it }, snap());

  out.auto5 = auto();                                  // 5/5 업그레이드 (차액 800)
  out.afterUpgrade = snap();
  it = 0; for (; it < 80 && !G0().tutDone; it++) { __HA.simulateSeconds(1); skip(); try { __HA_M46__.guide.refresh(); } catch (e) {} }
  out.final = Object.assign({ it }, snap());
  try { const gs = __HA_M46__.guideState() || {}; if (gs.key === 'celebrate') { __HA_M46__.guide.ok(); out.celebrateOk = true; } } catch (e) {}
  out.afterOk = snap();
  return out;
}"""


def run_tutorial(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    enter_game(pg)
    pg.wait_for_timeout(250)
    pg.evaluate("()=>{ try{ __HA_M49__.suppressPending(); __HA.newGoshiwonGame(); __HA_M49__.suppressPending(); __HA_M50__.setLabels(false); }catch(e){} }")
    pg.wait_for_timeout(80)
    out = pg.evaluate(TUT_JS)
    report['F_tutorial'] = out
    print('[F tutorial] start', out['start']['cash'], out['start']['step'], '| room', out['roomRect'], out['roomRec'], '| rest', out['restRec'],
          '| low4', out['auto4low'], out['afterLowCash']['spd'], '| low5', out['auto5low'], out['afterLow5']['spd'], '| final', out['final']['step'], out['final']['key'], out['final']['tut'])
    assert_true(out['start']['step'] == 1 and out['start']['cash'] == 3000, ('F start 3000 step1', out['start']))
    assert_true(out['afterWelcome']['step'] == 2, ('F step2 after welcome', out['afterWelcome']))
    assert_true(out['auto2']['clicked'] and out['afterRoom']['step'] == 3, ('F room auto -> step3', out['auto2'], out['afterRoom']))
    assert_true(out['roomRec'] and out['roomRec']['total'] == 400 and out['roomRec']['key'] == 'room1', ('F room1 record 400', out['roomRec']))
    assert_true(out['roomRect'] and (out['roomRect'][2] - out['roomRect'][0] + 1) == 4 and (out['roomRect'][3] - out['roomRect'][1] + 1) == 4, ('F room 4x4', out['roomRect']))
    assert_true(3000 - 400 <= out['afterRoom']['cash'] <= 3000 - 400 + 450, ('F room cost 400 (plus live income)', out['afterRoom']['cash']))
    assert_true(out['afterCorridor']['step'] == 4 and out['afterCorridor']['corW'] >= 16, ('F corridor ext', out['afterCorridor']))
    low4 = out['auto4low']
    assert_true(low4['clicked'] and ('남았어요' in low4['toast'] or '3x' in low4['toast']), ('F low-cash restaurant guidance', low4))
    assert_true(out['afterLowCash']['step'] == 4 and out['afterLowCash']['spd'] == '3', ('F 3x collect mode', out['afterLowCash']['spd']))
    assert_true(out['afterBank4']['step'] == 4 and out['afterBank4']['cash'] >= 4500, ('F banked for restaurant', out['afterBank4']))
    assert_true(out['afterRestaurant']['zones'].count('restaurant') == 1 and out['restRec'] and out['restRec']['total'] == 4500, ('F restaurant 4500', out['restRec']))
    assert_true(out['afterBank4']['cash'] - out['afterRestaurant']['cash'] == 4500, ('F restaurant cost exact 4500', out['afterBank4']['cash'], out['afterRestaurant']['cash']))
    assert_true(out['reachStep5']['step'] == 5, ('F reach step5', out['reachStep5']))
    assert_true(out['afterBank5']['step'] == 5 and out['afterBank5']['cash'] >= 800, ('F banked for upgrade', out['afterBank5']))
    assert_true(out['afterUpgrade']['step'] == 5 and out['final']['tut'] is True, ('F tutorial done', out['final']))
    assert_true(out['final']['key'] in ('done', 'celebrate'), ('F final guide key', out['final']['key']))
    assert_true(len(errs) == 0, ('F errors', errs[:5]))
    ctx.close()


def main():
    global URL
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'build': 'M5.2'}
    t0 = time.time()
    run_static(report)
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True, args=WEBGL_OFF + ['--no-sandbox'])
        section = sys.argv[1] if len(sys.argv) > 1 else 'all'
        if section in ('all', 'B'):
            run_economy_and_bars(b, URL, report)
        if section in ('all', 'C'):
            run_poses(b, URL, report)
        if section in ('all', 'B'):
            run_stamp_shot(report)
        if section in ('all', 'E'):
            run_mini(b, URL, report)
        if section in ('all', 'F'):
            run_tutorial(b, URL, report)
        b.close()
    srv.shutdown()
    report['elapsed_s'] = round(time.time() - t0, 1)
    Path(DATA, 'm52_qa_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[PASS] M5.2 QA —', report['elapsed_s'], 's · report data/m52_qa_report.json')


if __name__ == '__main__':
    main()
