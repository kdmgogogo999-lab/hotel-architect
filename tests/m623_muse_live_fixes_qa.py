# -*- coding: utf-8 -*-
"""M6.2.3 QA — 뮤즈 #508 실플레이 P1 소프트락 + P2 6건 · GPT #509 P1 2건 + P2 2건 · 동명님 Android P1 2건

  S1  정적 검사 (BUILD=M6.2.3 · 가드/랜딩/테마교체/정리/인재 시장/플로트 클램프/하늘/가이드 타깃)
  S2  [뮤즈 P1] 새 게임 3,000원·객실 0 → 2F 해금 차단 + 사유 문구 + 자금 유지 → 객실 1 + 잔고 3,400 경계
  S3  [뮤즈 P1] 빈 1F 상태에서 2F 랜딩 호출 → 복도(5×2)+계단 코어 100% 생성 + 1F 연결 코어 + 경로 존재
  S4  [뮤즈 P2①] 객실 선택 시 "🔄 테마 교체" 버튼 실재 + 클릭 → 테마 교체 모달 오픈
  S5  [뮤즈 P2②] 방 패키지 완성 후 3~4초 안에 완성 토스트·검사 패널·하단 임시 테마 바 자동 접힘
  S6  [뮤즈 P2③④⑤] 봄 미션 완료 후 "잠시 쉬어가요" 잔존 0 · 직원 패널 "FA 시장" 잔존 0 · 우측 레일 플로팅 팁 겹침 0
  S7  [GPT P1①] 표기 가격 단일 기준 — 399(차단) / 400(성공·잔액 0) / 619(성공·잔액 219) / 900(성공·잔액 500)
  S8  [GPT P1②] "식당 바로 짓기" → 고스트 겹침 0, 식당 안내 모달(총 설치비 + 조리/서빙 인력 비용) 직행
  S9  [GPT P2③] 객실 업그레이드 도크 → 대상·차액 확인 모달(취소 시 차감 0 · 확인 시 차액만 차감)
  S10 [GPT P2④] 첫 손님 이름 '하율' 0건 · '하늘' 통일
  S11 [동명님 P1①] 튜토리얼 중 상단 HUD(현황판·칩 줄) rect.top/height 변동 0.0px · 퀘스트 칩 깜빡임 0
  S12 [동명님 P1②] (직접 꾸미기 저장 기기) 튜토리얼 1단계 "👇 여기!" 타깃 == [+ 방 붙이기] · 로드맵 알약 무겹침
  S13 스크린샷 2종 — screenshots/m623_2f_guard_and_theme_swap.png · screenshots/m623_clean_goal_and_staff.png
"""
import os
import sys
import json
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
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

PROJ = Path(__file__).resolve().parents[1]
ROOT = Path(os.environ.get('HOTEL_TYCOON_DIR') or (PROJ.parent / 'mini-apps' / 'hotel-tycoon'))
if not (ROOT / 'index.html').exists() and (PROJ / 'index.html').exists():
    ROOT = PROJ
DATA = PROJ / 'data'
SHOTS = PROJ / 'screenshots'
KONG_FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.2.3'
GUARD_MSG = '1층 객실 1개 이상이고 해금 후 400원 이상 필요'  # M6.3 의도적 적응: OR→AND 문구 통일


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
        raise AssertionError(json.dumps([msg, extra], ensure_ascii=False, default=str)[:2000])


def skip_opening(pg):
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if r:
        pg.mouse.dblclick(r[0], r[1])
        pg.wait_for_timeout(500)
    pg.evaluate("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} }")
    pg.wait_for_timeout(120)
    for _ in range(4):
        rr = pg.evaluate("() => { const e=document.getElementById('m49Opening'); const b=document.getElementById('m49StartBtn'); if(!e||e.hidden||!b) return null; const r=b.getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]; }")
        if not rr:
            break
        pg.mouse.click(rr[0], rr[1])
        pg.wait_for_timeout(230)
    pg.evaluate("() => { try { if (window.__HA_M34__ && __HA_M34__.enterGame && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} }")
    pg.wait_for_timeout(180)


def compose(panels, title, subtitle, labels, foot, out_path, panel_w=300):
    try:
        font = ImageFont.truetype(KONG_FONT, 19)
        font_s = ImageFont.truetype(KONG_FONT, 14)
    except Exception:
        font = ImageFont.load_default()
        font_s = font
    imgs = [Image.open(p).convert('RGB') for p in panels]
    w = panel_w
    heights = [int(im.height * w / im.width) for im in imgs]
    ph = max(heights)
    gap = 12
    pad = 18
    head = 78
    foot_h = 70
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

    fit_text(title, pad, 12, W - pad * 2, 19, (72, 48, 30))
    fit_text(subtitle, pad, 44, W - pad * 2, 14, (110, 82, 58))
    for i, im in enumerate(imgs):
        rs = im.resize((w, heights[i]))
        x = pad + i * (w + gap)
        canvas.paste(rs, (x, head))
        dr.rectangle([x, head, x + w - 1, head + heights[i] - 1], outline=(202, 164, 120), width=2)
        fit_text(labels[i], x + 6, head + ph + 8, w - 8, 12, (90, 60, 30))
    fit_text(foot, pad, Hh - 40, W - pad * 2, 14, (120, 95, 70))
    canvas.save(out_path)
    return str(out_path)


def new_page(b):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
    return ctx, pg, errs


def boot(b, URL):
    ctx, pg, errs = new_page(b)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1400)
    skip_opening(pg)
    return ctx, pg, errs


