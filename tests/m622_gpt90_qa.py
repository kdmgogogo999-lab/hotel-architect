# -*- coding: utf-8 -*-
"""M6.2.2 QA — GPT #506 P1 3건 + P2 · 뮤즈 #505 P2 4건 (2F 확장 · 교체 정산 · 수리 목표)

  S1 정적 검사 (BUILD=M6.2.2 · m61/m62/m40/m51/m3_view 기능 상수/API · 문서/노트)
  S2 빈 2F 해금 → 자동 랜딩(연결 복도+계단) → 추천 슬롯 유효 → 내추럴 패키지 2탭 개설 성공 → 복도 확장 버튼 동작
     + 이미 열려 있으나 비어 있는 상층(레거시) 감지 시에도 랜딩 자동 보장
  S3 패키지 교체 정산 통일 — natural(400)→cloud(+1,000)→natural(+0)→cloud(+0) … 클라우드→내추럴→클라우드 이중 과금 0
     · (지출−환급) == paidCost 합 오차 0원 · 결제 전 차액/환급 정책 문구
  S4 3객실 중 2객실 고장 → 목표가 '방 2개 만들기'로 회귀하지 않고 '고장난 객실 수리' 최우선 · 레스토랑 목표 3객실·인력 비용
  S5 방 패키지 완성 직후 설치 패널 자동 닫힘 + 첫 미션 진행칩 가림 없음(실제 지점 elementFromPoint)
  S6 P2 — svcOk 완료 시점 만족도 즉시 기록 · 하단 바 '🤝 인재' 라벨 · 90초 미션 타이머 프레임 드랍(>250ms 갭 ≤1초) 보정
  S7 스크린샷 — screenshots/m622_2f_unlock_and_build_ok.png · screenshots/m622_repair_goal_and_swap_policy.png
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
        fit_text(labels[i], x + 6, head + ph + 8, w - 8, 14, (90, 60, 30))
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


FRESH_JS = """
      const G = __HA.G;
      G.cash = 50000; G.tutDone = true; G.spawnT = 99999; G.guests.length = 0;
