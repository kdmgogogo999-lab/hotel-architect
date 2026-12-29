# -*- coding: utf-8 -*-
"""M6.2 QA — 조작 단순화(패키지 3탭) · 미구현 시설 완전 숨김 · 도파민(몽글타임·단골·폴라로이드) · 카운터만 시작

  S1 정적 검사 (BUILD=M6.2.2 · m62_simplify_dopamine.js · __HA_M62__ · 문서/노트)
  S2 방 만들기 3탭 이내(테마 패키지 3종) + 기존 방 패키지 교체 + 개별 조작 0으로 입실·결제·청소
  S3 미구현 시설 완전 숨김 — 모든 탭·목록·모달·목표·알림·툴팁·토스트·계절 패널 스캔: 수영장/pool/준비 중 0건
  S4 몽글타임 — 만족 5연속 → 20초 팁 ×2.0 → 종료 원복(재로드 안전, 중복 0)
  S5 단골 & 폴라로이드 — 단골 재방문 보너스 팁 +25% 1회 · 폴라로이드 n/6 앨범 저장·재로드 보존
  S6 신규 게임 카운터만 시작 — 위쪽 3공간/왼쪽 공간 없음 · 첫 방 완성 전 손실 0 · 완성 직후 미션 미등장 → active 60~120초 후 등장
  S7 스크린샷 3장 (m62_package_3tap_and_no_pool.png · m62_mongle_time_and_polaroid.png · m62_pure_counter_start.png)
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

PROJ = Path('/workspace/hotel-architect-project')
ROOT = Path('/workspace/mini-apps/hotel-tycoon')
DATA = PROJ / 'data'
SHOTS = PROJ / 'screenshots'
KONG_FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD = 'M6.2.2'
BAD_RE = re.compile(r'수영장|pool|준비\s?중|파도풀|인피니티풀|미러볼|비트 플로어|DJ 몽글|댄스', re.I)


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


# =============================================================================
# S1 — 정적 검사
# =============================================================================
def run_static(report):
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    m62 = (PROJ / 'm2_parts' / 'm62_simplify_dopamine.js').read_text(encoding='utf-8')
    m613 = (PROJ / 'm2_parts' / 'm613_fixes.js').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap = (PROJ / 'ROADMAP.md').read_text(encoding='utf-8')
    notes = PROJ / 'M6_2_NOTES.md'
    qa = PROJ / 'tests' / 'm62_simplify_dopamine_qa.py'
    # M6.2.3 — 현재 빌드 태그는 최신 마일스톤이 세부 검증, 여기서는 M6.x 형식·동일 버전 일치만 확인
    import re as _re
    _cm = _re.search(r'BUILD=(M6\.[0-9.]+)', html)
    CUR = _cm.group(1) if _cm else 'M6.2.2'
    st = {
        'build_tag': ('BUILD=' + CUR) in html and ('data-build-end="' + CUR + '"') in html,
        'diag_build': ("build: '" + CUR + "'") in html and ("copyVersion = '" + CUR + "'") in html,
        'm62_part_in_html': 'window.__HA_M62__ = {' in html and ("build: 'M6." in m62),  # M6.3 의도적 적응: m62 내부 상수 M6.2.3 유지
        'm62_no_external': ('http://' not in m62) and ('https://' not in m62),
        'm613_part_bumped': 'window.__HA_M613__ = {' in html and ("build: '" + CUR + "'") in m613,
        'm62_features': all(s in m62 for s in ['M62_VERIFIED_FACILITIES', 'M62_HIDDEN_FACILITIES', "['pool', 'dance']", 'M62_PACKAGES', 'M62_FEVER_STREAK = 5', 'M62_FEVER_SEC = 20', 'M62_FEVER_MULT = 2.0', 'M62_REG_BONUS_PCT = 0.25', 'M62_POLAROIDS', 'm62BuildCounterStart', 'M62_REST_MIN = 60', 'M62_REST_MAX = 120', 'm62MissionTick', 'compatSeedRoom', 'm62SwapPackage']),
        'm62_fever_wraps': all(s in m62 for s in ['staffWorkReward', 'checkinDone', 'reviewAfter', 'addRevenue']),
        'm62_no_pool_ui': ('M37_ADS' in m62 and 'openPanel' in m62 and 'm37ZoneOrder' in m62 and 'm40OpenFacilities' in m62 and 'm33RenderSheet' in m62),
        'notes_exists': notes.exists() and 'M6.2' in notes.read_text(encoding='utf-8'),
        'roadmap_m62': 'M6.2.2' in roadmap,
        'readme_m62': 'M6.2.2' in readme and 'tests/m62_simplify_dopamine_qa.py' in readme,
        'readme_clean': ('backup/' not in readme and 'user_saved_values' not in readme and '@gmail' not in readme),
        'qa_exists': qa.exists(),
    }
    report['S1_static'] = st
    print('[static]', json.dumps(st, ensure_ascii=False))
    for k, v in st.items():
        assert_true(v is True, ('S1 static ' + k, st))


# =============================================================================
# S2 — 3탭 개설 · 패키지 교체 · 개별 조작 0 입실·결제·청소
# =============================================================================
def scenario_s2_package(b, URL, report):
    ctx, pg, errs = new_page(b)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1400)
    skip_opening(pg)
    # 신규 게임 = 카운터만 시작 상태
    r0 = pg.evaluate("""() => ({ zones: __HA.G.zones.map(z => z.type + ':' + z.status), m62: __HA_M62__.state(), modal: document.getElementById('modalBg').classList.contains('show') })""")
    print('[S2 fresh]', json.dumps(r0, ensure_ascii=False)[:300])

    # 1탭: ＋ 방 붙이기 → 테마 패키지 3종 카드 모달
    r1 = pg.evaluate("""() => {
      const b = document.querySelector('#m40Easy [data-m40="room"]');
      if (!b) return { err: 'no room btn' };
      b.click();
      /* M6.3.1 복도우선 루트 적응: 신규 1F 첫 [+ 방] 은 중앙 복도(1,515원) 설치 모달 → 확정 후 다시 [+ 방] → 테마 모달 */
      const cf = document.querySelector('[data-m63corfirstok]');
      const cfTitle = document.getElementById('modalTitle').textContent;
      if (cf) { cf.click(); document.querySelector('#m40Easy [data-m40="room"]').click(); }
      return { corridorFirstTitle: cfTitle, hadCorridorFirst: !!cf, modal: document.getElementById('modalBg').classList.contains('show'), title: document.getElementById('modalTitle').textContent,
        cards: Array.from(document.querySelectorAll('[data-m62pkg]')).map(e => e.getAttribute('data-m62pkg')),
        cardText: Array.from(document.querySelectorAll('[data-m62pkg]')).map(e => e.textContent.replace(/\\s+/g, ' ').trim()),
        presetActive: !!(window.__HA_M46__ && __HA_M46__.presetState && __HA_M46__.presetState()) };
    }""")
    print('[S2 modal]', json.dumps(r1, ensure_ascii=False)[:600])
    assert_true(r1.get('modal') is True and r1.get('title', '').find('테마') != -1, ('S2: 1탭 → 테마 패키지 모달', r1))
    assert_true(r1['cards'] == ['natural', 'honey', 'cloud'], ('S2: 테마 패키지 3종 카드', r1['cards']))
    for txt in r1['cardText']:
        assert_true(('원' in txt and '구성' in txt and '예상 1박 수익' in txt), ('S2: 카드에 가격·구성·예상 1박 수익 표시', txt))
    assert_true(r1['presetActive'] is False, ('S2: 개별 프리셋(구 방식) 선행 없음', r1))

    # 2탭: 카드 1개 선택 → 즉시 완성·영업 시작
    r2 = pg.evaluate("""() => {
      document.querySelector('[data-m62pkg="natural"]').click();
      const z = __HA.G.zones.find(x => x.type === 'room');
      return { modal: document.getElementById('modalBg').classList.contains('show'), cash: __HA.G.cash,
        zone: z ? { id: z.id, status: z.status, clean: z.clean } : null,
        insts: __HA.G.instances.map(i => i.itemId + ':' + i.state),
        pkg: __HA_M62__.state().pkg, pkgOf: z ? __HA_M62__.packageOf(z.id) : null,
        rate: z ? __HA.roomRate(z) : null, firstRoomDone: __HA_M62__.state().firstRoomDone, tutDone: __HA.G.tutDone };
    }""")
    print('[S2 build]', json.dumps(r2, ensure_ascii=False)[:500])
    assert_true(r2['modal'] is False, ('S2: 선택 후 모달 닫힘', r2))
    assert_true(r2['zone'] is not None and r2['zone']['status'] == 'valid' and r2['zone']['clean'] >= 70, ('S2: 2탭 만에 객실 영업 가능(유효·청결)', r2['zone']))
    assert_true(r2['cash'] == 1085, ('S2: 중앙 복도 1,515원 + 포근 내추럴 400원 결제 (3,000 → 1,085)', r2['cash']))
    assert_true(len([x for x in r2['insts'] if x.endswith(':ready')]) == 7 and 'bed_001:ready' in r2['insts'], ('S2: 바닥·벽·문·필수 가구 일괄 완성(ready)', r2['insts']))
    assert_true(r2['pkgOf'] and r2['pkgOf']['key'] == 'natural' and r2['rate'] == 150, ('S2: 테마 기록·객실료 150', r2['pkgOf'], r2['rate']))
    assert_true(r2['firstRoomDone'] is True and r2['tutDone'] is True, ('S2: 첫 방 완성 인식', r2))

    # 개별 가구/바닥 조작 없이 입실·결제·청소 정상
    r3 = pg.evaluate("""() => {
      const G = __HA.G, z = G.zones.find(x => x.type === 'room');
      const rev0 = G.daily.rev.room || 0, revOther0 = G.daily.rev.other || 0;
      let sawGuest = false, sawInRoom = false, sawDirty = false, sawCleaned = false, paid = 0;
      G.spawnT = 0.2;
      for (let i = 0; i < 2600; i++) {
        __HA.simulateSeconds(0.25);
        if (G.spawnT > 1.2) G.spawnT = 0.2;
        if (G.guests.length) sawGuest = true;
        if (G.guests.some(g => g.state === 'inRoom' || g.stayZoneId === z.id)) sawInRoom = true;
        const bed = G.instances.find(it => it.itemId.indexOf('bed') === 0);
        if (bed && bed.state === 'dirty') sawDirty = true;
        if (sawDirty && bed && bed.state === 'ready' && z.clean >= 70) sawCleaned = true;
        if ((G.stats.checkins || 0) >= 2 && sawCleaned && (G.daily.rev.room || 0) > rev0) break;
      }
      return { checkins: G.stats.checkins || 0, roomRev: (G.daily.rev.room || 0) - rev0, other: (G.daily.rev.other || 0) - revOther0,
        sawGuest, sawInRoom, sawDirty, sawCleaned, cash: Math.round(G.cash * 100) / 100,
        reviews: G.reviews.length, zone: { status: z.status, clean: Math.round(z.clean) }, fevers: __HA_M62__.fever().count };
    }""")
    print('[S2 flow]', json.dumps(r3, ensure_ascii=False)[:500])
    assert_true(r3['checkins'] >= 2 and r3['roomRev'] > 0, ('S2: 개별 조작 0으로 입실·결제 발생', r3))
    assert_true(r3['sawInRoom'] is True and r3['sawDirty'] is True and r3['sawCleaned'] is True, ('S2: 입실→청소→재영업 정상', r3))
    assert_true(r3['zone']['status'] == 'valid', ('S2: 영업 후에도 객실 유효', r3['zone']))

    # 기존 방 패키지 교체: 검사창 헤더의 🔄 패키지 교체 버튼 1탭 → 허니 우드로 교체
    r4 = pg.evaluate("""() => {
      const G = __HA.G, z = G.zones.find(x => x.type === 'room');
      G.spawnT = 99999; G.guests.length = 0;
      /* 테스트: 손님 직접 비운 뒤 남은 점유·작업 정리 */
      for (const it of G.instances) { if (it.reserved && it.reserved.length) { it.reserved = []; if (it.state === 'in_use') it.state = 'ready'; } }
      G.jobs.length = 0; for (const st of G.staff) { st.jobId = null; st.state = 'idle'; st.path = []; }
      try { __HA.refreshZones(); } catch (e) {}
      try { __HA_M602__.selectZone(z.id); } catch (e) { return { err: String(e) }; }
      const btn = document.getElementById('m62SwapBtn');
      const head = document.querySelector('#inspectPanel .ip-head');
      return { hasBtn: !!btn, inHead: !!(btn && head && head.contains(btn)), txt: btn ? btn.textContent : null, hidden: document.getElementById('inspectPanel').className };
    }""")
    print('[S2 inspect]', json.dumps(r4, ensure_ascii=False))
    assert_true(r4.get('hasBtn') is True and r4.get('inHead') is True, ('S2: 검사창 헤더 패키지 교체 버튼', r4))
    r5 = pg.evaluate("""() => {
      const G = __HA.G, z = G.zones.find(x => x.type === 'room');
      document.getElementById('m62SwapBtn').click();
      const cards = Array.from(document.querySelectorAll('[data-m62pkg]')).map(e => e.getAttribute('data-m62pkg'));
      const cash0 = G.cash;
      document.querySelector('[data-m62pkg="honey"]').click();
      const bed = G.instances.find(it => it.itemId.indexOf('bed') === 0);
      return { cards, modal: document.getElementById('modalBg').classList.contains('show'), cashDelta: Math.round((cash0 - G.cash) * 100) / 100,
        pkg: __HA_M62__.packageOf(z.id), status: z.status, reasons: z.reasonCodes, swaps: __HA_M62__.state().stats.swaps, items: G.instances.filter(i => i.x >= z.x1 && i.x <= z.x2 && i.y >= z.y1 && i.y <= z.y2).map(i => i.itemId + '@' + i.x + ',' + i.y + 'r' + i.rot),
        notBed: G.instances.filter(i => i.itemId.indexOf('bed') === 0).length };
    }""")
    print('[S2 swap]', json.dumps(r5, ensure_ascii=False)[:500])
    assert_true(r5['cards'] == ['natural', 'honey', 'cloud'], ('S2: 교체 모달 3종', r5['cards']))
    assert_true(r5['modal'] is False and r5['pkg'] and r5['pkg']['key'] == 'honey', ('S2: 1탭 패키지 교체 허니 우드', r5))
    assert_true(r5['cashDelta'] == 400 and r5['swaps'] == 1 and r5['status'] == 'valid' and r5['notBed'] == 1, ('S2: 교체 차액 400원·유효·침대 1', r5))
    out = {'modal': r1['cards'], 'build': r2, 'flow': r3, 'inspect': r4, 'swap': r5}
    report['S2_package'] = out
    assert_true(len(errs) == 0, ('S2 errs', errs[:4]))
    ctx.close()


# =============================================================================
# S3 — 미구현 시설 완전 숨김 스캔
# =============================================================================
SCAN_JS = """() => {
  const bits = [];
  bits.push(document.body.innerText || '');
  document.querySelectorAll('[title],[aria-label],[placeholder]').forEach(el => {
    bits.push(el.getAttribute('title') || ''); bits.push(el.getAttribute('aria-label') || ''); bits.push(el.getAttribute('placeholder') || '');
  });
  return bits.join('\\n');
}"""


def scan(pg, label, findings):
    txt = pg.evaluate(SCAN_JS)
    for m in BAD_RE.finditer(txt):
        a = max(0, m.start() - 40)
        b = min(len(txt), m.end() + 40)
        findings.append({'where': label, 'hit': m.group(0), 'ctx': txt[a:b].replace('\n', ' | ')})


def scenario_s3_hidden(b, URL, report):
    ctx, pg, errs = new_page(b)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1400)
    skip_opening(pg)
    findings = []
    scan(pg, 'boot', findings)
    # 스테이지 2로 올려 새 시설 모달까지 노출
    pg.evaluate("""() => { __HA.G.goals.completed = 2; __HA.G.goals.achieved = [0,1]; __HA.G.cash = 99999; try { __HA.refreshZones(); } catch(e){} }""")
    pg.wait_for_timeout(250)
    scan(pg, 'stage2', findings)
    # 탭 전수 (쉬운 모드 OFF)
    pg.evaluate("() => { try { __HA_M40__.setEasy(false, true); } catch(e){} }")
    pg.wait_for_timeout(200)
    tabs = pg.evaluate("""() => {
      const out = [];
      for (const mode of ['build', 'zone', 'item', 'staff', 'ops']) {
        const b = document.querySelector('.mode-btn[data-mode="' + mode + '"]');
        if (b) b.click();
        out.push(mode + ':' + Array.from(document.querySelectorAll('#toolStrip .tool-card')).map(e => (e.getAttribute('data-tool') || '') + ' ' + e.textContent.replace(/\\s+/g, ' ').trim()).join(' | '));
      }
      return out;
    }""")
    for i, t in enumerate(tabs):
        scan(pg, 'tab' + str(i), findings)
    # 구역 탭 카드/프리셋
    zonecards = pg.evaluate("""() => {
      const b = document.querySelector('.mode-btn[data-mode="zone"]'); if (b) b.click();
      return Array.from(document.querySelectorAll('#toolStrip .tool-card')).map(e => e.getAttribute('data-tool') + ':' + e.textContent);
    }""")
    print('[S3 zone cards]', json.dumps(zonecards, ensure_ascii=False)[:400])
    scan(pg, 'zone-cards', findings)
    # 전체 가구 시트: 모든 카테고리
    pg.evaluate("() => { try { __HA_M33__.openSheet(); } catch(e){} }")
    pg.wait_for_timeout(200)
    scan(pg, 'sheet-all', findings)
    chips = pg.evaluate("() => Array.from(document.querySelectorAll('#itemSheetChips .chip')).map(e => e.getAttribute('data-filter') + ':' + e.textContent)")
    print('[S3 chips]', json.dumps(chips, ensure_ascii=False))
    assert_true(all(('pool' not in c and 'dance' not in c and '수영장' not in c) for c in chips), ('S3: 가구 시트 카테고리 칩에 미구현 시설 0', chips))
    for f in ['bed', 'room', 'lobby', 'restaurant', 'bar', 'spa', 'gym', 'common', 'monthly']:
        pg.evaluate("(f) => { const c=document.querySelector('#itemSheetChips .chip[data-filter=\"' + f + '\"]'); c && c.click(); }", f)
        pg.wait_for_timeout(110)
        scan(pg, 'sheet:' + f, findings)
    sheet_n = pg.evaluate("() => ({ items: document.querySelectorAll('#itemSheetGrid .sheet-card').length, ids: Array.from(document.querySelectorAll('#itemSheetGrid .sheet-card')).length })")
    pg.evaluate("() => { const c = document.getElementById('itemSheetClose'); c && c.click(); }")
    pg.wait_for_timeout(150)

    # ✨ 새 시설 모달 (쉬운 모드 ON · 스테이지 2)
    pg.evaluate("() => { try { __HA_M40__.setEasy(true, true); } catch(e){} }")
    pg.wait_for_timeout(250)
    fac = pg.evaluate("""() => {
      const b = document.querySelector('[data-m40="fac"]'); if (!b) return { noButton: true };
      b.click();
      return { show: document.getElementById('modalBg').classList.contains('show'), title: document.getElementById('modalTitle').textContent,
        text: (document.getElementById('modalBody').innerText || '').replace(/\\s+/g, ' ').slice(0, 400) };
    }""")
    print('[S3 fac]', json.dumps(fac, ensure_ascii=False)[:400])
    assert_true(fac.get('show') is True and '새 시설' in fac.get('title', ''), ('S3: 새 시설 모달 열림', fac))
    scan(pg, 'fac-modal', findings)
    pg.evaluate("() => { try { closeModal(); } catch(e){} }")
    pg.wait_for_timeout(120)

    # ⭐ 리뷰 모달
    pg.evaluate("() => { try { window.__HA_M37__.openReviews(); } catch(e){} }")
    pg.wait_for_timeout(300)
    rev = pg.evaluate("() => ({ show: document.getElementById('modalBg').classList.contains('show'), text: (document.getElementById('modalBody').innerText || '').replace(/\\s+/g, ' ').slice(0, 300) })")
    print('[S3 reviews]', json.dumps(rev, ensure_ascii=False)[:300])
    scan(pg, 'reviews-modal', findings)
    assert_true('지은 시설' in rev.get('text', '') and '/5' not in rev.get('text', ''), ('S3: 리뷰 모달 시설 수 = 검증 시설만 (/5 잔재 0)', rev['text']))
    pg.evaluate("() => { try { closeModal(); } catch(e){} }")
    # 4계절 패널 (panelHtml 문자열 포함)
    season = pg.evaluate("""() => {
      let ph = ''; try { ph = window.__HA_M59__.panelHtml(); } catch(e) { ph = 'err:' + e; }
      try { __HA_M59__.openPanel(); } catch(e) {}
      return { ph: ph, body: (document.getElementById('modalBody').innerText || '').slice(0, 300) };
    }""")
    for v in (season.get('ph', ''), season.get('body', '')):
        for m in BAD_RE.finditer(v or ''):
            findings.append({'where': 'season-panel', 'hit': m.group(0), 'ctx': v[max(0, m.start() - 30):m.end() + 30]})
    pg.evaluate("() => { try { closeModal(); } catch(e){} }")
    # 모집 광고 + FA 시장
    pg.evaluate("() => { try { window.__HA_M37__.openRecruit(); } catch(e){} }")
    pg.wait_for_timeout(350)
    scan(pg, 'recruit', findings)
    pg.evaluate("() => { try { closeModal(); } catch(e){} }")
    pg.evaluate("() => { try { window.__HA_M38__.openFA(); } catch(e){} }")
    pg.wait_for_timeout(350)
    scan(pg, 'fa', findings)
    pg.evaluate("() => { try { closeModal(); } catch(e){} }")
    # 운영 탭: 목표 모달 · 시설/목표·알림 문구
    pg.evaluate("() => { try { __HA_M40__.setEasy(false, true); } catch(e){} const b = document.querySelector('.mode-btn[data-mode=\"ops\"]'); b && b.click(); }")
    pg.wait_for_timeout(150)
    pg.evaluate("() => { const c = document.querySelector('#toolStrip [data-tool=\"ops:goals\"]'); c && c.click(); }")
    pg.wait_for_timeout(300)
    scan(pg, 'ops-goals', findings)
    pg.evaluate("() => { try { closeModal(); } catch(e){} }")
    pg.evaluate("() => { const c = document.querySelector('#toolStrip [data-tool=\"ops:reviews\"]'); c && c.click(); }")
    pg.wait_for_timeout(300)
    scan(pg, 'ops-reviews', findings)
    pg.evaluate("() => { try { closeModal(); } catch(e){} }")
    # 구인/인사 모달 등 staff 탭 전체 툴카드 클릭 스캔(모달 열리는 카드만)
    pg.evaluate("() => { const b = document.querySelector('.mode-btn[data-mode=\"staff\"]'); b && b.click(); }")
    pg.wait_for_timeout(150)
    scan(pg, 'staff-tab', findings)
    # 다음 목표 텍스트(m35NextGoal)
    goals = pg.evaluate("""() => { const out = []; try { const g = window.__HA_M35__.nextGoal(); out.push(g ? g.msg : ''); } catch(e) {}
      try { out.push(__HA_M62__.nextGoal()); } catch(e) {}
      try { out.push(__HA_M59__.panelHtml()); } catch(e) {}
      return out; }""")
    for g in goals:
        for m in BAD_RE.finditer(g or ''):
            findings.append({'where': 'goal', 'hit': m.group(0), 'ctx': g[max(0, m.start() - 30):m.end() + 30]})
    print('[S3 findings]', len(findings), json.dumps(findings[:5], ensure_ascii=False))
    assert_true(len(findings) == 0, ('S3: 미구현 시설(수영장·pool 등) 노출 0건', findings[:8]))
    report['S3_hidden'] = {'findings': findings, 'chips': chips, 'zoneCards': zonecards, 'sheetItems': sheet_n['items'], 'facModal': fac}
    assert_true(len(errs) == 0, ('S3 errs', errs[:4]))
    ctx.close()


# =============================================================================
# S4 — 몽글타임 (만족 5연속 → 20초 팁 ×2.0 → 원복 · 재로드 · 중복 0)
# =============================================================================
def scenario_s4_fever(b, URL, report):
    ctx, pg, errs = new_page(b)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1400)
    skip_opening(pg)
    # 방 하나 개설 (수입 이벤트용) 후 기준 팁 측정
    r0 = pg.evaluate("""() => {
      const res = __HA_M62__.choosePackage('natural');
      const G = __HA.G;
      G.spawnT = 99999;
      const w = { id: 'w_fevertest', role: 'cleaner', x: 2, y: 2, tips: 0, xp: 0, lv: 1, stats: { cook: 10, kind: 30, clean: 30, repair: 10, manage: 10 } };
      const t0 = w.tips; window.__HA_M34_H__.staffWorkReward(w, { kind: 'serve' });
      const normalTip = Math.round((w.tips - t0) * 100) / 100;
      // 5연속 만족 → 몽글타임
      for (let i = 0; i < 4; i++) __HA_M62__.noteSatisfied('test');
      const f4 = __HA_M62__.fever();
      __HA_M62__.noteSatisfied('test');
      const f5 = __HA_M62__.fever();
      // 피버 중 추가 만족은 카운트 잠금(중복 발동 0)
      __HA_M62__.noteSatisfied('test');
      const f5b = __HA_M62__.fever();
      const t1 = w.tips; window.__HA_M34_H__.staffWorkReward(w, { kind: 'serve' });
      const feverTip = Math.round((w.tips - t1) * 100) / 100;
      return { built: !!(res && res.zone), normalTip, f4, f5, f5b, feverTip, teamTips: w.tips,
        ui: { chipOn: document.getElementById('m62FeverChip').classList.contains('m62-on'), txt: document.getElementById('m62FeverTxt').textContent,
          fxHidden: document.getElementById('m62FeverFx').hidden, banner: (document.querySelector('.m62-fx-banner') || {}).textContent || '' },
        stats: __HA_M62__.state().stats };
    }""")
    print('[S4 fever]', json.dumps({'normalTip': r0['normalTip'], 'feverTip': r0['feverTip'], 'f4': r0['f4'], 'f5': {k: r0['f5'][k] for k in ('active', 'remain', 'count', 'streak')}, 'ui': r0['ui']}, ensure_ascii=False))
    assert_true(r0['built'] is True, ('S4: 패키지 방 개설', r0))
    assert_true(r0['normalTip'] == 3, ('S4: 평시 서빙 팁 3원', r0['normalTip']))
    assert_true(r0['f4']['streak'] == 4 and r0['f4']['active'] is False, ('S4: 4연속까지는 피버 전', r0['f4']))
    assert_true(r0['f5']['active'] is True and r0['f5']['count'] == 1 and abs(r0['f5']['remain'] - 20) < 1.5 and r0['f5']['streak'] == 0, ('S4: 5연속 → 20초 몽글타임 발동', r0['f5']))
    assert_true(r0['f5b']['count'] == 1 and r0['f5b']['streak'] == 0, ('S4: 피버 중 중복 발동 0', r0['f5b']))
    assert_true(r0['feverTip'] == 6, ('S4: 몽글타임 팁 ×2.0 (3→6원)', r0['feverTip']))
    assert_true(r0['ui']['chipOn'] is True and r0['ui']['fxHidden'] is False and '몽글타임' in r0['ui']['banner'], ('S4: 상단 게이지·글로우/파티클·배너 표시', r0['ui']))
    assert_true(r0['stats']['feverTips'] == 3, ('S4: 피버 추가 팁 누적 3원', r0['stats'].get('feverTips')))

    # 종료 후 원복
    r1 = pg.evaluate("""() => {
      __HA.simulateSeconds(20.6);
      const f = __HA_M62__.fever();
      const w = { id: 'w_fevertest2', role: 'cleaner', x: 2, y: 2, tips: 0, xp: 0, lv: 1, stats: { cook: 10, kind: 30, clean: 30, repair: 10, manage: 10 } };
      window.__HA_M34_H__.staffWorkReward(w, { kind: 'serve' });
      return { f, afterTip: Math.round(w.tips * 100) / 100, fxHidden: document.getElementById('m62FeverFx').hidden,
        chipOn: document.getElementById('m62FeverChip').classList.contains('m62-on'), txt: document.getElementById('m62FeverTxt').textContent,
        ends: __HA_M62__.state().feverEnds };
    }""")
    print('[S4 end]', json.dumps(r1, ensure_ascii=False)[:400])
    assert_true(r1['f']['active'] is False and r1['f']['wasOn'] is False and r1['afterTip'] == 3, ('S4: 20초 종료 후 원복(팁 3원)', r1))
    assert_true(r1['fxHidden'] is True and r1['chipOn'] is False, ('S4: 종료 시 글로우 숨김', r1))

    # 재로드 안전: 피버 도중 저장 → 재로드하면 남은 시간 유지·중복 발동 0
    r2 = pg.evaluate("""() => {
      for (let i = 0; i < 5; i++) __HA_M62__.noteSatisfied('test');
      const f = __HA_M62__.fever();
      __HA.saveState(true);
      return { active: f.active, count: f.count, remain: f.remain };
    }""")
    assert_true(r2['active'] is True and r2['count'] == 2, ('S4: 2회차 몽글타임 발동', r2))
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    skip_opening(pg)
    r3 = pg.evaluate("""() => { const f = __HA_M62__.fever(); return { f, st: __HA_M62__.state(), fx: document.getElementById('m62FeverFx').hidden, chipOn: document.getElementById('m62FeverChip').classList.contains('m62-on') }; }""")
    print('[S4 reload]', json.dumps({'f': {k: r3['f'][k] for k in ('active', 'count', 'remain', 'wasOn')}, 'fx': r3['fx'], 'chipOn': r3['chipOn']}, ensure_ascii=False))
    assert_true(r3['f']['count'] == 2 and (r3['f']['active'] is True or r3['f']['wasOn'] is False), ('S4: 재로드 후 피버 상태 보존·중복 발동 0', r3['f']))
    if r3['f']['active']:
        assert_true(r3['fx'] is False and r3['chipOn'] is True, ('S4: 재로드 후에도 피버 연출 유지', r3))
    report['S4_fever'] = {'r0': {'normalTip': r0['normalTip'], 'feverTip': r0['feverTip'], 'f5': r0['f5'], 'ui': r0['ui']}, 'end': r1, 'reload': r3['f']}
    assert_true(len(errs) == 0, ('S4 errs', errs[:4]))
    ctx.close()


# =============================================================================
# S5 — 단골 & 폴라로이드 (재방문 +25% 팁 1회 · 앨범 n/6 저장·재로드)
# =============================================================================
def scenario_s5_regular_polaroid(b, URL, report):
    ctx, pg, errs = new_page(b)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1400)
    skip_opening(pg)
    r0 = pg.evaluate("""() => {
      const res = __HA_M62__.choosePackage('natural');
      const G = __HA.G; G.spawnT = 99999;
      const roster = __HA.GUEST_ROSTER.filter(k => !k.isCritic);
      const kind = roster[0];
      const g = { id: 'g_testreg', kindId: kind.id, kind: kind, x: 3, y: 3 };
      window.__HA_M34_H__.reviewAfter({ stars: 5, text: '전반적으로 만족스러운 투숙이었어요. 다음에도 꼭 올게요!', guest: '#001 손님', kind: null,
        day: 1, zoneName: '객실 1', factors: { clean: 5, wait: 5, grade: 5, kind: 5, price: 5 } }, g);
      return { built: !!(res && res.zone), kindId: kind.id, regulars: __HA_M62__.regulars(), pol: __HA_M62__.polaroids() };
    }""")
    print('[S5 seed regular]', json.dumps(r0, ensure_ascii=False)[:300])
    assert_true(r0['built'] is True and len(r0['regulars']) == 1 and r0['regulars'][0]['kindId'] == r0['kindId'], ('S5: 만족(4★+) 체크아웃 → 단골 등록', r0['regulars']))
    assert_true('firstCheckin' not in r0['pol'], ('S5: 아직 체크인 전 폴라로이드 없음', r0['pol']))
    assert_true(len(r0['regulars']) <= 8, ('S5: 단골 최대 8명', r0['regulars']))

    # 실제 손님 스폰·체크인 흐름으로 단골 재방문 +25% 팁 1회
    r1 = pg.evaluate("""() => {
      const G = __HA.G;
      let tip = null, regNow = null, polBefore = __HA_M62__.polaroids();
      for (let i = 0; i < 1600 && !tip; i++) {
        if (i % 8 === 0) G.spawnT = 0.2;
        __HA.simulateSeconds(0.25);
        regNow = __HA_M62__.regularNow();
        if (Object.keys(regNow).length) {
          tip = __HA_M62__.lastRegularTip();
        }
      }
      return { tip, regNow, checkins: G.stats.checkins || 0, regularTips: __HA_M62__.state().stats.regularTips,
        regularVisits: __HA_M62__.state().stats.regularVisits, polaroids: __HA_M62__.polaroids(),
        cap: (function () { try { return __HA.guestCap ? __HA.guestCap() : -1; } catch (e) { return -1; } })(),
        cash: Math.round(G.cash * 100) / 100 };
    }""")
    print('[S5 regular re]', json.dumps(r1, ensure_ascii=False)[:500])
    assert_true(r1['tip'] is not None, ('S5: 단골 재방문 발생', r1))
    tip = r1['tip']
    assert_true(tip['pct'] == 0.25 and tip['actualTip'] == 1 and abs(tip['bonus'] - round(tip['actualTip'] * 0.25 * 100) / 100) < 1e-9, ('S5: 단골 보너스 팁 = 실제 팁×25% (M6.2.2)', tip))
    assert_true(r1['regularTips'] == tip['bonus'] and r1['regularVisits'] == 1, ('S5: 단골 팁 1회만 지급', r1['regularTips'], r1['regularVisits']))
    assert_true('firstRegular' in r1['polaroids'], ('S5: 첫 단골 재방문 폴라로이드', r1['polaroids']))

    # 같은 손님 재-체크인 훅 호출해도 중복 팁 0
    r2 = pg.evaluate("""() => {
      const G = __HA.G; const s = __HA_M62__.state();
      const gid = Object.keys(s.regularNow)[0];
      const g = G.guests.find(x => x.id === gid) || { id: gid, state: 'toRoom', stayZoneId: null, kindId: tipkind() };
      function tipkind() { return __HA_M62__.regulars()[0].kindId; }
      const before = __HA_M62__.state().stats.regularTips;
      try { window.__HA_M34_H__.checkinDone(g); } catch (e) {}
      const after = __HA_M62__.state().stats.regularTips;
      return { before, after, paid: __HA_M62__.state().regularTipPaid, pol: __HA_M62__.polaroids() };
    }""")
    print('[S5 no double]', json.dumps({'before': r2['before'], 'after': r2['after']}, ensure_ascii=False))
    assert_true(r2['before'] == r2['after'], ('S5: 단골 보너스 팁 중복 0', r2))

    # 폴라로이드 앨범 UI n/6 + 저장·재로드 보존
    r3 = pg.evaluate("""() => {
      const n = __HA_M62__.polaroids().length;
      document.getElementById('m62AlbumBtn').click();
      const body = document.getElementById('modalBody');
      const title = document.getElementById('modalTitle').textContent;
      const txt = body.innerText.replace(/\\s+/g, ' ');
      const cards = body.querySelectorAll('.m62-pol').length;
      try { closeModal(); } catch (e) {}
      __HA.saveState(true);
      return { n, title, txt: txt.slice(0, 200), cards, badge: document.getElementById('m62AlbumN').textContent };
    }""")
    print('[S5 album]', json.dumps(r3, ensure_ascii=False)[:400])
    assert_true('몽글 폴라로이드 앨범' in r3['title'] and r3['cards'] == 6 and (str(r3['n']) + '/6') in r3['txt'], ('S5: 앨범 n/6 6칸 표시', r3))
    assert_true(r3['badge'] == str(r3['n']) + '/6', ('S5: HUD 앨범 배지 n/6', r3['badge']))
    assert_true('firstCheckin' in r1['polaroids'] or len(r1['polaroids']) >= 2, ('S5: 폴라로이드 누적', r1['polaroids']))

    pg.reload(wait_until='load')
    pg.wait_for_timeout(1400)
    skip_opening(pg)
    r4 = pg.evaluate("""() => ({ pol: __HA_M62__.polaroids(), regulars: __HA_M62__.regulars(), badge: document.getElementById('m62AlbumN').textContent, regN: document.getElementById('m62RegN').textContent })""")
    print('[S5 reload]', json.dumps(r4, ensure_ascii=False)[:300])
    assert_true(r4['pol'] == r1['polaroids'] and len(r4['pol']) >= 2, ('S5: 재로드 후 폴라로이드 보존', r4['pol'], r1['polaroids']))
    assert_true(r4['regulars'] == r0['regulars'] and r4['badge'] == str(len(r4['pol'])) + '/6' and r4['regN'] == '1', ('S5: 재로드 후 단골·앨범 배지 보존', r4))
    report['S5_regular_polaroid'] = {'regulars': r0['regulars'], 'tip': r1['tip'], 'polaroids': r1['polaroids'], 'album': r3, 'reload': r4}
    assert_true(len(errs) == 0, ('S5 errs', errs[:4]))
    ctx.close()


# =============================================================================
# S6 — 카운터만 시작 (신규 게임 전용): 공간·손실 0·미션 타이밍
# =============================================================================
def scenario_s6_counter_start(b, URL, report):
    ctx, pg, errs = new_page(b)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1400)
    skip_opening(pg)
    r0 = pg.evaluate("""() => {
      const G = __HA.G;
      const z = G.zones[0];
      const walls = [];
      for (let y = 0; y < G.rows; y++) for (let x = 0; x < G.cols; x++) { const t = G.tiles[y][x]; if (t && (t.wall || t.door)) walls.push([x, y, t.wall ? 'w' : 'd']); }
      return { zones: G.zones.map(z => ({ t: z.type, n: z.name, s: z.status, x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2 })),
        insts: G.instances.map(i => ({ item: i.itemId, x: i.x, y: i.y, st: i.state })),
        staff: G.staff.map(s => s.role), cash: G.cash, wallsN: walls.length, walls: walls,
        m62: __HA_M62__.state(), mission: __HA_M62__.mission(), entry: G.entry, cols: G.cols, rows: G.rows };
    }""")
    print('[S6 start]', json.dumps({'zones': r0['zones'], 'insts': r0['insts'], 'staff': r0['staff'], 'cash': r0['cash'], 'm62': {k: r0['m62'][k] for k in ('counterStart', 'firstRoomDone')}, 'mission': r0['mission']}, ensure_ascii=False)[:700])
    assert_true(len(r0['zones']) == 1 and r0['zones'][0]['t'] == 'lobby' and r0['zones'][0]['s'] == 'valid', ('S6: 로비(카운터)만 시작 — 위쪽 3공간·왼쪽 완성 공간 없음', r0['zones']))
    assert_true(len(r0['insts']) == 1 and r0['insts'][0]['item'] == 'LOB01', ('S6: 카운터(프런트) 1개만', r0['insts']))
    assert_true(sorted(r0['staff']) == ['cleaner', 'reception'], ('S6: 기본 직원 접수+청소 2명', r0['staff']))
    assert_true(r0['m62']['counterStart'] is True and r0['m62']['firstRoomDone'] is False, ('S6: 신규 게임 카운터만 시작 플래그', r0['m62']))
    assert_true(r0['mission']['counterStart'] is True and r0['mission']['shown'] is False and r0['mission']['visible'] is False, ('S6: 첫 방 전 미션 미등장', r0['mission']))
    # 위쪽 3공간(옛 스타터 객실·복도) 없음: 로비(6..9,10..12) 밖에 zone 없음 · walls는 로비 테두리(<=26개)만
    assert_true(r0['wallsN'] <= 26, ('S6: 로비 외 벽/문 없음', r0['wallsN']))

    # 첫 방 완성 전: 손님 도착 0 · 영업 손실 0
    r1 = pg.evaluate("""() => {
      const G = __HA.G; const cash0 = G.cash; const day0 = G.day;
      let guestsSeen = 0;
      G.spawnT = 0.1;
      for (let i = 0; i < 720; i++) {   /* 180초(하루 이상) */
        __HA.simulateSeconds(0.25);
        if (G.guests.length > guestsSeen) guestsSeen = G.guests.length;
        if (G.spawnT < 1) G.spawnT = 1;
      }
      const hist = (G.history || []).slice(0, 4).map(r => ({ expTotal: r.expTotal, wages: r.wages, maint: r.maint, power: r.power, m62Free: !!r.m62Free }));
      return { guestsSeen, cash: Math.round(G.cash * 100) / 100, cash0, day: G.day, hist, mission: __HA_M62__.mission(), firstRoomDone: __HA_M62__.state().firstRoomDone };
    }""")
    print('[S6 pre-room]', json.dumps({'guestsSeen': r1['guestsSeen'], 'cash': r1['cash'], 'cash0': r1['cash0'], 'day': r1['day'], 'hist': r1['hist']}, ensure_ascii=False)[:500])
    assert_true(r1['guestsSeen'] == 0, ('S6: 첫 방 완성 전 손님 도착 0', r1['guestsSeen']))
    assert_true(r1['cash'] == r1['cash0'], ('S6: 첫 방 완성 전 영업 손실 0(잔액 변화 0)', r1['cash'], r1['cash0']))
    assert_true(all(h['expTotal'] == 0 and h['wages'] == 0 and h['maint'] == 0 and h['power'] == 0 for h in r1['hist']), ('S6: 일일 정산 지출 0', r1['hist']))
    assert_true(r1['day'] >= 2 and r1['mission']['shown'] is False and r1['firstRoomDone'] is False, ('S6: 날짜 넘어가도 첫 방 전 미션 없음', r1['day'], r1['mission']))

    # 튜토리얼: 첫 방 1단계 안내(＋ 방 붙이기 타겟)
    tut = pg.evaluate("""() => { const st = __HA_M46__ ? (function(){ try { return __HA_M46__.tutorialStep ? __HA_M46__.tutorialStep() : null; } catch (e) { return 'err:' + e; } })() : null;
      const gd = document.getElementById('m46Guide'); return { step: st, guideShown: gd ? !gd.hidden : false }; }""")
    print('[S6 tut]', json.dumps(tut, ensure_ascii=False)[:300])
    assert_true(tut['step'] and tut['step']['key'] == 'm62room' and tut['step']['n'] == 1, ('S6: 카운터 시작 튜토리얼 = 첫 방 1단계', tut))

    # 패키지로 첫 방 개설 (＋방 붙이기 → 카드 선택)
    r2 = pg.evaluate("""() => {
      const G = __HA.G, t0 = G.gameTime, cash0 = G.cash;
      const b = document.querySelector('#m40Easy [data-m40="room"]'); b && b.click();
      /* M6.3.1 복도우선 루트 적응: 첫 [+ 방] → 중앙 복도(1,515원) 확정 → 다시 [+ 방] → 테마 카드 */
      const cf = document.querySelector('[data-m63corfirstok]'); if (cf) { cf.click(); document.querySelector('#m40Easy [data-m40="room"]').click(); }
      const cards = document.querySelectorAll('[data-m62pkg]').length;
      document.querySelector('[data-m62pkg="natural"]').click();
      const s = __HA_M62__.state(), z = G.zones.find(x => x.type === 'room');
      return { cards, zone: z ? { id: z.id, status: z.status } : null, cashDelta: cash0 - G.cash,
        firstRoomDone: s.firstRoomDone, doneAt: s.firstRoomDoneAt, restUntil: s.restUntil, now: G.gameTime, t0,
        restLen: s.restUntil - s.firstRoomDoneAt, mission: __HA_M62__.mission(), tutDone: G.tutDone, spawnT: G.spawnT };
    }""")
    print('[S6 first room]', json.dumps(r2, ensure_ascii=False)[:500])
    assert_true(r2['cards'] == 3 and r2['zone'] and r2['zone']['status'] == 'valid', ('S6: 첫 방 패키지 개설', r2))
    assert_true(r2['firstRoomDone'] is True and abs(r2['cashDelta'] - 1915) < 0.01, ('S6: 중앙 복도 1,515원 + 첫 방 400원 결제', r2))
    assert_true(60 <= r2['restLen'] <= 120, ('S6: 휴식 60~120초 범위', r2['restLen']))
    assert_true(r2['mission']['shown'] is False and r2['mission']['visible'] is False, ('S6: 첫 방 완성 직후 미션 미등장', r2['mission']))
    assert_true(r2['tutDone'] is True, ('S6: 첫 방 완성 시 튜토리얼 완료', r2))

    # active 60~120초(기본 90초) 뒤 등장 — M6.2.2: 배속 무관 실제 활성 wall-clock(restRemainingMs)
    r3 = pg.evaluate("""() => {
      const G = __HA.G; G.spawnT = 99999; G.guests.length = 0;
      __HA_M62__.advanceActiveMs(59000);
      const at59 = __HA_M62__.mission();
      __HA_M62__.advanceActiveMs(32000);
      const at91 = __HA_M62__.mission();
      const el = document.getElementById('m62Mission');
      return { at59, at91, ui: el ? { hidden: el.hidden, text: el.textContent.replace(/\\s+/g, ' ') } : null };
    }""")
    print('[S6 mission]', json.dumps({'at59': r3['at59'], 'at91': {k: r3['at91'][k] for k in ('shown', 'visible', 'progress', 'title', 'restUntil')}, 'ui': r3['ui']}, ensure_ascii=False)[:500])
    assert_true(r3['at59']['shown'] is False and r3['at59']['visible'] is False, ('S6: 59초 시점 미션 미등장', r3['at59']))
    assert_true(r3['at91']['shown'] is True and r3['at91']['visible'] is True and r3['at91']['counterStart'] is True, ('S6: 휴식 후 첫 계절 미션 등장', r3['at91']))
    assert_true(r3['at91']['title'].find('미션') != -1 and r3['at91']['title'].find('손님 3명') != -1, ('S6: 첫 계절 미션 문구', r3['at91']['title']))
    assert_true(r3['ui'] and r3['ui']['hidden'] is False and '미션' in r3['ui']['text'], ('S6: 미션 카드 UI 표시', r3['ui']))

    # 미션 완료: 손님 3명 맞이 → 보너스 +150원 (M6.2.2 계절 퀘스트와 통일)
    r4 = pg.evaluate("""() => {
      const G = __HA.G;
      const cash0 = G.cash; const before = __HA_M62__.mission().progress;
      G.stats.checkins = (G.stats.checkins || 0) + 3;
      __HA.simulateSeconds(0.5);
      const m = __HA_M62__.mission();
      const el = document.getElementById('m62Mission');
      return { before, m, cashDelta: Math.round((G.cash - cash0) * 100) / 100, uiHidden: el ? el.hidden : null, toast: (document.getElementById('toast') || {}).textContent || '' };
    }""")
    print('[S6 mission done]', json.dumps({'m': {k: r4['m'][k] for k in ('shown', 'done', 'visible', 'progress')}, 'cashDelta': r4['cashDelta'], 'uiHidden': r4['uiHidden']}, ensure_ascii=False)[:400])
    assert_true(r4['m']['done'] is True and r4['m']['visible'] is False and r4['uiHidden'] is True, ('S6: 미션 완료 시 카드 숨김', r4['m']))
    assert_true(r4['cashDelta'] == 150, ('S6: 미션 완료 보너스 +150원', r4['cashDelta']))

    # 기존 저장 호텔 무변경: 카운터 시작 플래그 없는 스냅샷 복원 → counterStart=false, 미션·차단 0
    r5 = pg.evaluate("""() => {
      const snap = JSON.parse(JSON.stringify(__HA.snapshot()));
      delete snap.m62;
      const ok = __HA.restoreSnap(snap);
      const s = __HA_M62__.state();
      return { ok, counterStart: s.counterStart, firstRoomDone: s.firstRoomDone, mission: __HA_M62__.mission() };
    }""")
    print('[S6 legacy]', json.dumps(r5, ensure_ascii=False)[:300])
    assert_true(r5['ok'] is True and r5['counterStart'] is False and r5['mission']['visible'] is False, ('S6: 기존 저장 호텔(snap.m62 없음) 무변경', r5))
    report['S6_counter_start'] = {'start': {'zones': r0['zones'], 'insts': r0['insts'], 'wallsN': r0['wallsN']}, 'preRoom': r1, 'tut': tut, 'firstRoom': r2,
        'mission': {'at59': r3['at59'], 'at91': r3['at91'], 'ui': r3['ui']}, 'done': r4, 'legacy': r5}
    assert_true(len(errs) == 0, ('S6 errs', errs[:4]))
    ctx.close()


# =============================================================================
# S7 — 스크린샷 3장
# =============================================================================
def scenario_s7_shots(b, URL, report):
    tmp = DATA / 'm62_shots'
    tmp.mkdir(parents=True, exist_ok=True)
    ctx, pg, errs = new_page(b)
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1400)
    skip_opening(pg)
    # 1) 카운터만 시작 깔끔한 1일차 화면
    pg.evaluate("""() => { try { if (document.getElementById('guidePill')) document.getElementById('guidePill').classList.remove('show'); } catch(e){} try { const g=document.getElementById('m46Guide'); if(g) { g.hidden=true; g.style.display='none'; } } catch(e){} try { const gb=document.getElementById('m46ActBtn'); if(gb) gb.blur(); } catch(e){} const t=document.getElementById('toast'); if(t) t.classList.remove('show'); }""")
    pg.wait_for_timeout(300)
    shot_counter = SHOTS / 'm62_pure_counter_start.png'
    pg.screenshot(path=str(shot_counter))
    print('[S7 counter shot]', str(shot_counter))

    # 2) 테마 패키지 3종 카드(3탭) — 모달
    pg.evaluate("() => { const b = document.querySelector('#m40Easy [data-m40=\"room\"]'); b && b.click(); }")
    pg.wait_for_timeout(350)
    pg.screenshot(path=str(tmp / 'm62_pkg_modal_raw.png'))

    # 3) 시설 메뉴(미구현 0건) — 스테이지 2 새 시설 모달
    pg.evaluate("() => { try { closeModal(); } catch(e){} __HA.G.goals.completed = 2; __HA.G.goals.achieved = [0,1]; __HA.G.cash = 99999; try { __HA.refreshZones(); } catch(e){} }")
    pg.wait_for_timeout(250)
    pg.evaluate("() => { const b = document.querySelector('[data-m40=\"fac\"]'); b && b.click(); }")
    pg.wait_for_timeout(350)
    pg.screenshot(path=str(tmp / 'm62_fac_modal_raw.png'))
    pg.evaluate("() => { const b = document.getElementById('modalClose'); if (b) b.click(); else { const bg = document.getElementById('modalBg'); if (bg) bg.click(); } }")
    pg.wait_for_timeout(200)
    shot_pkg = compose([str(tmp / 'm62_pkg_modal_raw.png'), str(tmp / 'm62_fac_modal_raw.png')],
                       'M6.2 — 방 만들기 3탭(테마 패키지 3종) + 미구현 시설 0건',
                       '빈 방 자리 → 테마 카드 선택 2탭 완성 · 수영장(pool) 등 미구현 시설은 새 시설 메뉴에서도 숨김(0건)',
                       ['테마 패키지 3종 (가격·구성·예상 1박 수익)', '새 시설 — 레스토랑·바·스파·헬스장만 (수영장 0)'],
                       '포트폴리오: 포근 내추럴 400 · 허니 우드 800(팁+15%) · 클라우드 화이트 1,400(객실료↑)',
                       str(SHOTS / 'm62_package_3tap_and_no_pool.png'))
    print('[S7 pkg shot]', shot_pkg)

    # 4) 몽글타임 피버 + 폴라로이드 앨범
    pg.evaluate("""() => {
      try { __HA_M40__.setEasy(true, true); } catch(e){}
      const G = __HA.G; G.spawnT = 99999;
      try { __HA_M62__.choosePackage('honey'); } catch(e){}
      for (let i = 0; i < 5; i++) __HA_M62__.noteSatisfied('shot');
    }""")
    pg.wait_for_timeout(500)
    pg.evaluate("""() => { const G = __HA.G; try { const g=document.getElementById('m46Guide'); if(g) { g.hidden=true; g.style.display='none'; } } catch(e){} try { const t=document.getElementById('toast'); if (t) t.classList.remove('show'); } catch(e){} }""")
    pg.wait_for_timeout(150)
    pg.screenshot(path=str(tmp / 'm62_fever_raw.png'))
    pg.evaluate("() => { document.getElementById('m62AlbumBtn').click(); }")
    pg.wait_for_timeout(350)
    pg.screenshot(path=str(tmp / 'm62_album_raw.png'))
    fever_state = pg.evaluate("() => __HA_M62__.fever()")
    shot_fever = compose([str(tmp / 'm62_fever_raw.png'), str(tmp / 'm62_album_raw.png')],
                         'M6.2 — 몽글타임 피버 + 몽글 폴라로이드 앨범',
                         '만족 5연속 → 20초 팁 ×2.0(글로우·하트/음표 파티클) · 폴라로이드 6종 순간 n/6 앨범',
                         ['몽글타임 발동(상단 게이지 ×2.0 · 글로우/파티클)', '몽글 폴라로이드 앨범 (n/6 · 6칸)'],
                         '단골 재방문 +25% 팁 · 앨범은 저장·재로드 보존 · 종료 시 원복(중복 0)',
                         str(SHOTS / 'm62_mongle_time_and_polaroid.png'))
    print('[S7 fever shot]', shot_fever, 'fever', fever_state.get('active'))
    report['S7_shots'] = {'counter': str(shot_counter), 'package': shot_pkg, 'mongle': shot_fever}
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
    rp = DATA / 'm62_report.json'
    report = {'build': BUILD, 'title': 'M6.2 단순화(패키지3탭)·미구현 숨김·몽글타임·단골·폴라로이드·카운터만 시작 QA'}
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
                scenario_s2_package(b, URL, report)
            if kinds is None or 's3' in kinds:
                scenario_s3_hidden(b, URL, report)
            if kinds is None or 's4' in kinds:
                scenario_s4_fever(b, URL, report)
            if kinds is None or 's5' in kinds:
                scenario_s5_regular_polaroid(b, URL, report)
            if kinds is None or 's6' in kinds:
                scenario_s6_counter_start(b, URL, report)
            if kinds is None or 's7' in kinds:
                scenario_s7_shots(b, URL, report)
        finally:
            b.close()
    srv.shutdown()
    rp.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    if kinds is None:
        print('\n[ALL PASS] M6.2 QA — report:', str(rp))
    else:
        print('\n[PASS] M6.2 QA (%s)' % only)


if __name__ == '__main__':
    main()