# =============================================================================
# S1 — 정적 검사
# =============================================================================
def run_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    m61 = (PROJ / 'm2_parts' / 'm61_floors.js').read_text(encoding='utf-8')
    m62 = (PROJ / 'm2_parts' / 'm62_simplify_dopamine.js').read_text(encoding='utf-8')
    m46 = (PROJ / 'm2_parts' / 'm46_extras.js').read_text(encoding='utf-8')
    m34 = (PROJ / 'm2_parts' / 'm34_extras.js').read_text(encoding='utf-8')
    m40 = (PROJ / 'm2_parts' / 'm40_extras.js').read_text(encoding='utf-8')
    m38 = (PROJ / 'm2_parts' / 'm38_extras.js').read_text(encoding='utf-8')
    m3v = (PROJ / 'm2_parts' / 'm3_view.js').read_text(encoding='utf-8')
    m601 = (PROJ / 'm2_parts' / 'm601_polish.js').read_text(encoding='utf-8')
    m59 = (PROJ / 'm2_parts' / 'm59_seasons.js').read_text(encoding='utf-8')
    buildpy = (PROJ / 'build_m3.py').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes = PROJ / 'M6_2_3_NOTES.md'
    qa = PROJ / 'tests' / 'm623_muse_live_fixes_qa.py'
    qa_src = qa.read_text(encoding='utf-8')
    st = {
        'build_tag': 'BUILD=M6.5.6' in html and 'data-build-end="M6.5.6"' in html,
        'diag_build': "build: 'M6.5.6'" in html and "copyVersion = 'M6.5.6'" in html,
        'm62_part_in_html': 'window.__HA_M62__ = {' in html and "build: 'M6.2.3'" in m62 and "var M62_BUILD = 'M6.2.3'" in m62,
        'm61_guard': all(s in m61 for s in [
            'M61_UNLOCK_RESERVE = 400', 'M61_UNLOCK_GUARD_MSG', 'm61UnlockGuard', 'need_room1', 'need_reserve',
            'room1', 'unlockGuard:', 'unlockReserve:', 'lastUnlockBlock:', 'm61-fm-need',
        ]),
        'm61_empty_landing': all(s in m61 for s in [
            'm61AddLandingTransitFree', 'm61EnsureTransitPair', 'm61EnsureEmptyFirstFloorLanding',
            'ensureEmptyFirstFloorLanding:', 'ensureTransitPair:', 'addLandingTransitFree:', 'freeStanding',
        ]),
        'm62_guard_landing': all(s in m62 for s in [
            'ensureEmptyFirstFloorLanding', 'm62EnsureLandingHere',
        ]),
        'm62_theme_swap': "btn.textContent = '🔄 테마 교체'" in m62 and "'🔄 테마 교체'" in m62 and "isSwap ? '🔄 테마 교체'" in m62,
        'm62_tidy': all(s in m62 for s in [
            'M62_TIDY_MS = 3200', 'm62TidyAfterPackage', 'm62ScheduleTidyAfterPackage', 'tidyAfterPackage:', 'tidyNow:',
            'm44-has-undo', 'm52SetBar',
        ]),
        'm62_goal_refresh': all(s in m62 for s in [
            "gen.getElementById('guidePill')", 's.missionShown && s.missionDone',
        ]) or ('s.missionShown && s.missionDone) pill.classList.remove' in m62),
        'm62_upgrade_confirm': all(s in m62 for s in [
            'm62OpenUpgradeConfirm', 'data-m62upconfirm', 'data-m62upcancel', 'm62-upc', '업그레이드할 침대',
        ]),
        'm62_facility_guide': all(s in m62 for s in [
            'm62OpenFacilityGuide', 'm62FacilityGuideInfo', 'm62StartFacilitySet', 'openFacilityGuide:',
            'data-m62fgfac', '총 설치비', '조리·서빙 인력', 'facilityGuides',
        ]),
        'm62_first_room_easy': all(s in m62 for s in [
            'm62EnsureFirstRoomEasy', 'ensureFirstRoomEasy:', 'easyForced',
            "#m40Easy [data-m40=\\\"room\\\"]", '#m46ActBtn',
        ]) or ('m62EnsureFirstRoomEasy' in m62 and '#m40Easy [data-m40=' in m62),
        'm62_fit_hud_stable': all(s in m62 for s in ['hud.style.top = useTop', '__HA_M62_QUEST_HIDDEN__', 'm601-quest-chip']),
        'm46_here_avoid': all(s in m46 for s in ['m601DockHead', 'addProt', 'freeAt', 'bestAny:', 'solveTarget:']),
        'm46_restaurant_guide': 'openFacilityGuide' in m46 and 'm46BestAny(\'restaurant\')' in m46,
        'm34_jump_guide': 'openFacilityGuide(f.zone)' in m34,
        'float_clamp': all(s in m3v for s in ['floatSafeR', 'm61FloorRail', 'clampedX', '__HA_FLOAT_SAFE_R__']),
        'm601_quest_hidden': all(s in m601 for s in ['__HA_M62_QUEST_HIDDEN__', '_m601ChipSig']),
        'm59_bridge_aware': '__HA_M62_BRIDGE__' in m59 and '__HA_M62_BRIDGE__' in m62,
        'fa_removed': ('FA 시장' not in m40) and ('FA 시장' not in m38) and ('FA 시장' not in html) and ('인재 시장' in m40),
        'guest_name_unified': ('하율' not in html) and ("'하늘'" in html) and ('M6.2.3 guest name' in buildpy),
        'notes_exists': notes.exists() and 'M6.2.3' in notes.read_text(encoding='utf-8'),
        'roadmap_m623': 'M6.2.3' in roadmap,
        'readme_m623': 'M6.2.3' in readme and 'tests/m623_muse_live_fixes_qa.py' in readme,
        'readme_clean': ('backup/' not in readme and 'user_saved_values' not in readme and '@gmail' not in readme),
        'qa_exists': qa.exists(),
        'qa_relative_path': str(PROJ) not in qa_src,
        'qa_build_const': "BUILD = 'M6.2.3'" in qa_src,
    }
    report['S1_static'] = st
    print('[static]', json.dumps(st, ensure_ascii=False))
    bad = [k for k, v in st.items() if v is not True]
    assert_true(not bad, ('S1 static 실패', bad, {k: st[k] for k in bad}))


