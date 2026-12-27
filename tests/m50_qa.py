#!/usr/bin/env python3
"""M5.0 QA — 클린 뷰(라벨 제로) · 창작 동물 도감 · 황금 벨 스카우트 · 그랜드 오픈 컷신.

검증 (WebGL 완전 차단 헤드리스 Chromium)
 A  정적: BUILD=M5.1 · __HA_M50__ · ops:m50cut · staff:dex/bell · ha_m50_* 키 · 외부 에셋 0
 B  384×824
   B1 부팅: BUILD=M5.1 · 3d-iso · 라벨 토글 버튼 존재 · 기본 OFF
   B2 클린 뷰: 라벨 OFF(구역/직원 이름표 0) · 바닥재/러그(복도 러너 · 객실 등급 러그 1/2/3★ · 레스토랑 체크 · 로비 웰컴 러그)
      · ⚠ N 경고 1개 압축 + 탭 시 상세 목록 펼침/점프 · 생각 말풍선 동시 최대 1개
      · 구역 카드 글씨 반토막(아이콘+제목+크기) · 라벨 ON/OFF 토글 동작 · 탭한 구역만 이름표
      · 스크린샷 screenshots/m50_clean_view.png
   B3 그랜드 오픈 컷신: 레스토랑 최초 완공 시 자동 발동(레터박스·배너·직원 이모지·콘페티·카메라 줌인/패닝)
      · 건너뛰기 → 카메라 복귀 · 운영 탭 [🎬 그랜드 오픈 컷신] 목록 → 재생 → 5초 후 자연 종료 · 카메라 복귀
      · 스크린샷 screenshots/m50_grand_open_cutscene.png
   B4 황금 벨 스카우트: 직원 탭 카드 · 구인광고 모달 진입 · 확률표/천장/무현금 공개 · 무료 조회 + 벨 딩
      · 3초 내 후보 공개(대사·5대 스탯·추천 역할·만능 멀티 포지션·확정 고용가) · 무료 패스 · 영입 → 도감 해금 연출 + 실제 직원 배치
      · 천장 10회/30회 · 확률 분포(40/30/18/9/3%) · 스크린샷 screenshots/m50_bell_scout.png
   B5 창작 동물 도감: 직원 탭 진입 · 수집 X/14 게이지 · 직군 필터 7칩 · 미보유 실루엣+???+힌트 · 보유 컬러+이름+★+대사
      · 만능 멀티 포지션/추천 배지 · 마일스톤 3/7/14종 1회 보상 · 스크린샷 screenshots/m50_animal_dex.png
   B6 새로고침 후 ha_m50_* 상태 유지 · 기존 호텔 저장값 무오염
 C  384×369 미니: 라벨 토글 버튼이 우측 툴바·뷰포트 안 · ⚠ N 배지/상세 목록 겹침 0 · 도감/황금 벨 모달 가로 넘침 0 · 컷신 건너뛰기 hit
출력: data/m50_qa_report.json
"""
import os
import sys
import re
import json
import time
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


def overlap(a, b, eps=0.5):
    if a is None or b is None:
        return 0
    w = min(a['x1'], b['x1']) - max(a['x0'], b['x0'])
    h = min(a['y1'], b['y1']) - max(a['y0'], b['y0'])
    return (w * h) if (w > eps and h > eps) else 0


def rect_of(pg, sel):
    return pg.evaluate("""(s) => { const e = document.querySelector(s); if (!e) return null;
        const cs = getComputedStyle(e); if (e.hidden || cs.display === 'none' || cs.visibility === 'hidden') return null;
        const b = e.getBoundingClientRect(); if (b.width < 1.5 || b.height < 1.5) return null;
        return { x0: b.left, y0: b.top, x1: b.right, y1: b.bottom, w: b.width, h: b.height }; }""", sel)


