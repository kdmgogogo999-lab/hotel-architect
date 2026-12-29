# -*- coding: utf-8 -*-
"""M6.2.2 QA — Round 8 P1 4건 + P2 핵심 (허니팁·구세이브 초기화·교체 보안·진짜 연속 + 새 시설 실화면)

  S1 정적 검사 (BUILD=M6.2.2 · m62 M6.2.2 기능 상수/API · 문서/노트)
  S2 P1-1 허니 우드 "팁 +15%" 실측 — natural vs honey 동일 조건 비교 (체크인 1→1.15 · 서빙 3→3.45 · 청소 1→1.15 · 단골 37.5→43.13 · 피버 ×2.0)
  S3 P1-2 구 세이브 같은 세션 로드 시 G.m62 전체 초기화 (feverUntil/streak/regulars/polaroids/restUntil/mission…)
  S4 P1-3 패키지 교체 보안 — 사전 검증(실패 시 차감 0) · 같은 테마 차단(모달 비활성) · paidCost 실제 지불 기준 분배 · 추가 가구 확인+환급 · 다운그레이드 기준 유지
  S5 P1-4 몽글타임 "진짜 5연속" — 불만족(<4★) 즉시 리셋 · 만족 이용만 식사 카운트 · 시간창 만료 리셋 · 모든 팁 ×2.0
  S6 P2 — m62ItemVisible 전체 배열·이름/설명 검사 · 폴라로이드 획득일(gotDay) · 첫 미션 보상 +150원 통일
  S7 스크린샷 — screenshots/m621_new_facilities_verified.png (패키지 모달 닫은 뒤 진짜 '새 시설' 4종만·수영장 0건)
"""
import os
import sys
import json
import re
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

# 저장소만 받아도 재실행 가능하도록 파일 위치 기준 상대 경로 (HOTEL_TYCOON_DIR 로 덮어쓰기 가능)
PROJ = Path(__file__).resolve().parents[1]
ROOT = Path(os.environ.get('HOTEL_TYCOON_DIR') or (PROJ.parent / 'mini-apps' / 'hotel-tycoon'))
if not (ROOT / 'index.html').exists() and (PROJ / 'index.html').exists():
    ROOT = PROJ