# =============================================================================
# S2 — 뮤즈 P1: 2F 해금 사전 가드 (소프트락 차단)
# =============================================================================
def scenario_s2_unlock_guard(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r0 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__;
      const out = {};
      out.cash0 = G.cash;
      out.room1 = M.floorRoomCount(0);
      out.guard0 = M.unlockGuard(1);
      const before = G.cash;
      const u = M.unlock(1);
      out.unlock = u; out.cashAfterBlocked = G.cash; out.cashKept = (G.cash === before);
      out.floor1Unlocked = !!(M.__M.floors[1] && M.__M.floors[1].unlocked);
      out.blockedStat = M.stats().unlockBlocked || 0;
      out.lastBlock = M.lastUnlockBlock();
      M.showFloorCard(1);
      const el = document.getElementById('m61FloorModal');
      out.modal = { hidden: el.hidden, mode: el.getAttribute('data-mode'), text: (el.textContent || '').replace(/\\s+/g, ' ').trim(),
        confirmBtn: !!el.querySelector('[data-m61confirm]'), goBtn: !!el.querySelector('[data-m61go]') };
      out.toast = (document.getElementById('toast') || {}).textContent || '';
      M.closeModal();
      return out;
    }""")
    print('[S2 guard]', json.dumps({'cash0': r0['cash0'], 'room1': r0['room1'], 'unlock': r0['unlock'], 'modalMode': r0['modal']['mode'], 'toast': r0['toast']}, ensure_ascii=False)[:600])
    assert_true(r0['cash0'] == 3000 and r0['room1'] == 0, ('S2: 새 게임 3,000원·1F 객실 0', r0['cash0'], r0['room1']))
    assert_true(r0['unlock']['ok'] is False and r0['unlock'].get('guard') is True and r0['unlock']['reason'] == 'need_room1', ('S2: 2F 해금 차단(need_room1)', r0['unlock']))
    assert_true(r0['unlock']['msg'] == GUARD_MSG and r0['cashAfterBlocked'] == 3000 and r0['cashKept'] is True and r0['floor1Unlocked'] is False, ('S2: 자금 3,000원 유지·미해금', r0['cashAfterBlocked'], r0['floor1Unlocked']))
    assert_true(r0['blockedStat'] >= 1, ('S2: unlockBlocked 통계', r0['blockedStat']))
    assert_true(r0['modal']['mode'] == 'deny' and GUARD_MSG in r0['modal']['text'] and r0['modal']['confirmBtn'] is False, ('S2: 해금 모달 차단 + 사유 문구', r0['modal']))
    assert_true(GUARD_MSG in r0['toast'], ('S2: 차단 토스트 사유 문구', r0['toast']))

    # 1F 객실 1개 + 잔고 경계: 3,399원(해금 후 399 < 400 → 차단) / 3,400원(해금 후 400 → 성공)
    r1 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__;
      const out = {};
      G.cash = 5000; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0;
      const res = __HA_M62__.choosePackage('natural');
      out.built = !!(res && res.zone); out.room1 = M.floorRoomCount(0); out.cashAfterRoom = G.cash;
      G.cash = 3399;
      const b1 = M.unlock(1);
      out.blocked = { ok: b1.ok, reason: b1.reason, msg: b1.msg, cash: G.cash, after: b1.after };
      out.floor1UnlockedAfterBlock = !!(M.__M.floors[1] && M.__M.floors[1].unlocked);
      G.cash = 3400;
      const ok = M.unlock(1);
      out.okRes = { ok: ok.ok, cost: ok.cost, cash: G.cash };
      out.li1 = M.landingInfo(1);
      M.switchFloor(1, { force: true });
      const q = __HA_M40__.quoteRoom();
      out.quoteRoom = q ? { ok: true, cost: q.cost } : null;
      const res2 = __HA_M62__.choosePackage('natural');
      out.room2 = { ok: !!(res2 && res2.zone), cashAfter: G.cash,
        status: res2 && res2.zone ? res2.zone.status : null,
        rooms1F: M.landingInfo(1).zones.filter(z => z.type === 'room').length };
      return out;
    }""")
    print('[S2 boundary]', json.dumps({'built': r1['built'], 'room1': r1['room1'], 'blocked': r1['blocked'], 'okRes': r1['okRes'], 'li1': {k: r1['li1'][k] for k in ('landed', 'zones', 'landingCores', 'transits')} if r1['li1'] else None}, ensure_ascii=False)[:700])
    assert_true(r1['built'] is True and r1['room1'] == 1, ('S2: 1F 객실 1개 생성', r1))
    assert_true(r1['blocked']['ok'] is False and r1['blocked']['reason'] == 'need_reserve' and r1['blocked']['msg'] == GUARD_MSG, ('S2: 해금 후 잔고 399원 → 차단(need_reserve)', r1['blocked']))
    assert_true(r1['blocked']['cash'] == 3399 and r1['floor1UnlockedAfterBlock'] is False, ('S2: 잔고 3,399원 유지·미해금', r1['blocked']['cash']))
    assert_true(r1['okRes']['ok'] is True and r1['okRes']['cost'] == 3000 and r1['okRes']['cash'] == 400, ('S2: 잔고 3,400원 → 해금 성공·잔액 400원', r1['okRes']))
    assert_true(r1['li1']['landed'] is True and len(r1['li1']['zones']) >= 1 and len(r1['li1']['landingCores']) >= 1, ('S2: 해금 후 2F 자동 랜딩', r1['li1']))
    assert_true(r1['quoteRoom'] is not None, ('S2: 2F 추천 슬롯 유효(자리 없음 0)', r1['quoteRoom']))
    assert_true(r1['room2']['ok'] is True and r1['room2']['cashAfter'] == 0 and r1['room2']['status'] == 'valid', ('S2: 해금 잔액 400원으로 2F 객실 완성 → 소프트락 0', r1['room2']))
    report['S2_unlock_guard'] = {'unlock': r0['unlock'], 'blocked': r1['blocked'], 'okRes': r1['okRes']}
    assert_true(len(errs) == 0, ('S2 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S3 — 뮤즈 P1: 빈 1F 상태에서도 자동 랜딩(복도 5×2 + 무료 계단 코어 100%) 보장
# =============================================================================
def scenario_s3_empty_first_floor(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r0 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__;
      const out = {};
      G.cash = 5000; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0;
      M.useFloor(0);
      const f0 = M.__M.floors[0];
      f0.zones.length = 0; f0.instances.length = 0;
      for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) {
        const t = f0.tiles[y][x]; if (t.floor !== 'road') { t.floor = 'grass'; t.wall = false; t.door = false; }
      }
      f0.landed = true;
      out.emptyBefore = { zones: f0.zones.length, insts: f0.instances.length };
      const u = M.unlock(1, { force: true });
      out.unlock = { ok: u.ok };
      out.li1 = M.landingInfo(1);
      out.li0 = M.landingInfo(0);
      out.f0inst = f0.instances.map(i => ({ item: i.itemId, x: i.x, y: i.y, state: i.state, source: i.source || '', free: !!i.freeStanding }));
      const cor = (M.__M.floors[1].zones || []).find(z => z.type === 'corridor');
      if (cor) {
        const cx = Math.floor((cor.x1 + cor.x2) / 2), cy = Math.floor((cor.y1 + cor.y2) / 2);
        out.cor2 = { x1: cor.x1, y1: cor.y1, x2: cor.x2, y2: cor.y2, w: cor.x2 - cor.x1 + 1, h: cor.y2 - cor.y1 + 1, landing: !!cor.m62landing };
        const p = M.path(0, G.entry.x, G.entry.y, 1, cx, cy, null);
        out.pathLen = p ? p.length : null;
      }
      // 1F 코어가 사라진 레거시 상태에서도 ensureEmptyFirstFloorLanding 으로 재보장
      f0.instances.length = 0; try { M.refreshAll(); } catch (eR0) {}
      out.li0Gone = M.landingInfo(0).landingCores.length;
      M.ensureEmptyFirstFloorLanding();
      out.li0After = M.landingInfo(0);
      return out;
    }""")
    print('[S3]', json.dumps({'li1': {k: r0['li1'][k] for k in ('landed', 'zones', 'landingCores', 'transits')} if r0['li1'] else None,
                                 'li0': {k: r0['li0'][k] for k in ('landingCores', 'transits')} if r0['li0'] else None,
                                 'cor2': r0.get('cor2'), 'pathLen': r0.get('pathLen'), 'li0After': r0['li0After']['landingCores']}, ensure_ascii=False)[:900])
    assert_true(r0['unlock']['ok'] is True, ('S3: force 해금', r0['unlock']))
    assert_true(r0['li1']['landed'] is True and len(r0['li1']['zones']) >= 1 and len(r0['li1']['landingCores']) >= 1, ('S3: 2F 랜딩 복도+계단 코어', r0['li1']))
    assert_true(all(c['state'] == 'ready' for c in r0['li1']['landingCores']) and r0['li1']['transits'] >= 1, ('S3: 2F 코어 ready', r0['li1']))
    assert_true(len(r0['li0']['landingCores']) >= 1 and r0['li0']['transits'] >= 1, ('S3: 빈 1F 연결 코어 100%', r0['li0']))
    c2 = r0.get('cor2') or {}
    # M6.4 의도적 사양 변경 [동명님 #13856]: 2~5F 해금 직후 1F와 같은 기본 중앙 복도(4..19 × 7..8 = 16×2)로 자동 확장
    assert_true(c2.get('w') == 16 and c2.get('h') == 2 and c2.get('landing') is True and c2.get('x1') == 4 and c2.get('x2') == 19, ('S3: 2F 기본 중앙 복도 16×2(4..19)', c2))
    assert_true(r0.get('pathLen') and r0['pathLen'] > 0, ('S3: 빈 1F 입구 → 2F 랜딩 복도 실제 경로', r0.get('pathLen')))
    assert_true(r0.get('li0Gone') == 0 and len(r0['li0After']['landingCores']) >= 1, ('S3: 레거시 재보장(ensureEmptyFirstFloorLanding)', r0.get('li0Gone'), r0['li0After']))
    report['S3_empty_first_floor'] = {'li1': r0['li1'], 'li0': r0['li0'], 'cor2': r0.get('cor2'), 'pathLen': r0.get('pathLen')}
    assert_true(len(errs) == 0, ('S3 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S4 — 뮤즈 P2①: "테마 교체" 버튼 + 교체 모달
# =============================================================================
def scenario_s4_theme_swap(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("""() => {
      const G = __HA.G; G.cash = 5000; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0;
      try { const gc = document.getElementById('guideClose'); if (gc) gc.click(); } catch (e) {}
      __HA_M62__.choosePackage('natural');
    }""")
    pg.wait_for_timeout(250)
    r0 = pg.evaluate("""() => {
      const z = __HA.G.zones.find(z => z.type === 'room');
      __HA_M602__.selectZone(z.id);
      const btn = document.getElementById('m62SwapBtn');
      const head = document.querySelector('#inspectPanel .ip-head');
      const b = btn ? btn.getBoundingClientRect() : null;
      return { zoneId: z.id, hasBtn: !!btn, inHead: !!(btn && head && head.contains(btn)), txt: btn ? btn.textContent : null,
        title: btn ? btn.title : null, aria: btn ? btn.getAttribute('aria-label') : null,
        visible: !!(b && b.width > 10 && b.height > 10), rect: b ? [Math.round(b.left), Math.round(b.top), Math.round(b.width), Math.round(b.height)] : null };
    }""")
    print('[S4 btn]', json.dumps(r0, ensure_ascii=False)[:400])
    assert_true(r0['hasBtn'] is True and r0['inHead'] is True and r0['visible'] is True, ('S4: 객실 선택 시 검사창 헤더 "테마 교체" 버튼', r0))
    assert_true('테마 교체' in (r0['txt'] or '') and '테마 교체' in (r0['aria'] or '') and '패키지 교체' not in (r0['txt'] or ''), ('S4: 라벨 "테마 교체"', r0['txt'], r0['aria']))
    pg.evaluate("() => { document.getElementById('m62SwapBtn').click(); }")
    pg.wait_for_timeout(350)
    r1 = pg.evaluate("""() => {
      const bg = document.getElementById('modalBg');
      const cards = Array.from(document.querySelectorAll('[data-m62pkg]')).map(c => c.getAttribute('data-m62pkg'));
      return { open: !!(bg && bg.classList.contains('show')), title: document.getElementById('modalTitle').textContent,
        cards, lead: (document.querySelector('.m62-pm-lead') || {}).textContent || '' };
    }""")
    print('[S4 modal]', json.dumps(r1, ensure_ascii=False)[:400])
    assert_true(r1['open'] is True and '테마 교체' in r1['title'] and r1['cards'] == ['natural', 'honey', 'cloud'], ('S4: 클릭 → 테마 교체 모달 오픈', r1))
    report['S4_theme_swap'] = {'btn': r0['txt'], 'title': r1['title'], 'cards': r1['cards']}
    assert_true(len(errs) == 0, ('S4 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S5 — 뮤즈 P2②: 패키지 완성 3~4초 뒤 토스트·검사 패널·하단 임시 테마 바 자동 정리
# =============================================================================
def scenario_s5_tidy(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("""() => {
      const G = __HA.G; G.cash = 5000; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0;
      try { const gc = document.getElementById('guideClose'); if (gc) gc.click(); } catch (e) {}
      __HA_M62__.choosePackage('natural');
    }""")
    pg.wait_for_timeout(500)
    r0 = pg.evaluate("""() => {
      const z = __HA.G.zones.find(z => z.type === 'room');
      __HA_M602__.selectZone(z.id);
      return { setBarBefore: __HA_M52__.setBar().hidden };
    }""")
    pg.wait_for_timeout(350)
    r1 = pg.evaluate("""() => ({
      toastCls: document.getElementById('toast').className,
      toastShow: document.getElementById('toast').classList.contains('show'),
      hasUndo: !!document.getElementById('m44UndoBtn'),
      ipCls: document.getElementById('inspectPanel').className,
      ipShow: document.getElementById('inspectPanel').classList.contains('show'),
      setBarHidden: __HA_M52__.setBar().hidden,
      tidyMs: __HA_M62__.tidyMs(),
      scheduled: __HA_M62__.stats().tidyScheduled || 0,
    })""")
    print('[S5 before tidy]', json.dumps(r1, ensure_ascii=False)[:400])
    assert_true(r1['setBarHidden'] is False and r1['ipShow'] is True, ('S5: 정리 전 하단 임시 테마 바·검사 패널 표시', r1))
    pg.wait_for_timeout(3200)
    r2 = pg.evaluate("""() => ({
      toastShow: document.getElementById('toast').classList.contains('show'),
      hasUndo: document.getElementById('toast').classList.contains('m44-has-undo') || !!document.getElementById('m44UndoBtn'),
      ipShow: document.getElementById('inspectPanel').classList.contains('show'),
      setBarHidden: __HA_M52__.setBar().hidden,
      ctxBarHidden: !!document.getElementById('m34CtxBar').hidden,
      runs: __HA_M62__.stats().tidyRuns || 0,
      last: __HA_M62__.stats().tidyLast || null,
    })""")
    print('[S5 after tidy]', json.dumps(r2, ensure_ascii=False)[:400])
    assert_true(r1['tidyMs'] == 3200 and r1['scheduled'] >= 1, ('S5: 자동 정리 예약(3.2초)', r1['tidyMs'], r1['scheduled']))
    assert_true(r2['runs'] >= 1 and r2['toastShow'] is False and r2['hasUndo'] is False, ('S5: 완성 토스트 자동 닫힘', r2))
    assert_true(r2['ipShow'] is False and r2['setBarHidden'] is True, ('S5: 검사 패널·하단 임시 테마 바 자동 접힘', r2))
    report['S5_tidy'] = {'before': r1, 'after': r2}
    assert_true(len(errs) == 0, ('S5 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S6 — 뮤즈 P2③④⑤: 봄 미션 완료 후 목표 갱신 · 인재 시장 · 우측 레일 플로팅 클램프
# =============================================================================
def scenario_s6_goal_staff_float(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r0 = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 5000; G.goals.completed = 2; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0;
      __HA_M62__.choosePackage('natural'); __HA_M62__.choosePackage('natural');
      __HA_M62__.advanceActiveMs(92000);
      const shown = __HA_M62__.mission().shown;
      G.stats.checkins = (G.stats.checkins || 0) + 3;
      __HA.simulateSeconds(0.5);
      const m = __HA_M62__.mission();
      const gc = document.getElementById('m62GoalChip');
      const gp = document.getElementById('guidePill');
      return { shown, done: m.done, goal: __HA_M62__.nextGoal(), chip: gc ? gc.textContent : null,
        chipDisp: gc ? getComputedStyle(gc).display : null, gpShow: !!(gp && gp.classList.contains('show')),
        bodyHas: document.body.innerText.indexOf('잠시 쉬어가요'),
        missionHidden: document.getElementById('m62Mission').hidden };
    }""")
    print('[S6 goal]', json.dumps(r0, ensure_ascii=False)[:500])
    assert_true(r0['shown'] is True and r0['done'] is True, ('S6: 봄 미션 완료', r0['shown'], r0['done']))
    assert_true('잠시 쉬어가요' not in r0['goal'] and '잠시 쉬어가요' not in (r0['chip'] or '') and r0['bodyHas'] == -1, ('S6: 미션 완료 후 "잠시 쉬어가요" 잔존 0', r0['goal'], r0['chip']))
    assert_true(r0['goal'] and ('레스토랑' in r0['goal'] or '방 2개' in r0['goal'] or '2층' in r0['goal'] or '만족' in r0['goal']), ('S6: 실제 다음 진행 목표로 교체', r0['goal']))
    assert_true(r0['chipDisp'] == 'block' and r0['gpShow'] is False and r0['missionHidden'] is True, ('S6: 목표 칩 즉시 표시(옛 알약 숨김)', r0['chipDisp'], r0['gpShow']))

    r1 = pg.evaluate("""() => {
      __HA_M40__.openStaff();
      const mb = document.getElementById('modalBody');
      const txt = mb.textContent.replace(/\\s+/g, ' ');
      return { hasFA: /FA/.test(txt), hasJaesa: txt.indexOf('인재 시장') !== -1, txt: txt.slice(-160) };
    }""")
    print('[S6 staff]', json.dumps(r1, ensure_ascii=False)[:300])
    assert_true(r1['hasFA'] is False and r1['hasJaesa'] is True, ('S6: 직원 패널 FA 시장 0 · 인재 시장 통일', r1))
    pg.evaluate("() => { try { closeModal(); } catch (e) {} }")

    r2 = pg.evaluate("""() => {
      const G = __HA.G;
      __HA_M52__.addFloat(G.cols - 1, 3, '🍯 허니 우드 ×1.15 · 팁 +9원', '#e8a13a');
      return { ok: true };
    }""")
    pg.wait_for_timeout(400)
    r3 = pg.evaluate("""() => {
      const fl = (window.__HA_M52_FLOATS__ || []).filter(f => String(f.text || '').indexOf('허니 우드 ×1.15') !== -1);
      const rail = document.getElementById('m61FloorRail');
      const rr = rail ? rail.getBoundingClientRect() : null;
      const vp = document.getElementById('viewport').getBoundingClientRect();
      const f = fl[fl.length - 1] || null;
      return { safeR: window.__HA_FLOAT_SAFE_R__, railLeft: rr ? Math.round(rr.left - vp.left) : null,
        f: f ? { x0: Math.round(f.x0), x1: Math.round(f.x1), clamped: !!f.clampedX, text: f.text } : null,
        overlapWithRail: !!(f && rr && (f.x1 > (rr.left - vp.left) - 1)) };
    }""")
    print('[S6 float]', json.dumps(r3, ensure_ascii=False)[:400])
    assert_true(r3['f'] is not None and r3['f']['clamped'] is True, ('S6: 우측 끝 플로팅 텍스트 좌측으로 클램프', r3['f']))
    assert_true(r3['safeR'] < r3['railLeft'] and r3['f']['x1'] <= r3['safeR'] + 0.01 and r3['overlapWithRail'] is False, ('S6: 우측 레일 겹침/잘림 0', r3))
    report['S6_goal_staff_float'] = {'goal': r0['goal'], 'chip': r0['chip'], 'staff': r1, 'float': r3}
    assert_true(len(errs) == 0, ('S6 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S7 — GPT P1①: 표기 가격 단일 기준 (399/400/619/900 경계)
# =============================================================================
def scenario_s7_price_boundary(b, URL, report):
    results = {}
    for cash in (399, 400, 619, 900):
        ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale='ko-KR')
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m, e=errs: e.append('console:' + m.text[:200]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e, e2=errs: e2.append('pageerror:' + str(e)[:300]))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1300)
        skip_opening(pg)
        r = pg.evaluate("""(cash) => {
          const G = __HA.G, M = __HA_M61__;
          G.cash = 50000; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0;
          M.unlock(1, { force: true });
          M.switchFloor(1, { force: true });
          try { const gp = document.getElementById('guidePill'); if (gp) gp.classList.remove('show'); } catch (e) {}
          G.cash = cash;
          const res = __HA_M62__.choosePackage('natural');
          const rooms = G.zones.filter(z => z.type === 'room');
          return { cash, ok: !!(res && res.zone), cashAfter: G.cash, toast: (document.getElementById('toast') || {}).textContent || '',
            rooms: rooms.map(z => ({ status: z.status })), pkg: rooms[0] ? __HA_M62__.packageOf(rooms[0].id) : null };
        }""", cash)
        results[str(cash)] = r
        print('[S7 %d]' % cash, json.dumps(r, ensure_ascii=False)[:300])
        if errs:
            print('[S7 errs]', errs[:3])
        assert_true(len(errs) == 0, ('S7 errs ' + str(cash), errs[:3]))
        ctx.close()
    assert_true(results['399']['ok'] is False and results['399']['cashAfter'] == 399 and results['399']['rooms'] == [], ('S7: 399원 차단·차감 0', results['399']))
    assert_true(results['400']['ok'] is True and results['400']['cashAfter'] == 0 and results['400']['rooms'][0]['status'] == 'valid', ('S7: 400원 성공·잔액 0원', results['400']))
    assert_true(results['619']['ok'] is True and results['619']['cashAfter'] == 219 and results['619']['rooms'][0]['status'] == 'valid', ('S7: 619원 성공·잔액 219원', results['619']))
    assert_true(results['900']['ok'] is True and results['900']['cashAfter'] == 500 and results['900']['rooms'][0]['status'] == 'valid', ('S7: 900원 성공·잔액 500원', results['900']))
    report['S7_price_boundary'] = results