def click_sel(pg, sel, wait=320, label=''):
    r = rect_of(pg, sel)
    assert_true(r is not None, 'click_sel: 요소 없음/숨김 ' + sel + ' ' + label)
    pg.mouse.click((r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2)
    pg.wait_for_timeout(wait)
    return r


def hit_test(pg, sel):
    return pg.evaluate("""(s) => { const e = document.querySelector(s); if (!e) return false;
        const cs = getComputedStyle(e); if (e.hidden || cs.display === 'none' || cs.visibility === 'hidden') return false;
        const r = e.getBoundingClientRect(); if (r.width < 2 || r.height < 2) return false;
        const pts = [[r.left + r.width / 2, r.top + r.height / 2], [r.left + 5, r.top + r.height / 2], [r.right - 5, r.top + r.height / 2]];
        for (const p of pts) { const h = document.elementFromPoint(Math.max(0, Math.min(window.innerWidth - 1, p[0])), Math.max(0, Math.min(window.innerHeight - 1, p[1]))); if (!h || (h !== e && !e.contains(h))) return false; }
        return true; }""", sel)


def wait_js(pg, js, pred=None, timeout_ms=4000, step=100):
    n = int(timeout_ms / step)
    v = None
    for _ in range(n):
        v = pg.evaluate(js)
        if (pred is None and bool(v)) or (pred is not None and pred(v)):
            return v
        pg.wait_for_timeout(step)
    return v


def dblclick_title(pg):
    r = rect_of(pg, '.m34-title')
    assert_true(r is not None, '인트로 타이틀 없음')
    pg.mouse.dblclick((r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2)


def boot_into_scenario(pg):
    """인트로 → 새 호텔 → M5.0 시나리오 상태 (튜토리얼 완료 확정 · 코인 지급 · M5.0 상태 초기화)."""
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1600)
    dblclick_title(pg)
    pg.wait_for_timeout(700)
    pg.evaluate("() => { try { __HA_M49__.suppressPending(); } catch (e) {} }")
    pg.evaluate("""() => {
        __HA_M49__.suppressPending();
        __HA_M50__.resetDex(); __HA_M50__.resetBell(); __HA_M50__.resetCutSeen(); __HA_M50__.setLabels(false);
        __HA.newGoshiwonGame(); __HA_M49__.suppressPending();
        const G = __HA.G; G.cash = 90000; G.goals.completed = 2;
        __HA_M46__.complete(); __HA_M46__.guide.ok(); __HA_M49__.clearReactionDom();
        try { __HA_M40__.setEasy(false); } catch (eE) {}
    }""")
    pg.wait_for_timeout(450)


def build_preset(pg, key):
    """완성형 세트를 실제 빌드 버튼 클릭으로 짓는다 (M4.6 흐름 그대로)."""
    pg.evaluate("(k) => { __HA_M46__.startPreset(k); }", key)
    pg.wait_for_timeout(320)
    r = rect_of(pg, '#m43BuildBtn')
    assert_true(r is not None, 'preset build btn missing: ' + key)
    pg.mouse.click((r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2)
    pg.wait_for_timeout(360)


def close_inspector(pg):
    if pg.evaluate("() => { const p = document.getElementById('inspectPanel'); return !!(p && p.classList.contains('show')); }"):
        click_sel(pg, '#inspectClose', 200, 'close inspector')


def deselect(pg):
    """빈 잔디(구역/가구 없는 칸)를 탭해 선택 해제."""
    close_inspector(pg)
    for i in range(14):
        pt = pg.evaluate("""(i) => { const G = __HA.G; const v = window.__HA_VIEW3D__; const vp = document.getElementById('viewport'); const vr = vp.getBoundingClientRect();
            const busy = new Set();
            for (const z of G.zones) for (const c of z.cells) busy.add(c[0] + ',' + c[1]);
            for (const it of G.instances) busy.add(it.x + ',' + it.y);
            const cand = [];
            for (let sy = vr.top + 14; sy < vr.bottom - 14; sy += 22) {
              for (let sx = vr.left + 14; sx < vr.right - 50; sx += 22) {
                const top = document.elementFromPoint(sx, sy);
                if (!top || !(top.id === 'm3Canvas' || top === vp)) continue;
                const w = v.unproject(sx - vr.left, sy - vr.top);
                const tx = Math.floor(w.x), ty = Math.floor(w.z);
                if (tx < 0 || ty < 0 || tx >= G.cols || ty >= G.rows) continue;
                const t = G.tiles[ty][tx]; if (!t || t.floor !== 'grass' || t.wall || t.door) continue;
                if (busy.has(tx + ',' + ty)) continue;
                // 캐릭터 근처도 피한다
                let nearC = false;
                for (const c of G.guests) if (Math.hypot(c.x - tx, c.y - ty) < 1.5) nearC = true;
                for (const c of G.staff) if (Math.hypot(c.x - tx, c.y - ty) < 1.5) nearC = true;
                if (nearC) continue;
                cand.push([sx, sy]);
              }
            }
            if (!cand.length) return null; return cand[i % cand.length]; }""", i)
        if not pt:
            break
        pg.mouse.click(pt[0], pt[1])
        pg.wait_for_timeout(200)
        still_sel = pg.evaluate("() => { const names = __HA.G.zones.map(z => z.name); const lbl = __HA_DEBUG__().labels.map(l => l.text); return lbl.some(t => names.some(n => t.indexOf(n) >= 0)); }")
        if not still_sel:
            return True
    print('[deselect debug]', pg.evaluate("""() => { const vp = document.getElementById('viewport'); const vr = vp.getBoundingClientRect(); const tops = {};
        for (let sy = vr.top + 14; sy < vr.bottom - 14; sy += 40) for (let sx = vr.left + 14; sx < vr.right - 50; sx += 40) { const t = document.elementFromPoint(sx, sy); const k = t ? (t.id || t.className || t.tagName) : 'null'; tops[k] = (tops[k] || 0) + 1; }
        return { labels: __HA_DEBUG__().labels.map(l => l.text), insp: document.getElementById('inspectPanel').classList.contains('show'), modal: document.getElementById('modalBg').classList.contains('show'), tops, vr: [Math.round(vr.left), Math.round(vr.top), Math.round(vr.right), Math.round(vr.bottom)], cam: __HA_VIEW3D__.camState() }; }"""))
    return False


def cur_debug(pg):
    return pg.evaluate("""() => { const d = __HA_DEBUG__(); return { labels: d.labels.map(l => l.text), staffTags: d.staffTags, floorDecor: d.floorDecor,
        m50: d.m50, bubbles: d.bubbles, thoughts: d.thoughts, mode: d.mode, build: d.build, ppu: d.ppu, viewW: d.viewW, viewH: d.viewH }; }""")


# =============================================================================
# B — 384×824
# =============================================================================
def run_full(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))

    # ---------- B1 부팅 ----------
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1600)
    boot = pg.evaluate("""() => ({ intro: __HA_M34__.isIntroOpen(), build: __HA_DIAG__.build, mode: __HA_DEBUG__().mode,
        m50: !!window.__HA_M50__, sp: __HA_M50__.species().length, chips: __HA_M50__.chips().map(c => c.label),
        lblBtn: (function () { const b = document.getElementById('m50LabelBtn'); return b ? { on: b.getAttribute('data-on'), hit: null, inSide: !!b.closest('.side-tools') } : null; })(),
        lblOn: __HA_M50__.labelsOn(), dex: __HA_M50__.dexState(), bell: __HA_M50__.bellState() })""")
    print('[B1 boot]', json.dumps({k: boot[k] for k in ('intro', 'build', 'mode', 'm50', 'sp', 'lblOn')}, ensure_ascii=False))
    assert_true(boot['intro'] is True and boot['build'] == 'M5.1' and boot['mode'] == '3d-iso' and boot['m50'] is True, boot)
    assert_true(boot['sp'] == 14 and boot['chips'] == ['전체', '프런트', '청소', '요리', '수리', '바', '경영'], boot)
    assert_true(boot['lblBtn'] is not None and boot['lblBtn']['on'] == '0' and boot['lblBtn']['inSide'] is True, boot['lblBtn'])
    assert_true(boot['lblOn'] is False, 'labels must default OFF')
    report['B1_boot'] = boot

    # ---------- 시나리오 준비 ----------
    dblclick_title(pg)
    pg.wait_for_timeout(700)
    assert_true(pg.evaluate("() => __HA_M49__.openingState().visible") is True, 'm49 opening should show on new hotel')
    pg.evaluate("""() => {
        __HA_M49__.suppressPending();
        __HA_M50__.resetDex(); __HA_M50__.resetBell(); __HA_M50__.resetCutSeen(); __HA_M50__.setLabels(false);
        __HA.newGoshiwonGame(); __HA_M49__.suppressPending();
        const G = __HA.G; G.cash = 90000; G.goals.completed = 2;
        __HA_M46__.complete(); __HA_M46__.guide.ok(); __HA_M49__.clearReactionDom();
        try { __HA_M40__.setEasy(false); } catch (eE) {}
    }""")
    pg.wait_for_timeout(450)
    gs = pg.evaluate("() => { const g = __HA_M46__.guideState(); return { active: g.active, tutDone: __HA.G.tutDone, st: __HA_M46__.state() }; }")
    assert_true(gs['active'] is False and gs['tutDone'] is True and gs['st']['done'] is True, gs)
    assert_true(hit_test(pg, '#m50LabelBtn'), 'label btn not hit after scenario setup')

    # 객실 1·2·3★ 완성 (시설 컷신 대상 아님 · 복도/로비 러그는 고시원 스타터 구역에서 확인)
    for k in ['room1', 'room2', 'room3']:
        build_preset(pg, k)
        pg.wait_for_timeout(120)
    pg.evaluate("() => { __HA_M49__.clearReactionDom(); }")
    deselect(pg)
    pg.wait_for_timeout(400)

    # ---------- B2 클린 뷰 ----------
    zones = pg.evaluate("() => __HA.G.zones.map(z => ({ t: z.type, st: z.status, g: z.grade, n: z.name }))")
    assert_true(sum(1 for z in zones if z['t'] == 'room' and z['st'] == 'valid') >= 3, ('rooms invalid', zones))
    d = cur_debug(pg)
    fd = d['floorDecor']
    kinds = {f['type']: f for f in fd}
    assert_true('corridor' in kinds and kinds['corridor']['kind'] == 'runner', ('corridor runner missing', fd))
    assert_true('lobby' in kinds and kinds['lobby']['kind'] == 'welcome', ('lobby welcome rug missing', fd))
    room_cols = sorted(set(f['color'] for f in fd if f['type'] == 'room'))
    assert_true(set(room_cols) == {'#CFE8F5', '#FBD8C7', '#E2D4F4'}, ('room grade rugs 1/2/3 colors', room_cols, fd))
    assert_true(d['m50']['labelsOn'] is False, d['m50'])
    assert_true(all(not s['shown'] for s in d['staffTags']), ('staff labels should be hidden', d['staffTags']))
    lbl_txt = ' '.join(d['labels'])
    assert_true('복도' not in lbl_txt and '로비' not in lbl_txt and '객실' not in lbl_txt, ('zone labels should be hidden in clean view', d['labels']))
    print('[B2 clean] floorDecor types=', [f['type'] + ':' + f['kind'] for f in fd], 'labels=', d['labels'])
    report['B2_clean_base'] = {'floorDecor': fd, 'labels': d['labels'], 'roomCols': room_cols, 'zones': len(zones)}

    # ⚠ N 경고 1개 압축
    pg.evaluate("""() => { const G = __HA.G; const insts = G.instances.filter(i => i.state === 'ready' && i.itemId !== 'LOB01');
        if (insts[0]) { insts[0].state = 'broken'; insts[0].broken = true; }
        if (insts[1]) { insts[1].state = 'dirty'; } }""")
    pg.wait_for_timeout(700)
    a1 = pg.evaluate("""() => { const strip = document.getElementById('alertStrip');
        return { al: __HA_M50__.alerts(), pill: (function () { const p = document.getElementById('m50AlertPill'); return p ? { text: p.textContent.trim(), n: p.getAttribute('data-n') } : null; })(),
          badges: strip.querySelectorAll('.alert-badge').length, inner: strip.innerText.trim() }; }""")
    print('[B2 alerts]', json.dumps(a1, ensure_ascii=False))
    assert_true(a1['pill'] is not None and a1['pill']['text'] == '⚠ 2' and a1['pill']['n'] == '2', ('compact alert pill', a1))
    assert_true(a1['badges'] == 1 and len(a1['al']) == 2, ('alert must be ONE compact badge', a1))
    # 탭 → 상세 목록 펼침
    click_sel(pg, '#m50AlertPill', 300, 'alert pill')
    pop = pg.evaluate("""() => { const p = document.getElementById('m50AlertPop'); if (!p || p.hidden) return null; const r = p.getBoundingClientRect();
        return { rows: p.querySelectorAll('.m50-alert-row').length, text: p.innerText.replace(/\\s+/g, ' '), x0: r.left, y0: r.top, x1: r.right, y1: r.bottom, expanded: document.getElementById('m50AlertPill').getAttribute('aria-expanded') }; }""")
    assert_true(pop is not None and pop['rows'] == 2 and '고장' in pop['text'] and pop['expanded'] == 'true', ('alert popover', pop))
    assert_true(pop['x0'] >= -1 and pop['x1'] <= 385 and pop['y0'] >= 0 and pop['y1'] <= 824, ('alert pop offscreen', pop))
    # 상세 항목 탭 → 점프 + 닫힘
    cam_before = pg.evaluate("() => __HA_VIEW3D__.camState()")
    click_sel(pg, '#m50AlertPop .m50-alert-row.jump', 350, 'alert row jump')
    pop2 = pg.evaluate("() => { const p = document.getElementById('m50AlertPop'); const c = __HA_VIEW3D__.camState(); return { hidden: p.hidden, cam: c }; }")
    assert_true(pop2['hidden'] is True, ('alert pop should close after jump', pop2))
    assert_true(abs(pop2['cam']['gx'] - cam_before['gx']) > 0.05 or abs(pop2['cam']['gz'] - cam_before['gz']) > 0.05, ('alert jump should move camera', cam_before, pop2['cam']))
    # 다시 열고 닫기
    click_sel(pg, '#m50AlertPill', 260, 'alert pill reopen')
    assert_true(pg.evaluate("() => !document.getElementById('m50AlertPop').hidden") is True, 'alert pop reopen')
    click_sel(pg, '#m50AlertPill', 260, 'alert pill close')
    assert_true(pg.evaluate("() => document.getElementById('m50AlertPop').hidden") is True, 'alert pop close')
    report['B2_alert'] = {'pill': a1, 'pop': pop}

    # 손님 생각 말풍선 동시 최대 1개
    pg.evaluate("() => { __HA.simulateSeconds(45); }")
    pg.wait_for_timeout(300)
    gn = pg.evaluate("() => __HA.G.guests.length")
    if gn < 2:
        pg.evaluate("() => { __HA.simulateSeconds(45); }")
        pg.wait_for_timeout(300)
        gn = pg.evaluate("() => __HA.G.guests.length")
    if gn < 2:
        print('[B2 thoughts debug]', gn, pg.evaluate("() => { const G = __HA.G; return { gt: Math.round(G.gameTime), day: G.day, spawnT: G.spawnT, checkins: G.stats.checkins, reviews: G.stats.reviewsTotal, zones: G.zones.map(z => z.type + ':' + z.status).join(','), cash: Math.round(G.cash), speed: (document.querySelector('.spd-btn.active') || {}).dataset }; }"), errs[:5])
    assert_true(gn >= 2, ('need 2 guests for thought cap', gn))
    pg.evaluate("""() => { const gs = __HA.G.guests; gs[0].m34Thought = '첫 번째 생각'; gs[0].m34ThoughtT = 9; gs[0].bubble = ''; gs[0].bubbleT = 0;
        gs[1].m34Thought = '두 번째 생각'; gs[1].m34ThoughtT = 9; gs[1].bubble = ''; gs[1].bubbleT = 0; }""")
    pg.wait_for_timeout(350)
    th = pg.evaluate("() => { const d = __HA_DEBUG__(); return { thoughts: d.thoughts, labels: d.labels.map(l => l.text) }; }")
    th_lbl = [t for t in th['labels'] if '💭' in t]
    assert_true(len(th['thoughts']) <= 1 and len(th_lbl) <= 1 and len(th['thoughts']) >= 1, ('thought cap 1', th))
    print('[B2 thoughts]', json.dumps({'thoughts': th['thoughts'], 'labels': th_lbl}, ensure_ascii=False))
    report['B2_thought_cap'] = {'thoughts': th['thoughts'], 'labels': th_lbl}

    # 경고 만들기용 인스턴스 복구 + 다시 1개만 broken (스크린샷용 ⚠ N 유지)
    pg.evaluate("""() => { const G = __HA.G; for (const i of G.instances) { if (i.state === 'dirty') i.state = 'ready'; }
        const b = G.instances.find(i => i.state === 'broken'); return !!b; }""")
    pg.wait_for_timeout(500)

    # 구역 카드 글씨 반토막 (아이콘 + 제목 + 크기만)
    click_sel(pg, '.mode-btn[data-mode="zone"]', 380, 'zone tab')
    cards = pg.evaluate("""() => { const out = {}; document.querySelectorAll('#toolStrip [data-m43preset]').forEach(b => {
        out[b.getAttribute('data-m43preset')] = { name: (b.querySelector('.tool-name') || {}).textContent || '', sub: (b.querySelector('.tool-cost') || {}).textContent || '', emoji: (b.querySelector('.tool-emoji') || {}).textContent || '' }; }); return out; }""")
    print('[B2 zone cards]', json.dumps(cards, ensure_ascii=False))
    assert_true(cards.get('room1', {}).get('name') == '객실 1★' and cards['room1']['sub'] == '3×3', ('room1 card', cards.get('room1')))
    assert_true(cards['room2']['sub'] == '3×3' and cards['room3']['sub'] == '3×3', ('room cards size', cards.get('room1')))
    assert_true(cards['corridor']['sub'] == '5×2' and cards['lobby']['sub'] == '4×3', ('corridor/lobby size', cards.get('corridor'), cards.get('lobby')))
    assert_true(cards['restaurant']['sub'] == '6×3↔', ('restaurant size', cards.get('restaurant')))
    for k, c in cards.items():
        assert_true('+' not in c['sub'] and '·' not in c['sub'], ('long sub text should be gone', k, c))
    report['B2_zone_cards'] = cards

    # 라벨 ON/OFF 토글
    click_sel(pg, '#m50LabelBtn', 360, 'label toggle ON')
    onst = pg.evaluate("() => ({ on: __HA_M50__.labelsOn(), btn: document.getElementById('m50LabelBtn').getAttribute('data-on'), d: null })")
    d_on = cur_debug(pg)
    lbl_on_txt = ' '.join(d_on['labels'])
    assert_true(onst['on'] is True and onst['btn'] == '1', ('label toggle ON', onst))
    assert_true(any(w in lbl_on_txt for w in ['복도', '로비', '객실', '고시원']), ('zone labels should show when ON', d_on['labels']))
    assert_true(any(s['shown'] for s in d_on['staffTags']), ('staff labels should show when ON', d_on['staffTags']))
    assert_true('입구' in lbl_on_txt, ('entry sign label when ON', d_on['labels']))
    print('[B2 labels ON] n=', len(d_on['labels']), 'staffShown=', sum(1 for s in d_on['staffTags'] if s['shown']))
    click_sel(pg, '#m50LabelBtn', 360, 'label toggle OFF')
    d_off = cur_debug(pg)
    lbl_off_txt = ' '.join(d_off['labels'])
    assert_true(pg.evaluate("() => __HA_M50__.labelsOn()") is False, 'label toggle OFF')
    assert_true('복도' not in lbl_off_txt and '로비' not in lbl_off_txt and '입구' not in lbl_off_txt, ('labels hidden again', d_off['labels']))
    assert_true(all(not s['shown'] for s in d_off['staffTags']), ('staff labels hidden again', d_off['staffTags']))

    # 탭한 구역만 이름표 표시 (라벨 OFF 상태) — 일시정지 후 캐릭터/가구가 없는 구역 칸을 탭
    try:
        click_sel(pg, '.spd-btn[data-spd="0"]', 220, 'pause for tap')
    except AssertionError:
        pass
    pg.wait_for_timeout(250)
    pt = pg.evaluate("""() => { const G = __HA.G; const v = window.__HA_VIEW3D__; const vp = document.getElementById('viewport'); const vr = vp.getBoundingClientRect();
        window.__m50SavedPos = { guests: G.guests.length, staff: G.staff.map(s => ({ id: s.id, x: s.x, y: s.y })) };
        G.guests.length = 0; G.staff.forEach(s => { s.x = 18; s.y = 14; s.path = []; s.state = 'idle'; });
        for (const z of G.zones) {
          if (z.type !== 'room') continue;
          for (const c of z.cells) {
            if (__HA.itemAt(c[0], c[1])) continue;
            const p = v.project(c[0] + 0.5, 0.1, c[1] + 0.5); const sx = vr.left + p.x, sy = vr.top + p.y;
            if (sx < vr.left + 12 || sx > vr.right - 56 || sy < vr.top + 36 || sy > vr.bottom - 40) continue;
            return { pt: [sx, sy], name: z.name, zid: z.id, ztype: z.type };
          }
        }
        return null; }""")
    assert_true(pt is not None, 'no free zone cell to tap')
    pg.mouse.click(pt['pt'][0], pt['pt'][1])
    pg.wait_for_timeout(380)
    sel_dbg = cur_debug(pg)
    sel_lbl = ' '.join(sel_dbg['labels'])
    pg.evaluate("() => { const G = __HA.G; const sv = window.__m50SavedPos; if (sv) for (const s of G.staff) { const o = sv.staff.find(k => k.id === s.id); if (o) { s.x = o.x; s.y = o.y; } } }")
    pg.wait_for_timeout(120)
    insp = pg.evaluate("() => ({ show: document.getElementById('inspectPanel').classList.contains('show'), txt: (document.getElementById('inspectPanel').innerText || '').slice(0, 240) })")
    assert_true(pt['name'] in sel_lbl, ('selected zone label should show when OFF', pt, sel_dbg['labels']))
    assert_true(insp['show'] is True and pt['name'] in insp['txt'], ('zone inspector', insp))
    report['B2_label_toggle'] = {'on': onst, 'onLabels': len(d_on['labels']), 'offLabels': len(d_off['labels']), 'selLabel': sel_lbl}
    # 점검 패널 닫기 → 카메라 넓게 → 선택 해제 → 클린 뷰 스크린샷
    close_inspector(pg)
    pg.evaluate("() => { const v = window.__HA_VIEW3D__; if (v) v.centerCamera(); }")
    pg.wait_for_timeout(900)
    assert_true(deselect(pg) is True, 'deselect failed')
    click_sel(pg, '.mode-btn[data-mode="build"]', 300, 'build tab')
    pg.evaluate("() => { try { __HA_M49__.clearReactionDom(); } catch (e) {} const v = window.__HA_VIEW3D__; if (v) v.centerCamera(); }")
    pg.wait_for_timeout(900)
    clean_final = cur_debug(pg)
    assert_true(clean_final['m50']['labelsOn'] is False and all(not s['shown'] for s in clean_final['staffTags']), clean_final['staffTags'])
    zone_names = pg.evaluate("() => __HA.G.zones.map(z => z.name)")
    assert_true(not any(any(n in t for n in zone_names) for t in clean_final['labels']), ('clean view should have no zone labels', clean_final['labels']))
    assert_true(pg.evaluate("() => document.getElementById('inspectPanel').classList.contains('show')") is False, 'inspector should be closed for clean view shot')
    assert_true(clean_final['ppu'] < 34, ('camera should be framed wide for clean view shot', clean_final['ppu']))
    pill_txt = pg.evaluate("() => { const p = document.getElementById('m50AlertPill'); return p ? p.textContent.trim() : null; }")
    assert_true(pill_txt is not None and pill_txt.startswith('⚠ '), ('alert pill for clean view shot', pill_txt))
    pg.screenshot(path=os.path.join(SHOTS, 'm50_clean_view.png'))
    report['B2_clean_shot'] = {'pill': pill_txt, 'labels': clean_final['labels'], 'floorDecor': clean_final['floorDecor'], 'ppu': clean_final['ppu']}
    print('[B2 screenshot] m50_clean_view.png pill=', pill_txt, 'ppu=', clean_final['ppu'])

    # ---------- B3 그랜드 오픈 컷신 ----------
    pg.evaluate("() => { try { __HA_M49__.clearReactionDom(); } catch (e) {} __HA_M50__.resetCutSeen(); }")
    pg.wait_for_timeout(250)
    if pg.evaluate("() => document.getElementById('inspectPanel').classList.contains('show')"):
        click_sel(pg, '#inspectClose', 200, 'close inspector before cutscene')
    cam_saved = pg.evaluate("() => __HA_VIEW3D__.camState()")
    build_preset(pg, 'restaurant')
    cs = wait_js(pg, "() => __HA_M50__.cutscene()", lambda v: v and v.get('active'), 2600, 80)
    if not (cs and cs['active']):
        print('[B3 debug]', pg.evaluate("""() => { const G = __HA.G; const zs = G.zones.filter(z => z.type === 'restaurant').map(z => ({ st: z.status, r: [z.x1, z.y1, z.x2, z.y2] }));
            const b = document.getElementById('m46Bubble');
            return { zs, seen: __HA_M50__.cutSeen(), preset: __HA_M46__.presetState(), bubble: b ? { hidden: b.hidden, off: b.offsetParent !== null, disp: getComputedStyle(b).display } : null,
              m46: __HA_M46__.state(), tutDone: G.tutDone, startMode: G.startMode, active: __HA_M50__.cutscene().active }; }"""))
    assert_true(cs and cs['active'] is True, ('cutscene did not auto trigger', cs))
    assert_true(cs['key'] == 'restaurant' and cs['reason'] == 'auto', ('cutscene facility/reason', cs['key'], cs['reason']))
    assert_true(cs['banner'] == '🎉 레스토랑 그랜드 오픈!', ('cutscene banner', cs['banner']))
    assert_true(cs['domVisible'] is True and cs['confetti'] >= 20 and cs['emojis'] >= 1, ('cutscene fx', cs['confetti'], cs['emojis']))
    assert_true(cs['duration'] == 5000 and cs['skipHit'] is True, ('cutscene duration/skip', cs['duration'], cs['skipHit']))
    assert_true(abs(cs['savedCam']['ppuT'] - cam_saved['ppuT']) < 0.01 and abs(cs['savedCam']['gx'] - cam_saved['gx']) < 0.01, ('saved cam mismatch', cs['savedCam'], cam_saved))
    cut_auto = {'key': cs['key'], 'banner': cs['banner'], 'emojis': cs['emojis'], 'confetti': cs['confetti'], 'duration': cs['duration'], 'saved': cs['savedCam']}
    # 건너뛰기 → 카메라 복귀 (자동 발동 직후 바로)
    assert_true(pg.evaluate("() => __HA_M50__.cutscene().active") is True, 'cutscene ended before skip click (too slow)')
    click_sel(pg, '#m50CutSkip', 380, 'cutscene skip auto')
    cs_after = pg.evaluate("() => __HA_M50__.cutscene()")
    assert_true(cs_after['active'] is False and cs_after['domVisible'] is False and cs_after['skipped'] is True, ('cutscene skip', cs_after))
    assert_true(cs_after['last']['skipped'] is True and cs_after['last']['ended'] is True and cs_after['last']['reason'] == 'auto', ('cutscene last', cs_after['last']))
    assert_true(abs(cs_after['cam']['gx'] - cs_after['savedCam']['gx']) < 0.01 and abs(cs_after['cam']['gz'] - cs_after['savedCam']['gz']) < 0.01 and abs(cs_after['cam']['ppuT'] - cs_after['savedCam']['ppuT']) < 0.01, ('camera restore after skip', cs_after['cam'], cs_after['savedCam']))
    cut_auto['afterSkip'] = {'cam': cs_after['cam'], 'last': cs_after['last']}
    print('[B3 cutscene auto] banner=', cs['banner'], 'emojis', cs['emojis'], 'confetti', cs['confetti'], 'skipRestored', cs_after['cam']['ppuT'] == cs_after['savedCam']['ppuT'])
    report['B3_cutscene_auto'] = cut_auto

    # 운영 탭 [🎬 그랜드 오픈 컷신] → 목록 → 재생 → 5초 자연 종료 + 카메라 복귀
    pg.wait_for_timeout(250)
    click_sel(pg, '.mode-btn[data-mode="ops"]', 380, 'ops tab')
    ops_card = pg.evaluate("() => { const b = document.querySelector('#toolStrip [data-tool=\"ops:m50cut\"]'); if (!b) return null; return { name: b.querySelector('.tool-name').textContent, sub: b.querySelector('.tool-cost').textContent }; }")
    assert_true(ops_card is not None and '그랜드 오픈' in ops_card['name'], ('ops:m50cut card', ops_card))
    click_sel(pg, '#toolStrip [data-tool="ops:m50cut"]', 380, 'ops cut list')
    lst = pg.evaluate("""() => { const root = document.getElementById('m50CutList'); if (!root) return null;
        return { rows: root.querySelectorAll('.m50-cut-row').length, play: [...root.querySelectorAll('[data-m50play]')].map(b => b.getAttribute('data-m50play')),
          off: root.querySelectorAll('.m50-cut-row.off').length, head: (root.querySelector('.m50-cutlist-head') || {}).textContent || '' }; }""")
    print('[B3 ops list]', json.dumps(lst, ensure_ascii=False))
    assert_true(lst is not None and lst['rows'] == 6 and 'restaurant' in lst['play'] and lst['off'] >= 4, ('cut list', lst))
    assert_true('실제 모습' in lst['head'], ('cut list copy', lst['head']))
    cam_saved2 = pg.evaluate("() => __HA_VIEW3D__.camState()")
    click_sel(pg, '#m50CutList [data-m50play="restaurant"]', 300, 'play cut replay')
    cs_r = wait_js(pg, "() => __HA_M50__.cutscene()", lambda v: v and v.get('active'), 1500, 80)
    assert_true(cs_r and cs_r['active'] is True and cs_r['reason'] == 'replay' and cs_r['key'] == 'restaurant', ('replay cutscene', cs_r))
    assert_true(abs(cs_r['savedCam']['ppuT'] - cam_saved2['ppuT']) < 0.01, ('replay saved cam', cs_r['savedCam'], cam_saved2))
    # 줌 인 + 팬 확인 (재생 중)
    cs_mid = wait_js(pg, "() => __HA_M50__.cutscene()", lambda v: v and v.get('active') and v['cam']['ppuT'] > v['savedCam']['ppuT'] + 10, 1500, 80)
    if not (cs_mid and cs_mid['active']):
        cs_mid = pg.evaluate("() => __HA_M50__.cutscene()")
    assert_true(cs_mid['active'] is True and cs_mid['cam']['ppuT'] > cs_mid['savedCam']['ppuT'] + 10, ('camera zoom in', cs_mid['cam'], cs_mid['savedCam']))
    assert_true(abs(cs_mid['cam']['gx'] - cs_mid['savedCam']['gx']) > 0.2 or abs(cs_mid['cam']['gz'] - cs_mid['savedCam']['gz']) > 0.2, ('camera pan', cs_mid['cam']))
    done = wait_js(pg, "() => __HA_M50__.cutscene()", lambda v: v and v.get('active') is False and v.get('last') and v['last'].get('ended'), 6500, 200)
    assert_true(done and done['active'] is False and done['last']['skipped'] is False and done['last']['reason'] == 'replay', ('cutscene natural end', done and done.get('last')))
    assert_true(done['last']['duration'] >= 4500, ('cutscene duration ~5s', done['last']))
    assert_true(abs(done['cam']['gx'] - done['savedCam']['gx']) < 0.01 and abs(done['cam']['gz'] - done['savedCam']['gz']) < 0.01 and abs(done['cam']['ppuT'] - done['savedCam']['ppuT']) < 0.01, ('camera restore after end', done['cam'], done['savedCam']))
    report['B3_cutscene_replay'] = {'ops': ops_card, 'list': lst, 'mid': cs_mid['cam'], 'last': done['last']}
    print('[B3 replay] natural end duration=', done['last']['duration'], 'midPpuT', cs_mid['cam']['ppuT'])

    # 컷신 스크린샷 (실시간 재생 중 — 여유 duration 으로 캡처)
    if pg.evaluate("() => document.getElementById('inspectPanel').classList.contains('show')"):
        click_sel(pg, '#inspectClose', 200, 'close inspector before shot cut')
    okp = pg.evaluate("() => __HA_M50__.playCut('restaurant', { reason: 'replay', dur: 8000 })")
    assert_true(okp is True, 'screenshot cutscene playCut failed')
    pg.wait_for_timeout(1000)
    cs_s = pg.evaluate("() => __HA_M50__.cutscene()")
    if not (cs_s['active'] is True and cs_s['elapsed'] >= 500):
        print('[B3 shot debug]', json.dumps({k: cs_s[k] for k in ('active', 'elapsed', 'duration', 'cam', 'savedCam', 'last')}, ensure_ascii=False))
    assert_true(cs_s['active'] is True and cs_s['elapsed'] >= 500, ('screenshot cutscene state', cs_s['active'], cs_s['elapsed']))
    emj_on = pg.evaluate("""() => { const vp = document.getElementById('viewport').getBoundingClientRect(); const el = document.querySelectorAll('#m50CutFx .m50-emj');
        let n = 0; for (const e of el) { const r = e.getBoundingClientRect(); if (r.width > 2 && r.left >= vp.left - 2 && r.right <= vp.right + 2 && r.top >= vp.top - 2 && r.bottom <= vp.bottom + 2) n++; } return n; }""")
    assert_true(emj_on >= 2, ('cutscene emoji should be on-screen', emj_on))
    pg.screenshot(path=os.path.join(SHOTS, 'm50_grand_open_cutscene.png'))
    if pg.evaluate("() => __HA_M50__.cutscene().active") is True:
        click_sel(pg, '#m50CutSkip', 300, 'screenshot cut skip')
    cs_s2 = pg.evaluate("() => __HA_M50__.cutscene()")
    assert_true(cs_s2['active'] is False and abs(cs_s2['cam']['ppuT'] - cs_s2['savedCam']['ppuT']) < 0.01, ('screenshot cut end/restore', cs_s2['cam'], cs_s2['savedCam']))
    report['B3_cutscene_shot'] = {'camMid': cs_s['cam'], 'saved': cs_s['savedCam']}

    # ---------- B4 황금 벨 스카우트 ----------
    # 직원 탭 카드 (상단 2개)
    click_sel(pg, '.mode-btn[data-mode="staff"]', 380, 'staff tab')
    staff_cards = pg.evaluate("""() => { const b = document.querySelector('#toolStrip [data-tool="staff:dex"]'), c = document.querySelector('#toolStrip [data-tool="staff:bell"]');
        const strip = [...document.querySelectorAll('#toolStrip .tool-card')].map(x => x.getAttribute('data-tool'));
        return { dex: b ? { name: b.querySelector('.tool-name').textContent, sub: b.querySelector('.tool-cost').textContent } : null,
          bell: c ? { name: c.querySelector('.tool-name').textContent, sub: c.querySelector('.tool-cost').textContent } : null, order: strip.slice(0, 4) }; }""")
    print('[B4 staff cards]', json.dumps(staff_cards, ensure_ascii=False))
    assert_true(staff_cards['dex'] is not None and '도감' in staff_cards['dex']['name'] and '/' in staff_cards['dex']['sub'], staff_cards)
    assert_true(staff_cards['bell'] is not None and '황금 벨' in staff_cards['bell']['name'], staff_cards)
    assert_true(staff_cards['order'][0] == 'staff:dex' and staff_cards['order'][1] == 'staff:bell', ('staff cards at top of staff tab', staff_cards['order']))
    assert_true(hit_test(pg, '#toolStrip [data-tool="staff:bell"]'), 'staff bell card not hit')

    # 구인광고 모달 → 황금 벨 진입 버튼
    click_sel(pg, '#toolStrip [data-tool="staff:recruit"]', 420, 'open recruit modal')
    assert_true(pg.evaluate("() => !!document.getElementById('m37AdBellBtn')") is True, 'recruit modal bell entry missing')
    assert_true(hit_test(pg, '#m37AdBellBtn'), 'recruit modal bell entry not hit')
    click_sel(pg, '#m37AdBellBtn', 420, 'bell entry from recruit')
    bt = pg.evaluate("() => ({ title: document.getElementById('modalTitle').textContent, odds: (document.getElementById('m50OddsRow') || {}).innerText || '', ceil: (document.getElementById('m50CeilText') || {}).innerText || '', free: document.querySelector('.m50-free') ? document.querySelector('.m50-free').textContent : '' })")
    print('[B4 bell modal]', json.dumps(bt, ensure_ascii=False))
    assert_true('황금 벨 스카우트' in bt['title'], ('bell modal title', bt['title']))
    for tok in ['1★ 40%', '2★ 30%', '3★ 18%', '4★ 9%', '5★ 3%']:
        assert_true(tok in bt['odds'].replace('\n', ' ').replace('  ', ' '), ('odds disclosure', tok, bt['odds']))
    assert_true('10회' in bt['ceil'] and '30회' in bt['ceil'] and '4★ 이상' in bt['ceil'] and '5★ 보장' in bt['ceil'], ('ceiling disclosure', bt['ceil']))
    assert_true('현금 결제 0' in bt['free'] and '코인' in bt['free'] and '무료' in bt['free'], ('free/coin disclosure', bt['free']))
    assert_true(hit_test(pg, '#m50BellBtn'), 'bell button not hit')
    report['B4_bell_disclosure'] = bt

    # 무료 조회 → 딩 → 3초 이내 후보 공개
    cash_b0 = pg.evaluate("() => Math.round(__HA.G.cash)")
    staff_b0 = pg.evaluate("() => __HA.G.staff.length")
    t0 = time.time()
    click_sel(pg, '#m50BellBtn', 120, 'ring bell')
    st1 = pg.evaluate("() => __HA_M50__.bellState()")
    assert_true(st1['phase'] == 'revealing' and st1['lastDingAt'] > 0, ('bell ring/ding', st1))
    st2 = wait_js(pg, "() => __HA_M50__.bellState()", lambda v: v and v['phase'] == 'revealed', 3000, 80)
    reveal_ms = int((time.time() - t0) * 1000)
    assert_true(st2 and st2['phase'] == 'revealed', ('reveal within 3s', reveal_ms, st2))
    assert_true(reveal_ms < 3000, ('reveal must be under 3s', reveal_ms))
    cand = pg.evaluate("""() => { const c = document.getElementById('m50Cand'); if (!c) return null;
        return { sp: c.getAttribute('data-sp'), star: c.getAttribute('data-star'), name: (c.querySelector('.m50-cand-name') || {}).textContent,
          quote: (c.querySelector('.m50-cand-quote') || {}).textContent, statRows: c.querySelectorAll('.m34-stat-row').length,
          badge: (c.querySelector('.m50-role-badge') || {}).textContent || '', multi: (c.querySelector('.m50-multi-badge') || {}).textContent || '',
          cost: (c.querySelector('#m50HireCost') || {}).textContent || '', hireHit: null, passHit: null,
          hireDisabled: document.getElementById('m50HireBtn').disabled }; }""")
    cand['hireHit'] = hit_test(pg, '#m50HireBtn')
    cand['passHit'] = hit_test(pg, '#m50PassBtn')
    print('[B4 revealed]', json.dumps({'ms': reveal_ms, **st2, 'cand': cand}, ensure_ascii=False)[:600])
    assert_true(cand is not None and cand['statRows'] == 5 and '저, 여기서 일하고 싶어요!' in cand['quote'].replace('“', '').replace('”', ''), ('candidate card', cand))
    assert_true('추천 역할' in cand['badge'] and '만능 멀티 포지션' in cand['multi'], ('candidate badges', cand))
    assert_true('원' in cand['cost'] and cand['hireHit'] and cand['passHit'], ('candidate buttons', cand))
    assert_true(pg.evaluate("() => Math.round(__HA.G.cash)") == cash_b0, 'free query must not cost coins')
    pg.wait_for_timeout(150)
    pg.screenshot(path=os.path.join(SHOTS, 'm50_bell_scout.png'))
    report['B4_reveal'] = {'revealMs': reveal_ms, 'state': st2, 'cand': cand}

    # 무료 패스
    click_sel(pg, '#m50PassBtn', 320, 'pass candidate')
    ps = pg.evaluate("() => ({ phase: __HA_M50__.bellState().phase, modal: document.getElementById('modalBg').classList.contains('show'), cash: Math.round(__HA.G.cash), staff: __HA.G.staff.length, pulls: __HA_M50__.bellState().pulls })")
    assert_true(ps['phase'] == 'passed' and ps['modal'] is False, ('pass flow', ps))
    assert_true(ps['cash'] == cash_b0 and ps['staff'] == staff_b0 and ps['pulls'] == st2['pulls'], ('pass must be free / no staff change', ps))
    report['B4_pass'] = ps

    # 다시 열어 영입 → 도감 해금 + 실제 직원 배치
    click_sel(pg, '#toolStrip [data-tool="staff:bell"]', 420, 'open bell from staff card')
    assert_true(pg.evaluate("() => document.getElementById('modalTitle').textContent.indexOf('황금 벨') >= 0 && !!document.getElementById('m50BellBtn')") is True, 'bell modal from staff card')
    click_sel(pg, '#m50BellBtn', 120, 'ring bell 2')
    st3 = wait_js(pg, "() => __HA_M50__.bellState()", lambda v: v and v['phase'] == 'revealed', 3000, 80)
    assert_true(st3 and st3['phase'] == 'revealed', ('reveal 2', st3))
    before_hire = pg.evaluate("""() => { const G = __HA.G; return { cash: Math.round(G.cash), staff: G.staff.length, ids: G.staff.map(s => s.id), dex: __HA_M50__.dexState(), cost: __HA_M50__.bellState().cost, spId: __HA_M50__.bellState().spId, star: __HA_M50__.bellState().star }; }""")
    click_sel(pg, '#m50HireBtn', 380, 'hire candidate')
    after_hire = pg.evaluate("""() => { const G = __HA.G; const M = __HA_M50__; const lh = M.bellState().lastHire; const ns = lh ? G.staff.find(s => s.id === lh.staffId) : null;
        const u = document.getElementById('m50Unlock');
        return { phase: M.bellState().phase, cash: Math.round(G.cash), staff: G.staff.length, dex: M.dexState(), lastHire: lh,
          unlock: u ? { sp: u.getAttribute('data-sp'), text: u.innerText.replace(/\\s+/g, ' '), okHit: null } : null,
          newStaff: ns ? { id: ns.id, role: ns.role, nick: ns.nick, skill: ns.skill, stats: ns.stats, wagePerDay: ns.wagePerDay } : null }; }""")
    after_hire['unlock']['okHit'] = hit_test(pg, '#m50UnlockOk')
    print('[B4 hire]', json.dumps({'before': {'cash': before_hire['cash'], 'staff': before_hire['staff'], 'cost': before_hire['cost'], 'sp': before_hire['spId']}, 'after': {'phase': after_hire['phase'], 'cash': after_hire['cash'], 'staff': after_hire['staff'], 'lastHire': after_hire['lastHire'], 'newStaff': after_hire['newStaff'], 'unlock': after_hire['unlock']['text'][:120]}}, ensure_ascii=False))
    sp_b = pg.evaluate("(id) => __HA_M50__.species().find(s => s.id === id)", before_hire['spId'])
    assert_true(after_hire['phase'] == 'hired' and after_hire['unlock'] is not None, ('hire phase/unlock', after_hire['phase'], after_hire['unlock']))
    assert_true('도감 등록' in after_hire['unlock']['text'] and after_hire['unlock']['sp'] == before_hire['spId'] and after_hire['unlock']['okHit'], ('unlock celebration', after_hire['unlock']))
    assert_true(after_hire['staff'] == before_hire['staff'] + 1 and after_hire['newStaff'] is not None, ('staff placed', after_hire['staff'], after_hire['newStaff']))
    ns = after_hire['newStaff']
    assert_true(ns['role'] == sp_b['role'] and ns['nick'] == sp_b['name'] and ns['skill'] == before_hire['star'], ('new staff species/role', ns, sp_b))
    assert_true(ns['stats'] and all(k in ns['stats'] for k in ['cook', 'kind', 'clean', 'repair', 'manage']), ('new staff stats', ns['stats']))
    # 코인 차감 = 고용가 (마일스톤 보상 제외)
    new_miles = [k for k in after_hire['dex']['miles'] if k not in before_hire['dex'].get('miles', {})]
    reward_coin = sum(300 if k == '3' else (700 if k == '7' else (1500 if k == '14' else 0)) for k in new_miles) if isinstance(new_miles, list) else 0
    reward_coin = 0
    for k in new_miles:
        reward_coin += {'3': 300, '7': 700, '14': 1500}.get(str(k), 0)
    assert_true(before_hire['cash'] - after_hire['cash'] + reward_coin == before_hire['cost'], ('hire cost deduction', before_hire['cash'], after_hire['cash'], before_hire['cost'], reward_coin))
    assert_true(before_hire['spId'] in after_hire['dex']['owned'], ('dex should contain hired species', before_hire['spId'], list(after_hire['dex']['owned'].keys())))
    assert_true('3' in after_hire['dex']['miles'], ('milestone 3 (starter 3 species) should be recorded on hire', after_hire['dex']['miles']))
    assert_true('도감 3종 달성 보상' in after_hire['unlock']['text'], ('milestone reward should show in unlock panel', after_hire['unlock']['text'][:160]))
    report['B4_hire'] = {'before': {'cash': before_hire['cash'], 'staff': before_hire['staff'], 'cost': before_hire['cost'], 'spId': before_hire['spId'], 'star': before_hire['star']},
                         'after': {'cash': after_hire['cash'], 'staff': after_hire['staff'], 'newStaff': ns, 'lastHire': after_hire['lastHire'], 'rewardCoin': reward_coin, 'dexCount': len(after_hire['dex']['owned'])}}
    click_sel(pg, '#m50UnlockOk', 280, 'unlock ok')
    assert_true(pg.evaluate("() => document.getElementById('modalBg').classList.contains('show')") is False, 'modal should close after unlock ok')

    # 빈 도감에서 영입 → "새 종 즉시 해금" (미보유 도감 우선)
    pg.evaluate("""() => { const d = JSON.parse(localStorage.getItem('ha_m50_dex') || '{}'); d.owned = {}; d.miles = {}; localStorage.setItem('ha_m50_dex', JSON.stringify(d)); }""")
    click_sel(pg, '#toolStrip [data-tool="staff:bell"]', 420, 'open bell for fresh dex hire')
    click_sel(pg, '#m50BellBtn', 120, 'ring bell 3')
    st4 = wait_js(pg, "() => __HA_M50__.bellState()", lambda v: v and v['phase'] == 'revealed', 3000, 80)
    assert_true(st4 and st4['phase'] == 'revealed' and st4['spId'] is not None, ('reveal 3', st4))
    d_before = pg.evaluate("() => __HA_M50__.dexState()")
    cash_b = pg.evaluate("() => Math.round(__HA.G.cash)")
    click_sel(pg, '#m50HireBtn', 380, 'hire fresh species')
    d_after = pg.evaluate("""() => ({ dex: __HA_M50__.dexState(), cash: Math.round(__HA.G.cash), phase: __HA_M50__.bellState().phase,
        unlock: (document.getElementById('m50Unlock') || {}).innerText || '', staff: __HA.G.staff.length }) """)
    assert_true(len(d_before['owned']) == 0 and st4['spId'] in d_after['dex']['owned'] and len(d_after['dex']['owned']) == 1, ('new species unlocked on hire', d_before['owned'], d_after['dex']['owned']))
    assert_true('수집 1 / 14' in d_after['unlock'].replace('\n', ' '), ('unlock panel shows 1/14', d_after['unlock'][:120]))
    assert_true(cash_b - d_after['cash'] == st4['cost'], ('fresh hire cost', cash_b, d_after['cash'], st4['cost']))
    report['B4_hire_new'] = {'spId': st4['spId'], 'cost': st4['cost'], 'ownedAfter': list(d_after['dex']['owned'].keys()), 'staff': d_after['staff']}
    click_sel(pg, '#m50UnlockOk', 280, 'unlock ok 2')

    # 천장 · 확률 검증 (순수 함수 + 통합)
    stats = pg.evaluate("""() => { const M = __HA_M50__;
        let g4 = true, g5 = true;
        for (let i = 0; i < 400; i++) { if (M.rollStar({ since4: 10, since5: 0 }) < 4) g4 = false; if (M.rollStar({ since4: 0, since5: 30 }) !== 5) g5 = false; }
        const cnt = [0, 0, 0, 0, 0]; const N = 20000;
        for (let i = 0; i < N; i++) cnt[M.rollStar({ since4: 0, since5: 0 }) - 1]++;
        const odds = M.odds();
        const hist = cnt.map(c => Math.round(c / N * 1000) / 1000);
        // 10회 연속 4★ 미만 → 다음 4★ 이상 보장 실측
        let st = { since4: 0, since5: 0 }; let c4 = 0, c5 = 0, seq = [];
        for (let i = 0; i < 5000; i++) { const s = M.rollStar(st); seq.push(s); if (s >= 4) st.since4 = 0; else st.since4++; if (s === 5) st.since5 = 0; else st.since5++; }
        let maxRun4 = 0, run = 0, maxRun5 = 0, run5 = 0;
        for (const s of seq) { if (s < 4) { run++; if (run > maxRun4) maxRun4 = run; } else run = 0; if (s < 5) { run5++; if (run5 > maxRun5) maxRun5 = run5; } else run5 = 0; }
        return { g4, g5, odds, hist, maxRun4, maxRun5 }; }""")
    print('[B4 odds/ceiling]', json.dumps(stats))
    assert_true(stats['g4'] is True and stats['g5'] is True, ('ceiling guarantee', stats))
    tol = [0.03, 0.03, 0.025, 0.02, 0.015]
    for i in range(5):
        assert_true(abs(stats['hist'][i] - stats['odds'][i]) <= tol[i], ('odds distribution', i, stats['hist'], stats['odds']))
    assert_true(stats['odds'] == [0.4, 0.3, 0.18, 0.09, 0.03], stats['odds'])
    # 통합: 카운터 10/30 도달 시 다음 보장 (실제 ring)
    integ = pg.evaluate("""() => { const M = __HA_M50__; M.resetBell();
        M.setBellCounters({ pulls: 10, since4: 10, since5: 1 }); const r1 = M.ring(); const s1 = M.bellState();
        M.finishReveal(); M.pass();
        M.setBellCounters({ pulls: 30, since4: 0, since5: 30 }); const r2 = M.ring(); const s2 = M.bellState();
        M.finishReveal(); M.pass();
        return { r1: r1 ? r1.star : null, s1: { since4: s1.since4, since5: s1.since5 }, r2: r2 ? r2.star : null, s2: { since4: s2.since4, since5: s2.since5, total5: s2.total5 } }; }""")
    assert_true(integ['r1'] is not None and integ['r1'] >= 4 and integ['s1']['since4'] == 0, ('integrated ceiling 4', integ))
    assert_true(integ['r2'] == 5 and integ['s2']['since5'] == 0 and integ['s2']['total5'] >= 1, ('integrated ceiling 5', integ))
    report['B4_odds_ceiling'] = {'stats': stats, 'integ': integ}

    # ---------- B5 창작 동물 도감 ----------
    pg.evaluate("() => { __HA_M50__.resetDex(); }")
    click_sel(pg, '.mode-btn[data-mode="staff"]', 300, 'staff tab again')
    click_sel(pg, '#toolStrip [data-tool="staff:dex"]', 420, 'open dex')
    dex = pg.evaluate("""() => { const root = document.getElementById('m50Dex'); if (!root) return null;
        const cards = [...root.querySelectorAll('.m50-dex-card')];
        return { title: document.getElementById('modalTitle').textContent, count: (document.getElementById('m50DexCount') || {}).textContent,
          pct: (document.getElementById('m50DexPct') || {}).textContent, cards: cards.length,
          owned: cards.filter(c => c.getAttribute('data-owned') === '1').length, unowned: cards.filter(c => c.getAttribute('data-owned') === '0').length,
          silOk: cards.filter(c => c.getAttribute('data-owned') === '0').every(c => { const s = c.querySelector('.m50-svg'); return s && s.getAttribute('data-sil') === '1' && c.textContent.indexOf('???') >= 0 && (c.querySelector('.m50-dex-sub') || {}).textContent.length > 2; }),
          ownOk: cards.filter(c => c.getAttribute('data-owned') === '1').every(c => { const s = c.querySelector('.m50-svg'); return s && s.getAttribute('data-sil') === '0' && c.textContent.indexOf('???') < 0 && (c.querySelector('.m50-dex-name') || {}).textContent.length > 1; }),
          chips: [...root.querySelectorAll('[data-m50chip]')].map(c => c.textContent), miles: root.querySelectorAll('.m50-mile').length,
          mileDone: root.querySelectorAll('.m50-mile.done').length }; }""")
    print('[B5 dex]', json.dumps(dex, ensure_ascii=False))
    assert_true(dex is not None and '동물 직원 도감' in dex['title'], ('dex modal', dex))
    assert_true(dex['cards'] == 14 and dex['chips'] == ['전체', '프런트', '청소', '요리', '수리', '바', '경영'], dex)
    assert_true(dex['owned'] >= 3 and dex['unowned'] >= 1 and dex['silOk'] and dex['ownOk'], ('dex cards', {k: dex[k] for k in ('owned', 'unowned', 'silOk', 'ownOk')}))
    dcnt = pg.evaluate("() => __HA_M50__.dexCount()")
    assert_true(dex['count'] == str(dcnt) and dex['miles'] == 3 and 0 <= dcnt <= 14, ('dex count/progress', dex['count'], dcnt))
    assert_true(pg.evaluate("() => __HA_M50__.dexState().miles['3'] !== undefined") is True, 'milestone 3 should already be recorded from hires')

    # 직군 필터
    for key, want in [('front', 2), ('clean', 2), ('cook', 2), ('repair', 2), ('bar', 2), ('manager', 2), ('all', 14)]:
        pg.evaluate("(k) => { const b = document.querySelector('[data-m50chip=\"' + k + '\"]'); if (b) b.click(); }", key)
        pg.wait_for_timeout(140)
        got = pg.evaluate("() => ({ n: document.querySelectorAll('.m50-dex-card').length, f: document.getElementById('m50Dex').getAttribute('data-filter'), ids: [...document.querySelectorAll('.m50-dex-card')].map(c => c.getAttribute('data-m50sp')) })")
        if got['n'] != want:
            print('[B5 filter debug]', key, want, got)
        n = got['n']
        assert_true(n == want, ('dex filter ' + key, n, want))
    fstate = pg.evaluate("() => ({ filter: document.getElementById('m50Dex').getAttribute('data-filter'), active: (document.querySelector('.m50-chip.active') || {}).textContent })")
    assert_true(fstate == {'filter': 'all', 'active': '전체'}, ('dex filter state', fstate))

    # 상세 카드 (보유 / 미보유)
    own_id = pg.evaluate("() => { const c = document.querySelector('.m50-dex-card[data-owned=\"1\"]'); return c ? c.getAttribute('data-m50sp') : null; }")
    click_sel(pg, '.m50-dex-card[data-m50sp="' + own_id + '"]', 240, 'owned card')
    det = pg.evaluate("() => { const d = document.getElementById('m50DexDetail'); if (!d) return null; return { sp: d.getAttribute('data-sp'), text: d.innerText.replace(/\\s+/g, ' '), badge: (d.querySelector('.m50-role-badge') || {}).textContent || '', multi: (d.querySelector('.m50-multi-badge') || {}).textContent || '' }; }")
    assert_true(det is not None and det['sp'] == own_id and '만능 멀티 포지션' in det['text'] and '추천 역할' in det['badge'] and '어떤 업무든' in det['text'], ('owned detail', det))
    un_id = pg.evaluate("() => { const c = document.querySelector('.m50-dex-card[data-owned=\"0\"]'); return c ? c.getAttribute('data-m50sp') : null; }")
    click_sel(pg, '.m50-dex-card[data-m50sp="' + un_id + '"]', 240, 'unowned card')
    det2 = pg.evaluate("() => { const d = document.getElementById('m50DexDetail'); return d ? { sp: d.getAttribute('data-sp'), text: d.innerText.replace(/\\s+/g, ' ') } : null; }")
    assert_true(det2 is not None and det2['sp'] == un_id and '???' in det2['text'] and '만나지 못했어요' in det2['text'], ('unowned detail', det2))
    # 보유 카드 선택 상태로 두고(그리드 상단은 그대로) 스크린샷
    click_sel(pg, '.m50-dex-card[data-m50sp="' + own_id + '"]', 240, 'owned card again')
    pg.evaluate("() => { const b = document.getElementById('modalBody'); if (b) b.scrollTop = 0; }")
    pg.wait_for_timeout(150)
    pg.screenshot(path=os.path.join(SHOTS, 'm50_animal_dex.png'))
    report['B5_dex'] = {'title': dex['title'], 'count': dex['count'], 'owned': dex['owned'], 'unowned': dex['unowned'], 'detail': det, 'detailUnowned': det2}
    print('[B5 screenshot] m50_animal_dex.png count=', dex['count'])
    # 닫기
    click_sel(pg, '#modalClose', 260, 'close dex')

    # 마일스톤 3/7/14종 1회 보상 (격리된 도감 상태에서)
    ms = pg.evaluate("""() => { const M = __HA_M50__, G = __HA.G; M.resetDex();
        const out = []; const cashOf = () => Math.round(G.cash); const kindOf = () => G.rep.kind;
        const ids = M.species().map(s => s.id);
        let c0 = cashOf(), k0 = kindOf();
        M.grantSpecies(ids[0]); M.grantSpecies(ids[1]); M.grantSpecies(ids[2]);
        const c3 = cashOf() - c0, k3 = kindOf() - k0, m3 = Object.keys(M.dexState().miles).sort();
        // 같은 종 재등록 → 중복 지급 없음
        M.grantSpecies(ids[2]);
        const c3b = cashOf() - c0;
        const c3b_kind = kindOf() - k0;
        M.grantSpecies(ids[3]); M.grantSpecies(ids[4]); M.grantSpecies(ids[5]); M.grantSpecies(ids[6]);
        const c7 = cashOf() - c0 - c3, m7 = Object.keys(M.dexState().miles).sort();
        for (let i = 7; i < 14; i++) M.grantSpecies(ids[i]);
        const c14 = cashOf() - c0 - c3 - c7, m14 = Object.keys(M.dexState().miles).sort();
        const ccount = M.dexCount();
        return { c3, k3, m3, c3b, c3b_kind, c7, m7, c14, m14, ccount, all: M.dexState().owned }; }""")
    print('[B5 milestones]', json.dumps({k: ms[k] for k in ('c3', 'k3', 'm3', 'c3b', 'c7', 'm7', 'c14', 'm14', 'ccount')}, ensure_ascii=False))
    assert_true(ms['c3'] == 300 and ms['k3'] == 8 and ms['m3'] == ['3'], ('milestone 3', ms))
    assert_true(ms['c3b'] == 300 and ms['c3b_kind'] == 8, ('milestone 3 must pay once', ms))
    assert_true(ms['c7'] == 700 and ms['m7'] == ['3', '7'], ('milestone 7', ms))
    assert_true(ms['c14'] == 1500 and ms['m14'] == ['14', '3', '7'] and ms['ccount'] == 14, ('milestone 14', ms))
    report['B5_milestones'] = {k: ms[k] for k in ('c3', 'k3', 'm3', 'c7', 'm7', 'c14', 'm14', 'ccount')}

    # ---------- B6 새로고침 후 상태 유지 ----------
    pre_reload = pg.evaluate("() => ({ bell: __HA_M50__.bellState().pulls, dex: __HA_M50__.dexCount(), labels: __HA_M50__.labelsOn(), cutSeen: Object.keys(__HA_M50__.cutSeen()), hotelKeys: Object.keys(localStorage).filter(k => k.indexOf('ha_m50_') === 0).sort() })")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1700)
    post_reload = pg.evaluate("() => ({ bell: __HA_M50__.bellState().pulls, dex: __HA_M50__.dexCount(), labels: __HA_M50__.labelsOn(), cutSeen: Object.keys(__HA_M50__.cutSeen()), build: __HA_DIAG__.build })")
    print('[B6 reload]', json.dumps({'pre': pre_reload, 'post': post_reload}, ensure_ascii=False))
    assert_true(post_reload['bell'] == pre_reload['bell'] and post_reload['dex'] == pre_reload['dex'] and post_reload['labels'] == pre_reload['labels'], ('state persistence', pre_reload, post_reload))
    assert_true('restaurant' in post_reload['cutSeen'], ('cut seen persistence', post_reload['cutSeen']))
    assert_true(set(pre_reload['hotelKeys']) >= {'ha_m50_bell', 'ha_m50_cut', 'ha_m50_dex', 'ha_m50_labels'}, ('ha_m50_* keys', pre_reload['hotelKeys']))
    report['B6_reload'] = {'pre': pre_reload, 'post': post_reload}
    report['B_errors'] = list(errs)
    assert_true(len(errs) == 0, errs)
    ctx.close()