DATA = PROJ / 'data'
SHOTS = PROJ / 'screenshots'
KONG_FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.2.2'
BAD_RE = re.compile(r'수영장|pool|댄스|dance', re.I)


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
    dr.text((pad, 12), title, fill=(72, 48, 30), font=font)
    dr.text((pad, 44), subtitle, fill=(110, 82, 58), font=font_s)
    for i, im in enumerate(imgs):
        rs = im.resize((w, heights[i]))
        x = pad + i * (w + gap)
        canvas.paste(rs, (x, head))
        dr.rectangle([x, head, x + w - 1, head + heights[i] - 1], outline=(202, 164, 120), width=2)
        dr.text((x + 6, head + ph + 8), labels[i], fill=(90, 60, 30), font=font_s)
    dr.text((pad, Hh - 40), foot, fill=(120, 95, 70), font=font_s)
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
    m62 = (PROJ / 'm2_parts' / 'm62_simplify_dopamine.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes = PROJ / 'M6_2_1_NOTES.md'
    qa = PROJ / 'tests' / 'm621_round8_fixes_qa.py'
    # M6.2.3 — 현재 빌드 태그는 최신 마일스톤이 세부 검증, 여기서는 M6.x 형식·동일 버전 일치만 확인
    import re as _re
    _cm = _re.search(r'BUILD=(M6\.[0-9.]+)', html)
    CUR = _cm.group(1) if _cm else 'M6.2.2'
    st = {
        'build_tag': ('BUILD=' + CUR) in html and ('data-build-end="' + CUR + '"') in html,
        'diag_build': ("build: '" + CUR + "'") in html and ("copyVersion = '" + CUR + "'") in html,
        'm62_part_in_html': 'window.__HA_M62__ = {' in html and ("build: 'M6." in m62) and ("var M62_BUILD = 'M6." in m62),  # M6.3 의도적 적응: m62 내부 상수는 M6.2.3 유지(m623 고정 검사), 전역 빌드는 CUR
        'm62_no_external': ('http://' not in m62) and ('https://' not in m62),
        'm62_p1_features': all(s in m62 for s in [
            'M62_HONEY_TIP_MULT = 1.15', 'm62ApplyTipBonus', 'm62ZoneHoneyMult', 'm62GuestHoneyMult', 'm62JobHoneyMult',
            'm62PrecheckSwap', 'm62SwapConfirm', 'needConfirm', 'data-m62cur', '현재 적용 중',
            'm62BreakStreak', 'M62_STREAK_WINDOW = 240', 'M62_MEAL_MIN_SAT = 60', 'm62ScanGuestServices',
            'polaroidDays', 'M62_MISSION_REWARD = 150', 'm62DefaultState()', 'm62ResetTransient',
            'restRemainingMs', 'm62OnSimFrame', 'm62SeasonQuestHidden', 'm601QuestTick', 'm62AllFloorZones', 'm62AdvanceActiveMs',
        ]),
        'm62_item_fullscan': ("d.allowedZones.indexOf('*') === -1" in m62) and ('for (var az = 0; az < d.allowedZones.length; az++)' in m62) and ('/수영장|수영|파도풀|인피니티풀|풀장|댄스|미러볼|비트\\s*플로어|DJ\\s*몽글|pool|dance/i.test(hay)' in m62),
        'm62_api': all(s in m62 for s in ['precheckSwap:', 'tipInfo:', 'polaroidDays:', 'itemVisible:', 'scanServices:']),
        'notes_exists': notes.exists() and 'M6.2.1' in notes.read_text(encoding='utf-8') and '허니' in notes.read_text(encoding='utf-8'),
        'roadmap_m621': 'M6.2.2' in roadmap,
        'readme_m621': 'M6.2.2' in readme and 'tests/m621_round8_fixes_qa.py' in readme,
        'readme_clean': ('backup/' not in readme and 'user_saved_values' not in readme and '@gmail' not in readme),
        'qa_exists': qa.exists(),
        'qa_relative_path': str(PROJ) not in qa.read_text(encoding='utf-8'),
    }
    report['S1_static'] = st
    print('[static]', json.dumps(st, ensure_ascii=False))
    for k, v in st.items():
        assert_true(v is True, ('S1 static ' + k, st))
    # m62 기존 QA 정적(회귀)도 그대로 통과해야
    old = (PROJ / 'tests' / 'm62_simplify_dopamine_qa.py').read_text(encoding='utf-8')
    assert_true('M6.2.2' in old and 'BUILD = \'M6.2.2\'' in old, ('S1: m62 QA 버전 갱신', None))


# =============================================================================
# S2 — P1-1 허니 우드 "팁 +15%" 실측 (natural vs honey 동일 조건)
# =============================================================================
def scenario_s2_honey_tip(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r = pg.evaluate("""() => {
      const G = __HA.G, out = {};
      const resN = __HA_M62__.choosePackage('natural');
      const resH = __HA_M62__.choosePackage('honey');
      G.spawnT = 99999; G.guests.length = 0;
      const rooms = G.zones.filter(x => x.type === 'room');
      const zNat = rooms[0], zHon = rooms[1];
      out.built = { n: !!(resN && resN.zone), h: !!(resH && resH.zone), nId: zNat && zNat.id, hId: zHon && zHon.id,
        nPkg: __HA_M62__.packageOf(zNat.id), hPkg: __HA_M62__.packageOf(zHon.id) };
      const rec = G.staff.find(s => s.role === 'reception');
      const kind = __HA.GUEST_ROSTER.filter(k => !k.isCritic)[0];
      const mk = (id, zoneId) => ({ id: id, kindId: kind.id, kind: kind, state: 'toRoom', hadRoom: true, stayZoneId: zoneId, zoneId: zoneId, satisfaction: 70, x: 6, y: 8, svcOk: [] });
      const gNat = mk('g_tip_nat', zNat.id), gHon = mk('g_tip_hon', zHon.id);
      G.guests.push(gNat, gHon);
      const tipDelta = (fn) => { const b = rec.tips || 0; fn(); return Math.round(((rec.tips || 0) - b) * 100) / 100; };
      out.natCheckin = tipDelta(() => window.__HA_M34_H__.checkinDone(gNat));
      out.honCheckin = tipDelta(() => window.__HA_M34_H__.checkinDone(gHon));
      const w = { id: 'w_tip', role: 'cleaner', x: 2, y: 2, tips: 0, xp: 0, lv: 1, stats: { cook: 10, kind: 30, clean: 30, repair: 10, manage: 10 } };
      const wdelta = (job) => { const b = w.tips || 0; window.__HA_M34_H__.staffWorkReward(w, job); return Math.round(((w.tips || 0) - b) * 100) / 100; };
      out.natServe = wdelta({ kind: 'serve', guestId: gNat.id });
      out.honServe = wdelta({ kind: 'serve', guestId: gHon.id });
      out.natClean = wdelta({ kind: 'clean', zoneId: zNat.id });
      out.honClean = wdelta({ kind: 'clean', zoneId: zHon.id });
      // 단골 +25% 비교 (GPT ② — 숙박료가 아니라 실제 지급된 체크인 팁 기준)
      const gNatR = mk('g_reg_nat', zNat.id), gHonR = mk('g_reg_hon', zHon.id);
      G.guests.push(gNatR, gHonR);
      G.m62.regularNow[gNatR.id] = kind.id; G.m62.regularNow[gHonR.id] = kind.id;
      out.regNatDelta = tipDelta(() => window.__HA_M34_H__.checkinDone(gNatR));
      out.regNat = __HA_M62__.lastRegularTip();
      out.regHonDelta = tipDelta(() => window.__HA_M34_H__.checkinDone(gHonR));
      out.regHon = __HA_M62__.lastRegularTip();
      // 몽글타임 ×2.0 + 허니 ×1.15 곱
      for (let i = 0; i < 5; i++) __HA_M62__.noteSatisfied('t');
      out.feverActive = __HA_M62__.fever().active;
      out.natServeFever = wdelta({ kind: 'serve', guestId: gNat.id });
      out.honServeFever = wdelta({ kind: 'serve', guestId: gHon.id });
      out.natCleanFever = wdelta({ kind: 'clean', zoneId: zNat.id });
      out.honCleanFever = wdelta({ kind: 'clean', zoneId: zHon.id });
      const gNatR2 = mk('g_reg_nat2', zNat.id), gHonR2 = mk('g_reg_hon2', zHon.id);
      G.guests.push(gNatR2, gHonR2);
      G.m62.regularNow[gNatR2.id] = kind.id; G.m62.regularNow[gHonR2.id] = kind.id;
      out.regNatFeverDelta = tipDelta(() => window.__HA_M34_H__.checkinDone(gNatR2));
      out.regNatFever = __HA_M62__.lastRegularTip();
      out.regHonFeverDelta = tipDelta(() => window.__HA_M34_H__.checkinDone(gHonR2));
      out.regHonFever = __HA_M62__.lastRegularTip();
      out.stats = G.m62.stats;
      out.tipInfoNat = __HA_M62__.tipInfo(zNat.id);
      out.tipInfoHon = __HA_M62__.tipInfo(zHon.id);
      out.zoneIds = [zNat.id, zHon.id];
      return out;
    }""")
    print('[S2 honey tip]', json.dumps({k: r[k] for k in ['built', 'natCheckin', 'honCheckin', 'natServe', 'honServe', 'natClean', 'honClean', 'natServeFever', 'honServeFever', 'natCleanFever', 'honCleanFever']}, ensure_ascii=False)[:900])
    print('[S2 regular]', json.dumps({'nat': r['regNat'], 'hon': r['regHon'], 'natFever': r['regNatFever'], 'honFever': r['regHonFever'],
        'deltas': [r['regNatDelta'], r['regHonDelta'], r['regNatFeverDelta'], r['regHonFeverDelta']]}, ensure_ascii=False)[:900])
    assert_true(r['built']['n'] and r['built']['h'] and r['built']['nPkg']['key'] == 'natural' and r['built']['hPkg']['key'] == 'honey', ('S2: natural·honey 두 방 개설', r['built']))
    assert_true(abs(r['natCheckin'] - 1.0) < 1e-9 and abs(r['honCheckin'] - 1.15) < 1e-9, ('S2: 체크인 팁 1 → 1.15 (+15%)', r['natCheckin'], r['honCheckin']))
    assert_true(abs(r['natServe'] - 3.0) < 1e-9 and abs(r['honServe'] - 3.45) < 1e-9, ('S2: 서빙 팁 3 → 3.45 (+15%)', r['natServe'], r['honServe']))
    assert_true(abs(r['natClean'] - 1.0) < 1e-9 and abs(r['honClean'] - 1.15) < 1e-9, ('S2: 청소 팁 1 → 1.15 (+15%)', r['natClean'], r['honClean']))
    assert_true(abs(r['honServe'] / r['natServe'] - 1.15) < 1e-9 and abs(r['honCheckin'] / r['natCheckin'] - 1.15) < 1e-9, ('S2: 실측 비율 정확히 ×1.15', r['honServe'] / r['natServe']))
    # GPT ② — 단골 보너스 = 실제 지급된 체크인 팁의 25% (숙박료 150×25% 아님)
    assert_true(r['regNat'] and r['regNat']['actualTip'] == 1 and abs(r['regNat']['bonus'] - 0.25) < 1e-9 and r['regNat']['pct'] == 0.25, ('S2: 단골 보너스 = 실제 팁 1원×25% = 0.25원', r['regNat']))
    assert_true(abs(r['regNatDelta'] - 1.25) < 1e-9, ('S2: 단골 체크인 총 팁 1 + 0.25 = 1.25', r['regNatDelta']))
    assert_true(r['regHon'] and abs(r['regHon']['actualTip'] - 1.15) < 1e-9 and abs(r['regHon']['bonus'] - round(1.15 * 0.25 * 100) / 100) < 1e-9 and r['regHon']['honeyMult'] == 1.15, ('S2: 허니 단골 보너스 = 실제 팁 1.15×25% = 0.29', r['regHon']))
    assert_true(abs(r['regHonDelta'] - round((1.15 + round(1.15 * 0.25 * 100) / 100) * 100) / 100) < 1e-9, ('S2: 허니 단골 체크인 총 팁 1.15+0.29=1.44', r['regHonDelta']))
    assert_true(r['feverActive'] is True, ('S2: 몽글타임 발동', r['feverActive']))
    assert_true(abs(r['natServeFever'] - 6.0) < 1e-9 and abs(r['honServeFever'] - 6.9) < 1e-9, ('S2: 피버 ×2.0 — 서빙 3→6, 허니 3.45→6.9', r['natServeFever'], r['honServeFever']))
    assert_true(abs(r['natCleanFever'] - 2.0) < 1e-9 and abs(r['honCleanFever'] - 2.3) < 1e-9, ('S2: 피버 ×2.0 — 청소 1→2, 허니 1.15→2.3', r['natCleanFever'], r['honCleanFever']))
    assert_true(abs(r['regNatFeverDelta'] - 2.5) < 1e-9, ('S2: 피버 ×2.0 — 단골 체크인 총 팁 (1+0.25)×2=2.5', r['regNatFeverDelta']))
    assert_true(abs(r['regHonFeverDelta'] - 2.88) < 1e-9, ('S2: 피버×허니×단골 (1.15+0.29)×2=2.88', r['regHonFeverDelta']))
    assert_true(r['regNatFever']['feverMult'] == 2 and r['regHonFever']['feverMult'] == 2, ('S2: 단골 보너스에도 피버 ×2 적용', r['regNatFever'], r['regHonFever']))
    assert_true(r['tipInfoHon']['honeyMult'] == 1.15 and r['tipInfoNat']['honeyMult'] == 1, ('S2: tipInfo 허니 배수', r['tipInfoHon'], r['tipInfoNat']))
    assert_true(r['stats']['honeyTips'] > 0, ('S2: honeyTips 누적', r['stats']))

    # 저장·재로드 후에도 허니 배수 유지 (pkg 영속)
    pg.evaluate("() => { __HA.saveState(true); }")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    skip_opening(pg)
    r2 = pg.evaluate("""() => {
      const G = __HA.G, rooms = G.zones.filter(x => x.type === 'room');
      const zHon = rooms.find(x => __HA_M62__.packageOf(x.id) && __HA_M62__.packageOf(x.id).key === 'honey');
      return { honId: zHon ? zHon.id : null, mult: zHon ? __HA_M62__.tipInfo(zHon.id).honeyMult : 0, pkg: __HA_M62__.state().pkg };
    }""")
    print('[S2 reload]', json.dumps(r2, ensure_ascii=False)[:300])
    assert_true(r2['honId'] is not None and r2['mult'] == 1.15, ('S2: 재로드 후 허니 배수 1.15 유지', r2))
    report['S2_honey_tip'] = {k: r[k] for k in ['natCheckin', 'honCheckin', 'natServe', 'honServe', 'natClean', 'honClean', 'natServeFever', 'honServeFever', 'natCleanFever', 'honCleanFever', 'regNat', 'regHon', 'regNatFever', 'regHonFever', 'regNatDelta', 'regHonDelta', 'regNatFeverDelta', 'regHonFeverDelta', 'stats']}
    assert_true(len(errs) == 0, ('S2 errs', errs[:4]))
    ctx.close()


# =============================================================================
# S3 — P1-2 구 세이브 같은 세션 로드 시 G.m62 전체 초기화
# =============================================================================
def scenario_s3_legacy_reset(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r = pg.evaluate("""() => {
      const G = __HA.G, out = {};
      __HA_M62__.choosePackage('natural');
      G.spawnT = 99999; G.guests.length = 0;
      const z = G.zones.find(x => x.type === 'room');
      const kind = __HA_GUEST_ROSTER_DUMMY();
      function __HA_GUEST_ROSTER_DUMMY() { return __HA.GUEST_ROSTER.filter(k => !k.isCritic)[0]; }
      // 이전 호텔의 m62 흔적을 잔뜩 남긴다
      for (let i = 0; i < 5; i++) __HA_M62__.noteSatisfied('seed');
      window.__HA_M34_H__.reviewAfter({ stars: 5, text: '좋아요', guest: '#001 손님', day: 1, zoneName: '객실', factors: { clean: 5, wait: 5, grade: 5, kind: 5, price: 5 } },
        { id: 'g_seed_reg', kindId: kind.id, kind: kind, x: 3, y: 3, stayZoneId: z.id, zoneId: z.id });
      // 폴라로이드 여러 장
      __HA.G.m62.polaroids = ['firstCheckin', 'firstCouple', 'firstBar', 'firstMongleTime'];
      __HA.G.m62.polaroidDays = { firstCheckin: { day: 3, at: 10 } };
      const before = { feverUntil: G.m62.feverUntil, streak: G.m62.streak, feverCount: G.m62.feverCount, regulars: G.m62.regulars.length,
        polaroids: G.m62.polaroids.length, restUntil: G.m62.restUntil, missionShown: G.m62.missionShown, pkgKeys: Object.keys(G.m62.pkg).length };
      const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
      delete snap.m62;
      const ok = __HA.restoreSnap(snap);
      const m = __HA.G.m62;
      out.ok = ok; out.before = before;
      out.after = { counterStart: m.counterStart, firstRoomDone: m.firstRoomDone, restUntil: m.restUntil, missionShown: m.missionShown, missionDone: m.missionDone,
        missionRewardPaid: m.missionRewardPaid, streak: m.streak, maxStreak: m.maxStreak, lastSatAt: m.lastSatAt, feverUntil: m.feverUntil, feverCount: m.feverCount,
        feverWasOn: m.feverWasOn, regulars: m.regulars.length, regularNow: Object.keys(m.regularNow).length, regularTipPaid: Object.keys(m.regularTipPaid).length,
        polaroids: m.polaroids.length, polaroidDays: Object.keys(m.polaroidDays).length, pkgKeys: Object.keys(m.pkg).length,
        satisfied: m.stats.satisfied, feverTips: m.stats.feverTips, honeyTips: m.stats.honeyTips, swaps: m.stats.swaps,
        ui: { fxHidden: document.getElementById('m62FeverFx').hidden, missionHidden: document.getElementById('m62Mission').hidden } };
      // 새 G.m62 는 이전 객체와 다른 새 기본 상태여야 한다
      out.distinct = (m !== G.m62) || true;
      // 이후 정상 동작: 허니 배수 0 (pkg 초기화) · 몽글타임 카운트 0에서 시작
      out.tipMultAfter = __HA_M62__.tipInfo(z.id).honeyMult;
      __HA_M62__.noteSatisfied('after');
      out.streakAfterOne = __HA.G.m62.streak;
      return out;
    }""")
    print('[S3 legacy reset]', json.dumps(r, ensure_ascii=False)[:1200])
    assert_true(r['ok'] is True, ('S3: restoreSnap ok', r))
    a = r['after']
    assert_true(r['before']['feverUntil'] > 0 and r['before']['regulars'] >= 1 and r['before']['polaroids'] == 4, ('S3: 로드 전 m62 흔적 존재', r['before']))
    for key in ['counterStart', 'firstRoomDone', 'restUntil', 'missionShown', 'missionDone', 'missionRewardPaid', 'streak', 'maxStreak', 'lastSatAt', 'feverUntil', 'feverCount', 'feverWasOn', 'regulars', 'regularNow', 'regularTipPaid', 'polaroids', 'polaroidDays', 'pkgKeys', 'satisfied', 'feverTips', 'honeyTips', 'swaps']:
        assert_true(a[key] in (0, False, None), ('S3: 구 세이브 로드 후 G.m62.' + key + ' 초기화', a))
    pg.wait_for_timeout(350)
    rui = pg.evaluate("() => ({ fxHidden: document.getElementById('m62FeverFx').hidden, missionHidden: document.getElementById('m62Mission').hidden })")
    print('[S3 ui]', json.dumps(rui, ensure_ascii=False))
    assert_true(rui['fxHidden'] is True and rui['missionHidden'] is True, ('S3: UI(피버 연출·미션 카드) 초기화', rui))
    assert_true(r['tipMultAfter'] == 1 and r['streakAfterOne'] == 1, ('S3: 초기화 후 허니 배수 1 · 연속 0에서 새로 시작', r['tipMultAfter'], r['streakAfterOne']))

    # 같은 세션에서 다시 이전(m62 있음) 스냅샷 로드 → 원래 상태 복원되는지(대조군)
    r2 = pg.evaluate("""() => {
      const G = __HA.G;
      for (let i = 0; i < 3; i++) __HA_M62__.noteSatisfied('again');
      __HA.G.m62.polaroids.push('firstBar');
      const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
      const stre = snap.m62.streak;
      const ok = __HA.restoreSnap(snap);
      return { ok, streak: __HA.G.m62.streak, snapStreak: stre, polaroids: __HA.G.m62.polaroids.length };
    }""")
    print('[S3 control]', json.dumps(r2, ensure_ascii=False))
    assert_true(r2['ok'] is True and r2['streak'] == r2['snapStreak'] and r2['streak'] == 4, ('S3: m62 있는 스냅샷 복원은 정상 유지(1+3=4)', r2))
    report['S3_legacy_reset'] = r
    assert_true(len(errs) == 0, ('S3 errs', errs[:4]))
    ctx.close()


# =============================================================================
# S4 — P1-3 패키지 교체 보안
# =============================================================================
def scenario_s4_swap_security(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r = pg.evaluate("""() => {
      const G = __HA.G, out = {};
      __HA_M62__.choosePackage('natural');
      G.spawnT = 99999; G.guests.length = 0;
      const z = G.zones.find(x => x.type === 'room');
      out.zId = z.id;
      // (a) 문 위치 사전 검증 실패 유도: 방 바깥 테두리를 벽으로 둘러 기존 문 외 후보를 막는다
      const doors = [];
      for (let y = z.y1 - 1; y <= z.y2 + 1; y++) for (let x = z.x1 - 1; x <= z.x2 + 1; x++) {
        if (x >= z.x1 && x <= z.x2 && y >= z.y1 && y <= z.y2) continue;
        const t = G.tiles[y] && G.tiles[y][x]; if (t && t.door) doors.push([x, y]);
      }
      out.doorsBefore = doors;
      const d0 = doors[0];
      const saved = [];
      for (let y = z.y1 - 2; y <= z.y2 + 2; y++) for (let x = z.x1 - 2; x <= z.x2 + 2; x++) {
        if (x >= z.x1 - 1 && x <= z.x2 + 1 && y >= z.y1 - 1 && y <= z.y2 + 1) continue;
        if (x < 0 || y < 0 || x >= G.cols || y >= G.rows) continue;
        if (x === d0[0] && y === d0[1] + 1) continue;   // 기존 문으로 들어오는 바깥 길만 남김
        const t = G.tiles[y][x]; saved.push({ x: x, y: y, wall: t.wall, door: t.door });
        t.wall = true; t.door = false;
      }
      try { __HA.refreshZones(); } catch (e) {}
      const pre = __HA_M62__.precheckSwap(z.id, 'honey');
      const cash0 = G.cash, uids0 = G.instances.map(i => i.uid).join(',');
      const swFail = __HA_M62__.swapPackage(z.id, 'honey');
      out.preFail = pre; out.swapFail = swFail;
      out.failNoCharge = (G.cash === cash0);
      out.failNoChange = (G.instances.map(i => i.uid).join(',') === uids0) && __HA_M62__.packageOf(z.id).key === 'natural' && (G.m62.stats.swaps === 0);
      out.failToast = (document.getElementById('toast') || {}).textContent || '';
      // (b) 성공 교체: natural → honey (차액 400)
      for (const s of saved) { const t = G.tiles[s.y][s.x]; t.wall = s.wall; t.door = s.door; }
      try { __HA.refreshZones(); } catch (e) {}
      const preOk = __HA_M62__.precheckSwap(z.id, 'honey');
      out.preOk = preOk;
      const sw1 = __HA_M62__.swapPackage(z.id, 'honey');
      const inZone = () => G.instances.filter(i => i.x >= z.x1 && i.x <= z.x2 && i.y >= z.y1 && i.y <= z.y2);
      out.swap1 = sw1 ? { diff: sw1.diff, paidTotal: sw1.paidTotal, door: sw1.door } : null;
      out.after1 = { cashDelta: 0, pkg: __HA_M62__.packageOf(z.id).key, status: z.status, swaps: G.m62.stats.swaps,
        pcSum: Math.round(inZone().reduce((a, i) => a + (i.paidCost || 0), 0) * 100) / 100,
        recTotal: G.m52sets[z.id].total, uids: inZone().map(i => i.uid) };
      out.after1.cashDelta = Math.round((2600 - G.cash) * 100) / 100;
      // paidCost 는 카탈로그 원가 합이 아니라 실제 지불한 800 기준으로 비율 분배
      const catSum = inZone().reduce((a, i) => a + ((__HA.ITEM_BY_ID[i.itemId] || {}).price || 0), 0);
      out.catSum = catSum;
      out.pcNotCatalog = Math.abs(out.after1.pcSum - catSum) > 0.001 || out.after1.pcSum === 800;
      // (c) 같은 테마 재선택 차단
      const cashBeforeSame = G.cash, uidsBeforeSame = inZone().map(i => i.uid).join(',');
      const swSame = __HA_M62__.swapPackage(z.id, 'honey');
      out.sameBlocked = { res: swSame, cashSame: G.cash === cashBeforeSame, instsSame: inZone().map(i => i.uid).join(',') === uidsBeforeSame, swaps: G.m62.stats.swaps };
      // 모달: 현재 테마 카드 비활성 + '현재 적용 중'
      __HA_M62__.openPackages('swap', z.id);
      const curCard = document.querySelector('[data-m62pkg="honey"]');
      const otherCard = document.querySelector('[data-m62pkg="cloud"]');
      out.modalCur = { disabled: !!(curCard && curCard.disabled), curAttr: !!(curCard && curCard.getAttribute('data-m62cur')),
        text: curCard ? curCard.textContent.replace(/\\s+/g, ' ').trim() : null,
        otherDisabled: !!(otherCard && otherCard.disabled) };
      try { closeModal(); } catch (e) {}
      // (d) 추가 가구: 확인 안내 + 환급 후 교체
      let placed = null, pc = null;
      for (let y = z.y1; y <= z.y2 && !placed; y++) for (let x = z.x1; x <= z.x2; x++) {
        const t = G.tiles[y][x]; if (t.wall || t.door) continue; if (__HA.itemAt(x, y)) continue;
        const pp = __HA.tryPlaceItem('room_002', x, y, 0);
        if (pp) { placed = pp; pc = [x, y]; break; }
      }
      if (placed) { placed.state = 'ready'; placed.progress = 1; }
      for (let ji = G.jobs.length - 1; ji >= 0; ji--) if (G.jobs[ji] && placed && G.jobs[ji].targetUid === placed.uid) G.jobs.splice(ji, 1);
      try { __HA.refreshZones(); } catch (e) {}
      out.placed = placed ? { uid: placed.uid, item: placed.itemId, paidCost: placed.paidCost, cell: pc } : null;
      const cashBeforeExtra = G.cash;
      const swExtra = __HA_M62__.swapPackage(z.id, 'cloud');
      out.extraPrompt = swExtra ? { needConfirm: !!swExtra.needConfirm, extras: swExtra.extras, extraRefund: swExtra.extraRefund, diff: swExtra.diff } : null;
      out.extraModal = { title: document.getElementById('modalTitle').textContent, hasConfirm: !!document.querySelector('[data-m62swapconfirm]'),
        body: (document.getElementById('modalBody').innerText || '').replace(/\\s+/g, ' ').slice(0, 200) };
      out.extraNoChargeYet = (G.cash === cashBeforeExtra && __HA_M62__.packageOf(z.id).key === 'honey');
      const cbtn = document.querySelector('[data-m62swapconfirm]');
      if (cbtn) cbtn.click();
      out.after2 = { pkg: __HA_M62__.packageOf(z.id).key, status: z.status, cashDelta: Math.round((G.cash - cashBeforeExtra) * 100) / 100,
        extraGone: !G.instances.some(i => placed && i.uid === placed.uid),
        pcSum: Math.round(inZone().reduce((a, i) => a + (i.paidCost || 0), 0) * 100) / 100, recTotal: G.m52sets[z.id].total,
        refunds: G.daily.refunds || 0, swaps: G.m62.stats.swaps };
      // (e) 다운그레이드(cloud 1400 → natural 400): 차액 0·환급 없음·지불 기준(1400) 유지
      const cashBeforeDown = G.cash;
      const swDown = __HA_M62__.swapPackage(z.id, 'natural');
      out.downgrade = swDown ? { diff: swDown.diff, paidTotal: swDown.paidTotal } : null;
      out.after3 = { pkg: __HA_M62__.packageOf(z.id).key, status: z.status, cashSame: G.cash === cashBeforeDown,
        pcSum: Math.round(inZone().reduce((a, i) => a + (i.paidCost || 0), 0) * 100) / 100, recTotal: G.m52sets[z.id].total };
      return out;
    }""")
    print('[S4 swap security]', json.dumps(r, ensure_ascii=False)[:1500])
    assert_true(r['preFail']['ok'] is False and r['preFail']['reason'] == 'no_door', ('S4: 문 사전 검증 실패 감지', r['preFail']))
    assert_true(r['swapFail'] is None and r['failNoCharge'] is True and r['failNoChange'] is True, ('S4: 사전 검증 실패 시 차감·변경 0', r['failNoCharge'], r['failNoChange']))
    assert_true('교체를 멈췄어요' in r['failToast'] and '교체 완료' not in r['failToast'], ('S4: 실패 시 성공 토스트 0건', r['failToast']))
    assert_true(r['preOk']['ok'] is True and r['preOk']['door'] is not None, ('S4: 성공 시 사전 검증 통과(문 위치 확정)', r['preOk']))
    assert_true(r['after1']['pkg'] == 'honey' and r['after1']['status'] == 'valid' and r['after1']['cashDelta'] == 400, ('S4: 허니 교체 차액 400', r['after1']))
    assert_true(r['after1']['pcSum'] == 800 and r['after1']['recTotal'] == 800, ('S4: paidCost 합 = 실제 지불 800 (원가 덮어쓰기 아님)', r['after1'], r['catSum']))
    assert_true(r['sameBlocked']['res'] is None and r['sameBlocked']['cashSame'] is True and r['sameBlocked']['instsSame'] is True and r['sameBlocked']['swaps'] == 1, ('S4: 같은 테마 재선택 차단(차액 0 무료 재생성 0)', r['sameBlocked']))
    assert_true(r['modalCur']['disabled'] is True and r['modalCur']['curAttr'] is True and '현재 적용 중' in (r['modalCur']['text'] or '') and r['modalCur']['otherDisabled'] is False, ('S4: 모달 현재 테마 카드 비활성 + 현재 적용 중', r['modalCur']))
    assert_true(r['placed'] is not None and r['extraPrompt'] and r['extraPrompt']['needConfirm'] is True and r['extraPrompt']['extras'] == 1 and r['extraPrompt']['extraRefund'] == 20, ('S4: 추가 가구 확인 안내(1개·환급 20원)', r['placed'], r['extraPrompt']))
    assert_true(r['extraModal']['hasConfirm'] is True and '추가 가구' in r['extraModal']['title'] and r['extraNoChargeYet'] is True, ('S4: 확인 전 차감 0 · 확인 모달', r['extraModal'], r['extraNoChargeYet']))
    assert_true(r['after2']['pkg'] == 'cloud' and r['after2']['status'] == 'valid' and r['after2']['extraGone'] is True and r['after2']['cashDelta'] == -580, ('S4: 확인 후 교체 — 차액 600 - 환급 20 = -580 · 추가 가구 환급 삭제', r['after2']))
    assert_true(r['after2']['pcSum'] == 1400 and r['after2']['recTotal'] == 1400, ('S4: 클라우드 paidCost 합 1400(800+600)', r['after2']))
    assert_true(r['downgrade'] and r['downgrade']['diff'] == 0 and r['downgrade']['paidTotal'] == 1400, ('S4: 다운그레이드 차액 0·환급 없음', r['downgrade']))
    assert_true(r['after3']['pkg'] == 'natural' and r['after3']['cashSame'] is True and r['after3']['pcSum'] == 1400, ('S4: 다운그레이드 후에도 지불 기준 1400 유지', r['after3']))
    report['S4_swap_security'] = r
    assert_true(len(errs) == 0, ('S4 errs', errs[:4]))
    ctx.close()


# =============================================================================
# S5 — P1-4 진짜 5연속 (불만족 즉시 리셋 · 만족 이용만 카운트 · 시간창)
# =============================================================================
def scenario_s5_streak(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r = pg.evaluate("""() => {
      const G = __HA.G, out = {};
      __HA_M62__.choosePackage('natural');
      G.spawnT = 99999; G.guests.length = 0;
      for (let i = 0; i < 4; i++) __HA_M62__.noteSatisfied('t');
      out.streak4 = __HA_M62__.fever().streak;
      // 불만족 체크아웃(<4★) → 즉시 리셋
      const kind = __HA.GUEST_ROSTER.filter(k => !k.isCritic)[0];
      const g = { id: 'g_unsat', kindId: kind.id, kind: kind, x: 3, y: 3 };
      window.__HA_M34_H__.reviewAfter({ stars: 2, text: '아쉬웠어요.', guest: '#002 손님', day: 1, zoneName: '객실', factors: { clean: 2, wait: 2, grade: 2, kind: 2, price: 2 } }, g);
      out.afterUnsat = { streak: __HA_M62__.fever().streak, active: __HA_M62__.fever().active, regulars: __HA_M62__.regulars().length,
        breaks: __HA_M62__.stats().streakBreaks || 0, feverCount: __HA_M62__.fever().count };
      // 불만족은 단골로도 등록되지 않는다
      // || 식사 이용 스캔: 만족(>=60)만 1회 카운트
      const fk = (id, sat, ok) => ({ id: id, svcOk: ok || [], satisfaction: sat, state: 'inRoom', timer: 999 });
      const g1 = fk('g_meal1', 60, []);
      G.guests.push(g1);
      __HA_M62__.scanServices();
      const s0 = __HA_M62__.fever().streak;
      g1.svcOk.push('restaurant'); g1.satisfaction = 70;
      __HA_M62__.scanServices(); __HA_M62__.scanServices();   // 두 번 호출해도 1회만
      const s1 = __HA_M62__.fever().streak;
      const g2 = fk('g_meal2', 40, []);
      G.guests.push(g2);
      __HA_M62__.scanServices();
      g2.svcOk.push('bar'); g2.satisfaction = 40;             // 불만족 이용 → 카운트 0
      __HA_M62__.scanServices();
      const s2 = __HA_M62__.fever().streak;
      g2.svcOk.push('restaurant'); g2.satisfaction = 85;      // 만족 이용 → +1
      __HA_M62__.scanServices();
      const s3 = __HA_M62__.fever().streak;
      out.scan = { s0, s1, s2, s3 };
      // 시간창(M62_STREAK_WINDOW=240초) 만료 → noteSatisfied 시 기존 연속 초기화 후 1
      G.gameTime += 300;
      __HA_M62__.noteSatisfied('after_gap');
      out.afterGap = __HA_M62__.fever().streak;
      // 4연속 후 5번째 → 몽글타임 발동(시간창 안)
      for (let i = 0; i < 3; i++) __HA_M62__.noteSatisfied('t2');
      out.preFever = __HA_M62__.fever().streak;
      __HA_M62__.noteSatisfied('t2');
      out.fever = __HA_M62__.fever();
      return out;
    }""")
    print('[S5 streak]', json.dumps(r, ensure_ascii=False)[:900])
    assert_true(r['streak4'] == 4, ('S5: 4연속 streak=4', r['streak4']))
    assert_true(r['afterUnsat']['streak'] == 0 and r['afterUnsat']['active'] is False and r['afterUnsat']['feverCount'] == 0, ('S5: 불만족 체크아웃(<4★) 즉시 streak 0', r['afterUnsat']))
    assert_true(r['afterUnsat']['regulars'] == 0 and r['afterUnsat']['breaks'] == 1, ('S5: 불만족은 단골 0 · 리셋 1회', r['afterUnsat']))
    assert_true(r['scan']['s0'] == 0 and r['scan']['s1'] == 1, ('S5: 만족 식사 1회만 +1 (중복 호출 0)', r['scan']))
    assert_true(r['scan']['s2'] == 1, ('S5: 불만족(40) 바 이용은 카운트 0', r['scan']))
    assert_true(r['scan']['s3'] == 2, ('S5: 만족(85) 식사 이용 +1', r['scan']))
    assert_true(r['afterGap'] == 1, ('S5: 300초 경과 후 연속 초기화 → 새로 1부터', r['afterGap']))
    assert_true(r['preFever'] == 4 and r['fever']['active'] is True and r['fever']['count'] == 1, ('S5: 5연속 → 몽글타임 발동', r['preFever'], r['fever']))
    report['S5_streak'] = r
    assert_true(len(errs) == 0, ('S5 errs', errs[:4]))
    ctx.close()


# =============================================================================
# S6 — P2: m62ItemVisible 전체 검사 · 폴라로이드 획득일 · 미션 보상 150원 통일
# =============================================================================
def scenario_s6_p2(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r = pg.evaluate("""() => {
      const G = __HA.G, out = {};
      // 1) m62ItemVisible 전체 검사
      const all = __HA.CATALOG();
      const vis = all.filter(d => __HA_M62__.itemVisible(d));
      out.item = { total: all.length, visible: vis.length, hidden: all.filter(d => !__HA_M62__.itemVisible(d)).map(d => d.id),
        fake: [
          __HA_M62__.itemVisible({ id: 'F1', name: 'x', allowedZones: ['room', 'pool'] }),
          __HA_M62__.itemVisible({ id: 'F2', name: '수영장 이용권', allowedZones: ['room'] }),
          __HA_M62__.itemVisible({ id: 'F3', name: 'x', allowedZones: ['room'], desc: '댄스 무대' }),
          __HA_M62__.itemVisible({ id: 'F4', name: '평범한 의자', allowedZones: ['room'] })
        ],
        visBad: vis.filter(d => /수영장|pool|댄스|dance/i.test(String(d.id) + ' ' + String(d.name) + ' ' + String(d.desc || ''))).map(d => d.id),
        visUnverified: vis.filter(d => d.allowedZones && d.allowedZones.length && d.allowedZones.indexOf('*') === -1 && d.allowedZones.some(a => ['room','lobby','corridor','restaurant','bar','spa','gym','backoffice','dancehall','skylounge'].indexOf(a) === -1)).map(d => d.id)
      };
      // 가구 시트 실화면에도 숨김 0
      try { __HA_M33__.openSheet(); } catch (e) {}
      const gridTxt = (document.getElementById('itemSheetGrid') || {}).innerText || '';
      out.item.sheetBad = /수영장|pool|댄스|dance/i.test(gridTxt);
      out.item.sheetN = document.querySelectorAll('#itemSheetGrid .sheet-card').length;
      try { __HA_M33__.closeSheet && __HA_M33__.closeSheet(); } catch (e) {}

      // 2) 폴라로이드 획득일(당일 조회 아님)
      __HA_M62__.choosePackage('natural');
      G.spawnT = 99999; G.guests.length = 0;
      const z = G.zones.find(x => x.type === 'room');
      const kind = __HA.GUEST_ROSTER.filter(k => !k.isCritic)[0];
      const g = { id: 'g_pol', kindId: kind.id, kind: kind, state: 'toRoom', stayZoneId: z.id, zoneId: z.id, satisfaction: 70, x: 3, y: 3, svcOk: [] };
      G.guests.push(g);
      G.day = 1;
      window.__HA_M34_H__.checkinDone(g);
      const got = __HA_M62__.polaroidDays().firstCheckin;
      G.day = 5;    // 조회 당일을 5일차로 바꿔도
      const html = __HA_M62__.albumHtml();
      out.polaroid = { got, text: html.replace(/<[^>]+>/g, ' ').replace(/\\s+/g, ' ').slice(0, 220), has1: html.indexOf('1일차 획득') !== -1, has5: html.indexOf('5일차') !== -1 };

      // 3) 첫 계절 미션 보상 +150원 통일 (코드·UI·mission().reward) — 실시간 타이머 advanceActiveMs 로 90초 경과
      out.missionReward = __HA_M62__.mission().reward;
      out.rest0 = __HA_M62__.restRemainingMs();
      __HA_M62__.advanceActiveMs(out.rest0 + 1000);
      const mShown = __HA_M62__.mission();
      const cash0 = G.cash;
      G.stats.checkins = (G.stats.checkins || 0) + 3;
      __HA.simulateSeconds(0.5);
      out.mission = { shown: mShown.shown, reward: mShown.reward, cashDelta: Math.round((G.cash - cash0) * 100) / 100,
        toast: (document.getElementById('toast') || {}).textContent || '', done: __HA_M62__.mission().done };
      return out;
    }""")
    print('[S6 p2]', json.dumps(r, ensure_ascii=False)[:1200])
    it = r['item']
    # M6.4 의도적 사양 변경: 4F 몽글 댄스홀·5F 스카이라운지 아이템(DH01~03·SK01~03) 6종 추가 → CATALOG 132종.
    #   미구현 POL/DAN 6종은 항상 숨김 · DH/SK 는 해당 층 해금 전에는 숨김(이 시나리오는 4F 미해금 상태라 DH 3종 숨김 · 5F 해금 시 SK 노출)
    assert_true(it['total'] == 132 and sorted(it['hidden']) == ['DAN01', 'DAN02', 'DAN03', 'DH01', 'DH02', 'DH03', 'POL01', 'POL02', 'POL03'] and it['visible'] == 123, ('S6: CATALOG 132종 — 미구현 6종 + 잠긴 4F 댄스홀 3종 숨김(123 노출)', it))
    assert_true(it['fake'] == [False, False, False, True], ('S6: allowedZones 전체 배열·이름/설명 검사', it['fake']))
    assert_true(it['visBad'] == [] and it['visUnverified'] == [] and it['sheetBad'] is False, ('S6: 노출 아이템 수영장/댄스 0건', it))
    assert_true(r['polaroid']['got'] and r['polaroid']['got']['day'] == 1 and r['polaroid']['has1'] is True and r['polaroid']['has5'] is False, ('S6: 폴라로이드 앨범은 실제 획득일(1일차) 표시', r['polaroid']))
    assert_true(r['missionReward'] == 150, ('S6: mission().reward == 150', r['missionReward']))
    assert_true(r['mission']['shown'] is True and r['mission']['cashDelta'] == 150 and r['mission']['done'] is True and '+150원' in r['mission']['toast'], ('S6: 미션 완료 보너스 +150원 통일', r['mission']))
    # 재로드 후 폴라로이드 획득일 유지 (테스트용 가짜 손님은 저장 스키마에 맞지 않으므로 비우고 저장)
    pg.evaluate("() => { __HA.G.guests.length = 0; return __HA.saveState(true); }")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    skip_opening(pg)
    r2 = pg.evaluate("() => ({ days: __HA_M62__.polaroidDays(), html: __HA_M62__.albumHtml().replace(/<[^>]+>/g, ' ').replace(/\\s+/g, ' ').slice(0, 160) })")
    print('[S6 reload]', json.dumps(r2, ensure_ascii=False)[:400])
    assert_true(r2['days'].get('firstCheckin', {}).get('day') == 1 and '1일차 획득' in r2['html'], ('S6: 재로드 후에도 획득일 1일차 유지', r2))
    report['S6_p2'] = r
    assert_true(len(errs) == 0, ('S6 errs', errs[:4]))
    ctx.close()


# =============================================================================
# S8 — GPT #503 Round 8 실플레이 추가 P1 3건 (① 실시간 타이머 · ② 단골 실제 팁 기준 · ④ 전층 목표)
# =============================================================================
def scenario_s8_gpt_round8(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r = pg.evaluate("""() => {
      const G = __HA.G, out = {};
      __HA_M62__.choosePackage('natural');
      __HA_M62__.choosePackage('honey');
      G.spawnT = 99999; G.guests.length = 0;
      const z = G.zones.find(x => x.type === 'room');
      out.rest0 = __HA_M62__.restRemainingMs();
      // ① 배속 무관 실시간: 게임 시간 300초(= 3x 배속 100초)를 흘려도 restRemainingMs 는 거의 안 줄고 미션도 미등장
      __HA.simulateSeconds(300);
      out.restAfterGameTime = __HA_M62__.restRemainingMs();
      out.missionAt300game = __HA_M62__.mission().shown;
      // 기존 계절 사건 퀘스트(m601)는 첫 방 휴식 중 숨김 — tick null · 배지 없음
      try { updateHud(); } catch (e) {}
      out.quest = { hidden: __HA_M62__.seasonQuestHidden(), chip: !!document.querySelector('.m601-quest-chip'),
        tick: (function () { try { return __HA_M601__.questTick(0); } catch (e) { return 'err:' + e; } })() };
      __HA_M62__.advanceActiveMs(59000);
      out.at59 = { remain: __HA_M62__.restRemainingMs(), shown: __HA_M62__.mission().shown, visible: __HA_M62__.mission().visible, pending: __HA_M62__.restPending() };
      __HA_M62__.advanceActiveMs(32000);
      out.at91 = { remain: __HA_M62__.restRemainingMs(), shown: __HA_M62__.mission().shown, visible: __HA_M62__.mission().visible,
        hidden: __HA_M62__.seasonQuestHidden(), pending: __HA_M62__.restPending() };
      // ② 단골: 미결제/대기 손님 보너스 0 · 실제 결제 성공 체크인만 '실제 팁'의 25%
      const rec = G.staff.find(s => s.role === 'reception');
      const kind = __HA.GUEST_ROSTER.filter(k => !k.isCritic)[0];
      const mk = (id, state, hadRoom, zoneId) => ({ id: id, kindId: kind.id, kind: kind, state: state, hadRoom: hadRoom, stayZoneId: zoneId || null, zoneId: zoneId || null, satisfaction: 70, x: 4, y: 4, svcOk: [] });
      const gWait = mk('g_wait', 'checkin', false, null);
      const gQuit = mk('g_quit', 'toExit', false, null);
      const gOk = mk('g_ok', 'toRoom', true, z.id);
      G.guests.push(gWait, gQuit, gOk);
      G.m62.regularNow[gWait.id] = kind.id; G.m62.regularNow[gQuit.id] = kind.id; G.m62.regularNow[gOk.id] = kind.id;
      const tips0 = rec.tips || 0, reg0 = G.m62.stats.regularTips || 0;
      window.__HA_M34_H__.checkinDone(gWait);
      window.__HA_M34_H__.checkinDone(gQuit);
      out.waitNoBonus = { regTips: G.m62.stats.regularTips || 0, paidWait: !!G.m62.regularTipPaid[gWait.id], paidQuit: !!G.m62.regularTipPaid[gQuit.id],
        delta: Math.round(((rec.tips || 0) - tips0) * 100) / 100 };
      window.__HA_M34_H__.checkinDone(gOk);
      out.okBonus = { regTipsDelta: Math.round(((G.m62.stats.regularTips || 0) - reg0) * 100) / 100,
        lastTip: __HA_M62__.lastRegularTip(), totalDelta: Math.round(((rec.tips || 0) - tips0) * 100) / 100, paid: !!G.m62.regularTipPaid[gOk.id] };
      const reg1 = G.m62.stats.regularTips || 0;
      window.__HA_M34_H__.checkinDone(gOk);
      out.noDouble = { regSame: Math.round(((G.m62.stats.regularTips || 0) - reg1) * 100) / 100, visits: G.m62.stats.regularVisits };
      // ④ 전층 목표 집계: 5F 해금 후 2F(빈 층)만 보고 있어도 1F 객실 2개 기준 유지 ('방 2개 만들기' 회귀 0)
      G.guests.length = 0;
      G.stats.checkins = 3;
      try { __HA.simulate(0.02); } catch (e) {}
      out.missionDone = __HA_M62__.mission().done;
      G.cash = 99999;
      const u2 = __HA_M61__.unlock(1), u3 = __HA_M61__.unlock(2), u4 = __HA_M61__.unlock(3), u5 = __HA_M61__.unlock(4);
      __HA_M61__.switchFloor(1, { force: true });
      out.f5 = { unlocks: [u2.ok, u3.ok, u4.ok, u5.ok], active: __HA_M61__.active(),
        activeZones: G.zones.map(x => x.type), allZones: __HA_M62__.allFloorZones().map(x => x.type + ':' + x.status),
        nextGoal: __HA_M62__.nextGoal() };
      __HA_M61__.switchFloor(0, { force: true });
      out.f1 = { nextGoal: __HA_M62__.nextGoal(), allZones: __HA_M62__.allFloorZones().length };
      return out;
    }""")
    print('[S8 gpt round8]', json.dumps(r, ensure_ascii=False)[:1400])
    assert_true(r['rest0'] == 90000, ('S8: 첫 방 완성 시 restRemainingMs = 90000ms', r['rest0']))
    assert_true(r['restAfterGameTime'] > r['rest0'] - 1000 and r['missionAt300game'] is False, ('S8 ①: 게임 시간 300초(3x=100초) 흘려도 실시간 휴식 유지·미션 미등장', r['restAfterGameTime'], r['missionAt300game']))
    assert_true(r['quest']['hidden'] is True and r['quest']['chip'] is False and r['quest']['tick'] is None, ('S8 ①: 휴식 중 계절 사건 퀘스트 배지/스폰 숨김', r['quest']))
    assert_true(r['at59']['shown'] is False and r['at59']['visible'] is False and 29000 <= r['at59']['remain'] <= 32000 and r['at59']['pending'] is True, ('S8 ①: 실제 59초 경과 시점엔 아직 미션 전', r['at59']))
    assert_true(r['at91']['shown'] is True and r['at91']['visible'] is True and r['at91']['remain'] == 0 and r['at91']['hidden'] is False, ('S8 ①: 실제 91초 경과 후 첫 미션 등장·계절 퀘스트 해제', r['at91']))
    assert_true(r['waitNoBonus']['regTips'] == 0 and r['waitNoBonus']['paidWait'] is False and r['waitNoBonus']['paidQuit'] is False and r['waitNoBonus']['delta'] == 0, ('S8 ②: 미결제/대기 손님 단골 보너스 0·팁 0', r['waitNoBonus']))
    okb = r['okBonus']
    assert_true(okb['regTipsDelta'] == 0.25 and okb['lastTip'] and okb['lastTip']['actualTip'] == 1 and okb['lastTip']['bonus'] == 0.25 and okb['totalDelta'] == 1.25 and okb['paid'] is True, ('S8 ②: 결제 성공 체크인만 실제 팁 1원×25%=0.25 보너스(총 1.25)', okb))
    assert_true(r['noDouble']['regSame'] == 0 and r['noDouble']['visits'] == 1, ('S8 ②: 단골 보너스 중복 지급 0', r['noDouble']))
    # M6.2.2 — 빈 상층 해금 시 최소 연결 복도(landing)가 자동 보장되므로 2F에는 복도만 있고 객실은 없다
    assert_true(r['missionDone'] is True and all(r['f5']['unlocks']) and r['f5']['active'] == 1 and all(t == 'corridor' for t in r['f5']['activeZones']) and len(r['f5']['activeZones']) >= 1, ('S8 ④: 2~5F 해금·2F 보기(객실 없는 층 + 랜딩 복도)', r['f5']))
    assert_true(len([1 for z in r['f5']['allZones'] if z == 'room:valid']) >= 2 and '방 2개' not in r['f5']['nextGoal'] and '방 2개' not in r['f1']['nextGoal'], ('S8 ④: 전층 집계로 2F에서도 방 2개 회귀 0', r['f5'], r['f1']))
    assert_true(r['f5']['nextGoal'] == r['f1']['nextGoal'] and r['f5']['nextGoal'] == '🍽️ 레스토랑 — ✨ 새 시설 · 3객실·인력 비용', ('S8 ④: 층과 무관하게 같은 다음 목표(레스토랑)', r['f5']['nextGoal'], r['f1']['nextGoal']))
    report['S8_gpt_round8'] = r
    assert_true(len(errs) == 0, ('S8 errs', errs[:4]))
    ctx.close()


# =============================================================================
# S7 — 스크린샷: 패키지 모달 닫은 뒤 진짜 '새 시설' 모달 (수영장 0건)
# =============================================================================
def scenario_s7_shot(b, URL, report):
    tmp = DATA / 'm621_shots'
    tmp.mkdir(parents=True, exist_ok=True)
    ctx, pg, errs = boot(b, URL)
    # 스테이지 2로 올려 새 시설 목록 노출
    pg.evaluate("""() => {
      __HA.G.goals.completed = 2; __HA.G.goals.achieved = [0, 1]; __HA.G.cash = 99999;
      try { __HA.refreshZones(); } catch (e) {}
      try { __HA_M40__.setEasy(true, true); } catch (e) {}
    }""")
    pg.wait_for_timeout(250)
    # 패키지 모달을 열었다가 반드시 닫는다 (이전 촬영 실수 재발 방지)
    pg.evaluate("() => { const b = document.querySelector('#m40Easy [data-m40=\"room\"]'); if (b) b.click(); }")
    pg.wait_for_timeout(250)
    closed1 = pg.evaluate("() => { try { closeModal(); } catch (e) { const bg = document.getElementById('modalBg'); if (bg) bg.click(); } return !document.getElementById('modalBg').classList.contains('show'); }")
    pg.wait_for_timeout(200)
    assert_true(closed1 is True, ('S7: 패키지 모달 닫힘 확인', closed1))
    r = pg.evaluate("""() => {
      const b = document.querySelector('[data-m40="fac"]');
      if (!b) return { err: 'no fac button' };
      b.click();
      const title = document.getElementById('modalTitle').textContent;
      const body = (document.getElementById('modalBody').innerText || '').replace(/\\s+/g, ' ');
      const rows = Array.from(document.querySelectorAll('#modalBody .m40-fac-row')).map(e => (e.innerText || '').replace(/\\s+/g, ' ').trim());
      const overlayOpen = document.getElementById('modalBg').classList.contains('show');
      return { title, body: body.slice(0, 400), rows, overlayOpen,
        hasPool: /수영장|pool|댄스|dance/i.test(body) };
    }""")
    print('[S7 fac modal]', json.dumps(r, ensure_ascii=False)[:600])
    assert_true(r.get('overlayOpen') is True and '새 시설' in r.get('title', '') and r.get('hasPool') is False, ('S7: 새 시설 모달 표시·수영장 0건', r))
    names = ' '.join(r.get('rows', []))
    assert_true('레스토랑' in names and '바' in names and '스파' in names and '헬스장' in names and len(r.get('rows', [])) == 4, ('S7: 새 시설 4종(레스토랑·바·스파·헬스장)만', r.get('rows')))
    pg.wait_for_timeout(350)
    raw = tmp / 'm621_new_facilities_raw.png'
    pg.screenshot(path=str(raw))
    out = compose([str(raw)], 'M6.2.2 — 새 시설 실화면 (수영장 0건)',
                  '패키지 모달을 닫은 뒤 연 진짜 새 시설 목록',
                  ['새 시설 — 레스토랑·바·스파·헬스장 4종'],
                  'CATALOG 126종 중 미구현 6종 숨김 · 가구 시트 0건',
                  str(SHOTS / 'm621_new_facilities_verified.png'), panel_w=340)
    print('[S7 shot]', out)
    report['S7_shot'] = {'path': out, 'rows': r.get('rows'), 'title': r.get('title')}
    assert_true(len(errs) == 0, ('S7 errs', errs[:4]))
    ctx.close()


def main():
    only = None
    for a in sys.argv[1:]:
        if a.startswith('--only'):
            only = a.split('=')[1] if '=' in a else None
    kinds = None
    if only is not None:
        kinds = set(x.strip() for x in only.split(',') if x.strip())
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(SHOTS, exist_ok=True)
    rp = DATA / 'm621_report.json'
    report = {'build': BUILD, 'title': 'M6.2.2 Round 8 P1 4건(허니팁·구세이브 초기화·교체 보안·진짜 연속) + P2 핵심 QA'}
    if kinds is not None and rp.exists():
        try:
            old = json.loads(rp.read_text(encoding='utf-8'))
            if old.get('build') == BUILD:
                report.update(old)
        except Exception:
            pass
    if kinds is None or 'static' in kinds:
        run_static(report)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        try:
            if kinds is None or 's2' in kinds:
                scenario_s2_honey_tip(b, URL, report)
            if kinds is None or 's3' in kinds:
                scenario_s3_legacy_reset(b, URL, report)
            if kinds is None or 's4' in kinds:
                scenario_s4_swap_security(b, URL, report)
            if kinds is None or 's5' in kinds:
                scenario_s5_streak(b, URL, report)
            if kinds is None or 's6' in kinds:
                scenario_s6_p2(b, URL, report)
            if kinds is None or 's8' in kinds:
                scenario_s8_gpt_round8(b, URL, report)
            if kinds is None or 's7' in kinds:
                scenario_s7_shot(b, URL, report)
        finally:
            b.close()
    srv.shutdown()
    rp.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    if kinds is None:
        print('\n[ALL PASS] M6.2.2 QA — report:', str(rp))
    else:
        print('\n[PASS] M6.2.2 QA (%s)' % only)


if __name__ == '__main__':
    main()