# =============================================================================
# S8 — GPT P1②: "식당 바로 짓기" → 고스트 0 + 식당 안내 모달(설치비 + 인력 비용)
# =============================================================================
def scenario_s8_facility_guide(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r0 = pg.evaluate("""() => {
      const G = __HA.G; G.cash = 5000; G.goals.completed = 2; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0;
      __HA_M37__.jumpFacility('restaurant');
      const mb = document.getElementById('modalBody');
      const txt = mb ? mb.textContent.replace(/\\s+/g, ' ') : '';
      return { title: document.getElementById('modalTitle').textContent, txt,
        preset: __HA_M46__.presetState(), open: document.getElementById('modalBg').classList.contains('show'),
        ghost: !!document.querySelector('[data-m62fgset]'), hasFac: !!document.querySelector('[data-m62fgfac]') };
    }""")
    print('[S8]', json.dumps(r0, ensure_ascii=False)[:500])
    assert_true(r0['open'] is True and '식당 짓기 안내' in r0['title'], ('S8: 식당 안내 모달 직행', r0['title']))
    assert_true(r0['preset'] is None, ('S8: 자유 구역 고스트 없음(겹침 0)', r0['preset']))
    assert_true('총 설치비' in r0['txt'] and '조리·서빙 인력' in r0['txt'] and '요리사' in r0['txt'] and '콩이' in r0['txt'], ('S8: 총 설치비 + 조리/서빙 인력 비용 안내', r0['txt']))
    assert_true('4,500원' in r0['txt'] and '190원' in r0['txt'] and '170원' in r0['txt'], ('S8: 설치비 4,500 · 요리사 190 · 콩이 170', r0['txt']))

    r1 = pg.evaluate("""() => {
      const b = document.querySelector('[data-m62fgfac]'); if (b) b.click();
      return { title: document.getElementById('modalTitle').textContent, hasZoneBtns: !!document.querySelector('#modalBody [data-m40zone]') };
    }""")
    print('[S8 card]', json.dumps(r1, ensure_ascii=False)[:300])
    assert_true('새 시설' in r1['title'] and r1['hasZoneBtns'] is True, ('S8: 새 시설 카드로 바로 연결', r1))
    report['S8_facility_guide'] = {'title': r0['title'], 'txt': r0['txt'][:260], 'card': r1}
    assert_true(len(errs) == 0, ('S8 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S9 — GPT P2③: 객실 업그레이드 도크 확인 모달(오터치 방지)
# =============================================================================
def scenario_s9_upgrade_confirm(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("""() => {
      const G = __HA.G; G.cash = 5000; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0;
      try { const gc = document.getElementById('guideClose'); if (gc) gc.click(); } catch (e) {}
      __HA_M62__.choosePackage('natural');
    }""")
    pg.wait_for_timeout(300)
    pg.evaluate("() => { try { updateHud(); } catch (e) {} }")
    pg.wait_for_timeout(200)
    r0 = pg.evaluate("""() => {
      const G = __HA.G; const st = __HA_M40__.upgradeState();
      const c0 = G.cash;
      const btn = document.querySelector('#m63MoreMenu [data-m63="upgrade"]') || document.querySelector('#m40Easy [data-m40="up"]');
      if (btn) btn.click();
      return { c0, cashAfterClick: G.cash, diff: st ? st.priceDiff : null, item0: st ? st.inst.itemId : null, uid: st ? st.inst.uid : null,
        title: document.getElementById('modalTitle').textContent,
        body: document.getElementById('modalBody').textContent.replace(/\\s+/g, ' '),
        confirmBtn: !!document.querySelector('[data-m62upconfirm]'), cancelBtn: !!document.querySelector('[data-m62upcancel]') };
    }""")
    print('[S9 modal]', json.dumps(r0, ensure_ascii=False)[:450])
    assert_true(r0['confirmBtn'] is True and r0['cancelBtn'] is True and '객실 업그레이드' in r0['title'], ('S9: 대상·차액 확인 모달', r0['title']))
    assert_true(r0['cashAfterClick'] == r0['c0'] and r0['diff'] == 800 and '800원' in r0['body'] and '대상' in r0['body'] and '차액' in r0['body'], ('S9: 1탭 즉시 차감 0 · 차액 800원 표기', r0))

    # 취소 → 차감 0
    r1 = pg.evaluate("""() => {
      document.querySelector('[data-m62upcancel]').click();
      const G = __HA.G; const inst = G.instances.find(i => i.uid === arguments0);
      return { cash: G.cash, modalOpen: document.getElementById('modalBg').classList.contains('show') };
    }""".replace('arguments0', json.dumps(r0['uid'])))
    print('[S9 cancel]', json.dumps(r1, ensure_ascii=False)[:200])
    assert_true(r1['cash'] == r0['c0'] and r1['modalOpen'] is False, ('S9: 취소 시 차감 0', r1))

    # 다시 눌러 확인 → 차액만 차감 + 침대 업그레이드
    pg.evaluate("() => { (document.querySelector('#m63MoreMenu [data-m63=\"upgrade\"]') || document.querySelector('#m40Easy [data-m40=\"up\"]')).click(); }")
    pg.wait_for_timeout(200)
    r2 = pg.evaluate("""(uid) => {
      const G = __HA.G; const c0 = G.cash;
      document.querySelector('[data-m62upconfirm]').click();
      const inst = G.instances.find(i => i.uid === uid);
      return { cashDelta: G.cash - c0, item: inst ? inst.itemId : null, bedUp: __HA_M40__.stats().upgrades };
    }""", r0['uid'])
    print('[S9 confirm]', json.dumps(r2, ensure_ascii=False)[:200])
    assert_true(r2['cashDelta'] == -800 and r2['item'] is not None and r2['item'] != r0['item0'], ('S9: 확인 시 차액 800원만 차감·침대 업그레이드', r2))
    report['S9_upgrade_confirm'] = {'modal': r0['body'][:200], 'confirm': r2}
    assert_true(len(errs) == 0, ('S9 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S10 — GPT P2④: 첫 손님 이름 '하율' → '하늘' 통일
# =============================================================================
def scenario_s10_guest_name(b, URL, report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    has_hayul = '하율' in html
    m = None
    for line in html.splitlines():
        if 'const FIRST_NAMES' in line:
            m = line
            break
    print('[S10]', json.dumps({'hayul': has_hayul, 'hasHaneul': (m is not None and "'하늘'" in m)}, ensure_ascii=False)[:300])
    assert_true(has_hayul is False, ('S10: 빌드에 "하율" 0건', has_hayul))
    assert_true(m is not None and "'하늘'" in m, ('S10: 손님 이름 목록 "하늘" 포함', m[:120] if m else None))
    assert_true("M601_OPENING_GUEST = { name: '하늘'" in (PROJ / 'm2_parts' / 'm601_polish.js').read_text(encoding='utf-8'), ('S10: 스토리 첫 손님 = 하늘', None))
    report['S10_guest_name'] = {'hayulInHtml': has_hayul, 'firstNamesHasHaneul': bool(m and "'하늘'" in m)}


# =============================================================================
# S11 — 동명님 Android P1①: 튜토리얼 중 상단 HUD(현황판) 흔들림 0px
# =============================================================================
HUD_MEASURE_JS = """() => {
  const sels = ['.topbar', '.toprow', '.speed-group', '#m62Hud', '#m62GoalChip', '#alertStrip'];
  const out = {};
  sels.forEach(sel => {
    const el = document.querySelector(sel);
    if (!el) { out[sel] = null; return; }
    const r = el.getBoundingClientRect();
    out[sel] = [Math.round(r.top * 100) / 100, Math.round(r.height * 100) / 100];
  });
  out.qchips = document.querySelectorAll('.m601-quest-chip').length;
  out.alKids = (document.getElementById('alertStrip') || { children: [] }).children.length;
  out.hudTopStyle = (document.getElementById('m62Hud') || { style: {} }).style.top;
  return out;
}"""


def scenario_s11_hud_stable(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    samples = []
    for _ in range(40):
        samples.append(pg.evaluate(HUD_MEASURE_JS))
        pg.wait_for_timeout(100)
    sels = ['.topbar', '.toprow', '.speed-group', '#m62Hud', '#m62GoalChip', '#alertStrip']
    var = {}
    for sel in sels:
        tops = sorted(set(s[sel][0] for s in samples if s[sel]))
        hs = sorted(set(s[sel][1] for s in samples if s[sel]))
        var[sel] = {'tops': tops, 'heights': hs, 'dTop': round(max(tops) - min(tops), 2) if tops else None, 'dH': round(max(hs) - min(hs), 2) if hs else None}
    qmax = max(s['qchips'] for s in samples)
    alarmax = max(s['alKids'] for s in samples)
    print('[S11]', json.dumps({'var': var, 'qchipsMax': qmax, 'alertKidsMax': alarmax, 'hudTopStyle': samples[0]['hudTopStyle']}, ensure_ascii=False)[:800])
    for sel in ['.topbar', '.toprow', '.speed-group', '#m62Hud', '#m62GoalChip']:
        assert_true(var[sel]['dTop'] == 0 and var[sel]['dH'] == 0, ('S11: 튜토리얼 중 ' + sel + ' top/height 변동 0px', var[sel]))
    assert_true(qmax == 0 and alarmax == 0, ('S11: 퀘스트 칩 깜빡임 0(스트립 고정)', qmax, alarmax))
    report['S11_hud_stable'] = {'var': var, 'qchipsMax': qmax, 'alertKidsMax': alarmax}
    assert_true(len(errs) == 0, ('S11 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S12 — 동명님 Android P1②: 튜토리얼 1단계 "👇 여기!" 타깃 == [+ 방 붙이기], 로드맵 알약 무겹침
# =============================================================================
def scenario_s12_tutorial_target(b, URL, report):
    ctx, pg, errs = new_page(b)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(900)
    # 사용자 폰처럼 '직접 꾸미기' 모드가 저장된 상태를 재현
    pg.evaluate("() => { try { localStorage.setItem('ha_m40_mode', 'free'); } catch (e) {} }")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1300)
    skip_opening(pg)
    pg.wait_for_timeout(400)
    r0 = pg.evaluate("""() => {
      const gs = __HA_M46__.guideState();
      const gc = document.getElementById('m62GoalChip');
      const here = gs.here, dh = (function () { const e = document.getElementById('m601DockHead'); if (!e) return null; const r = e.getBoundingClientRect(); return { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom }; })();
      const bubble = gs.bubble;
      function ov(a, b) { if (!a || !b) return 0; const w = Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0); const h = Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0); return (w > 0.5 && h > 0.5) ? w * h : 0; }
      const roomBtn = document.querySelector('#m40Easy [data-m40="room"]');
      const rb = roomBtn ? roomBtn.getBoundingClientRect() : null;
      return { easy: __HA_M40__.isEasy(), savedMode: (function () { try { return localStorage.getItem('ha_m40_mode'); } catch (e) { return null; } })(), easyForced: (__HA_M62__.stats() || {}).easyForced || 0,
        guideActive: gs.active, key: gs.key, text: gs.text, target: gs.target,
        here, dockHead: dh, bubble,
        hereOverlapDockHead: ov(here, dh), bubbleOverlapDockHead: ov(bubble, dh),
        hereOverlapTarget: ov(here, rb ? { x0: rb.left, y0: rb.top, x1: rb.right, y1: rb.bottom } : null),
        hereInViewport: !!(here && here.x0 >= 0 && here.x1 <= 384 && here.y0 >= 0 && here.y1 <= 824),
        goalChip: gc ? gc.textContent : null };
    }""")
    print('[S12]', json.dumps({'easy': r0['easy'], 'key': r0['key'], 'targetSel': r0['target']['selector'], 'found': r0['target']['found'],
                                 'visible': r0['target']['visible'], 'hit': r0['target']['hit'], 'here': r0['here'], 'dockHead': r0['dockHead'],
                                 'ovDH': r0['hereOverlapDockHead'], 'ovTgt': r0['hereOverlapTarget'], 'text': r0['text'][:60]}, ensure_ascii=False)[:800])
    # M6.3 의도적 적응: 기본 UX 모드가 simple(ha_ux_mode) 이라 레거시 m40 easy 강제 카운터(easyForced)는 0 — easy 상태와 튜토리얼 타깃으로 확인
    assert_true(r0['easy'] is True, ('S12: 직접 꾸미기 저장 기기여도 튜토리얼 1단계는 쉬운 모드 유지', r0.get('savedMode'), r0['easy']))
    assert_true(r0['guideActive'] is True and r0['key'] == 'm62room', ('S12: 튜토리얼 1단계(m62room) 가이드 활성', r0['key']))
    assert_true(r0['target']['selector'] == '#m40Easy [data-m40="room"]' and r0['target']['found'] is True and r0['target']['visible'] is True and r0['target']['hit'] is True,
                ('S12: "👇 여기!" 타깃 == [+ 방 붙이기] 버튼', r0['target']))
    # M6.5.6 의도적 적응: 문구 통일 [＋ 방 붙이기] → [+ 방] (복도 우선 루트)
    assert_true('[+ 방]' in r0['text'] and '중앙 복도' in r0['text'], ('S12: 안내 문구와 타깃 1:1 일치 ([+ 방])', r0['text'][:120]))
    assert_true(r0['here'] is not None and r0['hereOverlapDockHead'] == 0 and r0['bubbleOverlapDockHead'] == 0, ('S12: 로드맵 알약("★3.0→4.5 · 1F→5F 예정") 무겹침', r0['hereOverlapDockHead'], r0['bubbleOverlapDockHead']))
    assert_true(r0['hereOverlapTarget'] == 0 and r0['hereInViewport'] is True, ('S12: "👇 여기!"가 대상 버튼을 가리지 않고 화면 안', r0['hereOverlapTarget']))
    report['S12_tutorial_target'] = {'target': r0['target']['selector'], 'here': r0['here'], 'dockHead': r0['dockHead'], 'ovDockHead': r0['hereOverlapDockHead']}
    assert_true(len(errs) == 0, ('S12 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S13 — 스크린샷 2종
# =============================================================================
def scenario_s13_screenshots(b, URL, report):
    shots = {}
    # ① 2F 해금 가드 안내 + "테마 교체" 버튼
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("""() => {
      __HA_M61__.showFloorCard(1);
    }""")
    pg.wait_for_timeout(450)
    a = SHOTS / '_m623_guard_a.png'
    pg.screenshot(path=str(a))
    infoA = pg.evaluate("() => ({ mode: document.getElementById('m61FloorModal').getAttribute('data-mode'), txt: document.getElementById('m61FloorModal').textContent.replace(/\\s+/g, ' ') })")
    print('[S13a]', json.dumps(infoA, ensure_ascii=False)[:260])
    assert_true(infoA['mode'] == 'deny' and GUARD_MSG in infoA['txt'], ('S13a: 2F 해금 가드 모달 캡처', infoA))

    pg.evaluate("""() => {
      try { __HA_M61__.closeModal(); } catch (e) {}
      const G = __HA.G; G.cash = 5000; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0;
      try { const gc = document.getElementById('guideClose'); if (gc) gc.click(); } catch (e) {}
      __HA_M62__.choosePackage('natural');
    }""")
    pg.wait_for_timeout(3700)   # M6.2.3 자동 정리(3.2초) 후 깔끔한 화면에서 캡처
    pg.evaluate("""() => {
      const z = __HA.G.zones.find(z => z.type === 'room');
      __HA_M602__.selectZone(z.id);
    }""")
    pg.wait_for_timeout(500)
    bs = SHOTS / '_m623_guard_b.png'
    pg.screenshot(path=str(bs))
    infoB = pg.evaluate("() => { const btn = document.getElementById('m62SwapBtn'); return { txt: btn ? btn.textContent : null, vis: !!(btn && btn.getBoundingClientRect().width > 10) }; }")
    print('[S13b]', json.dumps(infoB, ensure_ascii=False)[:200])
    assert_true(infoB['vis'] is True and '테마 교체' in (infoB['txt'] or ''), ('S13b: 테마 교체 버튼 캡처', infoB))

    pg.evaluate("() => { document.getElementById('m62SwapBtn').click(); }")
    pg.wait_for_timeout(450)
    c = SHOTS / '_m623_guard_c.png'
    pg.screenshot(path=str(c))
    infoC = pg.evaluate("() => ({ title: document.getElementById('modalTitle').textContent })")
    assert_true('테마 교체' in infoC['title'], ('S13c: 테마 교체 모달 캡처', infoC))
    out1 = compose([str(a), str(bs), str(c)],
                   'M6.2.3 — 2F 해금 사전 가드(소프트락 차단) + "테마 교체" 버튼 (384×824)',
                   '새 게임 3,000원·객실 0 → 2F 해금 차단 + 사유 표시 · 객실 선택 시 "테마 교체" 1탭 진입',
                   ['① 2F 해금 차단 — 사유 문구 표시', '② 객실 선택 → "테마 교체" 버튼', '③ "테마 교체" 모달 (테마 3종)'],
                   'QA ALL PASS · 399원 차단 / 400·619·900원 성공(표기 가격 단일 기준) · 빈 1F 랜딩 100% 보장',
                   str(SHOTS / 'm623_2f_guard_and_theme_swap.png'))
    shots['guard_swap'] = out1
    assert_true(len(errs) == 0, ('S13a errs', errs[:5]))
    ctx.close()

    # ② 갱신된 목표 칩 + "🤝 인재 시장" 통일
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("""() => {
      const G = __HA.G; G.cash = 5000; G.goals.completed = 2; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0;
      __HA_M62__.choosePackage('natural'); __HA_M62__.choosePackage('natural');
      __HA_M62__.advanceActiveMs(92000);
      G.stats.checkins = (G.stats.checkins || 0) + 3;
      __HA.simulateSeconds(0.5);
      try { const gc = document.getElementById('guideClose'); if (gc) gc.click(); } catch (e) {}
    }""")
    pg.wait_for_timeout(3700)   # 완성 토스트 자동 정리 후 캡처
    d = SHOTS / '_m623_goal_a.png'
    pg.screenshot(path=str(d))
    infoD = pg.evaluate("() => ({ goal: __HA_M62__.nextGoal(), chip: document.getElementById('m62GoalChip').textContent, disp: getComputedStyle(document.getElementById('m62GoalChip')).display })")
    print('[S13d]', json.dumps(infoD, ensure_ascii=False)[:260])
    assert_true('잠시 쉬어가요' not in infoD['chip'] and infoD['disp'] == 'block', ('S13d: 갱신된 목표 칩 캡처', infoD))

    pg.evaluate("() => { __HA_M40__.openStaff(); }")
    pg.wait_for_timeout(450)
    e = SHOTS / '_m623_goal_b.png'
    pg.screenshot(path=str(e))
    infoE = pg.evaluate("() => ({ txt: document.getElementById('modalBody').textContent.replace(/\\s+/g, ' '), title: document.getElementById('modalTitle').textContent })")
    assert_true('인재 시장' in infoE['txt'] and 'FA' not in infoE['txt'], ('S13e: 직원 패널 인재 시장 캡처', infoE['txt'][-160:]))
    out2 = compose([str(d), str(e)],
                   'M6.2.3 — 봄 미션 완료 즉시 다음 목표 갱신 + "인재 시장" 문구 통일 (384×824)',
                   '미션 완료 → 옛 목표 알약 숨김 + m62 목표 칩을 실제 다음 진행 목표로 즉시 교체 · 직원 패널 "FA 시장" 0건',
                   ['① 봄 미션 완료 → 다음 목표 칩(레스토랑)', '② 직원 패널 — "인재 시장" 문구 통일'],
                   'QA ALL PASS · "잠시 쉬어가요" 잔존 0 · "FA 시장" 잔존 0 · 우측 레일 플로팅 팁 겹침 0',
                   str(SHOTS / 'm623_clean_goal_and_staff.png'))
    shots['goal_staff'] = out2
    assert_true(len(errs) == 0, ('S13b errs', errs[:5]))
    ctx.close()
    report['S13_screenshots'] = shots


# =============================================================================
def main():
    only = None
    for a in sys.argv[1:]:
        if a.startswith('--only'):
            only = a.split('=')[1] if '=' in a else None
    kinds = None if only is None else [x.strip() for x in only.split(',') if x.strip()]
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(SHOTS, exist_ok=True)
    rp = DATA / 'm623_report.json'
    report = {'build': BUILD, 'title': 'M6.2.3 뮤즈 #508 P1+P2 · GPT #509 P1 2+P2 2 · Android P1 2'}
    if kinds is None or 's1' in kinds:
        run_static(report)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        try:
            if kinds is None or 's2' in kinds:
                scenario_s2_unlock_guard(b, URL, report)
            if kinds is None or 's3' in kinds:
                scenario_s3_empty_first_floor(b, URL, report)
            if kinds is None or 's4' in kinds:
                scenario_s4_theme_swap(b, URL, report)
            if kinds is None or 's5' in kinds:
                scenario_s5_tidy(b, URL, report)
            if kinds is None or 's6' in kinds:
                scenario_s6_goal_staff_float(b, URL, report)
            if kinds is None or 's7' in kinds:
                scenario_s7_price_boundary(b, URL, report)
            if kinds is None or 's8' in kinds:
                scenario_s8_facility_guide(b, URL, report)
            if kinds is None or 's9' in kinds:
                scenario_s9_upgrade_confirm(b, URL, report)
            if kinds is None or 's10' in kinds:
                scenario_s10_guest_name(b, URL, report)
            if kinds is None or 's11' in kinds:
                scenario_s11_hud_stable(b, URL, report)
            if kinds is None or 's12' in kinds:
                scenario_s12_tutorial_target(b, URL, report)
            if kinds is None or 's13' in kinds:
                scenario_s13_screenshots(b, URL, report)
        finally:
            b.close()
    srv.shutdown()
    rp.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    if kinds is None:
        print('\n[ALL PASS] M6.2.3 QA — report:', str(rp))
    else:
        print('\n[PASS] M6.2.3 QA (%s)' % only)


if __name__ == '__main__':
    main()