# =============================================================================
# C — 384×369 미니
# =============================================================================
def run_mini(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 369}, device_scale_factor=2.8125, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1600)
    dblclick_title(pg)
    pg.wait_for_timeout(700)
    pg.evaluate("""() => {
        __HA_M49__.suppressPending();
        __HA_M50__.resetDex(); __HA_M50__.resetBell(); __HA_M50__.resetCutSeen(); __HA_M50__.setLabels(false);
        __HA.newGoshiwonGame(); __HA_M49__.suppressPending();
        const G = __HA.G; G.cash = 90000; G.goals.completed = 2;
        __HA_M46__.complete(); __HA_M46__.guide.ok(); __HA_M49__.clearReactionDom();
        try { __HA_M40__.setEasy(false); } catch (eE) {}
    }""")
    pg.wait_for_timeout(420)
    build_preset(pg, 'room1')
    deselect(pg)
    pg.wait_for_timeout(350)
    W, H = 384, 369

    # 라벨 토글 버튼: 우측 툴바 · 뷰포트 안 · 다른 버튼과 겹침 0
    geo = pg.evaluate("""() => { const vp = document.getElementById('viewport').getBoundingClientRect(); const b = document.getElementById('m50LabelBtn');
        if (!b) return null; const r = b.getBoundingClientRect();
        const others = [...document.querySelectorAll('.side-tools .icon-btn')].filter(x => x !== b && !x.hidden && getComputedStyle(x).display !== 'none').map(x => { const q = x.getBoundingClientRect(); return { x0: q.left, y0: q.top, x1: q.right, y1: q.bottom }; });
        return { vp: { x0: vp.left, y0: vp.top, x1: vp.right, y1: vp.bottom }, btn: { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom, w: r.width, h: r.height }, others: others }; }""")
    assert_true(geo is not None, 'label btn missing at mini')
    assert_true(geo['btn']['x0'] >= geo['vp']['x0'] - 0.5 and geo['btn']['x1'] <= geo['vp']['x1'] + 0.5 and geo['btn']['y0'] >= geo['vp']['y0'] - 0.5 and geo['btn']['y1'] <= geo['vp']['y1'] + 0.5, ('label btn offscreen/outside viewport at mini', geo))
    for o in geo['others']:
        assert_true(overlap(geo['btn'], o) == 0, ('label btn overlaps other side tool', geo['btn'], o))
    assert_true(geo['btn']['w'] >= 22 and geo['btn']['h'] >= 22, ('label btn too small', geo['btn']))
    assert_true(hit_test(pg, '#m50LabelBtn') is True, 'label btn not hit at mini')
    # 토글 동작 (미니)
    pg.evaluate("() => document.getElementById('m50LabelBtn').click()")
    pg.wait_for_timeout(300)
    assert_true(pg.evaluate("() => __HA_M50__.labelsOn()") is True, 'toggle ON at mini')
    pg.evaluate("() => document.getElementById('m50LabelBtn').click()")
    pg.wait_for_timeout(300)

    # ⚠ N 배지/상세 목록: 뷰포트 안 · 사이드 툴과 겹침 0
    pg.evaluate("() => { const G = __HA.G; const i = G.instances.find(x => x.state === 'ready'); if (i) { i.state = 'broken'; i.broken = true; } }")
    pg.wait_for_timeout(650)
    ap = pg.evaluate("""() => { const vp = document.getElementById('viewport').getBoundingClientRect(); const p = document.getElementById('m50AlertPill'); const st = document.querySelector('.side-tools').getBoundingClientRect();
        if (!p) return null; const r = p.getBoundingClientRect(); return { pill: { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom, text: p.textContent.trim() }, vp: { x0: vp.left, y0: vp.top, x1: vp.right, y1: vp.bottom }, side: { x0: st.left, y0: st.top, x1: st.right, y1: st.bottom } }; }""")
    assert_true(ap is not None and ap['pill']['text'] == '⚠ 1', ('mini alert pill', ap))
    assert_true(overlap(ap['pill'], ap['side']) == 0, ('mini alert pill overlaps side tools', ap))
    assert_true(ap['pill']['x0'] >= ap['vp']['x0'] and ap['pill']['x1'] <= ap['vp']['x1'] and ap['pill']['y1'] <= ap['vp']['y1'], ('mini alert pill offscreen', ap))
    click_sel(pg, '#m50AlertPill', 280, 'mini alert pill')
    pop = pg.evaluate("""() => { const p = document.getElementById('m50AlertPop'); if (!p || p.hidden) return null; const r = p.getBoundingClientRect(); const vp = document.getElementById('viewport').getBoundingClientRect(); const st = document.querySelector('.side-tools').getBoundingClientRect();
        return { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom, rows: p.querySelectorAll('.m50-alert-row').length, vp: { x0: vp.left, y0: vp.top, x1: vp.right, y1: vp.bottom }, side: { x0: st.left, y0: st.top, x1: st.right, y1: st.bottom } }; }""")
    assert_true(pop is not None and pop['rows'] == 1, ('mini alert pop', pop))
    assert_true(pop['x0'] >= pop['vp']['x0'] - 1 and pop['x1'] <= pop['vp']['x1'] + 1 and pop['y1'] <= pop['vp']['y1'] + 1, ('mini alert pop offscreen', pop))
    assert_true(overlap(pop, pop['side']) == 0, ('mini alert pop overlaps side', pop))
    click_sel(pg, '#m50AlertPill', 240, 'mini alert pill close')

    # 도감 모달 (미니)
    pg.evaluate("() => { __HA_M50__.resetDex(); __HA_M50__.openDex(); }")
    pg.wait_for_timeout(400)
    dg = pg.evaluate("""() => { const m = document.querySelector('.modal').getBoundingClientRect(); const b = document.getElementById('modalBody'); const g = document.getElementById('m50DexGrid');
        const cards = [...document.querySelectorAll('.m50-dex-card')]; const first = cards[0] ? cards[0].getBoundingClientRect() : null;
        return { modal: { x0: m.left, y0: m.top, x1: m.right, y1: m.bottom }, bodySW: b.scrollWidth, bodyCW: b.clientWidth, gridSW: g.scrollWidth, gridCW: g.clientWidth,
          cards: cards.length, first: first ? { x0: first.left, y0: first.top, x1: first.right, y1: first.bottom } : null, docSW: document.documentElement.scrollWidth, vw: window.innerWidth, vh: window.innerHeight }; }""")
    print('[C mini dex]', json.dumps(dg, ensure_ascii=False)[:400])
    assert_true(dg['modal']['x0'] >= -0.5 and dg['modal']['x1'] <= W + 0.5 and dg['modal']['y0'] >= -0.5 and dg['modal']['y1'] <= H + 0.5, ('mini dex modal offscreen', dg['modal']))
    assert_true(dg['bodySW'] <= dg['bodyCW'] + 1 and dg['gridSW'] <= dg['gridCW'] + 1 and dg['docSW'] <= W + 1, ('mini dex horizontal overflow', dg))
    assert_true(dg['cards'] == 14 and dg['first'] is not None, ('mini dex cards', dg['cards']))
    click_sel(pg, '#modalClose', 260, 'mini close dex')

    # 황금 벨 모달 (미니)
    pg.evaluate("() => { __HA_M50__.resetBell(); __HA_M50__.openBell(); }")
    pg.wait_for_timeout(380)
    bm = pg.evaluate("""() => { const m = document.querySelector('.modal').getBoundingClientRect(); const b = document.getElementById('modalBody');
        return { modal: { x0: m.left, y0: m.top, x1: m.right, y1: m.bottom }, bodySW: b.scrollWidth, bodyCW: b.clientWidth, title: document.getElementById('modalTitle').textContent }; }""")
    assert_true(bm['modal']['x0'] >= -0.5 and bm['modal']['x1'] <= W + 0.5 and bm['modal']['y0'] >= -0.5 and bm['modal']['y1'] <= H + 0.5, ('mini bell modal offscreen', bm['modal']))
    assert_true(bm['bodySW'] <= bm['bodyCW'] + 1, ('mini bell horizontal overflow', bm))
    pg.evaluate("() => { const b = document.getElementById('m50BellBtn'); if (b) b.scrollIntoView({ block: 'center' }); }")
    pg.wait_for_timeout(160)
    assert_true(hit_test(pg, '#m50BellBtn') is True, 'mini bell btn not hit')
    pg.evaluate("() => document.getElementById('m50BellBtn').click()")
    pg.wait_for_timeout(1400)
    cb = pg.evaluate("""() => { const b = document.getElementById('modalBody'); const c = document.getElementById('m50Cand'); if (!c) return null;
        const h = document.getElementById('m50HireBtn'), p = document.getElementById('m50PassBtn');
        h.scrollIntoView({ block: 'center' }); const hr = h.getBoundingClientRect(); const pr = p.getBoundingClientRect();
        const hh = document.elementFromPoint(hr.left + hr.width / 2, hr.top + hr.height / 2); const ph = document.elementFromPoint(pr.left + pr.width / 2, pr.top + pr.height / 2);
        return { sw: b.scrollWidth, cw: b.clientWidth, hire: { w: hr.width, h: hr.height, hit: !!(hh && (hh === h || h.contains(hh))) }, pass: { w: pr.width, h: pr.height, hit: !!(ph && (ph === p || p.contains(ph))) },
          overlap: !(hr.right <= pr.left || hr.left >= pr.right || hr.bottom <= pr.top || hr.top >= pr.bottom) }; }""")
    assert_true(cb is not None and cb['sw'] <= cb['cw'] + 1, ('mini bell revealed overflow', cb))
    assert_true(cb['hire']['hit'] and cb['pass']['hit'] and not cb['overlap'], ('mini bell buttons', cb))
    pg.evaluate("() => { __HA_M50__.pass(); }")
    pg.wait_for_timeout(220)

    # 컷신 (미니)
    pg.evaluate("() => { __HA_M50__.resetCutSeen(); }")
    build_preset(pg, 'restaurant')
    cs = wait_js(pg, "() => __HA_M50__.cutscene()", lambda v: v and v.get('active'), 2600, 80)
    assert_true(cs and cs['active'] is True, ('mini cutscene auto', cs))
    cg = pg.evaluate("""() => { const vp = document.getElementById('viewport').getBoundingClientRect(); const b = document.getElementById('m50CutBanner').getBoundingClientRect(); const s = document.getElementById('m50CutSkip'); const r = s.getBoundingClientRect();
        const h = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        return { vp: { x0: vp.left, y0: vp.top, x1: vp.right, y1: vp.bottom }, banner: { x0: b.left, y0: b.top, x1: b.right, y1: b.bottom }, skip: { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom, w: r.width, h: r.height }, hit: !!(h && (h === s || s.contains(h))) }; }""")
    assert_true(cg['hit'] is True, ('mini cut skip not hit', cg))
    assert_true(cg['skip']['x0'] >= cg['vp']['x0'] and cg['skip']['x1'] <= cg['vp']['x1'] and cg['skip']['y1'] <= cg['vp']['y1'] + 0.5, ('mini cut skip offscreen', cg))
    assert_true(overlap(cg['banner'], cg['skip']) == 0, ('mini cut banner/skip overlap', cg))
    assert_true(cg['banner']['x0'] >= cg['vp']['x0'] - 1 and cg['banner']['x1'] <= cg['vp']['x1'] + 1 and cg['banner']['y0'] >= cg['vp']['y0'] - 1, ('mini cut banner offscreen', cg))
    click_sel(pg, '#m50CutSkip', 380, 'mini cut skip')
    cs2 = pg.evaluate("() => __HA_M50__.cutscene()")
    assert_true(cs2['active'] is False and abs(cs2['cam']['gx'] - cs2['savedCam']['gx']) < 0.01 and abs(cs2['cam']['ppuT'] - cs2['savedCam']['ppuT']) < 0.01, ('mini cut skip restore', cs2))
    report['C_mini'] = {'labelBtn': geo['btn'], 'alertPill': ap['pill'], 'dexModal': dg['modal'], 'bellModal': bm['modal'], 'cutSkip': cg['skip']}
    report['C_errors'] = list(errs)
    assert_true(len(errs) == 0, errs)
    ctx.close()