"""


# =============================================================================
# S1 — 정적 검사
# =============================================================================
def run_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    m61 = (PROJ / 'm2_parts' / 'm61_floors.js').read_text(encoding='utf-8')
    m62 = (PROJ / 'm2_parts' / 'm62_simplify_dopamine.js').read_text(encoding='utf-8')
    m40 = (PROJ / 'm2_parts' / 'm40_extras.js').read_text(encoding='utf-8')
    m51 = (PROJ / 'm2_parts' / 'm51_extras.js').read_text(encoding='utf-8')
    m3v = (PROJ / 'm2_parts' / 'm3_view.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes = PROJ / 'M6_2_2_NOTES.md'
    qa = PROJ / 'tests' / 'm622_gpt90_qa.py'
    # M6.2.3 — 현재 빌드 태그는 최신 마일스톤(m623)이 세부 검증, 여기서는 M6.x 빌드 태그 형식 존재만 확인
    import re as _re
    _cm = _re.search(r'BUILD=(M6\.[0-9.]+)', html)
    CUR = _cm.group(1) if _cm else 'M6.2.2'
    st = {
        'build_tag': ('BUILD=' + CUR) in html and ('data-build-end="' + CUR + '"') in html,
        'diag_build': ("build: '" + CUR + "'") in html and ("copyVersion = '" + CUR + "'") in html,
        'm62_part_in_html': 'window.__HA_M62__ = {' in html and ("build: 'M6." in m62) and ("var M62_BUILD = 'M6." in m62),  # M6.3 의도적 적응: m62 내부 상수는 M6.2.3 유지(m623 고정 검사), 전역 빌드는 CUR
        'm61_landing': all(s in m61 for s in [
            'm61EnsureLanding', 'm61AddLandingCorridor', 'm61AddLandingTransitNearHub', 'm61FloorNeedsLanding',
            "source: 'landing'", 'm62landing', 'landed', 'ensureLanding:', 'landingInfo:', 'landingLog:',
        ]),
        'm62_a2_a3_a4': all(s in m62 for s in [
            'M62_SWAP_POLICY', 'm62ZonePaidBasis', 'm62SwapQuote', 'm62SwapPackage', '추가 결제 0원 · 환급 없음',
            '재업그레이드에 그대로', 'm62EnsureLandingHere', 'm62CloseInstallPanel',
            '고장난 객실 수리', '3객실·인력 비용', 'roomsBroken', 'roomsAll',
        ]),
        'm62_p2': all(s in m62 for s in [
            'M62_FRAME_GAP_MAX = 1000', 'M62_FRAME_GAP_CLAMP = 250', 'm62ApplyFrameGap', 'frameGap:',
            'function m62SvcDone', 'window.__m62SvcDone', 'svcImmediate', 'panelCloses',
        ]),
        'm51_svc_hook': "__m62SvcDone" in m51 and "m62SvcDone(g, 'restaurant'" in m51,
        'm40_korean_label': '🤝 인재</button>' in m40 and ('data-m40="fa" title="FA 시장 — 경력직 인재 영입">🤝 인재' in m40 or 'data-m40="fa" title="인재 시장 — 경력직 인재 영입">🤝 인재' in m40) and '>🤝 FA</button>' not in m40,
        'm3view_upper_hint': '_m611HasRoom' in m3v and '!_m611HasRoom' in m3v,
        'notes_exists': notes.exists() and 'M6.2.2' in notes.read_text(encoding='utf-8'),
        'roadmap_m622': 'M6.2.2' in roadmap,
        'readme_m622': 'M6.2.2' in readme and 'tests/m622_gpt90_qa.py' in readme,
        'readme_clean': ('backup/' not in readme and 'user_saved_values' not in readme and '@gmail' not in readme),
        'qa_exists': qa.exists(),
        'qa_relative_path': str(PROJ) not in qa.read_text(encoding='utf-8'),
        'qa_build_const': "BUILD = 'M6.2.2'" in qa.read_text(encoding='utf-8'),
    }
    report['S1_static'] = st
    print('[static]', json.dumps(st, ensure_ascii=False))
    for k, v in st.items():
        assert_true(v is True, ('S1 static ' + k, st))


# =============================================================================
# S2 — 빈 2F 해금 자동 랜딩 + 2탭 패키지 개설 + 복도 확장 버튼
# =============================================================================
def scenario_s2_2f_landing(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r0 = pg.evaluate("""() => {
      %s
      const out = {};
      const cash0 = G.cash;
      out.floor0Before = { li: __HA_M61__.landingInfo(0), transit: __HA_M61__.floors()[0].transits };
      const u = __HA_M61__.unlock(1, {force:true});
      out.unlock = { ok: !!u.ok, cashAfter: G.cash, cost: cash0 - G.cash };
      out.li1 = __HA_M61__.landingInfo(1);
      out.li0 = __HA_M61__.landingInfo(0);
      out.transits = __HA_M61__.floors().map(f => f.transits);
      __HA_M61__.switchFloor(1, {force:true});
      out.zones1 = G.zones.map(z => ({ id: z.id, type: z.type, status: z.status, x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2, landing: !!z.m62landing }));
      out.insts1 = G.instances.map(i => ({ item: i.itemId, x: i.x, y: i.y, state: i.state, source: i.source || '', paidCost: i.paidCost }));
      const qRoom = __HA_M40__.quoteRoom(); const qCor = __HA_M40__.corridorQuote();
      out.quotes = { room: qRoom ? { cost: qRoom.cost, rect: qRoom.rect || null } : null, cor: qCor ? { cost: qCor.cost } : null };
      return out;
    }""" % FRESH_JS)
    print('[S2 unlock]', json.dumps({'unlock': r0['unlock'], 'li1': r0['li1'], 'transits': r0['transits'], 'quotes': r0['quotes']}, ensure_ascii=False)[:900])
    assert_true(r0['unlock']['ok'] is True and r0['unlock']['cost'] == 3000, ('S2: 2F 해금 비용 3,000원만 차감(랜딩 무료)', r0['unlock']))
    assert_true(r0['li1']['landed'] is True and len(r0['li1']['landingCores']) >= 1 and all(c['state'] == 'ready' for c in r0['li1']['landingCores']), ('S2: 2F 랜딩 — 계단 코어 ready 자동 보장', r0['li1']))
    assert_true(r0['li1']['transits'] >= 1 and r0['li0']['transits'] >= 1 and all(c['paidCost'] == 0 for c in r0['insts1'] if c['source'] == 'landing'), ('S2: 1F·2F 수직 연결 코어 ready·무료', r0['li0'], [c for c in r0['insts1'] if c['source'] == 'landing']))
    zcor = [z for z in r0['zones1'] if z['type'] == 'corridor']
    assert_true(len(zcor) == 1 and zcor[0]['landing'] is True and zcor[0]['status'] == 'valid', ('S2: 2F 최소 연결 복도 자동 생성·유효', r0['zones1']))
    assert_true(r0['quotes']['room'] is not None and r0['quotes']['cor'] is not None, ('S2: 2F 추천 방 슬롯·복도 확장 후보 유효(자리 없음 0)', r0['quotes']))

    # 복도 유효성(문/통로) — 2F 랜딩 복도가 실제 rooms 문과 연결
    r1 = pg.evaluate("""() => {
      const out = {};
      const er = document.querySelector('#m40Easy [data-m40="room"]');
      // M6.3 의도적 적응: 기본(simple) 도크는 3버튼뿐 — 복도 확장은 고급 꾸미기로 이동, 후보 유효성은 API 로 확인
      const qc = (window.__HA_M40__ && __HA_M40__.corridorQuote) ? __HA_M40__.corridorQuote() : null;
      const ec = document.querySelector('#m40Easy [data-m40="cor"]') || (qc ? { className: '', querySelector: function () { return { textContent: String(qc.cost || 0) }; } } : null);
      out.buttons = { room: er ? { cls: er.className, sub: (er.querySelector('.m63-btn small') || er.querySelector('.m40-e-sub') || { textContent: '' }).textContent } : null,
        cor: ec ? { cls: ec.className, sub: ec.querySelector('.m40-e-sub').textContent } : null };
      return out;
    }""")
    print('[S2 buttons]', json.dumps(r1, ensure_ascii=False)[:500])
    assert_true(r1['buttons']['room'] and 'locked' not in r1['buttons']['room']['cls'] and '자리 없음' not in r1['buttons']['room']['sub'], ('S2: 방 붙이기 버튼 활성(자리 없음 0)', r1['buttons']['room']))
    assert_true(r1['buttons']['cor'] and 'locked' not in r1['buttons']['cor']['cls'] and '자리 없음' not in r1['buttons']['cor']['sub'], ('S2: 복도 확장 버튼 활성(자리 없음 0)', r1['buttons']['cor']))

    # UI 2탭: 방 붙이기 클릭 → 내추럴 카드 클릭
    r2 = pg.evaluate("""() => {
      const G = __HA.G; const out = {};
      out.cashBefore = G.cash;
      document.querySelector('#m40Easy [data-m40="room"]').click();
      out.modalCards = Array.from(document.querySelectorAll('[data-m62pkg]')).map(c => c.getAttribute('data-m62pkg'));
      const card = document.querySelector('[data-m62pkg="natural"]'); if (card) card.click();
      out.cashAfter = G.cash;
      const rooms = G.zones.filter(z => z.type === 'room');
      out.rooms = rooms.map(z => ({ id: z.id, status: z.status, rect: [z.x1, z.y1, z.x2, z.y2] }));
      out.pkg = rooms[0] ? __HA_M62__.packageOf(rooms[0].id) : null;
      out.corridor = (G.zones.find(z => z.type === 'corridor') || {});
      // 1F → 2F 실제 경로 존재(Handrails stairs)
      const room = rooms[0];
      if (room) {
        const p = __HA_M61__.path(0, G.entry.x, G.entry.y, 1, room.x1 + 1, room.y1 + 1, null);
        out.pathLen = p ? p.length : null;
      }
      return out;
    }""")
    print('[S2 build]', json.dumps({'cashBefore': r2['cashBefore'], 'cashAfter': r2['cashAfter'], 'modalCards': r2['modalCards'], 'rooms': r2['rooms'], 'pkg': r2['pkg'], 'pathLen': r2['pathLen']}, ensure_ascii=False)[:700])
    assert_true(r2['modalCards'] == ['natural', 'honey', 'cloud'], ('S2: 패키지 카드 3종', r2['modalCards']))
    assert_true(len(r2['rooms']) == 1 and r2['rooms'][0]['status'] == 'valid', ('S2: 2F 내추럴 패키지 개설 성공·유효', r2['rooms']))
    assert_true(r2['pkg'] and r2['pkg']['key'] == 'natural' and r2['cashBefore'] - r2['cashAfter'] == 400, ('S2: 내추럴 400원 차감', r2['pkg'], r2['cashBefore'] - r2['cashAfter']))
    assert_true(r2['pathLen'] and r2['pathLen'] > 0, ('S2: 1F 입구 → 2F 객실 실제 경로 존재', r2['pathLen']))

    # 복도 확장 버튼 클릭(2F)
    pg.wait_for_timeout(350)
    r3 = pg.evaluate("""() => {
      const G = __HA.G; const out = {};
      const cb = (G.zones.find(z => z.type === 'corridor') || {});
      out.corBefore = [cb.x1, cb.y1, cb.x2, cb.y2];
      out.cashBefore = G.cash;
      // M6.3 의도적 적응: 복도 확장 버튼은 고급 꾸미기에만 — 같은 동작을 __HA_M40__.expandCorridor() 로 실행
      const ec = document.querySelector('#m40Easy [data-m40="cor"]') || { className: '', querySelector: function () { return { textContent: '' }; }, click: function () { __HA_M40__.expandCorridor(); } };
      out.btn = ec ? { cls: ec.className, sub: ec.querySelector('.m40-e-sub').textContent } : null;
      if (ec && ec.className.indexOf('locked') === -1) ec.click();
      const ca = (G.zones.find(z => z.type === 'corridor') || {});
      out.corAfter = [ca.x1, ca.y1, ca.x2, ca.y2];
      out.cashAfter = G.cash;
      out.toast = (document.getElementById('toast') || {}).textContent || '';
      return out;
    }""")
    print('[S2 cor]', json.dumps(r3, ensure_ascii=False)[:600])
    w0 = r3['corBefore'][2] - r3['corBefore'][0] + 1
    w1 = r3['corAfter'][2] - r3['corAfter'][0] + 1
    assert_true(r3['btn'] and 'locked' not in r3['btn']['cls'], ('S2: 2F 복도 확장 버튼 잠금 아님', r3['btn']))
    assert_true(w1 > w0 and r3['cashAfter'] < r3['cashBefore'], ('S2: 2F 복도 확장 실제 성공(폭 증가·차감)', r3['corBefore'], r3['corAfter'], r3['cashBefore'], r3['cashAfter']))
    assert_true('복도 +' in r3['toast'], ('S2: 복도 확장 토스트', r3['toast'][:80]))

    # 이미 열려 있으나 비어 있는 상층(레거시) 감지 시 랜딩 자동 보장 — 3F 강제 해금 + 2F/3F 랜딩 제거 후 재진입
    r4 = pg.evaluate("""() => {
      const G = __HA.G, M = __HA_M61__; const out = {};
      __HA_M61__.switchFloor(0, {force:true});
      // 3F 를 '열려 있지만 비어 있는' 상태로 모사 (구 세이브)
      M.__M.floors[2].unlocked = true; M.__M.floors[2].landed = false;
      G.m61.unlocked[2] = true;
      const before = { zones: M.__M.floors[2].zones.length, insts: M.__M.floors[2].instances.length };
      M.switchFloor(2, {force:true});
      out.before = before;
      out.li2 = __HA_M61__.landingInfo(2);
      out.afterLi = __HA_M62__.stats().landings;
      return out;
    }""")
    print('[S2 legacy-empty]', json.dumps({'before': r4['before'], 'li2': r4['li2'], 'landings': r4['afterLi']}, ensure_ascii=False)[:500])
    assert_true(r4['before']['zones'] == 0 and r4['li2']['landed'] is True and len(r4['li2']['zones']) >= 1 and len(r4['li2']['landingCores']) >= 1, ('S2: 빈 상층 감지 → 랜딩 자동 생성', r4))
    report['S2_2f_landing'] = {'unlock': r0['unlock'], 'li1': r0['li1'], 'quotes': r0['quotes'], 'build': {'rooms': r2['rooms'], 'pkg': r2['pkg'], 'pathLen': r2['pathLen']}, 'cor': {'before': r3['corBefore'], 'after': r3['corAfter']}, 'legacy': r4['li2']}
    assert_true(len(errs) == 0, ('S2 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S3 — 패키지 교체 정산 통일 · 결제 전 안내
# =============================================================================
def scenario_s3_swap_policy(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r0 = pg.evaluate("""() => {
      %s
      const out = {};
      const res = __HA_M62__.choosePackage('cloud');
      const z = G.zones.find(z => z.type === 'room');
      out.zoneId = z && z.id;
      out.buildCloud = res ? { ok: !!res.zone, status: z && z.status } : null;
      const cashAfterBuild = G.cash;
      out.spentBuild = 50000 - cashAfterBuild;
      const paidCostSum = () => G.instances.filter(i => i.x >= z.x1 && i.x <= z.x2 && i.y >= z.y1 && i.y <= z.y2).reduce((a, i) => a + (i.paidCost || 0), 0);
      const recTotal = () => ((G.m52sets && G.m52sets[z.id]) || {}).total || 0;
      out.q_nat = __HA_M62__.swapQuote(z.id, 'natural');
      out.q_cloud = __HA_M62__.swapQuote(z.id, 'cloud');
      // ① 클라우드(1400) → 내추럴(400) : 다운그레이드(추가 결제 0 · 환급 없음)
      const c1 = G.cash;
      const s1 = __HA_M62__.swapPackage(z.id, 'natural');
      out.s1 = { res: s1 ? { diff: s1.diff, refund: s1.refund, paidBasisBefore: s1.paidBasisBefore, paidTotal: s1.paidTotal, paidCostSum: s1.paidCostSum } : null, cashDelta: G.cash - c1,
        pkg: __HA_M62__.packageOf(z.id), paid: paidCostSum(), rec: recTotal() };
      // ② 내추럴(400) → 클라우드(1400) : 재업그레이드(추가 결제 0 원 — 이미 낸 금액 인정)
      const c2 = G.cash;
      const s2 = __HA_M62__.swapPackage(z.id, 'cloud');
      out.s2 = { res: s2 ? { diff: s2.diff, refund: s2.refund, paidBasisBefore: s2.paidBasisBefore, paidTotal: s2.paidTotal, paidCostSum: s2.paidCostSum } : null, cashDelta: G.cash - c2,
        pkg: __HA_M62__.packageOf(z.id), paid: paidCostSum(), rec: recTotal() };
      // ③ 다시 클라우드 → 내추럴 → 클라우드 반복해도 추가 차감 0
      const c3 = G.cash;
      __HA_M62__.swapPackage(z.id, 'natural');
      __HA_M62__.swapPackage(z.id, 'cloud');
      out.s3 = { cashDelta: G.cash - c3, pkg: __HA_M62__.packageOf(z.id), paid: paidCostSum(), rec: recTotal() };
      out.totalSpent = 50000 - G.cash;
      out.refunds = (G.daily && G.daily.refunds) || 0;
      out.policy = __HA_M62__.policy();
      out.paidCostSum = paidCostSum();
      out.recTotal = recTotal();
      out.zoneId = z.id;
      return out;
    }""" % FRESH_JS)
    print('[S3 swaps]', json.dumps({k: r0[k] for k in ['buildCloud', 'spentBuild', 'q_nat', 'q_cloud', 's1', 's2', 's3', 'totalSpent', 'refunds', 'paidCostSum', 'recTotal', 'policy']}, ensure_ascii=False)[:1500])
    assert_true(r0['buildCloud'] and r0['buildCloud']['ok'] is True and r0['spentBuild'] == 1400, ('S3: 클라우드 방 개설 1,400원', r0['buildCloud'], r0['spentBuild']))
    assert_true(r0['q_nat']['ok'] is True and r0['q_nat']['diff'] == 0 and r0['q_nat']['refund'] == 0 and r0['q_nat']['curPaid'] == 1400 and r0['q_nat']['price'] == 400, ('S3: 다운그레이드 견적 — 추가 결제 0·환급 없음·누적 1,400 인정', r0['q_nat']))
    assert_true(r0['q_cloud']['same'] is True, ('S3: 같은 테마 견적 same', r0['q_cloud']))
    assert_true(r0['s1']['res'] and r0['s1']['res']['diff'] == 0 and r0['s1']['res']['refund'] == 0 and r0['s1']['cashDelta'] == 0, ('S3: 클라우드→내추럴 차감 0·환급 0', r0['s1']))
    assert_true(r0['s1']['pkg']['key'] == 'natural' and r0['s1']['paid'] == 1400 and r0['s1']['rec'] == 1400, ('S3: 다운그레이드 후 paidCost 합·누적 = 1,400 유지', r0['s1']))
    assert_true(r0['s2']['res'] and r0['s2']['res']['diff'] == 0 and r0['s2']['res']['paidBasisBefore'] == 1400 and r0['s2']['cashDelta'] == 0, ('S3: 내추럴→클라우드 재업그레이드 이중 과금 0', r0['s2']))
    assert_true(r0['s2']['pkg']['key'] == 'cloud' and r0['s2']['paid'] == 1400 and r0['s2']['rec'] == 1400, ('S3: 재업그레이드 후 paidCost 합·누적 = 1,400', r0['s2']))
    assert_true(r0['s3']['cashDelta'] == 0 and r0['totalSpent'] == 1400, ('S3: 반복 교체 추가 차감 0 · 총 지출 1,400', r0['s3'], r0['totalSpent']))
    assert_true(abs((r0['totalSpent'] - r0['refunds']) - r0['paidCostSum']) == 0 and r0['paidCostSum'] == r0['recTotal'] == 1400, ('S3: (지출−환급) == paidCost 합 오차 0원', r0['totalSpent'], r0['refunds'], r0['paidCostSum'], r0['recTotal']))
    assert_true('재업그레이드' in r0['policy'] and '환급' in r0['policy'], ('S3: 교체 정책 한 줄', r0['policy']))

    # 결제 전 안내(모달) — 다운그레이드 카드/정책 문구
    r1 = pg.evaluate("""() => {
      __HA_M62__.openPackages('swap', '"""+r0['zoneId']+"""');
      const cards = Array.from(document.querySelectorAll('[data-m62pkg]')).map(c => ({ k: c.getAttribute('data-m62pkg'), dis: !!c.disabled, cur: !!c.getAttribute('data-m62cur'), txt: c.textContent }));
      const pol = document.querySelector('.m62-pm-policy');
      return { cards, policyTxt: pol ? pol.textContent : '', policyVisible: !!(pol && pol.getBoundingClientRect().height > 0) };
    }""")
    print('[S3 modal]', json.dumps({'cards': [(c['k'], c['dis'], c['txt'][:80]) for c in r1['cards']], 'policy': r1['policyTxt']}, ensure_ascii=False)[:800])
    nat = next(c for c in r1['cards'] if c['k'] == 'natural')
    cl = next(c for c in r1['cards'] if c['k'] == 'cloud')
    assert_true(cl['dis'] is True and cl['cur'] is True and '현재 적용 중' in cl['txt'], ('S3: 현재 테마 카드 비활성(현재 적용 중)', cl))
    assert_true(nat['dis'] is False and '추가 결제 0원 · 환급 없음' in nat['txt'], ('S3: 다운그레이드 카드에 추가 결제 0원·환급 없음', nat['txt'][:140]))
    assert_true('이미 낸 금액 1,400원' in r1['policyTxt'] and '재업그레이드' in r1['policyTxt'] and r1['policyVisible'] is True, ('S3: 모달 정책 문구 — 이미 낸 금액 1,400 + 재업그레이드 정책', r1['policyTxt']))

    # 업그레이드 확인 모달(추가 결제 1,000원) 문구 — natural 방 새로 지어 cloud 로 올릴 때
    r2 = pg.evaluate("""() => {
      const G = __HA.G; const out = {};
      const bg = document.getElementById('modalBg'); if (bg) bg.click();
      const res = __HA_M62__.choosePackage('natural');
      const z = G.zones.filter(z => z.type === 'room')[1];
      out.ok = !!(res && res.zone);
      out.zoneId = z && z.id;
      __HA_M62__.openPackages('swap', z.id);
      const cards = Array.from(document.querySelectorAll('[data-m62pkg]')).map(c => ({ k: c.getAttribute('data-m62pkg'), txt: c.textContent, dis: !!c.disabled }));
      out.cloudCardTxt = (cards.find(c => c.k === 'cloud') || {}).txt || '';
      out.policyTxt = (document.querySelector('.m62-pm-policy') || {}).textContent || '';
      const bg2 = document.getElementById('modalBg'); if (bg2) bg2.click();
      const c0 = G.cash;
      const s = __HA_M62__.swapPackage(z.id, 'cloud');
      out.s = s ? { diff: s.diff, cashDelta: G.cash - c0, paid: s.paidTotal } : null;
      __HA_M62__.openPackages('swap', z.id);
      const cards2 = Array.from(document.querySelectorAll('[data-m62pkg]')).map(c => ({ k: c.getAttribute('data-m62pkg'), txt: c.textContent, dis: !!c.disabled }));
      out.natAfterTxt = (cards2.find(c => c.k === 'natural') || {}).txt || '';
      out.cloudAfterDis = (cards2.find(c => c.k === 'cloud') || {}).dis;
      return out;
    }""")
    print('[S3 up]', json.dumps({'ok': r2['ok'], 's': r2['s'], 'cloudCard': r2['cloudCardTxt'][:120], 'policy': r2['policyTxt'][:90]}, ensure_ascii=False)[:500])
    assert_true(r2['ok'] is True and r2['s'] and r2['s']['diff'] == 1000 and r2['s']['cashDelta'] == -1000 and r2['s']['paid'] == 1400, ('S3: 내추럴→클라우드 업그레이드 차액 1,000원만 결제', r2['s']))
    assert_true('추가 결제 1,000원' in r2['cloudCardTxt'], ('S3: 업그레이드 카드 차액 표기 — 추가 결제 1,000원', r2['cloudCardTxt'][:140]))
    assert_true('이미 낸 금액 400원' in r2['policyTxt'] and '재업그레이드' in r2['policyTxt'], ('S3: 업그레이드 방 모달에도 교체 정책·누적 400원 문구', r2['policyTxt']))
    assert_true(r2['cloudAfterDis'] is True and '추가 결제 0원 · 환급 없음' in r2['natAfterTxt'], ('S3: 업그레이드 후에는 클라우드가 현재 테마·내추럴은 추가 0원 환급 없음', r2['natAfterTxt'][:140]))

    report['S3_swap_policy'] = {'policy': r0['policy'], 'totalSpent': r0['totalSpent'], 'refunds': r0['refunds'], 'paidCostSum': r0['paidCostSum'], 'recTotal': r0['recTotal'], 's1': r0['s1'], 's2': r0['s2'], 'modalPolicy': r1['policyTxt']}
    assert_true(len(errs) == 0, ('S3 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S4 — 고장 객실 수리 목표 최우선 · 레스토랑 목표 안내
# =============================================================================
def scenario_s4_repair_goal(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r0 = pg.evaluate("""() => {
      %s
      const out = {};
      for (let i = 0; i < 3; i++) __HA_M62__.choosePackage('natural');
      const rooms = G.zones.filter(z => z.type === 'room');
      out.rooms = rooms.map(z => ({ id: z.id, st: z.status }));
      // 첫 미션 종료(진행칩을 다음 목표로)
      __HA_M62__.advanceActiveMs(91500);
      G.stats.checkins = 3;
      __HA.simulate(0.02);
      out.mission = __HA_M62__.mission();
      out.goalRest = __HA_M62__.nextGoal();
      // 3객실 중 2객실 고장 주입
      for (const z of rooms.slice(0, 2)) {
        for (const it of G.instances) if (it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2 && __HA.ITEM_BY_ID[it.itemId].zoneTags.indexOf('bed') !== -1) { it.state = 'broken'; it.broken = true; }
      }
      __HA.refreshZones();
      out.rs = rooms.map(z => { const r = __HA_M602__.roomStatus(z); return { id: z.id, status: r.status, brokenBed: r.brokenBed, usable: r.usable }; });
      out.goalBroken = __HA_M62__.nextGoal();
      return out;
    }""" % FRESH_JS)
    print('[S4]', json.dumps({'rooms': r0['rooms'], 'missionDone': r0['mission']['done'], 'goalRest': r0['goalRest'], 'rs': r0['rs'], 'goalBroken': r0['goalBroken']}, ensure_ascii=False)[:900])
    assert_true(len(r0['rooms']) == 3 and all(r['st'] == 'valid' for r in r0['rooms']), ('S4: 3객실 개설', r0['rooms']))
    assert_true(r0['goalRest'] == '🍽️ 레스토랑 — ✨ 새 시설 · 3객실·인력 비용', ('S4: 레스토랑 목표에 3객실·인력 비용 안내', r0['goalRest']))
    assert_true(sum(1 for x in r0['rs'] if x['status'] == 'broken') == 2 and all(x['brokenBed'] for x in r0['rs'][:2]), ('S4: 2객실 고장 상태', r0['rs']))
    assert_true('수리' in r0['goalBroken'] and '수리공' in r0['goalBroken'] and '방 2개' not in r0['goalBroken'], ('S4: 고장 시 수리 목표 최우선(방 2개 회귀 0)', r0['goalBroken']))

    # 튜토리얼 가이드 알약이 우선 표시되면 목표 칩이 숨겨지므로 가이드 닫기 → 칩 실측
    pg.wait_for_timeout(450)
    pg.evaluate("() => { try { const gc = document.getElementById('guideClose'); if (gc) gc.click(); } catch(e){} }")
    pg.wait_for_timeout(450)
    r1 = pg.evaluate("""() => {
      const el = document.getElementById('m62GoalChip');
      if (!el) return null;
      const r = el.getBoundingClientRect();
      return { text: el.textContent, disp: getComputedStyle(el).display, w: Math.round(r.width), h: Math.round(r.height), scrollW: el.scrollWidth, clientW: el.clientWidth, clipped: el.scrollWidth > el.clientWidth + 1 };
    }""")
    print('[S4 chip]', json.dumps(r1, ensure_ascii=False)[:400])
    assert_true(r1 is not None and r1['disp'] != 'none' and not r1['clipped'] and '고장난 객실 수리' in r1['text'], ('S4: 수리 목표 칩 표시·잘림 0', r1))

    # 고장 복구 → 레스토랑 목표 복귀 + 칩 잘림 0
    r2 = pg.evaluate("""() => {
      const G = __HA.G; const out = {};
      for (const it of G.instances) if (it.state === 'broken') { it.state = 'ready'; it.broken = false; }
      __HA.refreshZones();
      out.goal = __HA_M62__.nextGoal();
      return out;
    }""")
    pg.wait_for_timeout(450)
    r3 = pg.evaluate("""() => {
      const el = document.getElementById('m62GoalChip');
      if (!el) return null;
      return { text: el.textContent, disp: getComputedStyle(el).display, scrollW: el.scrollWidth, clientW: el.clientWidth, clipped: el.scrollWidth > el.clientWidth + 1 };
    }""")
    print('[S4 repaired]', json.dumps({'goal': r2['goal'], 'chip': r3}, ensure_ascii=False)[:400])
    assert_true(r2['goal'] == '🍽️ 레스토랑 — ✨ 새 시설 · 3객실·인력 비용', ('S4: 수리 후 레스토랑 목표 복귀', r2['goal']))
    assert_true(r3 is not None and r3['disp'] != 'none' and not r3['clipped'] and '레스토랑' in r3['text'], ('S4: 레스토랑 목표 칩 표시·잘림 0', r3))

    # 고장 1객실 + 체크인 0 이어도 수리 최우선(방 2개 회귀 금지)
    r4 = pg.evaluate("""() => {
      const G = __HA.G; const rooms = G.zones.filter(z => z.type === 'room');
      const z = rooms[0];
      for (const it of G.instances) if (it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2 && __HA.ITEM_BY_ID[it.itemId].zoneTags.indexOf('bed') !== -1) { it.state = 'broken'; it.broken = true; }
      __HA.refreshZones();
      G.stats.checkins = 0;
      return { goal: __HA_M62__.nextGoal() };
    }""")
    assert_true('수리' in r4['goal'] and '방 2개' not in r4['goal'], ('S4: 체크인 0이어도 고장 수리 우선', r4['goal']))

    report['S4_repair_goal'] = {'goalRest': r0['goalRest'], 'goalBroken': r0['goalBroken'], 'chipBroken': r1, 'chipRest': r3}
    assert_true(len(errs) == 0, ('S4 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S5 — 패키지 완성/교체 직후 설치 패널 자동 닫힘 + 첫 미션 진행칩 가림 0
# =============================================================================
def scenario_s5_panel_autoclose(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r0 = pg.evaluate("""() => {
      %s
      const out = {};
      __HA_M602__.selectZone('z_1');   /* 설치 패널 열림 */
      const ip = document.getElementById('inspectPanel');
      out.panelBefore = { cls: ip.className, show: ip.classList.contains('show') };
      document.querySelector('#m40Easy [data-m40="room"]').click();
      const _cf = document.querySelector('[data-m63corfirstok]');
      if (_cf) { _cf.click(); }   /* M6.3.2 복도우선 루트 적응: 신규 1F 첫 [+ 방] 은 중앙 복도 설치 */
      document.querySelector('#m40Easy [data-m40="room"]').click();
      document.querySelector('[data-m62pkg="natural"]').click();
      out.panelAfter = { cls: ip.className, show: ip.classList.contains('show'), disp: getComputedStyle(ip).display };
      out.stats0 = __HA_M62__.stats();
      out.room = (function(){ const z = __HA.G.zones.find(z => z.type === 'room'); return z ? z.id : null; })();
      return out;
    }""" % FRESH_JS)
    pg.wait_for_timeout(500)
    r1 = pg.evaluate("""() => {
      const out = {};
      const ip = document.getElementById('inspectPanel');
      const cb = document.getElementById('m34CtxBar');
      __HA_M62__.advanceActiveMs(91500);
      out.mission = __HA_M62__.mission();
      out.panel = { show: ip.classList.contains('show'), disp: getComputedStyle(ip).display };
      out.ctxbar = cb ? { hidden: cb.hidden, html: cb.textContent.slice(0, 30) } : null;
      return out;
    }""")
    pg.wait_for_timeout(500)
    r2 = pg.evaluate("""() => {
      const chip = document.getElementById('m62Mission');
      if (!chip) return null;
      const b = chip.getBoundingClientRect();
      const el = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2);
      const ip = document.getElementById('inspectPanel');
      const cov = (function () {
        const r = ip.getBoundingClientRect();
        return Math.round(Math.max(0, Math.min(b.right, r.right) - Math.max(b.left, r.left)) * Math.max(0, Math.min(b.bottom, r.bottom) - Math.max(b.top, r.top)));
      })();
      return { rect: { x: Math.round(b.x), y: Math.round(b.y), w: Math.round(b.width), h: Math.round(b.height) },
        disp: getComputedStyle(chip).display, hidden: chip.hidden,
        atPoint: el ? { id: el.id, cls: String(el.className || ''), inChip: chip.contains(el), inPanel: ip.contains(el) } : null,
        panelOverlap: cov, panelShow: ip.classList.contains('show') };
    }""")
    print('[S5]', json.dumps({'panelBefore': r0['panelBefore'], 'panelAfter': r0['panelAfter'], 'stat0': r0['stats0'], 'mission': {k: r1['mission'][k] for k in ('shown', 'visible')}, 'chip': r2}, ensure_ascii=False)[:800])
    assert_true(r0['panelBefore']['show'] is True, ('S5: 사전 조건 — 설치 패널 열림', r0['panelBefore']))
    assert_true(r0['panelAfter']['show'] is False and r0['panelAfter']['disp'] == 'none', ('S5: 패키지 개설 직후 설치 패널 자동 닫힘', r0['panelAfter']))
    assert_true(r0['stats0']['panelCloses'] >= 1, ('S5: panelCloses 카운터', r0['stats0']))
    assert_true(r1['mission']['shown'] is True and r1['mission']['visible'] is True, ('S5: 90초 후 첫 미션 등장', r1['mission']))
    assert_true(r1['ctxbar'] is None or r1['ctxbar']['hidden'] is True, ('S5: 선택 해제 후 컨텍스트 바 숨김', r1['ctxbar']))
    assert_true(r2 is not None and r2['hidden'] is False and r2['disp'] != 'none', ('S5: 미션 진행칩 표시', r2))
    assert_true(r2['atPoint'] and r2['atPoint']['inChip'] is True and r2['atPoint']['inPanel'] is False, ('S5: 진행칩 중앙이 다른 요소에 가리지 않음', r2['atPoint'], r2))
    assert_true(r2['panelOverlap'] == 0 and r2['panelShow'] is False, ('S5: 설치 패널-진행칩 겹침 0', r2['panelOverlap']))

    # 교체(swap) 직후에도 패널 자동 닫힘
    r3 = pg.evaluate("""() => {
      const out = {}; const ip = document.getElementById('inspectPanel');
      const rid = """ + json.dumps(r0['room']) + """;
      __HA_M602__.selectZone(rid);
      out.before = ip.classList.contains('show');
      const res = __HA_M62__.swapPackage(rid, 'honey');
      out.after = { show: ip.classList.contains('show'), disp: getComputedStyle(ip).display };
      out.stats = __HA_M62__.stats();
      out.swap = res ? { diff: res.diff } : null;
      return out;
    }""")
    print('[S5 swap]', json.dumps(r3, ensure_ascii=False)[:400])
    assert_true(r3['before'] is True and r3['after']['show'] is False and r3['swap'] and r3['stats']['panelCloses'] >= 2, ('S5: 교체 직후에도 패널 자동 닫힘', r3))

    report['S5_panel_autoclose'] = {'panelBefore': r0['panelBefore'], 'panelAfter': r0['panelAfter'], 'chip': r2, 'panelCloses': r3['stats']['panelCloses']}
    assert_true(len(errs) == 0, ('S5 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S6 — 뮤즈 #505 P2: svcOk 즉시 만족도 · FA 라벨 · 프레임 드랍 타이머
# =============================================================================
def scenario_s6_p2_leftovers(b, URL, report):
    ctx, pg, errs = boot(b, URL)
    r0 = pg.evaluate("""() => {
      %s
      const out = {};
      // ① svcOk 완료 시점 만족도 즉시 기록 — g.satisfaction 은 아직 낮아도(10) 전달된 완료 시점 만족도 75 로 카운트
      const f0 = __HA_M62__.fever().streak;
      const g1 = { id: 'g_svc_a', svcOk: ['restaurant'], satisfaction: 10 };
      const a1 = __HA_M62__.svcDone(g1, 'restaurant', 75);
      const s1 = __HA_M62__.fever().streak;
      const a2 = __HA_M62__.svcDone(g1, 'restaurant', 75);   /* 같은 svcOk 중복 0 */
      const s2 = __HA_M62__.fever().streak;
      const g2 = { id: 'g_svc_b', svcOk: ['restaurant'], satisfaction: 90 };
      const a3 = __HA_M62__.svcDone(g2, 'restaurant', 50);   /* 완료 시점 만족도 50 은 미달 */
      const s3 = __HA_M62__.fever().streak;
      out.svc = { f0, a1, s1, a2, s2, a3, s3, stats: __HA_M62__.stats() };
      // ② 90초 미션 타이머 프레임 드랍 보정
      const res = __HA_M62__.choosePackage('natural');
      out.built = !!(res && res.zone);
      const m0 = __HA_M62__.mission();
      const d1 = __HA_M62__.frameGap(30000);   /* >1초 백그라운드 갭 → 250ms 클램프 */
      const m1 = __HA_M62__.mission();
      const d2 = __HA_M62__.frameGap(400);     /* 250ms 초과 드랍 프레임 → 실제 400ms 반영 */
      const m2 = __HA_M62__.mission();
      for (let i = 0; i < 223; i++) __HA_M62__.frameGap(400);
      const m3 = __HA_M62__.mission();
      const d3 = __HA_M62__.frameGap(400);
      const m4 = __HA_M62__.mission();
      out.fg = { m0: m0.restRemainingMs, d1, m1: m1.restRemainingMs, d2, m2: m2.restRemainingMs, m3: m3.restRemainingMs,
        shown3: m3.shown, d3, m4: m4.restRemainingMs, shown4: m4.shown };
      // ③ 하단 바 한국어 라벨 (3단계 이상에서 노출)
      G.goals.completed = 3;
      return out;
    }""" % FRESH_JS)
    pg.wait_for_timeout(500)
    r1 = pg.evaluate("""() => {
      // M6.3 의도적 적응: 인재 버튼은 ⋯ 더보기 메뉴 안으로 이동(기본 도크 3버튼)
      const fa = document.querySelector('#m63MoreMenu [data-m40="fa"]') || document.querySelector('#m40Easy [data-m40="fa"]');
      const bar = document.getElementById('m40Easy');
      const txt = bar ? bar.textContent : '';
      return { fa: fa ? { txt: fa.textContent.trim(), title: fa.title } : null,
        hasFA: /FA/.test(txt), barTxt: txt.slice(0, 200) };
    }""")
    print('[S6]', json.dumps({'svc': r0['svc'], 'fg': r0['fg'], 'fa': r1['fa'], 'hasFA': r1['hasFA']}, ensure_ascii=False)[:900])
    svc = r0['svc']
    assert_true(svc['a1'] is True and svc['s1'] == svc['f0'] + 1, ('S6: svcOk 완료 시점 만족도 75 → 즉시 카운트(현재 satisfaction 10 무관)', svc))
    assert_true(svc['a2'] is False and svc['s2'] == svc['s1'], ('S6: 같은 svcOk 중복 카운트 0', svc))
    assert_true(svc['a3'] is True and svc['s3'] == svc['s1'], ('S6: 완료 시점 만족도 50 은 미달 → 카운트 0', svc))
    assert_true(svc['stats']['svcImmediate'] == 2 and svc['stats']['svcScanned'] == 0, ('S6: svcImmediate 2회 기록·틱 스캔 중복 0', svc['stats']))
    fg = r0['fg']
    assert_true(fg['m0'] == 90000 and fg['d1'] == 250 and fg['m1'] == 89750, ('S6: >1초 갭은 250ms 만 반영', fg))
    assert_true(fg['d2'] == 400 and fg['m2'] == 89350, ('S6: 400ms 드랍 프레임은 실제 400ms 반영(기존 250ms 클램프 아님)', fg))
    assert_true(fg['m3'] == 150 and fg['shown3'] is False, ('S6: 224프레임 경과 후 150ms 남음', fg))
    assert_true(fg['m4'] == 0 and fg['shown4'] is True, ('S6: 90초 정확히 도달 → 미션 등장', fg))
    assert_true(r1['fa'] is not None and r1['fa']['txt'] == '🤝 인재' and r1['hasFA'] is False, ('S6: 하단 바 FA 약자 0 → 🤝 인재', r1))
    report['S6_p2_leftovers'] = {'svc': svc, 'fg': fg, 'fa': r1['fa']}
    assert_true(len(errs) == 0, ('S6 errs', errs[:5]))
    ctx.close()


# =============================================================================
# S7 — 스크린샷 2종
# =============================================================================
def scenario_s7_screenshots(b, URL, report):
    shots = {}
    # ① 2F 해금 → 자동 랜딩 → 2탭 패키지 개설 성공
    ctx, pg, errs = boot(b, URL)
    pg.evaluate("""() => {
      %s
      __HA_M61__.unlock(1, {force:true});
      __HA_M61__.switchFloor(1, {force:true});
      try { const gc = document.getElementById('guideClose'); if (gc) gc.click(); } catch(e) {}
    }""" % FRESH_JS)
    pg.wait_for_timeout(700)
    a = SHOTS / '_m622_2f_a.png'; pg.screenshot(path=str(a))
    pg.evaluate("() => { document.querySelector('#m40Easy [data-m40=\"room\"]').click(); }")
    pg.wait_for_timeout(450)
    bshot = SHOTS / '_m622_2f_b.png'; pg.screenshot(path=str(bshot))
    pg.evaluate("() => { document.querySelector('[data-m62pkg=\"natural\"]').click(); }")
    pg.wait_for_timeout(600)
    c = SHOTS / '_m622_2f_c.png'; pg.screenshot(path=str(c))
    info = pg.evaluate("""() => {
      const G = __HA.G; const room = G.zones.find(z => z.type === 'room');
      return { room: room ? { id: room.id, status: room.status } : null, pkg: room ? __HA_M62__.packageOf(room.id) : null,
        corridor: !!G.zones.find(z => z.type === 'corridor'), cash: G.cash };
    }""")
    print('[S7a]', json.dumps(info, ensure_ascii=False)[:300])
    assert_true(info['room'] and info['room']['status'] == 'valid' and info['pkg'] and info['pkg']['key'] == 'natural' and info['corridor'], ('S7a: 2F 스크린샷 상태', info))
    out1 = compose([str(a), str(bshot), str(c)],
                   'M6.2.2 — 빈 2F 해금 자동 랜딩 → 내추럴 패키지 2탭 개설 성공 (384×824)',
                   '상층 해금 시 최소 연결 복도+계단 코어 자동 보장 · 2F 패키지·복도 확장 버튼 "자리 없음" 0',
                   ['① 2F 해금 — 연결 복도·계단 자동 + 버튼 활성', '② 방 붙이기 → 테마 패키지 3종', '③ 포근 내추럴 2탭 개설 → 2F valid'],
                   'QA ALL PASS · unlock 3,000원만 차감(랜딩 무료) · natural 400원 · 2F 복도 확장 성공 · 1F↔2F 경로 존재',
                   str(SHOTS / 'm622_2f_unlock_and_build_ok.png'))
    shots['s2f'] = out1
    assert_true(len(errs) == 0, ('S7a errs', errs[:5]))
    ctx.close()

    # ② 고장 수리 우선 목표 + 다운그레이드/재업그레이드 안내
    ctx, pg, errs = boot(b, URL)
    r = pg.evaluate("""() => {
      %s
      for (let i = 0; i < 3; i++) __HA_M62__.choosePackage('natural');
      const rooms = __HA.G.zones.filter(z => z.type === 'room');
      __HA_M62__.advanceActiveMs(91500);
      __HA.G.stats.checkins = 3;
      __HA.simulate(0.02);
      for (const z of rooms.slice(0, 2)) {
        for (const it of __HA.G.instances) if (it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2 && __HA.ITEM_BY_ID[it.itemId].zoneTags.indexOf('bed') !== -1) { it.state = 'broken'; it.broken = true; }
      }
      __HA.refreshZones();
      try { const gc = document.getElementById('guideClose'); if (gc) gc.click(); } catch(e) {}
      return { goal: __HA_M62__.nextGoal(), rooms: rooms.map(z => z.id), zoneId: rooms[2] ? rooms[2].id : rooms[0].id };
    }""" % FRESH_JS)
    pg.wait_for_timeout(5600)  # 직전 토스트·되돌리기 바 사라진 뒤 수리 목표 화면 캡처
    d = SHOTS / '_m622_rep_a.png'; pg.screenshot(path=str(d))
    # 교체 대상 방을 클라우드(1,400) 로 설정 → 교체 모달(다운그레이드 카드 + 정책 문구)
    r2 = pg.evaluate("""(zid) => {
      /* 캡처 대기 중 게임이 흘러 손님이 들어오지 않도록 정리 후 교체 */
      const G = __HA.G; G.guests.length = 0; G.spawnT = 99999;
      const z = __HA.zoneById ? __HA.zoneById(zid) : G.zones.find(x => x.id === zid);
      if (z) { for (const it of G.instances) if (it.x >= z.x1 && it.x <= z.x2 && it.y >= z.y1 && it.y <= z.y2) { if (it.reserved) it.reserved.length = 0; if (it.state === 'in_use' || it.state === 'dirty') it.state = 'ready'; } z.clean = 100; }
      __HA.refreshZones();
      const sw = __HA_M62__.swapPackage(zid, 'cloud');
      __HA_M62__.openPackages('swap', zid);
      return { diff: sw ? sw.diff : null, paid: sw ? sw.paidTotal : null, sw: sw ? { ok: sw.ok, reason: sw.reason, key: sw.key } : null };
    }""", r['zoneId'])
    pg.wait_for_timeout(500)
    e = SHOTS / '_m622_rep_b.png'; pg.screenshot(path=str(e))
    info2 = pg.evaluate("""() => ({ pol: (document.querySelector('.m62-pm-policy') || {}).textContent || '',
      nat: (document.querySelector('[data-m62pkg="natural"]') || {}).textContent || '' })""")
    print('[S7b]', json.dumps({'goal': r['goal'], 'swap': r2, 'pol': info2['pol'][:100]}, ensure_ascii=False)[:500])
    assert_true('수리' in r['goal'] and r2['diff'] == 1000, ('S7b: 수리 목표 & 클라우드 교체', r['goal'], r2))
    assert_true('재업그레이드' in info2['pol'] and '추가 결제 0원 · 환급 없음' in info2['nat'], ('S7b: 교체 모달 정책 문구', info2['pol'][:120]))
    out2 = compose([str(d), str(e)],
                   'M6.2.2 — 고장 객실 수리 목표 최우선 + 교체 정산(다운그레이드/재업그레이드) 안내 (384×824)',
                   '고장 객실 ≥1 → "고장난 객실 수리" 목표 최우선("방 2개 만들기" 회귀 0) · 클라우드→내추럴→클라우드 추가 결제 0원',
                   ['① 3객실 중 2객실 고장 → 🔧 수리 최우선', '② 교체 모달 — 추가 0원·환급 없음 + 정책'],
                   'QA ALL PASS · paidCost 합 == 누적 지출 1,400 · 오차 0원 · 이중 과금 0원',
                   str(SHOTS / 'm622_repair_goal_and_swap_policy.png'))
    shots['repair'] = out2
    assert_true(len(errs) == 0, ('S7b errs', errs[:5]))
    ctx.close()
    report['S7_screenshots'] = shots


# =============================================================================
def main():
    only = None
    for a in sys.argv[1:]:
        if a.startswith('--only'):
            only = a.split('=')[1] if '=' in a else None
    kinds = None if only is None else [x.strip() for x in only.split(',') if x.strip()]
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(SHOTS, exist_ok=True)
    rp = DATA / 'm622_report.json'
    report = {'build': BUILD, 'title': 'M6.2.2 GPT 90점 돌파 — 2F확장·교체정산·수리목표·뮤지 #505 P2'}
    if kinds is None or 's1' in kinds:
        run_static(report)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        try:
            if kinds is None or 's2' in kinds:
                scenario_s2_2f_landing(b, URL, report)
            if kinds is None or 's3' in kinds:
                scenario_s3_swap_policy(b, URL, report)
            if kinds is None or 's4' in kinds:
                scenario_s4_repair_goal(b, URL, report)
            if kinds is None or 's5' in kinds:
                scenario_s5_panel_autoclose(b, URL, report)
            if kinds is None or 's6' in kinds:
                scenario_s6_p2_leftovers(b, URL, report)
            if kinds is None or 's7' in kinds:
                scenario_s7_screenshots(b, URL, report)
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
