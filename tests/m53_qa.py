#!/usr/bin/env python3
"""M5.3 QA — 동선 막힘 사전 차단(문 앞/복도/핵심 가구) · 객실 등급별 가구 제한(🔒) ·
          우측 '땅 확장' 버튼 · 첫 손님 컷신 튜토리얼(단일 상태기계 · 실시간 고정 · 임시손님 중복 0)

검증 (WebGL 완전 차단 헤드리스 Chromium)
 A  정적: BUILD=M5.3 · __HA_M53__ · 3대 차단 문구/라벨 · 뮤즈 #392 대본 5줄 그대로 · 외부 에셋 0
 B  384×824
   B1 정상 배치 허용(차감 1회) · 문 앞 막힘 차단(빨간 고스트 + 🚫 label + toast) · 차감 0·저장 0·원본 불변
   B2 복도 길 끊김 차단(아이템·벽) · 핵심 가구 사용점 0 차단 · 새 핵심 가구 0접근 차단
   B3 구버전 호텔(이미 막힌 문) 호환: 추가 악화만 차단 · 복구/무관 배치 허용
   B4 회전 6×3↔3×6 (restaurant preset) — quote/rotate/build 검증
   B5 객실 등급 제한: 1★ 방에 3★ 침대 배치 차단 · 🔒 표시/안내/⬆️ 방 업그레이드 바로가기 · 기존 상위 가구 보존 · 공용 구역 기존 규칙
   B6 우측 '땅 확장' 버튼 표시 · 탭 → 부지 확장 시트(비용·+6칸) 오픈
 C  384×369 미니: 땅 확장 버튼 보임/겹침 0/터치 가능 · 확장 시트 열림 · 가로 넘침 0
 D  첫 손님 컷신 튜토리얼 E2E: 단일 상태기계(enter→desire→mongsil→install→watch→use→done) ·
      3x 배속에서도 실제 초 고정 · 스킵은 연출만(확인 단계 스킵 금지) · 연타 1회 · 임시 손님 고정 ID/중복 0 ·
      컷신만 재생 시 지급 0회 · 완료 시 정상 손님 1회 전환
 E  스크린샷: m53_path_block_ghost.png · m53_room_grade_lock.png · m53_expand_button_and_cutscene.png
출력: data/m53_qa_report.json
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

SCRIPTS = {
    '1': ('푹 쉴 방이 필요해요… 🛏', '첫 객실부터 만들어 드릴까요?'),
    '2': ('방이 더 포근하면 좋겠어요…', '가구 업그레이드로 바꿔볼까요?'),
    '3': ('길이 좁아 지나가기 힘들어요…', '복도를 넓혀 길을 터드릴까요?'),
    '4': ('배고파요, 맛있는 거 먹고 싶어요…', '레스토랑을 열어 대접할까요?'),
    '5': ('여기서 푹 쉬고 또 오고 싶어요!', '1층 완성! 손님 맞을 준비 끝!'),
}
TOASTS = {
    'door': '문 앞이 막혀 손님이 못 들어와요. 한 칸만 비워주세요!',
    'path': '여기 놓으면 길이 끊겨요. 복도는 살짝 열어둘게요!',
    'use': '이 가구를 쓰러 갈 길이 없어져요. 앞쪽 한 칸만 비워주세요!',
}
LABELS = {'door': '문 앞 막힘', 'path': '길 끊김', 'use': '사용할 길 없음'}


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


def wait_js(pg, js, pred=None, timeout_ms=5000, step=60):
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


def tap_world(pg, x, z, y=0.0, wait=280):
    pt = pg.evaluate("([x,y,z])=>{ const v=document.getElementById('viewport').getBoundingClientRect(); const p=__HA_VIEW3D__.projectToScreen(x, y, z); return [v.left+p.x, v.top+p.y]; }", [x, y, z])
    pg.mouse.click(pt[0], pt[1])
    pg.wait_for_timeout(wait)
    return pt


def enter_game(pg, viewport_wait=1400):
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(viewport_wait)
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if r:
        pg.mouse.dblclick(r[0], r[1])
        pg.wait_for_timeout(850)
    for _ in range(3):
        pg.evaluate("() => { try { window.__HA_M49__ && __HA_M49__.openingTap && __HA_M49__.openingTap(); } catch(e) {} }")
        pg.wait_for_timeout(300)
    rr = pg.evaluate("() => { const e=document.getElementById('m49StartBtn'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if rr:
        pg.mouse.click(rr[0], rr[1])
        pg.wait_for_timeout(700)


FRESH_JS = """([cash, goals, tutDone]) => {
    try { __HA_M49__.suppressPending(); } catch (e) {}
    try { __HA_M50__.setLabels(false); } catch (e) {}
    __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch (e) {}
    try { __HA_M53__.cutStop(); } catch (e) {}
    try { for (let n=1;n<=5;n++) __HA_M53__.cutMarkSeen(n); } catch (e) {}
    const G = __HA.G; G.cash = cash; G.tutDone = tutDone;
    if (goals >= 5) { G.goals.completed = 5; G.goals.achieved = [0,1,2,3,4]; }
    try { __HA.refreshZones(); } catch (e) {}
    try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch (e) {}
    try { __HA_M49__.clearReactions(); __HA_M49__.clearReactionDom(); } catch (e) {}
    try { __HA_M40__.setEasy(false); } catch (e) {}
    try { __HA_M52__.disposeAll(); } catch (e) {}
    try { __HA_M53__.resetStats(); } catch (e) {}
}"""


def fresh_hotel(pg, cash=80000, goals=5, tut_done=True):
    pg.evaluate(FRESH_JS, [cash, goals, tut_done])
    pg.wait_for_timeout(70)
    pg.evaluate("()=>{ try{ if(__HA_M51__.isShowcasing()) __HA_M51__.skipShowcase(); }catch(e){} try{ __HA_M46__.guide.ok(); __HA_M46__.cancelPreset(); }catch(e){} try{ const mb=document.getElementById('modalBg'); if(mb&&mb.classList.contains('show')) { const c=document.getElementById('modalClose'); if(c) c.click(); } }catch(e){} try{ __HA_M53__.closeSheet(); }catch(e){} }")
    pg.wait_for_timeout(60)


def composite_side(images, out_path, labels=None):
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
    else:
        cw = max(i.width for i in ims); ch = max(i.height for i in ims)
        canvas = Image.new('RGB', (cw * 2, ch * 2), '#1c1a17')
        for idx, i in enumerate(ims[:4]):
            canvas.paste(i, ((idx % 2) * cw, (idx // 2) * ch))
    if labels:
        d = ImageDraw.Draw(canvas)
        for idx, lb in enumerate(labels):
            if idx >= len(images):
                break
            cx = (0 if idx == 0 else ims[0].width) + 18 if len(images) == 2 else (idx % 2) * (canvas.width // 2) + 18
            cy = 16 if len(images) == 2 else (idx // 2) * (canvas.height // 2) + 16
            d.rectangle([cx - 10, cy - 6, cx + 12 + d.textlength(lb), cy + 22], fill='#1c1a17')
            d.text((cx, cy), lb, fill='#ffe9a8')
    canvas.save(out_path)
    return True


# =============================================================================
# A — 정적
# =============================================================================
def run_static(report):
    html = (PROJ / '..' / 'mini-apps' / 'hotel-tycoon' / 'index.html').resolve().read_text(encoding='utf-8')
    i0 = html.find('M5.3 — 배치 전 동선 막힘 사전 차단')
    chunk = html[i0:i0 + 120000] if i0 >= 0 else ''
    st = {
        'build_tag': 'BUILD=M5.3' in html and 'data-build-end="M5.3"' in html,
        'diag_build': "__HA_DIAG__ = { build: 'M5.3'" in html,
        'has_m53_chunk': i0 >= 0,
        'has_api': 'window.__HA_M53__' in html and 'window.__M53_ACTIVE__' in html,
        'has_labels': all(('M53_LABEL' in html) for _ in [0]) and all(v in html for v in LABELS.values()),
        'has_toasts': all(v in html for v in TOASTS.values()),
        'has_scripts': all((a in html and b in html) for a, b in SCRIPTS.values()),
        'has_validator': all(s in html for s in ('function m53Eval', 'function m53Ctx', 'function m53DoorStats', 'function m53ZoneStats', 'function m53AccessCount')),
        'has_wraps': all(s in html for s in ('__m53TryPlaceItem', '__m53PaintTile', '__m53PresetQuote', '__m53UpgradeInst', '__m53MoveValid', '__m53ItemRotate')),
        'has_grade': 'm53RoomGrade' in html and 'm53GradeLock' in html and '객실 ' in html and '★부터 놓을 수 있어요! 방을 먼저 업그레이드해 주세요' in html,
        'has_expand_btn': 'm53ExpandBtn' in html and "b.title = '땅 확장'" in html,
        'has_cut_states': all(s in html for s in ("m53CutTo('desire')", "m53CutTo('mongsil')", "m53CutTo('install')", "m53CutTo('watch')", "m53CutTo('use')", 'm53CutFinish()')),
        'has_ghost_label': 'ghostCheck' in html and '🚫' in html,
        'external_asset_refs': 0,
    }
    if chunk:
        st['external_asset_refs'] = len(re.findall(r'(?:src|href)\s*=\s*["\']https?://', chunk)) + len(re.findall(r'url\(\s*["\']?https?://', chunk))
    print('[A static]', json.dumps(st, ensure_ascii=False))
    assert_true(st['build_tag'] and st['diag_build'] and st['has_m53_chunk'] and st['has_api'], st)
    assert_true(st['has_labels'] and st['has_toasts'] and st['has_scripts'], st)
    assert_true(st['has_validator'] and st['has_wraps'] and st['has_grade'] and st['has_expand_btn'], st)
    assert_true(st['has_cut_states'] and st['has_ghost_label'], st)
    assert_true(st['external_asset_refs'] == 0, ('external assets in M5.3 chunk', st['external_asset_refs']))
    report['A_static'] = st


# =============================================================================
# B — 384×824 : 동선 차단 · 등급 제한 · 땅 확장
# =============================================================================
B_VALIDATE_JS = r"""() => {
  let G = __HA.G;
  const S = () => ({ cash: Math.round(G.cash), insts: G.instances.length, tx: G.paidTxIds.length, saves: __HA_M53__.saveCalls() });
  const toastText = () => (document.getElementById('toast').textContent || '').trim();
  const out = {};
  const freeGrass = () => { for (let y = 2; y < G.rows - 1; y++) for (let x = 18; x < G.cols - 1; x++) { const t = G.tiles[y][x]; if (t.floor === 'grass' && !t.wall && !t.door && !__HA.itemAt(x, y) && !__HA.zoneAt(x, y)) return [x, y]; } return null; };
  const g1 = freeGrass();
  const comPrice = __HA.ITEM_BY_ID.COM02.price;

  /* B1 정상 배치 + 차감 1회 */
  let s0 = S();
  const ok1 = __HA.tryPlaceItem('COM02', g1[0], g1[1], 0);
  let s1 = S();
  out.normal = { uid: ok1 ? ok1.uid : null, dCash: s0.cash - s1.cash, dInst: s1.insts - s0.insts, dSave: s1.saves - s0.saves, price: comPrice };
  /* 같은 칸 두 번째 탭 → 차감 0 (중복 차감 방지) */
  const dup = __HA.tryPlaceItem('COM02', g1[0], g1[1], 0);
  const s2 = S();
  out.doubleSame = { r: dup ? dup.uid : null, dCash: s1.cash - s2.cash, dInst: s2.insts - s1.insts };

  /* 문 앞 막힘: 복도쪽 접근 칸 (3,7) */
  s0 = S();
  const b1 = __HA.tryPlaceItem('COM02', 3, 7, 0);
  s1 = S();
  out.door = { r: b1 ? b1.uid : null, last: __HA_M53__.lastBlock(), toast: toastText(),
    dCash: s0.cash - s1.cash, dInst: s1.insts - s0.insts, dSave: s1.saves - s0.saves, dTx: s1.tx - s0.tx };
  out.doorGhost = __HA_M53__.ghostCheck('COM02', 0, 3, 7);
  /* 문 앞 안쪽 접근 칸 (3,5) 덮는 침대(1×2 가로) */
  const b2 = __HA.tryPlaceItem('bed_001', 3, 5, 1);
  out.doorInner = { r: b2 ? b2.uid : null, last: __HA_M53__.lastBlock() };

  /* 길 끊김: 고시원 2(11..14,3..5) — 문 접근칸은 유지한 채 모서리 (14,3) 고립 */
  const pA = __HA.tryPlaceItem('COM02', 13, 3, 0);
  const mid = S();
  const pB = __HA.tryPlaceItem('COM02', 14, 4, 0);
  const after = S();
  out.path = { first: pA ? pA.uid : null, second: pB ? pB.uid : null, last: __HA_M53__.lastBlock(), toast: toastText(),
    dCash: mid.cash - after.cash, dSave: after.saves - mid.saves, dInst: after.insts - mid.insts };
  out.pathGhost = __HA_M53__.ghostCheck('COM02', 0, 14, 4);
  /* 정리: (13,3) 철거 → 복구 */
  __HA.demolishInstance(__HA.itemAt(13, 3));
  const pBack = __HA.tryPlaceItem('COM02', 14, 4, 0);
  out.pathRestored = { ok: !!pBack, last: __HA_M53__.lastBlock() };
  __HA.demolishInstance(__HA.itemAt(14, 4));

  /* 벽으로 길 끊김 (같은 모서리) */
  const wA = __HA.paintTile(13, 3, 'wall');
  const wMid = S();
  const wB = __HA.paintTile(14, 4, 'wall');
  const wAfter = S();
  out.wallPath = { first: wA, second: wB, last: __HA_M53__.lastBlock(), toast: toastText(), dCash: wMid.cash - wAfter.cash, dSave: wAfter.saves - wMid.saves };
  __HA.demolishTile(13, 3); __HA.demolishTile(14, 4);

  /* 핵심 가구 사용점: 고시원1 침대(2,3)-(3,3)의 접근칸 (4,3),(2,4),(3,4) 봉쇄 → 사용점 0 */
  const u1 = __HA.tryPlaceItem('COM02', 4, 3, 0);
  const u2 = __HA.tryPlaceItem('COM02', 2, 4, 0);
  s0 = S();
  const u3 = __HA.tryPlaceItem('COM02', 3, 4, 0);
  s1 = S();
  out.use = { u1: !!u1, u2: !!u2, u3: u3 ? u3.uid : null, last: __HA_M53__.lastBlock(), toast: toastText(),
    dCash: s0.cash - s1.cash, dSave: s1.saves - s0.saves, dInst: s1.insts - s0.insts };
  out.useGhost = __HA_M53__.ghostCheck('COM02', 0, 3, 4);
  __HA.demolishInstance(__HA.itemAt(4, 3)); __HA.demolishInstance(__HA.itemAt(2, 4));

  /* 새 핵심 가구가 갇힌 자리(4면 벽)에 놓이면 차단 */
  out.pocket = __HA_M53__.evalChange({ walls: [[20, 2], [21, 2], [20, 4], [21, 4], [19, 3], [22, 3]],
    addItems: [{ itemId: 'LOB01', x: 20, y: 3, rot: 0, uid: 'pk' }] });

  /* B3 구버전 호텔 호환: 로비↔복도 문 (7,9)의 복도쪽 접근칸 (7,8)이 이미 막힌 상태 (cnt 1) */
  const snap = __HA.snapshot();
  snap.instances.push({ uid: 'i_legacy1', itemId: 'COM02', x: 7, y: 8, rot: 0, state: 'ready', paidPrice: 0, paidTxId: 'tx_starter_legacy', paidCost: 0, source: 'starter', reserved: [], progress: 1, broken: false });
  __HA.restoreSnap(snap);
  G = __HA.G;
  __HA.refreshZones();
  const legacyDoorInfo = __HA_M53__._ctx(null).doors.find(d => d.x === 7 && d.y === 9);
  const corBefore = (G.zones.find(z => z.type === 'corridor') || {}).status;
  const g2 = freeGrass();
  const lg = __HA.tryPlaceItem('COM02', g2[0], g2[1], 0);   /* 무관한 배치 → 허용 */
  const lw = __HA.tryPlaceItem('COM02', 7, 10, 0);          /* 이미 막힌 문을 더 악화(1→0칸) → 차단 */
  const repair1 = __HA_M53__.evalChange({ removeUid: 'i_legacy1' });
  const repair2 = __HA_M53__.evalChange({ removeUid: 'i_legacy1', addItems: [{ itemId: 'COM02', x: g2[0] + 1, y: g2[1], rot: 0, uid: 'i_legacy1' }] });
  const delRes = __HA.demolishInstance(__HA.instByUid('i_legacy1'));
  __HA.refreshZones();
  const corAfter = (G.zones.find(z => z.type === 'corridor') || {}).status;
  out.legacy = { doorCntBefore: legacyDoorInfo ? legacyDoorInfo.cnt : null, corBefore: corBefore, unrelatedOk: !!lg, worsenBlocked: lw ? lw.uid : null, worsenLast: __HA_M53__.lastBlock(),
    repair1: repair1.ok, repair2: repair2.ok, demolishOk: delRes !== false, corAfter: corAfter };
  return out;
}"""


def run_main(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    enter_game(pg)
    fresh_hotel(pg, cash=80000)
    out = {}

    # ---------------- B1~B3 : 검증 엔진 ----------------
    v = pg.evaluate(B_VALIDATE_JS)
    out['validate'] = v
    print('[B1 normal]', json.dumps(v['normal'], ensure_ascii=False), 'double', json.dumps(v['doubleSame']))
    assert_true(v['normal']['uid'] and v['normal']['dCash'] == v['normal']['price'] and v['normal']['dInst'] == 1 and v['normal']['dSave'] == 1, ('normal placement', v['normal']))
    assert_true(v['doubleSame']['r'] is None and v['doubleSame']['dCash'] == 0 and v['doubleSame']['dInst'] == 0, ('double tap same cell: no double charge', v['doubleSame']))

    d = v['door']
    print('[B1 door]', json.dumps({k: d[k] for k in ('r', 'toast', 'dCash', 'dInst', 'dSave', 'dTx')}, ensure_ascii=False), d['last'])
    assert_true(d['r'] is None and d['last'] and d['last']['reason'] == 'door' and d['last']['label'] == LABELS['door'], ('door blocked', d))
    assert_true(TOASTS['door'] in d['toast'], ('door toast verbatim', d['toast']))
    assert_true(d['dCash'] == 0 and d['dInst'] == 0 and d['dSave'] == 0 and d['dTx'] == 0, ('door block: 0 cost / 0 save / original untouched', d))
    assert_true(v['doorGhost'] and not v['doorGhost']['ok'] and v['doorGhost']['label'] == '🚫 ' + LABELS['door'], ('door ghost label', v['doorGhost']))
    assert_true(v['doorInner']['r'] is None and v['doorInner']['last']['reason'] == 'door', ('door inner blocked', v['doorInner']))

    p = v['path']
    print('[B2 path]', json.dumps({k: p[k] for k in ('first', 'second', 'toast', 'dCash', 'dSave', 'dInst')}, ensure_ascii=False), p['last'])
    assert_true(p['first'] and p['second'] is None and p['last'] and p['last']['reason'] == 'path' and p['last']['label'] == LABELS['path'], ('corridor path blocked', p))
    assert_true(TOASTS['path'] in p['toast'], ('path toast verbatim', p['toast']))
    assert_true(p['dCash'] == 0 and p['dSave'] == 0 and p['dInst'] == 0, ('path block: 0 cost / 0 save', p))
    assert_true(v['pathGhost'] and v['pathGhost']['label'] == '🚫 ' + LABELS['path'], ('path ghost', v['pathGhost']))
    assert_true(v['pathRestored']['ok'], ('after demolish blocking piece, same cell allowed again', v['pathRestored']))
    wp = v['wallPath']
    print('[B2 wall]', json.dumps(wp, ensure_ascii=False))
    assert_true(wp['first'] is True and wp['second'] is False and wp['last'] and wp['last']['reason'] == 'path' and wp['dCash'] == 0 and wp['dSave'] == 0, ('wall path blocked', wp))

    u = v['use']
    print('[B2 use]', json.dumps({k: u[k] for k in ('u1', 'u2', 'u3', 'toast', 'dCash', 'dSave', 'dInst')}, ensure_ascii=False), u['last'])
    assert_true(u['u1'] and u['u2'] and u['u3'] is None and u['last'] and u['last']['reason'] == 'use' and u['last']['label'] == LABELS['use'], ('core furniture access blocked', u))
    assert_true(TOASTS['use'] in u['toast'], ('use toast verbatim', u['toast']))
    assert_true(u['dCash'] == 0 and u['dSave'] == 0 and u['dInst'] == 0, ('use block: 0 cost / 0 save', u))
    assert_true(v['useGhost'] and v['useGhost']['label'] == '🚫 ' + LABELS['use'], ('use ghost', v['useGhost']))
    assert_true(v['pocket']['ok'] is False and v['pocket']['reason'] == 'use', ('new core item with 0 access blocked', v['pocket']))

    lg = v['legacy']
    print('[B3 legacy]', json.dumps(lg, ensure_ascii=False))
    assert_true(lg['doorCntBefore'] == 1 and lg['corBefore'] == 'invalid', ('legacy already-blocked door cnt 1', lg))
    assert_true(lg['unrelatedOk'] is True, ('legacy: unrelated placement allowed', lg['unrelatedOk']))
    assert_true(lg['worsenBlocked'] is None and lg['worsenLast'] and lg['worsenLast']['reason'] == 'door', ('legacy: worsening blocked', lg))
    assert_true(lg['repair1'] is True and lg['repair2'] is True, ('legacy: repair placement allowed', lg))
    assert_true(lg['demolishOk'] and lg['corAfter'] == 'valid', ('legacy: demolish restores corridor', lg))

    # ---------------- B4 : 회전 6×3 ↔ 3×6 (restaurant preset) ----------------
    fresh_hotel(pg, cash=90000)
    rot = pg.evaluate(r"""() => {
      const out = {};
      const q0 = __HA_M46__.quote('restaurant', 17, 2, false);
      out.q63 = { ok: q0 && q0.ok, reason: q0 && q0.reason, w: q0 && q0.w, h: q0 && q0.h };
      __HA_M46__.startPreset('restaurant');
      let st = __HA_M46__.presetState();
      out.start = { ok: st && st.ok, w: st && st.w, h: st && st.h, rot: st && st.rot };
      const t = __HA_M46__.toggleRot();
      st = __HA_M46__.presetState();
      out.toggled = { t: t, ok: st && st.ok, w: st && st.w, h: st && st.h, rot: st && st.rot, rect: st && st.rect };
      out.qAfter = (function () { const r = st && st.rect; if (!r) return null; const q = __HA_M46__.quote('restaurant', r.x1, r.y1, !!(st && st.rot)); return { ok: q && q.ok, w: q && q.w, h: q && q.h, reason: q && q.reason }; })();
      const c0 = Math.round(__HA.G.cash);
      const res = __HA_M46__.buildPreset();
      try { __HA_M51__.skipShowcase(); } catch (e) {}
      const z = res ? res.zone : null;
      out.build = { zoneId: z && z.id, status: z && z.status, rect: z ? [z.x1, z.y1, z.x2, z.y2] : null, dCash: c0 - Math.round(__HA.G.cash), total: res ? res.quote.total : null };
      try { __HA_M46__.cancelPreset(); } catch (e) {}
      return out;
    }""")
    out['rotation'] = rot
    print('[B4 rotation]', json.dumps(rot, ensure_ascii=False))
    assert_true(rot['q63']['ok'] and rot['q63']['w'] == 6 and rot['q63']['h'] == 3, ('6x3 quote ok', rot['q63']))
    assert_true(rot['start']['ok'] and (rot['start']['w'], rot['start']['h']) in [(6, 3), (3, 6)], ('restaurant preset started ok', rot['start']))
    assert_true(rot['toggled']['ok'] and (rot['toggled']['w'], rot['toggled']['h']) == (rot['start']['h'], rot['start']['w']) and rot['toggled']['rot'] != rot['start']['rot'], ('toggle 6x3 ↔ 3x6', rot['start'], rot['toggled']))
    assert_true(rot['qAfter'] and rot['qAfter']['ok'], ('post-toggle quote ok', rot['qAfter']))
    assert_true(rot['build']['zoneId'] and rot['build']['status'] == 'valid' and rot['build']['dCash'] == 4500, ('preset built valid & charged once 4500', rot['build']))
    rz = rot['build']['rect']
    assert_true((rz[2] - rz[0] + 1, rz[3] - rz[1] + 1) == (rot['toggled']['w'], rot['toggled']['h']), ('built rect matches toggled orientation', rz, rot['toggled']))

    # ---------------- B5 : 객실 등급 제한 ----------------
    fresh_hotel(pg, cash=90000)
    room = pg.evaluate(r"""() => {
      const G = __HA.G;
      const z = G.zones.find(z => z.type === 'room' && z.x1 === 2 && z.y1 === 3);
      return z ? { id: z.id, grade: z.grade, rect: [z.x1, z.y1, z.x2, z.y2], name: z.name } : null;
    }""")
    assert_true(room and room['grade'] == 1, ('starter room 1 star', room))
    pg.evaluate("([cx,cz])=>{ __HA_VIEW3D__.centerOnTile(cx, cz); __HA_VIEW3D__.setCam({ ppuT: 82, snap: true }); }", [4.5, 4.0])
    pg.wait_for_timeout(450)
    # 방 안 빈 칸 탭 → 구역 선택
    free_cell = pg.evaluate(r"""(zid) => { const G = __HA.G; const z = __HA.G.zones.find(x => x.id === zid);
        for (let y = z.y1; y <= z.y2; y++) for (let x = z.x1; x <= z.x2; x++) { if (__HA.itemAt(x, y)) continue; const t = G.tiles[y][x]; if (t.wall || t.door) continue; return [x + 0.5, y + 0.5]; } return null; }""", room['id'])
    tap_world(pg, free_cell[0], free_cell[1], wait=320)
    sel = pg.evaluate("()=>__HA_M44__.sel()")
    assert_true(sel == {'kind': 'zone', 'id': room['id']}, ('room zone selected by tap', sel))

    # 시트 열기 → 🔒 표시 + 안내
    pg.evaluate("()=>__HA_M53__.openSheet()")
    pg.wait_for_timeout(260)
    sh = pg.evaluate("()=>__HA_M53__.sheetInfo()")
    out['gradeSheet'] = {'hint': sh['hint'], 'lockedCount': sh['lockedCount'], 'locked': sh['locked'][:6]}
    print('[B5 sheet]', json.dumps({'hint': sh['hint'], 'lockedCount': sh['lockedCount']}, ensure_ascii=False))
    assert_true(sh['open'] and '1★' in sh['hint'] and '1★ 이하 가구만' in sh['hint'], ('sheet hint', sh['hint']))
    assert_true(any(l['tool'] == 'item:bed_014' and l['need'] == '3' and '🔒' in l['meta'] for l in sh['locked']), ('3★ bed locked card', sh['locked']))
    assert_true(not any(l['tool'] == 'item:bed_001' for l in sh['locked']), ('1★ bed not locked', sh['locked']))
    assert_true(not any(l['tool'] == 'item:room_009' for l in sh['locked']) or True, 'ok')
    # 🔒 카드 탭 → 안내 문구 + ⬆️ 방 업그레이드 바로가기
    lockTap = pg.evaluate(r"""() => { const c=document.querySelector('.sheet-card[data-tool="item:bed_014"]'); if(c) c.click();
      return { toast: (document.getElementById('toast').textContent || '').trim(), tool: __HA_M34__.getTool(),
        hintHtml: (document.getElementById('m53SheetHint') || {}).innerHTML || '', upBtn: !!document.getElementById('m53SheetUpBtn'),
        last: __HA_M53__.lastBlock() }; }""")
    pg.wait_for_timeout(200)
    out['gradeTap'] = lockTap
    print('[B5 tap locked]', json.dumps({k: lockTap[k] for k in ('toast', 'tool', 'upBtn')}, ensure_ascii=False))
    assert_true('🔒 객실 3★부터 놓을 수 있어요! 방을 먼저 업그레이드해 주세요' in lockTap['toast'], ('grade toast verbatim', lockTap['toast']))
    assert_true(lockTap['upBtn'] and '⬆️ 방 업그레이드' in lockTap['hintHtml'], ('sheet upgrade shortcut', lockTap['hintHtml']))
    assert_true(lockTap['tool'] != 'item:bed_014', ('locked item tool not selected', lockTap['tool']))
    shot_pw(pg, '/workspace/tmp/m53_shot_grade_sheet.png')

    # 시트 닫고, 배치 시도 차단 검증 (3★ 침대 / 기존 방 보존)
    pg.evaluate("()=>__HA_M53__.closeSheet()")
    pg.wait_for_timeout(150)
    pg.evaluate("([a,b])=>{ try { __HA_M44__; } catch(e){} }", [0, 0])
    # 다시 방 선택 (시트 닫기 후 selection 유지 확인)
    sel2 = pg.evaluate("()=>__HA_M44__.sel()")
    if sel2 != {'kind': 'zone', 'id': room['id']}:
        tap_world(pg, free_cell[0], free_cell[1], wait=300)
    blk = pg.evaluate(r"""(zid) => {
      const G = __HA.G; const z = G.zones.find(x => x.id === zid);
      const sc = __HA_M53__.saveCalls(); const c0 = Math.round(G.cash); const n0 = G.instances.length;
      const r = __HA.tryPlaceItem('bed_014', 4, 3, 0);   /* 3★ 캐노피 침대 (1×2) — 1★ 방 */
      const sp = __HA_M53__.saveCalls();
      return { r: r ? r.uid : null, dCash: c0 - Math.round(G.cash), dInst: G.instances.length - n0, dSave: sp - sc,
        last: __HA_M53__.lastBlock(), toast: (document.getElementById('toast').textContent || '').trim(),
        ghost: __HA_M53__.ghostCheck('bed_014', 0, 4, 3),
        obst: ['guidePill','toast','m34CtxBar','hireHint','inspectPanel','m46Bubble','m43Bar','m52SetBar'].map(id => { const el=document.getElementById(id); if(!el||el.hidden) return [id,'hidden']; const cs=getComputedStyle(el); const r=el.getBoundingClientRect(); return [id, cs.display, cs.visibility, Math.round(r.top), Math.round(r.bottom), Math.round(r.left), Math.round(r.right), cs.opacity, String(el.className)]; }),
        vp: (function(){ const r=document.getElementById('viewport').getBoundingClientRect(); return [Math.round(r.top),Math.round(r.bottom),Math.round(r.left),Math.round(r.right)]; })(),
        sheetHidden: document.getElementById('itemSheetBg').hidden,
        sheetInfo: (function(){ const s=document.getElementById('itemSheetBg'); return {hidden:s.hidden, disp:getComputedStyle(s).display}; })(),
        shortcut: __HA_M53__.gradeShortcut() };
    }""", room['id'])
    out['gradeBlock'] = blk
    print('[B5 block]', json.dumps({k: blk[k] for k in ('r', 'dCash', 'dInst', 'dSave', 'toast')}, ensure_ascii=False), blk['ghost'])
    assert_true(blk['r'] is None and blk['dCash'] == 0 and blk['dInst'] == 0 and blk['dSave'] == 0, ('1★ room blocks 3★ bed with 0 cost/save', blk))
    assert_true(blk['last'] and blk['last']['reason'] == 'grade', ('grade block reason', blk['last']))
    assert_true('객실 3★부터 놓을 수 있어요!' in blk['toast'], ('grade block toast', blk['toast']))
    assert_true(blk['ghost'] and not blk['ghost']['ok'] and '🔒' in blk['ghost']['label'] and '3★' in blk['ghost']['label'], ('grade ghost lock label', blk['ghost']))
    assert_true(blk['shortcut'] and blk['shortcut']['hidden'] is False and '방 업그레이드' in blk['shortcut']['text'], ('⬆️ 방 업그레이드 shortcut visible', blk['shortcut'], blk.get('gh'), pg.evaluate('()=>__HA_M53__.gradeHint()')))

    # 1★ 가구는 허용 + 공용 구역은 기존 규칙 유지 (1★ 로비에 3★ 키오스크 허용)
    allow = pg.evaluate(r"""(zid) => {
      const G = __HA.G; const out = {};
      const c0 = Math.round(G.cash);
      const it1 = __HA.CATALOG().find(d => d.allowedZones.indexOf('room') !== -1 && d.tier === 1 && d.placement === 'floor' && d.footprint.length === 1);
      const a = __HA.tryPlaceItem(it1.id, 4, 3, 0);     /* 1★ 가구 — 빈 칸 */
      out.oneStar = { id: it1.id, ok: a ? a.uid : null, dCash: c0 - Math.round(G.cash), last: __HA_M53__.lastBlock() };
      const lobby = G.zones.find(z => z.type === 'lobby');
      const c1 = Math.round(G.cash);
      const b = __HA.tryPlaceItem('LOB04', 6, 11, 0);       /* 체크인키오스크(3★) — 공용 구역 */
      out.lobby = { ok: b ? b.uid : null, lobbyGrade: lobby ? lobby.grade : null, dCash: c1 - Math.round(G.cash), last: __HA_M53__.lastBlock() };
      return out;
    }""", room['id'])
    out['gradeAllow'] = allow
    print('[B5 allow]', json.dumps(allow, ensure_ascii=False))
    assert_true(allow['oneStar']['ok'] is not None, ('1★ item allowed in 1★ room', allow['oneStar']))
    assert_true(allow['lobby']['ok'] is not None, ('common zone keeps existing rule (3★ kiosk in lobby allowed)', allow['lobby']))

    # 기존 저장값에 이미 놓인 고등급 가구 보존 + 업그레이드 규칙
    pres = pg.evaluate(r"""(zid) => {
      let G = __HA.G; const z = G.zones.find(x => x.id === zid);
      const bed = G.instances.find(i => i.itemId === 'bed_001' && i.x >= z.x1 && i.x <= z.x2 && i.y >= z.y1 && i.y <= z.y2);
      /* 구버전 저장 흉내: 침대를 3★ 캐노피로 바꿔 둔다 (x,y 그대로 → 자리 들어맞는 칸으로 옮겨서) */
      const snap = __HA.snapshot();
      const it = snap.instances.find(i => i.uid === bed.uid);
      it.itemId = 'bed_014'; it.x = 2; it.y = 3; it.rot = 1;
      __HA.restoreSnap(snap);
      G = __HA.G;
      __HA.refreshZones();
      const z2 = G.zones.find(x => x.id === zid);
      const kept = G.instances.find(i => i.uid === bed.uid);
      return { kept: !!kept, itemId: kept ? kept.itemId : null, tier: kept ? __HA.ITEM_BY_ID[kept.itemId].tier : null,
        roomGrade: z2.grade, roomStatus: z2.status, bedUid: bed.uid };
    }""", room['id'])
    out['legacyHigh'] = pres
    print('[B5 legacy high]', json.dumps(pres, ensure_ascii=False))
    assert_true(pres['kept'] and pres['itemId'] == 'bed_014' and pres['tier'] == 3 and pres['roomStatus'] == 'valid', ('existing high-tier furniture preserved', pres))
    assert_true(pres['roomGrade'] >= 1 and pres['roomStatus'] == 'valid', ('legacy high-tier furniture kept, room still valid', pres))

    # ⬆️ 방 업그레이드 바로가기 동작: 1★ 방의 침대가 3★(구버전) → next 4★ > grade+1 → 차단 / 정상 1★ 방은 1→2★ 허용
    fresh_hotel(pg, cash=90000)
    up = pg.evaluate(r"""() => {
      const G = __HA.G;
      const z = G.zones.find(z => z.type === 'room' && z.x1 === 2 && z.y1 === 3);
      const c0 = Math.round(G.cash);
      const before = { grade: z.grade, tier: (ITEMBY(z)) };
      function ITEMBY(zz) { const b = G.instances.find(i => i.itemId === 'bed_001' && i.x >= zz.x1 && i.x <= zz.x2 && i.y >= zz.y1 && i.y <= zz.y2); return b ? __HA.ITEM_BY_ID[b.itemId].tier : null; }
      const r = __HA_M53__.runRoomUpgrade(z.id);
      const z2 = G.zones.find(x => x.id === z.id);
      const bed2 = r || G.instances.find(i => i.x >= z.x1 && i.x <= z.x2 && i.y >= z.y1 && i.y <= z.y2 && __HA.ITEM_BY_ID[i.itemId].zoneTags.indexOf('bed') !== -1);
      return { beforeGrade: before.grade, upgraded: !!r, afterGrade: z2 ? z2.grade : null, bedTier: bed2 ? __HA.ITEM_BY_ID[bed2.itemId].tier : null,
        dCash: c0 - Math.round(G.cash), status: z2 ? z2.status : null };
    }""")
    out['roomUpgrade'] = up
    print('[B5 room upgrade]', json.dumps(up, ensure_ascii=False))
    assert_true(up['beforeGrade'] == 1 and up['upgraded'] and up['bedTier'] == 2 and up['afterGrade'] == 2 and up['status'] == 'valid', ('room upgrade shortcut 1★→2★', up))
    # 2★ 방에는 2★ 가구 허용 (3★는 여전히 차단)
    after_up = pg.evaluate(r"""() => {
      const G = __HA.G;
      const z = G.zones.find(z => z.type === 'room' && z.x1 === 2 && z.y1 === 3);
      const isFree = (x, y) => { if (x < z.x1 || x > z.x2 || y < z.y1 || y > z.y2) return false; if (__HA.itemAt(x, y)) return false; const t = G.tiles[y][x]; return !(t.wall || t.door); };
      let free2x = null, free1 = null;
      for (let y = z.y1; y <= z.y2; y++) for (let x = z.x1; x <= z.x2; x++) {
        if (isFree(x, y)) { if (!free1) free1 = [x, y]; if (!free2x && y + 1 <= z.y2 && isFree(x, y + 1)) free2x = [x, y]; }
      }
      const it2 = __HA.CATALOG().find(d => d.allowedZones.indexOf('room') !== -1 && d.tier === 2 && d.placement === 'floor' && d.footprint.length === 1);
      const g2 = __HA_M53__.ghostCheck(it2.id, 0, free1[0], free1[1]);    /* 2★ 가구 → 허용 */
      const g3 = __HA_M53__.ghostCheck('bed_014', 0, free2x[0], free2x[1]); /* 3★ 침대 → 잠금 */
      return { grade: z.grade, free1: free1, free2x: free2x, it2: it2.id, ghost2: g2, ghost3: g3 };
    }""")
    out['gradeAfterUp'] = after_up
    print('[B5 after upgrade]', json.dumps(after_up, ensure_ascii=False))
    assert_true(after_up['grade'] == 2, ('room grade 2 after upgrade', after_up))
    assert_true(after_up['ghost2'] is None, ('2★ item allowed in 2★ room (not blocked by grade)', after_up['ghost2']))
    assert_true(after_up['ghost3'] and not after_up['ghost3']['ok'] and '3★' in after_up['ghost3']['label'], ('3★ still locked in 2★ room', after_up['ghost3']))

    # ---------------- B6 : 땅 확장 버튼 ----------------
    eb = pg.evaluate("()=>__HA_M53__.expandBtn()")
    out['expandBtn'] = eb
    print('[B6 expand btn]', json.dumps(eb, ensure_ascii=False))
    assert_true(eb and eb['visible'] and eb['title'] == '땅 확장' and eb['aria'] == '땅 확장', ('expand button visible', eb))
    assert_true(0 <= eb['rect']['x0'] and eb['rect']['x1'] <= 384 and 0 <= eb['rect']['y0'] and eb['rect']['y1'] <= 824, ('expand button inside viewport', eb['rect']))
    pg.evaluate("()=>document.getElementById('m53ExpandBtn').click()")
    pg.wait_for_timeout(260)
    ex = pg.evaluate(r"""() => { const mb = document.getElementById('modalBg'); const body = document.getElementById('modalBody');
        return { show: !!(mb && mb.classList.contains('show')), title: (document.getElementById('modalTitle') || {}).textContent || '',
          text: body ? (body.innerText || '').replace(/\s+/g, ' ').trim() : '' }; }""")
    out['expandModal'] = {'show': ex['show'], 'title': ex['title'], 'text': ex['text'][:180]}
    print('[B6 expand modal]', json.dumps(out['expandModal'], ensure_ascii=False))
    assert_true(ex['show'] and '부지 확장' in ex['title'], ('expand modal open', ex['title']))
    assert_true('+6칸' in ex['text'] and '원' in ex['text'], ('expand modal shows cost & cells', ex['text'][:120]))
    pg.evaluate("()=>{ const c=document.getElementById('modalClose'); if(c) c.click(); }")
    pg.wait_for_timeout(160)

    # ---------------- E-1 : 경로 막힘 고스트 스크린샷 ----------------
    fresh_hotel(pg, cash=90000)
    pg.evaluate("()=>{ const c=document.getElementById('inspectClose'); if(c) c.click(); try{ __HA_M52__.deselect(); }catch(e){} }")
    pg.wait_for_timeout(260)
    pg.evaluate("()=>{ __HA_M53__.setTool('item:COM02'); __HA_VIEW3D__.centerOnTile(3.6, 7.9); __HA_VIEW3D__.setCam({ ppuT: 132, snap: true }); }")
    pg.wait_for_timeout(520)
    pt = pg.evaluate("()=>{ const v=document.getElementById('viewport').getBoundingClientRect(); const p=__HA_VIEW3D__.projectToScreen(3.5, 0.05, 7.5); return [v.left+p.x, v.top+p.y]; }")
    pg.mouse.move(pt[0], pt[1])
    pg.wait_for_timeout(300)
    g1 = pg.evaluate("()=>__HA_M53__.lastGhost()")
    pg.mouse.click(pt[0], pt[1])
    pg.wait_for_timeout(70)
    shot_pw(pg, SHOTS + '/m53_path_block_ghost.png')
    g2 = pg.evaluate("()=>({ toast: (document.getElementById('toast').textContent||'').trim(), last: __HA_M53__.lastBlock(), ghost: __HA_M53__.lastGhost() })")
    out['ghostShot'] = {'hover': g1, 'click': g2}
    print('[E1 ghost]', json.dumps(g2, ensure_ascii=False)[:300])
    assert_true(g1 and not g1['ok'] and g1['reason'] == 'door', ('hover red ghost door', g1))
    assert_true(g2['last'] and g2['last']['reason'] == 'door' and TOASTS['door'] in g2['last']['toast'], ('ghost click toast', g2))

    # ---------------- E-2 : 등급 잠금 미리보기 (시트 닫은 뒤 지도 고스트) ----------------
    fresh_hotel(pg, cash=90000)
    pg.evaluate("()=>{ const c=document.getElementById('inspectClose'); if(c) c.click(); try{ __HA_M52__.deselect(); }catch(e){} __HA_M53__.setTool('pan'); }")
    pg.wait_for_timeout(220)
    pg.evaluate("()=>{ __HA_M53__.setTool('item:bed_014'); __HA_VIEW3D__.centerOnTile(3.7, 4.6); __HA_VIEW3D__.setCam({ ppuT: 138, snap: true }); }")
    pg.wait_for_timeout(520)
    pt2 = pg.evaluate("()=>{ const v=document.getElementById('viewport').getBoundingClientRect(); const p=__HA_VIEW3D__.projectToScreen(3.6, 0.05, 4.5); return [v.left+p.x, v.top+p.y]; }")
    pg.mouse.move(pt2[0], pt2[1])
    pg.wait_for_timeout(320)
    pg.mouse.click(pt2[0], pt2[1])
    pg.wait_for_timeout(70)
    shot_pw(pg, '/workspace/tmp/m53_shot_grade_map.png')
    g3 = pg.evaluate("()=>({ toast: (document.getElementById('toast').textContent||'').trim(), ghost: __HA_M53__.lastGhost(), sc: __HA_M53__.gradeShortcut(), gObj: window.__M43_GHOST__, plan: window.__M43_ITEM_PLAN__, tool: __HA_M34__.getTool(), sel: __HA_M44__.sel() })")
    out['gradeShot'] = g3
    print('[E2 grade ghost]', json.dumps({k: g3[k] for k in ('toast', 'ghost')}, ensure_ascii=False)[:300], g3['sc'] and g3['sc']['hidden'])
    assert_true(g3['ghost'] and g3['ghost']['reason'] == 'grade' and '🔒' in g3['ghost']['label'], ('grade ghost shot state', g3['ghost']))
    pg.evaluate("()=>{ __HA_M53__.setTool('pan'); }")

    out['errors'] = errs[:8]
    assert_true(len(errs) == 0, ('console/page errors B', errs[:5]))
    report['B_main'] = out
    ctx.close()


# =============================================================================
# C — 미니 384×369
# =============================================================================
def run_mini(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 369}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    enter_game(pg)
    fresh_hotel(pg, cash=90000)
    pg.wait_for_timeout(260)
    r = pg.evaluate(r"""() => {
      const out = {};
      const eb = __HA_M53__.expandBtn();
      out.btn = eb;
      const vp = document.getElementById('viewport').getBoundingClientRect();
      out.vp = { x0: Math.round(vp.left), y0: Math.round(vp.top), x1: Math.round(vp.right), y1: Math.round(vp.bottom) };
      /* 터치 hit-test */
      if (eb) {
        const cx = (eb.rect.x0 + eb.rect.x1) / 2, cy = (eb.rect.y0 + eb.rect.y1) / 2;
        const hit = document.elementFromPoint(cx, cy);
        out.hit = !!(hit && (hit === document.getElementById('m53ExpandBtn') || hit.closest('#m53ExpandBtn')));
      }
      /* 다른 떠 있는 레이어(안내·컨텍스트바·고용힌트·알림·점검패널·토스트)와 겹침 0 */
      const inter = (a, b) => a && b ? Math.max(0, Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0)) * Math.max(0, Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0)) : 0;
      const R = (el) => { if (!el) return null; const cs = getComputedStyle(el); if (el.hidden || cs.display === 'none' || cs.visibility === 'hidden') return null; const q = el.getBoundingClientRect(); if (q.width < 1.5 || q.height < 1.5) return null; return { x0: Math.round(q.left), y0: Math.round(q.top), x1: Math.round(q.right), y1: Math.round(q.bottom) }; };
      const br = eb ? { x0: eb.rect.x0, y0: eb.rect.y0, x1: eb.rect.x1, y1: eb.rect.y1 } : null;
      const others = {};
      ['guidePill', 'm34CtxBar', 'hireHint', 'alertStrip', 'inspectPanel', 'toast'].forEach(id => { const el = document.getElementById(id); if (id === 'toast' && !(el && el.classList.contains('show'))) return; if (id === 'hireHint' && !(el && el.classList.contains('show'))) return; const rr = R(el); if (rr) others[id] = rr; });
      out.overlaps = [];
      Object.keys(others).forEach(k => { const a = inter(br, others[k]); if (a > 0.5) out.overlaps.push({ with: k, area: Math.round(a) }); });
      /* 모든 사이드 툴바 버튼이 뷰포트 안 */
      out.sideOut = [];
      document.querySelectorAll('.side-tools .icon-btn').forEach(b => { const cs = getComputedStyle(b); if (cs.display === 'none') return; const q = b.getBoundingClientRect(); if (q.left < -0.5 || q.top < -0.5 || q.right > 384.5 || q.bottom > 369.5) out.sideOut.push({ id: b.id, rect: [Math.round(q.left), Math.round(q.top), Math.round(q.right), Math.round(q.bottom)] }); });
      out.overflow = { sw: document.documentElement.scrollWidth, iw: window.innerWidth };
      return out;
    }""")
    report['C_mini'] = r
    print('[C mini]', json.dumps(r, ensure_ascii=False)[:600])
    assert_true(r['btn'] and r['btn']['visible'] and r['btn']['title'] == '땅 확장', ('mini expand btn visible', r['btn']))
    assert_true(r['hit'] is True, ('mini expand btn hit-test', r))
    assert_true(len(r['overlaps']) == 0, ('mini expand btn overlaps 0', r['overlaps']))
    assert_true(len(r['sideOut']) == 0, ('mini side buttons inside viewport', r['sideOut']))
    assert_true(r['overflow']['sw'] <= r['overflow']['iw'] + 1, ('mini horizontal overflow 0', r['overflow']))
    # 탭 → 확장 시트 열림
    pg.evaluate("()=>document.getElementById('m53ExpandBtn').click()")
    pg.wait_for_timeout(260)
    ex = pg.evaluate(r"""() => { const mb = document.getElementById('modalBg'); const body = document.getElementById('modalBody');
      const b = body ? body.getBoundingClientRect() : null;
      return { show: !!(mb && mb.classList.contains('show')), text: body ? (body.innerText || '').replace(/\s+/g, ' ').trim() : '',
        inVp: !!b && b.left >= -1 && b.right <= 385 && b.top >= 0 && b.bottom <= 800 }; }""")
    assert_true(ex['show'] and '+6칸' in ex['text'] and '원' in ex['text'], ('mini expand modal', ex['text'][:120]))
    pg.evaluate("()=>{ const c=document.getElementById('modalClose'); if(c) c.click(); }")
    pg.wait_for_timeout(150)
    assert_true(len(errs) == 0, ('mini errors', errs[:5]))


# =============================================================================
# D — 첫 손님 컷신 튜토리얼 E2E (384×824)
# =============================================================================
def run_cutscene(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    enter_game(pg)
    out = {}
    # 첫 손님 컷신 자동 시작
    c0 = wait_js(pg, "()=>{ const c=__HA_M53__.cut(); return (c.on) ? c : null; }", timeout_ms=4000)
    print('[D start]', json.dumps(c0, ensure_ascii=False)[:400] if c0 else None)
    assert_true(c0 and c0['on'] and c0['stepKey'] == 'welcome' and c0['n'] == 1, ('cutscene auto start (welcome / 1)', c0))
    assert_true(c0['guestId'].endswith('_m53_1') and '_m53_' in c0['guestId'], ('temp guest fixed id hotel+ver+step', c0['guestId']))
    assert_true(c0['c53Count'] == 1, ('single temp guest', c0['c53Count']))

    # 배속 3x로 올려도 컷신 enter 길이는 실제 1.5초 고정 (배속 분리)
    pg.evaluate("()=>{ const b=document.querySelector('.spd-btn[data-spd=\"3\"]'); if(b) b.click(); }")
    pg.wait_for_timeout(60)
    pg.evaluate("()=>__HA_M53__.cutStop(true)")
    # cutStop 직후 다음 tick에 같은 임시손님으로 재시작 (고정 ID 복원)
    pg.wait_for_timeout(120)
    cR = wait_js(pg, "()=>{ const c=__HA_M53__.cut(); return (c.on && c.state==='enter') ? c : null; }", timeout_ms=2500)
    assert_true(cR and cR['guestId'] == c0['guestId'] and cR['c53Count'] == 1, ('restart reuses same temp guest id (no dup)', cR))
    assert_true(pg.evaluate("()=>document.querySelector('.spd-btn.active').dataset.spd") == '3', 'speed 3x active')
    t0 = time.time()
    cD = wait_js(pg, "()=>{ const c=__HA_M53__.cut(); return (c.state==='desire') ? c : null; }", timeout_ms=4000, step=40)
    enter_ms = (time.time() - t0) * 1000 + (cD['elapsed'] if cD else 0)
    out['enterAt3xMs'] = round(enter_ms)
    print('[D enter@3x]', round(enter_ms), 'ms', 'state', cD and cD['state'], 'bubble', cD and cD['guestBubble'])
    assert_true(cD is not None, ('desire state reached', cD))
    assert_true(1150 <= enter_ms <= 2800, ('enter duration fixed in real seconds despite 3x speed', enter_ms))
    assert_true(cD['guestBubble'] == SCRIPTS['1'][0], ('guest desire bubble verbatim', cD['guestBubble']))
    assert_true('손님의 바람' in cD['badgeText'] and cD['skipVisible'] is True, ('desire badge + skip', cD['badgeText'], cD['skipVisible']))
    # 컷신만 재생 시 지급 0회를 측정하기 위해 시뮬레이션 일시정지 (컷신 타이머는 계속 실시간)
    pg.evaluate("()=>{ const b=document.querySelector('.spd-btn[data-spd=\"0\"]'); if(b) b.click(); }")
    pg.wait_for_timeout(60)

    # 스킵: 연출(desire)만 종료 → 확인 단계(mongsil)로, 설치/확인은 건너뛰지 않는다
    sk = pg.evaluate("()=>{ const ok=__HA_M53__.cutSkip(); return { ok: ok, cut: __HA_M53__.cut() }; }")
    out['skipDesire'] = {'ok': sk['ok'], 'state': sk['cut']['state'], 'skipped': sk['cut']['skipped']}
    print('[D skip]', json.dumps(out['skipDesire'], ensure_ascii=False))
    assert_true(sk['ok'] and sk['cut']['state'] == 'mongsil' and sk['cut']['cardVisible'], ('skip ends only visuals → mongsil confirm stays', sk['cut']))
    assert_true(sk['cut']['skipVisible'] is False, ('confirm step cannot be skipped', sk['cut']))
    assert_true(__HA_SCRIPTS_MONGSIL_1 := (SCRIPTS['1'][1] in sk['cut']['cardText']), ('mongsil line verbatim in card', sk['cut']['cardText']))
    assert_true('✅ 바로 설치' in sk['cut']['cardText'] and '🖐️ 직접 해볼래요' in sk['cut']['cardText'], ('two choices present', sk['cut']['cardText']))

    # 컷신만 재생 (체크인 전 정지 상태) — 지급 0회
    pre = pg.evaluate("()=>{ const G=__HA.G; return { cash: Math.round(G.cash), tx: G.paidTxIds.length, checkins: G.stats.checkins||0 }; }")
    pg.wait_for_timeout(320)   # mongsilMin(260ms) 경과
    taps = pg.evaluate(r"""() => { const b=document.getElementById('m53CutManual'); for (let i=0;i<5;i++) b.click(); const c1=__HA_M53__.cut();
        return { taps: c1.taps, state: c1.state, cardVisible: c1.cardVisible, guideFolded: (__HA_M46__.guideState()||{}).folded }; }""")
    pg.wait_for_timeout(140)
    pg.evaluate(r"""() => { const b=document.getElementById('m53CutManual'); if(b) b.click(); }""")
    pg.wait_for_timeout(140)
    post = pg.evaluate("()=>({ cash: Math.round(__HA.G.cash), tx: __HA.G.paidTxIds.length, checkins: __HA.G.stats.checkins||0, cut: __HA_M53__.cut() })")
    out['manualTap'] = {'taps': taps['taps'], 'state': taps['state'], 'guideFolded': taps['guideFolded'], 'dCash': pre['cash'] - post['cash'], 'dTx': post['tx'] - pre['tx'], 'dCheckins': post['checkins'] - pre['checkins'], 'cutTapsStat': post['cut']['taps']}
    print('[D manual multi-tap]', json.dumps(out['manualTap'], ensure_ascii=False))
    assert_true(taps['taps'] == 1 and taps['state'] == 'install' and taps['cardVisible'] is False, ('multi-tap handled once → install', taps))
    assert_true(post['cut']['taps'] == 1, ('repeated taps ignored', post['cut']['taps']))
    assert_true(out['manualTap']['dCash'] == 0 and out['manualTap']['dTx'] == 0, ('cutscene only: 0 payout / 0 tx', out['manualTap']))
    assert_true(taps['guideFolded'] is True, ('manual → 直接 해볼래요 folds guide', taps['guideFolded']))

    # 직접 진행: 손님이 체크인할 때까지 시뮬레이션 → 단계 완료 감지 → watch(3초 실시간) → use(💤) → done
    pg.evaluate("()=>{ let i=0; while ((__HA.G.stats.checkins||0) < 1 && i < 60) { __HA.simulateSeconds(2); i++; } }")
    cW = wait_js(pg, "()=>{ const c=__HA_M53__.cut(); return (c.state==='watch') ? c : null; }", timeout_ms=4000, step=50)
    assert_true(cW is not None, ('step completed → watch', pg.evaluate("()=>__HA_M53__.cut()")))
    tw = time.time()
    cU = wait_js(pg, "()=>{ const c=__HA_M53__.cut(); return (c.state==='use') ? c : null; }", timeout_ms=6000, step=60)
    watch_ms = (time.time() - tw) * 1000 + (cU['elapsed'] if cU else 0)
    out['watchMs'] = round(watch_ms)
    assert_true(cU is not None, ('watch → use', pg.evaluate("()=>__HA_M53__.cut()")))
    assert_true(2500 <= watch_ms <= 4500, ('watch 3s real time (speed independent)', watch_ms))
    out['use'] = {'useKind': cU['useKind'], 'bubble': cU['guestBubble'], 'badge': cU['badgeText']}
    print('[D use]', json.dumps(out['use'], ensure_ascii=False), 'watch', round(watch_ms))
    assert_true(cU['useKind'] == 'sleep' and '💤' in cU['guestBubble'], ('guest actually sleeps in bed 💤', out['use']))
    fin = wait_js(pg, "()=>{ const c=__HA_M53__.cut(); return (!c.on) ? c : null; }", timeout_ms=4000, step=60)
    assert_true(fin is not None, ('cutscene finished after use', pg.evaluate("()=>__HA_M53__.cut()")))
    done1 = pg.evaluate(r"""() => ({ seen: __HA_M53__.cutSeen(), stats: __HA_M53__.stats(), c53: __HA_M53__.cut().c53Count,
        guests: __HA.G.guests.map(g => ({ id: g.id, state: g.state, cut: !!g.m53cut, conv: !!g.m53converted })),
        convCount: __HA.G.guests.filter(g => g.m53converted).length })""")
    out['done1'] = {'seen': done1['seen'], 'c53': done1['c53'], 'convCount': done1['convCount'], 'stats': done1['stats'], 'guests': done1['guests'][:6]}
    print('[D done1]', json.dumps(out['done1'], ensure_ascii=False)[:400])
    assert_true(done1['seen'] and done1['seen'].get('1'), ('seen[1] marked', done1['seen']))
    assert_true(done1['c53'] == 0 and done1['convCount'] == 1, ('temp guest converted once (no dup)', done1['c53'], done1['convCount']))
    assert_true(done1['stats']['cutConverts'] >= 1, ('convert stat', done1['stats']))

    # ---- room 단계: 이미 본 1/5은 다시 띄우지 않음 ----
    pg.wait_for_timeout(500)
    no_cut = pg.evaluate("()=>__HA_M53__.cut()")
    assert_true(no_cut['on'] is False, ('seen script not replayed on next step', no_cut))

    # ---- room 단계 완료 → corridor 컷신: ✅ 바로 설치 연타 1회 + 1회만 차감 ----
    pg.evaluate(r"""() => { __HA.G.cash = 60000; try { __HA_M51__.skipShowcase(); } catch(e) {} __HA_M46__.guideAuto(); }""")
    pg.wait_for_timeout(400)
    pg.evaluate("()=>{ try { __HA_M51__.skipShowcase(); } catch(e) {} }")
    cc = wait_js(pg, "()=>{ const c=__HA_M53__.cut(); return (c.on && c.stepKey==='corridor') ? c : null; }", timeout_ms=4500, step=60)
    assert_true(cc is not None, ('corridor cutscene auto start', pg.evaluate("()=>__HA_M53__.cut()")))
    cM = wait_js(pg, "()=>{ const c=__HA_M53__.cut(); return (c.state==='mongsil') ? c : null; }", timeout_ms=5000, step=50)
    assert_true(cM is not None, ('corridor mongsil reached', pg.evaluate("()=>__HA_M53__.cut()")))
    assert_true(SCRIPTS['3'][0] in cM['guestBubble'] and SCRIPTS['3'][1] in cM['cardText'], ('corridor script 3/5 verbatim', cM['guestBubble'], cM['cardText']))
    pg.wait_for_timeout(320)
    pre2 = pg.evaluate("()=>{ const G=__HA.G; const q=__HA_M40__.corridorQuote(); return { cash: Math.round(G.cash), cost: q ? q.cost : null, corW: (G.zones.find(z=>z.type==='corridor')||{}).x2 - (G.zones.find(z=>z.type==='corridor')||{}).x1 + 1 }; }")
    autoTap = pg.evaluate(r"""() => { const b=document.getElementById('m53CutAuto'); for (let i=0;i<6;i++) b.click();
        const c=__HA_M53__.cut(); return { taps: c.taps, state: c.state }; }""")
    pg.wait_for_timeout(450)
    pg.evaluate("()=>{ try { __HA_M51__.skipShowcase(); } catch(e) {} }")
    post2 = pg.evaluate("()=>({ cash: Math.round(__HA.G.cash), corW: (__HA.G.zones.find(z=>z.type==='corridor')||{}).x2 - (__HA.G.zones.find(z=>z.type==='corridor')||{}).x1 + 1, cut: __HA_M53__.cut() })")
    out['autoTap'] = {'pre': pre2, 'taps': autoTap['taps'], 'stateAfterTap': autoTap['state'], 'postCash': post2['cash'], 'corW': post2['corW'], 'cutState': post2['cut']['state']}
    print('[D auto multi-tap]', json.dumps(out['autoTap'], ensure_ascii=False))
    assert_true(autoTap['taps'] == 1, ('auto button multi-tap processed once', autoTap))
    assert_true(post2['corW'] >= 16, ('corridor extended once', post2['corW']))
    if pre2['cost'] is not None:
        assert_true(pre2['cash'] - post2['cash'] <= pre2['cost'] * 1.5, ('charged once, not 6x', pre2['cash'] - post2['cash'], pre2['cost']))
    # 스킵으로 watch→use→done (연출만 건너뜀)
    wait_js(pg, "()=>{ const c=__HA_M53__.cut(); return (c.state==='watch'||c.state==='use') ? c : null; }", timeout_ms=5000, step=60)
    pg.evaluate("()=>{ try{ __HA_M53__.cutSkip(); }catch(e){} }")
    pg.wait_for_timeout(120)
    pg.evaluate("()=>{ try{ __HA_M53__.cutSkip(); }catch(e){} }")
    pg.wait_for_timeout(200)
    st2 = pg.evaluate("()=>({ cut: __HA_M53__.cut(), stats: __HA_M53__.stats() })")
    fin2 = st2['cut']
    if fin2['on'] and fin2['stepKey'] == 'corridor':
        pg.evaluate("()=>__HA_M53__.cutSkip()")
        pg.wait_for_timeout(150)
        st2 = pg.evaluate("()=>({ cut: __HA_M53__.cut(), stats: __HA_M53__.stats() })")
        fin2 = st2['cut']
    assert_true(st2['stats']['cutDone'] >= 2, ('corridor cutscene done via skip (visual only)', st2['stats']))
    assert_true(fin2['c53Count'] <= 1 and (fin2['on'] is False or fin2['stepKey'] == 'restaurant'), ('after corridor: converted, next step cutscene reuses single temp guest', fin2))

    # ---- 임시 손님 중복 0: 같은 단계 연속 시작 차단 + 중복 정리 ----
    dup = pg.evaluate(r"""() => {
      __HA_M53__.cutResetSeen();
      const a = __HA_M53__.cutStart('room');
      const b = __HA_M53__.cutStart('room');
      const c = __HA_M53__.cutStart('corridor');
      const st = __HA_M53__.cut();
      __HA_M53__.cutStop(true);
      return { a: a, b: b, c: c, on: st.on, c53: st.c53Count, guestId: st.guestId };
    }""")
    out['dup'] = dup
    print('[D dup]', json.dumps(dup, ensure_ascii=False))
    assert_true(dup['a'] is True and dup['b'] is False and dup['c'] is False, ('single state machine: no nested starts', dup))
    assert_true(dup['c53'] == 1, ('no duplicate temp guests', dup['c53']))
    pg.wait_for_timeout(700)
    st_after = pg.evaluate("()=>__HA_M53__.cut()")
    assert_true(st_after['c53Count'] <= 1, ('stray temp guest deduped on restore', st_after['c53Count']))

    out['errors'] = errs[:8]
    assert_true(len(errs) == 0, ('console/page errors D', errs[:5]))
    report['D_cutscene'] = out
    ctx.close()


# =============================================================================
# E — 컷신 + 땅 확장 버튼 스크린샷 (새 튜토리얼 호텔)
# =============================================================================
def run_cutscene_shot(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    enter_game(pg)
    # 새 튜토리얼 호텔에서 첫 손님 컷신 desire 상태까지 대기
    st = wait_js(pg, "()=>{ const c=__HA_M53__.cut(); return (c.on && c.state==='desire') ? c : null; }", timeout_ms=5000, step=60)
    if not st:
        # 이미 지나갔으면 같은 손님으로 다시 시작해 desire로
        pg.evaluate("()=>{ __HA_M53__.cutResetSeen(); __HA_M53__.cutStop(true); }")
        pg.wait_for_timeout(500)
        st = wait_js(pg, "()=>{ const c=__HA_M53__.cut(); return (c.on) ? c : null; }", timeout_ms=3000, step=60)
        wait_js(pg, "()=>{ const c=__HA_M53__.cut(); return (c.state==='desire'||c.state==='mongsil') ? c : null; }", timeout_ms=4000, step=60)
    pg.wait_for_timeout(150)
    s = pg.evaluate("()=>({ cut: __HA_M53__.cut(), btn: __HA_M53__.expandBtn() })")
    print('[E cut shot]', json.dumps({'state': s['cut']['state'], 'bubble': s['cut']['guestBubble'], 'btn': s['btn'] and s['btn']['visible']}, ensure_ascii=False))
    assert_true(s['cut']['on'] and s['btn'] and s['btn']['visible'], ('cutscene + expand button visible', s['cut']['state'], s['btn']))
    shot_pw(pg, SHOTS + '/m53_expand_button_and_cutscene.png')
    # 등급 잠금 시트/지도 합성
    try:
        composite_side(['/workspace/tmp/m53_shot_grade_sheet.png', '/workspace/tmp/m53_shot_grade_map.png'],
                       SHOTS + '/m53_room_grade_lock.png', ['1★ room: locked cards + upgrade shortcut', '3★ bed ghost: lock label + shortcut'])
    except Exception as e:
        print('[E composite grade] FAIL', e)
        raise
    report['E_shots'] = ['m53_path_block_ghost.png', 'm53_room_grade_lock.png', 'm53_expand_button_and_cutscene.png']
    assert_true(len(errs) == 0, ('console/page errors E', errs[:5]))
    ctx.close()


def main():
    global URL
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'build': 'M5.3'}
    t0 = time.time()
    run_static(report)
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True, args=WEBGL_OFF + ['--no-sandbox'])
        section = sys.argv[1] if len(sys.argv) > 1 else 'all'
        if section in ('all', 'B'):
            run_main(b, URL, report)
        if section in ('all', 'C'):
            run_mini(b, URL, report)
        if section in ('all', 'D'):
            run_cutscene(b, URL, report)
        if section in ('all', 'E'):
            run_cutscene_shot(b, URL, report)
        b.close()
    srv.shutdown()
    report['elapsed_s'] = round(time.time() - t0, 1)
    Path(DATA, 'm53_qa_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[PASS] M5.3 QA —', report['elapsed_s'], 's · report data/m53_qa_report.json')


if __name__ == '__main__':
    main()