# =============================================================================
# D — 관리인 튜토리얼: 새 몽실 아기 구름양 초상화 · 말풍선 버튼 개편(바로 설치/직접 해볼래요/✕)
# =============================================================================
def run_tutorial(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1600)
    dblclick_title(pg)
    pg.wait_for_timeout(900)
    op = pg.evaluate("""() => { const st = __HA_M49__.openingState(); const i = document.querySelector('#m49OpenPortrait img.m49-img');
        return { vis: st.visible, img: i ? { mood: i.getAttribute('data-mood'), nw: i.naturalWidth, nh: i.naturalHeight, src: i.getAttribute('src').slice(0, 40), cls: i.className } : null }; }""")
    assert_true(op['vis'] is True and op['img'] is not None, ('D opening portrait img missing', op))
    assert_true(op['img']['mood'] == 'welcome' and op['img']['nw'] == 256 and op['img']['nh'] == 256 and op['img']['src'].startswith('data:image/webp;base64,'), ('D welcome portrait (webp data URI)', op['img']))
    welcome_src = pg.evaluate("() => document.querySelector('#m49OpenPortrait img.m49-img').getAttribute('src')")
    # 3줄 완료까지 탭 → celebrate 표정으로 교체
    for _ in range(2):
        pg.evaluate("() => __HA_M49__.openingTap()")
        pg.wait_for_timeout(500)
    opc = pg.evaluate("""() => { const st = __HA_M49__.openingState(); const i = document.querySelector('#m49OpenPortrait img.m49-img');
        return { vis: st.visible, shown: st.shown, complete: st.complete, mood: i ? i.getAttribute('data-mood') : null, src: i ? i.getAttribute('src') : '', n: document.querySelectorAll('#m49OpenPortrait img.m49-img').length }; }""")
    assert_true(opc['mood'] == 'celebrate' and opc['n'] == 1 and opc['src'] != welcome_src, ('D celebrate portrait swap', opc))
    pg.wait_for_timeout(250)
    pg.screenshot(path=os.path.join(SHOTS, 'm50_mongsil_new.png'))
    report['D_mongsil'] = {'welcome': op['img']['mood'], 'celebrate': opc['mood'], 'imgCount': opc['n']}

    # 시작 → 관리인 말풍선 1/5
    click_sel(pg, '#m49StartBtn', 800, 'm49 start')
    g1 = wait_js(pg, "() => __HA_M46__.guideState()", lambda v: v and v.get('active') and v.get('step') == 1, 2500, 120)
    assert_true(g1 and g1['active'] is True and g1['step'] == 1 and g1['key'] == 'welcome', ('D guide step1', g1 and g1.get('step')))
    btn = pg.evaluate("""() => { const a = document.getElementById('m46AutoBtn'), f = document.getElementById('m46FoldBtn'), x = document.getElementById('m46SkipBtn');
        const vis = (e) => { if (!e) return false; const cs = getComputedStyle(e); const r = e.getBoundingClientRect(); return !e.hidden && cs.display !== 'none' && r.width > 4 && r.height > 4; };
        return { auto: a ? { text: a.textContent.trim(), vis: vis(a) } : null, fold: f ? { text: f.textContent.trim(), vis: vis(f) } : null,
          skip: x ? { text: x.textContent.trim(), label: x.getAttribute('aria-label'), vis: vis(x) } : null }; }""")
    print('[D guide buttons]', json.dumps(btn, ensure_ascii=False))
    assert_true(btn['auto'] and '바로 설치' in btn['auto']['text'] and btn['auto']['vis'], ('D auto button', btn['auto']))
    assert_true(btn['fold'] and '직접 해볼래요' in btn['fold']['text'] and btn['fold']['vis'], ('D fold button', btn['fold']))
    assert_true(btn['skip'] and btn['skip']['text'] == '✕' and btn['skip']['label'] == '안내 끄기' and btn['skip']['vis'], ('D skip button', btn['skip']))
    hb = pg.evaluate("""() => { const out = {}; for (const id of ['m46AutoBtn', 'm46FoldBtn', 'm46SkipBtn']) {
        const e = document.getElementById(id); const r = e.getBoundingClientRect();
        const pts = [[r.left + r.width / 2, r.top + r.height / 2], [r.left + 5, r.top + r.height / 2], [r.right - 5, r.top + r.height / 2]];
        out[id] = { rect: [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)], hits: pts.map(p => { const h = document.elementFromPoint(p[0], p[1]); return h ? (h.id || h.className || h.tagName) : null; }) };
      } return out; }""")
    if not (hit_test(pg, '#m46AutoBtn') and hit_test(pg, '#m46FoldBtn') and hit_test(pg, '#m46SkipBtn')):
        print('[D hit debug]', hb)
    assert_true(hit_test(pg, '#m46AutoBtn') and hit_test(pg, '#m46FoldBtn') and hit_test(pg, '#m46SkipBtn'), 'D guide buttons not hit')
    bw0 = g1['bubble']['w']

    # 🖐️ 직접 해볼래요 → 말풍선 작아지고 빛나는 자리 + 👇 여기! 유지
    click_sel(pg, '#m46FoldBtn', 380, 'direct mode')
    f1 = pg.evaluate("""() => { const s = __HA_M46__.guideState(); const b = document.getElementById('m46Bubble'); const f = document.getElementById('m46FoldBtn');
        const t = s.target.rect; const ringEl = document.getElementById('m46Ring'), hereEl = document.getElementById('m46Here');
        return { folded: s.folded, active: s.active, bubble: s.bubble, ring: s.ring, here: s.here, cls: b.className, foldTxt: f.textContent.trim(),
          ringShown: !ringEl.hidden, hereShown: !hereEl.hidden, target: t }; }""")
    print('[D direct mode]', json.dumps({'folded': f1['folded'], 'bubbleW': f1['bubble']['w'] if f1['bubble'] else None, 'cls': f1['cls'], 'foldTxt': f1['foldTxt'], 'ring': f1['ringShown'], 'here': f1['hereShown']}, ensure_ascii=False))
    assert_true(f1['folded'] is True and f1['active'] is True and f1['bubble'] is not None and 'm46-folded' in f1['cls'], ('D direct mode folded bubble', f1['folded'], f1['cls']))
    assert_true(f1['bubble']['w'] <= bw0 - 24, ('D direct mode bubble should shrink', f1['bubble']['w'], bw0))
    assert_true(f1['ringShown'] and f1['hereShown'] and f1['ring'] is not None and f1['here'] is not None, ('D direct mode keeps ring/here highlight', f1['ringShown'], f1['hereShown']))
    assert_true(overlap(f1['ring'], f1['target']) > 0, ('D direct mode ring around target', f1['ring'], f1['target']))
    assert_true(overlap(f1['bubble'], f1['target']) == 0, ('D direct mode bubble covers target', f1['bubble'], f1['target']))
    assert_true('다시 펼치기' in f1['foldTxt'], ('D fold button text toggles', f1['foldTxt']))
    click_sel(pg, '#m46FoldBtn', 380, 'unfold')
    f2 = pg.evaluate("() => { const s = __HA_M46__.guideState(); const b = document.getElementById('m46Bubble'); return { folded: s.folded, bubble: s.bubble, cls: b.className, foldTxt: document.getElementById('m46FoldBtn').textContent.trim() }; }")
    assert_true(f2['folded'] is False and 'm46-folded' not in f2['cls'] and f2['bubble']['w'] >= bw0 - 4, ('D unfold restores bubble', f2['folded'], f2['bubble']['w'], bw0))

    # ✅ 바로 설치 — 1/5 (속도 2x) → 손님 체크인 대기
    click_sel(pg, '#m46AutoBtn', 300, 'auto step1')
    sp = pg.evaluate("() => (document.querySelector('.spd-btn.active') || {}).dataset ? document.querySelector('.spd-btn.active').dataset.spd : null")
    assert_true(sp == '2', ('D auto step1 should press 2x speed', sp))
    g2 = None
    for _ in range(10):
        pg.evaluate("() => __HA.simulateSeconds(6)")
        pg.wait_for_timeout(160)
        g2 = pg.evaluate("() => __HA_M46__.guideState()")
        if g2 and g2.get('step') == 2:
            break
    assert_true(g2 and g2.get('step') == 2 and g2.get('key') == 'room', ('D step2 after first checkin', g2 and g2.get('step')))
    report['D_step1'] = {'speed': sp, 'step2': g2['step']}

    # ✅ 바로 설치 — 2/5 객실 세트 자동 설치 + 카메라 줌 인
    pre2 = pg.evaluate("""() => { const G = __HA.G; return { rooms: G.zones.filter(z => z.type === 'room' && z.status === 'valid').length, cash: Math.round(G.cash),
        cam: __HA_VIEW3D__.camState(), zones: G.zones.length }; }""")
    pg.wait_for_timeout(250)
    click_sel(pg, '#m46AutoBtn', 500, 'auto step2')
    post2 = pg.evaluate("""() => { const G = __HA.G; return { rooms: G.zones.filter(z => z.type === 'room' && z.status === 'valid').length, cash: Math.round(G.cash),
        cam: __HA_VIEW3D__.camState(), zones: G.zones.length, st: __HA_M46__.guideState() }; }""")
    assert_true(post2['rooms'] == pre2['rooms'] + 1 and post2['zones'] == pre2['zones'] + 1, ('D auto room built', pre2, post2['rooms'], post2['zones']))
    assert_true(post2['cash'] < pre2['cash'], ('D auto room should cost coins', pre2['cash'], post2['cash']))
    assert_true(post2['cam']['ppuT'] > pre2['cam']['ppuT'] + 4, ('D auto room camera zoom-in', pre2['cam']['ppuT'], post2['cam']['ppuT']))
    g3 = wait_js(pg, "() => __HA_M46__.guideState()", lambda v: v and v.get('step') == 3, 2500, 120)
    assert_true(g3 and g3.get('step') == 3 and g3.get('key') == 'corridor', ('D step3 after room', g3 and g3.get('step')))
    report['D_step2'] = {'pre': {'rooms': pre2['rooms'], 'cash': pre2['cash'], 'ppuT': pre2['cam']['ppuT']}, 'post': {'rooms': post2['rooms'], 'cash': post2['cash'], 'ppuT': post2['cam']['ppuT']}}

    # ✅ 바로 설치 — 3/5 복도 확장: 자금 부족 토스트 → 충전 후 자동 확장
    pg.evaluate("() => { __HA.G.cash = 0; }")
    pg.wait_for_timeout(280)
    click_sel(pg, '#m46AutoBtn', 320, 'auto step3 no cash')
    low = pg.evaluate("""() => { const G = __HA.G; const t = document.getElementById('toast'); return { toast: t ? t.textContent.trim() : '', show: !!(t && t.classList.contains('show')),
        step: __HA_M46__.guideState().step, zones: G.zones.length, cash: Math.round(G.cash) }; }""")
    print('[D step3 no cash]', json.dumps(low, ensure_ascii=False))
    assert_true('코인이 부족해요' in low['toast'] and '원 더 필요해요' in low['toast'], ('D insufficient funds toast with shortfall', low['toast']))
    assert_true(low['step'] == 3, ('D step3 must stay when broke', low['step']))
    pg.evaluate("() => { __HA.G.cash = 60000; }")
    pg.wait_for_timeout(320)
    zc0 = pg.evaluate("() => __HA.G.zones.length")
    click_sel(pg, '#m46AutoBtn', 600, 'auto step3')
    post3 = pg.evaluate("""() => { const G = __HA.G; const c = G.zones.filter(z => z.type === 'corridor').reduce((a, z) => a + (z.cells ? z.cells.length : ((z.x2 - z.x1 + 1) * (z.y2 - z.y1 + 1))), 0);
        return { zones: G.zones.length, corridorCells: c, step: __HA_M46__.guideState().step, key: __HA_M46__.guideState().key, cam: __HA_VIEW3D__.camState() }; }""")
    assert_true(post3['zones'] > zc0 or post3['corridorCells'] >= 20, ('D auto corridor extended', post3, zc0))
    g4 = wait_js(pg, "() => __HA_M46__.guideState()", lambda v: v and v.get('step') == 4, 2500, 120)
    assert_true(g4 and g4.get('step') == 4 and g4.get('key') == 'restaurant', ('D step4 after corridor', g4 and g4.get('step')))
    report['D_step3'] = {'noCash': low, 'post': {'zones': post3['zones'], 'corridorCells': post3['corridorCells'], 'step': g4['step']}}

    # ✅ 바로 설치 — 4/5 레스토랑 → 5/5 업그레이드 → 완성 축하
    if pg.evaluate("() => __HA.G.goals.completed < 1"):
        pg.evaluate("() => { try { __HA.G.goals.completed = 1; } catch (e) {} }")
    click_sel(pg, '#m46AutoBtn', 700, 'auto step4')
    rest = wait_js(pg, "() => ({ z: __HA.G.zones.filter(x => x.type === 'restaurant' && x.status === 'valid').length, g: __HA_M46__.guideState() })", lambda v: v['z'] >= 1 and v['g'].get('step') == 5, 3000, 120)
    assert_true(rest and rest['z'] >= 1 and rest['g'].get('step') == 5 and rest['g'].get('key') == 'upgrade', ('D step5 after restaurant auto', rest and rest['z'], rest and rest['g'].get('step')))
    up_pre = pg.evaluate("() => ({ cash: Math.round(__HA.G.cash), st: __HA_M46__.state() })")
    click_sel(pg, '#m46AutoBtn', 700, 'auto step5')
    up_post = pg.evaluate("() => { const gs = __HA_M46__.guideState(); return { up: !!__HA_M46__.state().upgraded, mode: gs.mode, step: gs.step, cash: Math.round(__HA.G.cash), sel: gs.target.selector, vis: gs.target.visible, hit: gs.target.hit }; }")
    assert_true(up_post['up'] is True and up_post['mode'] == 'celebrate', ('D auto upgrade -> celebrate', up_post))
    assert_true(up_post['cash'] < up_pre['cash'], ('D auto upgrade cost', up_pre['cash'], up_post['cash']))
    if up_post['vis'] and up_post['hit']:
        click_sel(pg, '#m46ActBtn', 400, 'celebrate ok')
    done = pg.evaluate("() => ({ tutDone: !!__HA.G.tutDone, celebrated: __HA_M46__.state().celebrated, active: __HA_M46__.guideState().active })")
    assert_true(done['tutDone'] is True and done['active'] is False, ('D tutorial complete via auto', done))
    report['D_step4_5'] = {'upgrade': up_post, 'done': done}
    report['D_errors'] = list(errs)
    assert_true(len(errs) == 0, errs)
    ctx.close()


def main():
    os.makedirs(SHOTS, exist_ok=True)
    os.makedirs(DATA, exist_ok=True)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {}

    # =====================================================================
    # A. 정적 검사
    # =====================================================================
    html = Path(ROOT, 'index.html').read_text(encoding='utf-8')
    m50_src = (PROJ / 'm2_parts' / 'm50_extras.js').read_text(encoding='utf-8')
    a = {
        'build_tag': 'BUILD=M5.1' in html and 'data-build-end="M5.1"' in html,
        'has_api': '__HA_M50__' in html,
        'has_ops_card': 'ops:m50cut' in html,
        'has_staff_cards': 'staff:dex' in m50_src and 'staff:bell' in m50_src,
        'has_keys': all(k in m50_src for k in ['ha_m50_dex', 'ha_m50_bell', 'ha_m50_cut', 'ha_m50_labels']),
        'has_css': all(c in html for c in ['.m50-dex-grid', '.m50-dome', '.m50-cut', '.m50-alert-pill', '.m50-lbl-btn']),
        'has_species': len(re.findall(r"\{ id: '[a-z_]+', no: \d+", m50_src)) == 14 and '딸랑토끼' in m50_src and '꿈결고래' in m50_src and '별솜기린' in m50_src,
        'bell_entry_in_recruit': 'm37AdBellBtn' in html and 'm37AdBellBtn' in (PROJ / 'm2_parts' / 'm34_extras.js').read_text(encoding='utf-8'),
        'external_asset_refs': len(re.findall(r'https?://(?!www\\.w3\\.org/2000/svg)', m50_src)) + m50_src.count('<img') + len(re.findall(r'\\.(?:png|jpe?g|webp|mp3|gif)(?![a-zA-Z0-9_])', m50_src)),
    }
    print('[A static]', json.dumps(a, ensure_ascii=False))
    assert_true(all(a[k] for k in ('build_tag', 'has_api', 'has_ops_card', 'has_staff_cards', 'has_keys', 'has_css', 'has_species', 'bell_entry_in_recruit')), a)
    assert_true(a['external_asset_refs'] == 0, ('A: 외부 에셋 참조', a['external_asset_refs']))
    report['A_static'] = a

    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        run_full(b, URL, report)
        run_mini(b, URL, report)
        run_tutorial(b, URL, report)
        b.close()

    report['build'] = 'M5.1'
    with open(os.path.join(DATA, 'm50_qa_report.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    print('\n[ALL PASS] M5.0 QA — report:', str(PROJ / 'data' / 'm50_qa_report.json'))


if __name__ == '__main__':
    main()
