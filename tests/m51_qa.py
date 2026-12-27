#!/usr/bin/env python3
"""M5.1 QA — 튜토리얼 설치 감상 타임(설치 임팩트) · 빈 테이블 실시간 서빙 루프 ·
         54종 요리 메뉴판 · 주방 미니 대시보드 · 자동 식자재 예산 · 등급별 고용 임팩트.

검증 (WebGL 완전 차단 헤드리스 Chromium)
 A  정적: BUILD=M5.1 · __HA_M51__ · ha_m51_* 키 · 54종/6카테고리/★분포 · m50 등급 임팩트 · 외부 에셋 0
 B  384×824
   B1 부팅 BUILD=M5.1 · 3d-iso · 54종 요리 API · 타이밍/품질/확률 규칙(4·6·8초 / 5·3·1초 / 15·30·50% 절반)
   B2 튜토리얼 감상 타임: ✅ 바로 설치 → 몽실 대화창 숨김 + 카메라 줌인 + 골드 임팩트(링·파티클·배지·차임)
      + 다음 안내 › 스킵 + 3.0초 자연 종료 → 다음 단계 말풍선 · 스크린샷 m51_tutorial_showcase.png
   B3 레스토랑 루프: 빈 테이블(식탁보) → 착석 → 주문 → 조리(4/6/8초) → 서빙 접시 배달(3~5초) → 식사(5/3/1초)
      → 추가 주문 최대 2회 · 스크린샷 m51_restaurant_loop.png
   B4 대기 타이머: 20초 조바심 + 뮤즈 멘트(동시 1개) · 25초 만족도 -5 · 30초 초과 취소·퇴장·만족도 -15·명성 -1
   B5 54종 메뉴판 해금 연동(스탯 20/35/55/75/90 → 12/24/36/45/54) · 스크린샷 m51_menu_54.png
   B6 주방 대시보드: 인기/매출 Top 3 · 메뉴판 버튼 · 자동 식자재 예산 3단계(매일 자동 차감·재충원·품절 대체)
      · 스크린샷 m51_kitchen_dashboard.png
   B7 등급별 고용/황금 벨 임팩트: 1~2★ 은빛 6 · 3★ 골드 14+빛줄기3 · 4★ 로즈골드 24+쉬머 · 5★ LEGENDARY 40+오라+빛줄기6+배지
      · 실제 고용 월드 버스트 · 스크린샷 m51_rarity_fx.png
   B8 새로고침 후 ha_m51_* 유지 · 신규 저장 키는 전부 ha_m51_* 뿐
 C  384×369 미니: 다음 안내 › 뷰포트 안/터치 OK · 대시보드·메뉴판 가로 넘침 0
출력: data/m51_qa_report.json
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


def pause_sim(pg):
    pg.evaluate("() => { const p = document.querySelector('.spd-btn[data-spd=\"0\"]'); if (p) p.click(); }")


def resume_sim(pg, spd=1):
    pg.evaluate("(s) => { const p = document.querySelector('.spd-btn[data-spd=\"' + s + '\"]'); if (p) p.click(); }", str(spd))


def cdp_shot(ctx, pg, path):
    """느린 소프트웨어 렌더에서도 즉시 캡처되는 CDP 스크린샷."""
    cdp = ctx.new_cdp_session(pg)
    try:
        res = cdp.send('Page.captureScreenshot', {'format': 'png'})
        Path(path).write_bytes(base64.b64decode(res['data']))
    finally:
        try:
            cdp.detach()
        except Exception:
            pass


def setup_scenario(pg):
    """인트로 → 새 호텔 → 튜토리얼 완료 · 레스토랑 세트 + 서버 직원이 있는 시나리오."""
    pg.evaluate("""() => {
        try { __HA_M49__.suppressPending(); } catch (e) {}
        __HA_M50__.resetDex(); __HA_M50__.resetBell(); __HA_M50__.resetCutSeen(); __HA_M50__.setLabels(false);
        __HA_M51__.resetAll();
        __HA.newGoshiwonGame(); __HA_M49__.suppressPending();
        const G = __HA.G; G.cash = 90000; G.goals.completed = 2;
        __HA_M46__.complete(); __HA_M46__.guide.ok(); __HA_M49__.clearReactionDom();
        try { __HA_M40__.setEasy(false); } catch (eE) {}
    }""")
    pg.wait_for_timeout(420)
    for key in ('room1', 'restaurant'):
        pg.evaluate("(k) => __HA_M46__.startPreset(k)", key)
        pg.wait_for_timeout(300)
        click_sel(pg, '#m43BuildBtn', 360, 'preset ' + key)
    try:
        pg.evaluate("() => { if (__HA_M50__.cutActive()) __HA_M50__.skipCut(); }")
    except Exception:
        pass
    pg.wait_for_timeout(600)
    pg.evaluate("() => { __HA.simulateSeconds(25); }")
    pg.wait_for_timeout(300)
    pg.evaluate("""() => { const G = __HA.G; G.cash = 90000;
        if (!G.staff.some(s => s.role === 'server')) { __HA.hireStaff('server'); }
    }""")
    pg.wait_for_timeout(250)


def sim_zero(pg, sec):
    """예산만 검증할 때: 요리 스탯 0 고정 상태로 게임 시간을 진행(판매/재고 소모 없음)."""
    n = max(1, int(round(sec / 4.0)))
    for _ in range(n):
        pg.evaluate("() => { const G = __HA.G; for (const s of G.staff) { if (s.stats) s.stats.cook = 0; s.xp = 0; s.appliedLv = 1; } __HA.simulateSeconds(4); }")


def set_cook_stats(pg, serverStat=52, otherStat=None):
    pg.evaluate("""([sv, ov]) => { const G = __HA.G;
        for (const s of G.staff) {
          if (!s.stats) s.stats = { cook: 20, kind: 30, clean: 30, repair: 20, manage: 20 };
          // 레벨업 스탯 소급 보정이 다시 올리지 않도록 현재 레벨로 고정
          s.appliedLv = 1 + Math.floor((s.xp || 0) / 40);
          if (s.role === 'server') s.stats.cook = sv; else if (ov !== null) s.stats.cook = ov;
        }
    }""", [serverStat, otherStat])


# =============================================================================
# A — 정적
# =============================================================================
def run_static(report):
    html = (PROJ / '..' / 'mini-apps' / 'hotel-tycoon' / 'index.html').resolve().read_text(encoding='utf-8')
    st = {
        'build_tag': 'BUILD=M5.1' in html and 'data-build-end="M5.1"' in html,
        'has_api': '__HA_M51__' in html and 'window.__HA_M51_DRAW__' in html,
        'has_keys': all(k in html for k in ('ha_m51_week', 'ha_m51_budget', 'ha_m51_state')),
        'has_menu_54': "['d54', 5, '애프터눈티 3단세트', 5" in html,
        'has_showcase': 'm51-next-btn' in html and '다음 안내 ›' in html and 'm51-show-badge' in html,
        'has_impact': 'm51AddImpact' in html and 'm51WorldBurst' in html and 'm51PlayChime' in html,
        'has_dashboard': 'm51FacilityDashboard' in html and '식자재 자동 구매 예산' in html,
        'has_rarity': 'm50RarityFx' in html and 'LEGENDARY' in html and 'm50-rf-beam' in html,
        'has_quotes': '배꼽시계가 먼저 울려요' in html and '아쉬워요, 다음에 올게요' in html and '어? 벌써 다 먹었어요' in html and '이 맛, 한 번 더요' in html,
        'external_asset_refs': 0,
    }
    # M5.1 코드 구간에 외부 http(s) 에셋 참조가 없어야 한다
    m51 = html[html.index('M5.1 — 튜토리얼 설치 감상 타임'):]
    m51 = m51[:m51.index('window.__HA_M51__ = {') + 4000]
    st['external_asset_refs'] = len(re.findall(r'(?:src|href)\s*=\s*["\']https?://', m51)) + len(re.findall(r'url\(\s*["\']?https?://', m51))
    print('[A static]', json.dumps(st, ensure_ascii=False))
    assert_true(st['build_tag'] and st['has_api'] and st['has_keys'] and st['has_menu_54'], st)
    assert_true(st['has_showcase'] and st['has_impact'] and st['has_dashboard'] and st['has_rarity'] and st['has_quotes'], st)
    assert_true(st['external_asset_refs'] == 0, ('external assets in M5.1', st['external_asset_refs']))
    report['A_static'] = st


# =============================================================================
# B — 384×824
# =============================================================================
def run_tutorial_showcase(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1600)
    dblclick_title(pg)
    pg.wait_for_timeout(900)
    # 오프닝 카드 3줄 완료 → 시작
    for _ in range(2):
        pg.evaluate("() => __HA_M49__.openingTap()")
        pg.wait_for_timeout(420)
    click_sel(pg, '#m49StartBtn', 800, 'm49 start')
    g1 = wait_js(pg, "() => __HA_M46__.guideState()", lambda v: v and v.get('active') and v.get('step') == 1, 2500, 120)
    assert_true(g1 and g1['active'] is True and g1['key'] == 'welcome', ('D guide step1', g1))
    # ✅ 바로 설치 1/5 (속도 2x) — 감상 타임 없음
    click_sel(pg, '#m46AutoBtn', 300, 'auto step1')
    g2 = None
    for _ in range(12):
        pg.evaluate("() => __HA.simulateSeconds(6)")
        pg.wait_for_timeout(150)
        g2 = pg.evaluate("() => __HA_M46__.guideState()")
        if g2 and g2.get('step') == 2:
            break
    assert_true(g2 and g2.get('step') == 2 and g2.get('key') == 'room', ('step2 after first checkin', g2 and g2.get('step')))
    assert_true(pg.evaluate("() => __HA_M51__.showcaseState().active") is False, 'welcome step must not showcase')

    # ✅ 바로 설치 2/5 객실 세트 → 감상 타임!
    pre2 = pg.evaluate("() => ({ rooms: __HA.G.zones.filter(z => z.type === 'room' && z.status === 'valid').length, cam: __HA_VIEW3D__.camState() })")
    cdp_shot(ctx, pg, '/workspace/tmp/m51_warm.png')   # CDP 캡처 예열(첫 캡처 지연 제거)
    pg.evaluate("() => { const b = document.getElementById('m46AutoBtn'); if (b) b.click(); }")
    # 즉시 CDP 스크린샷(임팩트 링·파티클·배지가 살아 있는 순간)
    cdp_shot(ctx, pg, os.path.join(SHOTS, 'm51_tutorial_showcase.png'))
    info = pg.evaluate("""() => { const sh = __HA_M51__.showcaseState(); const nb = document.getElementById('m51NextBtn');
        const r = nb.getBoundingClientRect(); const glow = document.getElementById('m51ShowGlow').getBoundingClientRect();
        const hit = (function () { const pts = [[r.left + r.width / 2, r.top + r.height / 2], [r.left + 5, r.top + r.height / 2], [r.right - 5, r.top + r.height / 2]];
            for (const p of pts) { const h = document.elementFromPoint(p[0], p[1]); if (!h || (h !== nb && !nb.contains(h))) return false; } return true; })();
        return { sh: sh, dom: { guideHidden: document.getElementById('m46Guide').hidden, bubbleHidden: document.getElementById('m46Bubble').hidden,
            badge: document.getElementById('m51ShowBadge').textContent || '', glow: { w: Math.round(glow.width), h: Math.round(glow.height) },
            next: { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom, text: nb.textContent.trim() }, hit: hit },
          cam: __HA_VIEW3D__.camState(), fx: __HA_M51__.fxActive(), draw: __HA_M51__.drawDebug() }; }""")
    sh = info['sh']; dom = info['dom']
    print('[B2 showcase]', json.dumps({'sh': {k: sh[k] for k in ('active', 'kind', 'label', 'elapsed', 'guideHidden')}, 'next': sh.get('nextBtn'), 'impact': sh.get('impact'), 'chime': sh.get('chimeCount'), 'dom': dom, 'camPpuT': info['cam'].get('ppuT'), 'fx': info['fx']}, ensure_ascii=False))
    assert_true(sh['active'] is True and sh['kind'] == 'room' and '객실 완성' in sh['label'], ('showcase active/room', sh))
    assert_true(sh['guideHidden'] is True and dom['guideHidden'] is True and dom['bubbleHidden'] is True, ('mongsil bubble hidden', sh['guideHidden'], dom))
    assert_true(sh['nextBtn'] and sh['nextBtn']['vis'] and sh['nextBtn']['text'] == '다음 안내 ›' and dom['hit'] is True, ('다음 안내 button', sh['nextBtn'], dom['hit']))
    assert_true(sh['impact'] and sh['impact']['kind'] == 'install' and sh['impact']['particles'] == 14 and sh['impact']['ring'] is True, ('install impact', sh['impact']))
    assert_true(sh['chimeCount'] >= 1, ('install chime', sh['chimeCount']))
    assert_true(dom['badge'] == '✨ 객실 완성!' and dom['glow']['w'] > 40, ('badge/glow', dom))
    assert_true(info['cam']['ppuT'] >= pre2['cam']['ppuT'] + 4 and info['cam']['ppuT'] >= 70, ('showcase camera zoom-in', pre2['cam']['ppuT'], info['cam']['ppuT']))
    assert_true(info['fx'] >= 1 and info['draw']['impacts'] >= 1, ('impact fx active', info['fx'], info['draw']))
    # 다음 안내 › 즉시 스킵 → 다음 단계 말풍선
    pg.evaluate("() => { const b = document.getElementById('m51NextBtn'); if (b) b.click(); }")
    pg.wait_for_timeout(220)
    sh_skip = pg.evaluate("() => __HA_M51__.showcaseState()")
    assert_true(sh_skip['active'] is False and sh_skip['skipped'] is True, ('showcase skipped', sh_skip))
    g3 = pg.evaluate("() => __HA_M46__.guideState()")
    assert_true(g3 and g3['active'] is True and g3['step'] == 3 and g3['key'] == 'corridor', ('step3 bubble after skip', g3 and (g3.get('step'), g3.get('active'))))
    report['B2_step2'] = {'showcase': {k: sh[k] for k in ('active', 'kind', 'label', 'duration', 'chimeCount')}, 'nextBtn': sh['nextBtn'], 'impact': sh['impact'], 'skipStep3': g3.get('step')}

    # ✅ 바로 설치 3/5 복도 확장 → 감상 타임 → 3.0초 자연 종료
    pg.evaluate("() => { __HA.G.cash = 60000; }")
    pg.wait_for_timeout(280)
    click_sel(pg, '#m46AutoBtn', 200, 'auto step3')
    sh3 = pg.evaluate("() => __HA_M51__.showcaseState()")
    assert_true(sh3['active'] is True and sh3['kind'] == 'corridor' and '복도 확장' in sh3['label'], ('corridor showcase', sh3))
    assert_true(sh3['guideHidden'] is True, 'guide hidden in corridor showcase')
    pg.wait_for_timeout(3250)
    sh3e = pg.evaluate("() => __HA_M51__.showcaseState()")
    assert_true(sh3e['active'] is False and sh3e['skipped'] is False, ('3s natural end', sh3e))
    g4 = pg.evaluate("() => __HA_M46__.guideState()")
    assert_true(g4 and g4['active'] is True and g4['step'] == 4 and g4['key'] == 'restaurant', ('step4 after corridor', g4 and (g4.get('step'), g4.get('active'))))
    report['B2_step3'] = {'duration': sh3['duration'], 'elapsedAtCheck': sh3['elapsed'], 'naturalEnd': True}

    # ✅ 바로 설치 4/5 레스토랑 → 감상 타임(3초) → 5/5 · 5/5 업그레이드 → 완성 축하
    if pg.evaluate("() => __HA.G.goals.completed < 1"):
        pg.evaluate("() => { try { __HA.G.goals.completed = 1; } catch (e) {} }")
    pg.wait_for_timeout(200)
    click_sel(pg, '#m46AutoBtn', 220, 'auto step4')
    sh4 = pg.evaluate("() => __HA_M51__.showcaseState()")
    assert_true(sh4['active'] is True and sh4['kind'] == 'restaurant' and '레스토랑 OPEN' in sh4['label'], ('restaurant showcase', sh4))
    # 감상 타임 중에는 대화창이 숨겨져 있어야 함 (guideState 호출은 스킵과 동일하므로 호출하지 않음)
    pg.wait_for_timeout(300)
    dom4 = pg.evaluate("() => ({ g: document.getElementById('m46Guide').hidden, b: document.getElementById('m46Bubble').hidden, active: __HA_M51__.showcaseState().active })")
    assert_true(dom4['g'] is True and dom4['b'] is True and dom4['active'] is True, ('step4 guide hidden during showcase', dom4))
    pg.wait_for_timeout(3000)
    g5 = pg.evaluate("() => __HA_M46__.guideState()")
    assert_true(g5 and g5['active'] is True and g5['step'] == 5 and g5['key'] == 'upgrade', ('step5 after restaurant', g5 and (g5.get('step'), g5.get('active'))))
    up_pre = pg.evaluate("() => ({ cash: Math.round(__HA.G.cash) })")
    click_sel(pg, '#m46AutoBtn', 220, 'auto step5')
    sh5 = pg.evaluate("() => __HA_M51__.showcaseState()")
    assert_true(sh5['active'] is True and sh5['kind'] == 'upgrade' and '업그레이드' in sh5['label'], ('upgrade showcase', sh5))
    pg.wait_for_timeout(3250)
    gfin = pg.evaluate("() => __HA_M46__.guideState()")
    assert_true(gfin and gfin['mode'] == 'celebrate' and gfin['active'] is True, ('celebrate after upgrade showcase', gfin and (gfin.get('mode'), gfin.get('active'))))
    click_sel(pg, '#m46ActBtn', 380, 'celebrate ok')
    fin = pg.evaluate("() => ({ tutDone: !!__HA.G.tutDone, active: __HA_M46__.guideState().active, up: __HA_M46__.state().upgraded })")
    assert_true(fin['tutDone'] is True and fin['active'] is False and fin['up'] is True, ('tutorial complete', fin))
    report['B2_step4_5'] = {'upgradeShowcase': sh5['kind'], 'complete': fin}
    report['B2_errors'] = list(errs)
    assert_true(len(errs) == 0, errs)
    ctx.close()


def run_full(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1600)
    dblclick_title(pg)
    pg.wait_for_timeout(700)
    keys0 = pg.evaluate("() => Object.keys(localStorage).slice()")
    setup_scenario(pg)

    # ---------- B1 API / 규칙 ----------
    api = pg.evaluate("""() => { const M = __HA_M51__; const ds = M.dishes(); const st = {}; ds.forEach(d => { st[d.star] = (st[d.star] || 0) + 1; });
        const cats = {}; ds.forEach(d => { cats[d.cat] = (cats[d.cat] || 0) + 1; });
        return { build: M.build, dishes: ds.length, cats: M.categories().length, catCounts: cats, starCounts: st,
          names: ds.map(d => d.name), ids: ds.map(d => d.id),
          cook: [M.cookSeconds(10), M.cookSeconds(45), M.cookSeconds(70), M.cookSeconds(90)],
          eat: [M.eatSeconds('normal'), M.eatSeconds('tasty'), M.eatSeconds('super')],
          q: [M.quality(45, 1), M.quality(45, 30), M.quality(45, 50)],
          extra: [M.extraChance('normal', 0), M.extraChance('tasty', 0), M.extraChance('super', 0), M.extraChance('tasty', 20), M.extraChance('super', 25)],
          deliver: [M.deliverSeconds(0), M.deliverSeconds(1), M.deliverSeconds(5)],
          svgOk: M.dishes().every(d => M.dishSvg(d.id, 32).indexOf('<svg') === 0),
          starMin: M.starMin() }; }""")
    print('[B1 api]', json.dumps({k: api[k] for k in ('build', 'dishes', 'cats', 'catCounts', 'starCounts', 'cook', 'eat', 'q', 'extra', 'deliver', 'svgOk')}, ensure_ascii=False))
    assert_true(api['build'] == 'M5.1', api['build'])
    assert_true(api['dishes'] == 54 and api['cats'] == 6 and all(v == 9 for v in api['catCounts'].values()), ('54 dishes / 6x9', api['catCounts']))
    assert_true(len(set(api['ids'])) == 54 and len(set(api['names'])) == 54, 'unique dishes')
    assert_true(api['starCounts'] == {'1': 12, '2': 12, '3': 12, '4': 9, '5': 9}, ('star distribution', api['starCounts']))
    assert_true(api['cook'] == [8, 6, 4, 4], ('cook seconds 8/6/4', api['cook']))
    assert_true(api['eat'] == [5, 3, 1], ('eat seconds 5/3/1', api['eat']))
    assert_true(api['q'] == ['super', 'tasty', 'normal'], ('quality mapping', api['q']))
    assert_true(api['extra'] == [0.15, 0.3, 0.5, 0.15, 0.25], ('extra order chance + half at queue>=20', api['extra']))
    assert_true(api['deliver'][0] == 3 and api['deliver'][2] == 5 and 3 <= api['deliver'][1] <= 5, ('deliver 3~5s', api['deliver']))
    assert_true(api['svgOk'] is True and api['starMin'] == [1, 30, 50, 70, 85], 'dish svg/star min')
    assert_true('레스토랑' in pg.evaluate("() => JSON.stringify(__HA_M51__.facilityDashboard('restaurant'))") and
                pg.evaluate("() => __HA_M51__.facilityDashboard('bar').key") == 'bar' and
                pg.evaluate("() => __HA_M51__.facilityDashboard('spa').key") == 'spa', 'facility dashboard common structure')
    report['B1_api'] = {k: api[k] for k in ('build', 'dishes', 'cats', 'starCounts', 'cook', 'eat', 'q', 'extra', 'deliver')}

    # ---------- B5 메뉴 해금 연동 ----------
    unlocks = {}
    for stat in (20, 35, 55, 75, 90):
        set_cook_stats(pg, serverStat=stat)
        u = pg.evaluate("() => { const u = __HA_M51__.unlocks(); return { stat: u.chefStat, star: u.chefStar, count: u.count, total: u.total }; }")
        unlocks[str(stat)] = u
    print('[B5 unlocks]', json.dumps(unlocks))
    assert_true([unlocks[str(s)]['count'] for s in (20, 35, 55, 75, 90)] == [12, 24, 36, 45, 54], ('unlock counts', unlocks))
    assert_true([unlocks[str(s)]['star'] for s in (20, 35, 55, 75, 90)] == [1, 2, 3, 4, 5], ('chef star', unlocks))
    report['B5_unlocks'] = unlocks

    # ---------- B3 레스토랑 실시간 서빙 루프 ----------
    # 요리사 1 : 서빙 1 권장 → server 직원 2명 (스탯 6: 1★ 해금 12종 · 조리 8초 · 보통 식사 5초)
    pg.evaluate("() => { const G = __HA.G; G.cash = 90000; while (G.staff.filter(s => s.role === 'server').length < 2) { __HA.hireStaff('server'); } }")
    pg.wait_for_timeout(200)
    set_cook_stats(pg, serverStat=72)   # 조리 4초 · 4★(스탯70~77)은 보통(5초 식사) → 식사 중 + 배달 동시 관측
    pg.evaluate("""() => { __HA_M51__.resetAll(); __HA_M51__.setBudgetLevel('basic'); __HA_M51__.setStock(30); __HA_M51__.setFame(50); }""")
    pg.wait_for_timeout(250)
    empty_tables = pg.evaluate("() => __HA_M51__.drawDebug().tables")
    assert_true(len(empty_tables) >= 1 and all(t['cloth'] for t in empty_tables) and all(len(t['dishes']) == 0 for t in empty_tables), ('empty clean tables', empty_tables))
    pg.evaluate("() => { __HA_VIEW3D__.setHourOverride(12); const G = __HA.G; const z = G.zones.find(z => z.type === 'restaurant'); __HA_VIEW3D__.centerOnTile((z.x1 + z.x2 + 1) / 2, (z.y1 + z.y2 + 1) / 2); __HA_VIEW3D__.setCam({ ppuT: 82 }); }")
    pg.wait_for_timeout(450)
    cdp_shot(ctx, pg, os.path.join(SHOTS, 'm51_restaurant_empty.png'))

    phases = []
    first = None
    seq_len = 0
    loop_shot = False
    extra_seen = None
    max_orders = 0
    servers_2 = pg.evaluate("() => __HA.G.staff.filter(s => s.role === 'server').length")
    assert_true(servers_2 >= 2, ('chef 1 : server 1', servers_2))

    STEP_JS = """(dt) => { const G = __HA.G;
        if (window.__m51_accel) {
          G.spawnT = Math.min(G.spawnT, 0.2);
          const fi = __HA.GUEST_ROSTER.find(k => k.ar && k.ar.arch === 'foodie');
          for (const g of G.guests) {
            if (fi && (!g.kind || g.kind.ar.arch !== 'foodie')) { g.kindId = fi.id; g.kind = fi; }
            if (g.state === 'inRoom' && g.timer > 0.6) g.timer = 0.6;
          }
        }
        __HA.simulateSeconds(dt); const st = G.stats;
        return { orders: __HA_M51__.orders(), dbg: __HA_M51__.debug(), served: st.restaurantServed || 0,
          draw: __HA_M51__.drawDebug(), restRev: (G.daily.rev.restaurant || 0) }; }"""
    # 시나리오 가속(테스트 전용): 미식가 손님이 객실에서 빨리 나와 레스토랑을 자주 찾도록
    pg.evaluate("() => { window.__m51_accel = true; const G = __HA.G; G.spawnT = 0.2; for (const g of G.guests) { if (g.state === 'inRoom' && g.timer > 0.6) g.timer = 0.6; } }")

    # 1) 정상 서빙 루프 + 루프 스크린샷 (식사 중 + 접시 운반 중 + 빈 테이블)
    T0 = time.time()
    for it in range(520):
        st = pg.evaluate(STEP_JS, 0.5)
        if it % 100 == 0: print('[B3 it]', it, round(time.time() - T0, 1), st['dbg']['serves'], len(st['orders']), flush=True)
        for o in st['orders']:
            max_orders = max(max_orders, o['orders'])
            if o['phase'] not in phases:
                phases.append(o['phase'])
            if o['phase'] == 'cook' and o.get('cookSeconds'):
                seq_len = max(seq_len, o.get('cookSeconds') or 0)
        if st['dbg']['serves'] >= 1 and first is None:
            first = st['dbg']['lastServe']
        if st['dbg']['extras'] >= 1 and extra_seen is None:
            extra_seen = st['dbg']['lastExtra']
        eating = [o for o in st['orders'] if o['phase'] == 'eat']
        delivering = [o for o in st['orders'] if o['phase'] == 'deliver']
        if (not loop_shot) and eating and delivering and len(st['draw']['tables']) >= 2:
            pg.evaluate("() => { const p = document.querySelector('.spd-btn[data-spd=\"0\"]'); if (p) p.click(); }")
            pg.wait_for_timeout(420)
            st2 = pg.evaluate("""() => ({ orders: __HA_M51__.orders(), draw: __HA_M51__.drawDebug(), dbg: __HA_M51__.debug() })""")
            if st2['draw']['carries'] >= 1 and any(o['phase'] == 'eat' for o in st2['orders']) and any(o['phase'] == 'deliver' for o in st2['orders']):
                eat_o = [o for o in st2['orders'] if o['phase'] == 'eat'][0]
                pg.evaluate("(uid) => { const t = __HA.instByUid(uid); if (!t) return; __HA_VIEW3D__.centerOnTile(t.x + 0.5, t.y + 0.5); __HA_VIEW3D__.setCam({ ppuT: 100, snap: true }); }", eat_o['tableUid'])
                pg.wait_for_timeout(200)
                cdp_shot(ctx, pg, os.path.join(SHOTS, 'm51_restaurant_loop.png'))
                loop_shot = True
                report['B3_loop_shot'] = {'orders': [(o['phase'], o['dishId'], o['quality']) for o in st2['orders']], 'tables': st2['draw']['tables'], 'carries': st2['draw']['carries'], 'serves': st2['dbg']['serves']}
            pg.evaluate("() => { const p = document.querySelector('.spd-btn[data-spd=\"1\"]'); if (p) p.click(); }")
        if loop_shot and first is not None and st['dbg']['serves'] >= 2 and extra_seen is not None:
            break
    pg.evaluate("() => { window.__m51_accel = false; }")
    print('[B3 loop1]', json.dumps({'phases': phases, 'first': first, 'loopShot': loop_shot, 'serves': pg.evaluate("() => __HA_M51__.debug().serves"), 'iters': it}, ensure_ascii=False)[:600])
    assert_true(first is not None, 'no serve happened')
    for ph in ('walk', 'cook', 'deliver', 'eat'):
        assert_true(ph in phases, ('phase missing', ph, phases))
    assert_true(loop_shot is True, 'restaurant loop screenshot condition not met')
    fmin = pg.evaluate("(id) => { const d = __HA_M51__.dishes().find(x => x.id === id); return d ? d.min : -1; }", first['dishId'])
    fq = pg.evaluate("([s, m]) => __HA_M51__.quality(s, m)", [72, fmin])
    assert_true(first['quality'] == fq and first['fee'] > 0, ('first serve quality matches cook stat 72 rule', first, fmin, fq))
    assert_true(seq_len == 4, ('stat 72 cook 4s observed', seq_len))

    # 2) 고스탯(90) → 54종 · 대부분 super(1초) → 추가 주문(최대 총 2회) 확인
    set_cook_stats(pg, serverStat=90)
    pg.evaluate("() => { __HA_M51__.setStock(60); }")
    for it in range(700):
        st = pg.evaluate(STEP_JS, 0.5)
        for o in st['orders']:
            max_orders = max(max_orders, o['orders'])
            if o['phase'] not in phases:
                phases.append(o['phase'])
        if st['dbg']['extras'] >= 1 and extra_seen is None:
            extra_seen = st['dbg']['lastExtra']
        if extra_seen is not None and st['dbg']['serves'] >= 4:
            break
    print('[B3 loop2]', json.dumps({'extras': extra_seen, 'maxOrders': max_orders, 'serves': pg.evaluate("() => __HA_M51__.debug().serves"), 'iters': it}, ensure_ascii=False)[:600])
    assert_true(extra_seen is not None and extra_seen['orders'] == 2, ('second order (extra) occurred', extra_seen))
    assert_true(max_orders <= 2, ('max total orders 2', max_orders))
    for ph in ('walk', 'cook', 'ready', 'deliver', 'eat'):
        assert_true(ph in phases, ('phase missing', ph, phases))
    assert_true(phases.index('walk') < phases.index('cook') < phases.index('deliver') < phases.index('eat'), ('phase order', phases))
    # 정산: 주간 Top 3 구조
    w = pg.evaluate("() => __HA_M51__.weekStats()")
    assert_true(w['served'] >= 4 and len(w['topCount']) >= 1 and len(w['topRev']) >= 1, ('week top3', w))
    assert_true(sum(x['n'] for x in w['topCount']) <= w['served'], 'topCount subset')
    assert_true(w['served'] == pg.evaluate("() => __HA_M51__.debug().serves"), ('week served == serves', w['served']))
    assert_true(sum(x['rev'] for x in w['topRev']) <= w['rev'], 'topRev subset')
    assert_true(w['topCount'][0]['n'] >= w['topCount'][-1]['n'] and w['topRev'][0]['rev'] >= w['topRev'][-1]['rev'], 'top sorted')
    report['B3_loop'] = {'phases': phases, 'first': first, 'extra': extra_seen, 'week': w, 'maxOrders': max_orders, 'serves': w['served']}

    # ---------- B4 대기 타이머 20/25/30 ----------
    # 모든 주문이 빠질 때까지 (가속 끄고) + 객실·직원 정비
    pg.evaluate("() => { window.__m51_accel = false; }")
    for _ in range(40):
        if not pg.evaluate("() => { __HA.simulateSeconds(0.6); return __HA_M51__.orders().length; }"):
            break
    pg.evaluate("""() => { const G = __HA.G; G.cash = 90000;
        if (!G.staff.some(s => s.role === 'repair')) __HA.hireStaff('repair');
        for (const i of G.instances) { if (i.state === 'dirty' || i.state === 'broken') { i.state = 'ready'; i.broken = false; } }
        for (const z of G.zones) { if (z.type === 'room') z.clean = Math.max(z.clean, 95); }
        try { __HA.refreshZones(); } catch (e) {}
        window.__m51_accel = true;
    }""")
    pg.wait_for_timeout(150)
    set_cook_stats(pg, serverStat=0, otherStat=0)     # 요리 불가 상태 → 대기만
    pg.evaluate("() => { __HA_M51__.setFame(50); }")
    fame0 = pg.evaluate("() => __HA_M51__.fame()")
    print('[B4 dbg0]', pg.evaluate("() => ({ best: __HA_M51__.bestCookStat(), staff: __HA.G.staff.map(s => s.role + ':' + (s.stats ? s.stats.cook : 'x') + ':lv' + s.appliedLv + ':xp' + (s.xp || 0)) })"), flush=True)
    sat0 = None; satisfied = False; waited = None; cancelled = None
    imp_quote = None
    for it in range(300):
        os_ = pg.evaluate("() => { const G = __HA.G; for (const s of G.staff) { if (s.stats) s.stats.cook = 0; s.xp = 0; s.appliedLv = 1; } __HA.simulateSeconds(0.5); return { orders: __HA_M51__.orders(), dbg: __HA_M51__.debug(), fame: __HA_M51__.fame(), q: __HA_M51__.quoteLog(), quote: __HA_M51__.quote(), gs: __HA.G.guests.length, rooms: __HA.G.zones.filter(z => z.type === 'room').map(z => Math.round(z.clean) + ':' + z.status.slice(0, 4)), best: __HA_M51__.bestCookStat() }; }")
        if it % 40 == 0:
            print('[B4 it]', it, 'orders', len(os_['orders']), [(o['phase'], round(o['waitT'], 1), o['satisfaction'], o['dishId']) for o in os_['orders']][:3], 'cancels', os_['dbg']['cancels'], 'gs', os_['gs'], 'rooms', os_['rooms'], 'best', os_.get('best'), flush=True)
        if os_['orders']:
            o = os_['orders'][0]
            if o['phase'] == 'order' and sat0 is None:
                sat0 = o['satisfaction']
            if o['waitT'] >= 20 and imp_quote is None:
                for q in os_['q']:
                    if q['kind'] == 'imp':
                        imp_quote = q; break
            if o['waitT'] >= 25.5 and not satisfied and sat0 is not None:
                satisfied = True
                waited = {'waitT': o['waitT'], 'sat': o['satisfaction'], 'sat0': sat0}
            if os_['dbg']['cancels'] >= 1:
                cancelled = {'dbg': os_['dbg']['lastCancel'], 'fame': os_['fame'], 'sat': os_['dbg']['lastCancel']['satisfaction'], 'quotes': [q['kind'] for q in os_['q'][-4:]]}
                break
    print('[B4 wait]', json.dumps({'imp': imp_quote, 'at25': waited, 'cancel': cancelled}, ensure_ascii=False)[:700])
    assert_true(imp_quote is not None, '20s impatience quote missing')
    assert_true(imp_quote['text'] in ('배꼽시계가 먼저 울려요…', '조금만요, 거의 다 됐어요!'), ('muse imp line', imp_quote))
    assert_true(waited is not None and waited['sat'] == max(0, sat0 - 5), ('25s satisfaction -5', waited))
    assert_true(cancelled is not None, '30s cancel not reached')
    assert_true(cancelled['sat'] == max(0, sat0 - 20), ('30s satisfaction -15 (total -20)', cancelled['sat'], sat0))
    assert_true(cancelled['fame'] == max(0, fame0 - 1), ('fame -1 on cancel', fame0, cancelled['fame']))
    assert_true('fail' in cancelled['quotes'], ('cancel muse quote', cancelled['quotes']))
    # 동시 말풍선 1개 규칙: quoteLog 간격 >= 7초(게임초)
    ql = pg.evaluate("() => __HA_M51__.quoteLog()")
    gap_ok = True
    for i in range(1, len(ql)):
        if ql[i]['at'] - ql[i - 1]['at'] < 6.9:
            gap_ok = False
    assert_true(gap_ok, ('quote cooldown', [q['at'] for q in ql]))
    report['B4_wait'] = {'imp': imp_quote, 'at25': waited, 'cancel': cancelled}

    # ---------- B6 자동 식자재 예산 + 대시보드 + 메뉴판 ----------
    set_cook_stats(pg, serverStat=0, otherStat=0)   # 판매로 인한 재고 소모 없이 예산만 검증
    pg.evaluate("() => { __HA_M51__.setBudgetLevel('basic'); __HA_M51__.setStock(10); }")
    b0 = pg.evaluate("() => ({ b: __HA_M51__.budget(), day: __HA.G.day, gt: __HA.G.gameTime, cash: __HA.G.cash })")
    rem = pg.evaluate("() => (__HA.G.day * 120 - __HA.G.gameTime + 1)")
    sim_zero(pg, rem)
    pg.wait_for_timeout(120)
    b1 = pg.evaluate("() => ({ b: __HA_M51__.budget(), day: __HA.G.day, cash: __HA.G.cash })")
    assert_true(b1['day'] > b0['day'] and b1['b']['lastDay'] == b1['day'], ('daily budget charged on new day', b0['day'], b1))
    assert_true(b1['b']['totalSpent'] - b0['b']['totalSpent'] == 40 and b1['b']['lastCost'] == 40, ('basic cost 40', b0['b'], b1['b']))
    assert_true(b1['b']['stock'] == min(36, 10 + 12), ('basic restock +12 cap36', b1['b']['stock']))
    assert_true(b1['cash'] < b0['cash'] - 40 + 1, ('cash deducted', b0['cash'], b1['cash']))
    # premium
    pg.evaluate("() => { __HA_M51__.setBudgetLevel('premium'); __HA_M51__.setStock(10); }")
    b2 = pg.evaluate("() => __HA_M51__.budget()")
    sim_zero(pg, 121)
    b3 = pg.evaluate("() => __HA_M51__.budget()")
    assert_true(b3['totalSpent'] - b2['totalSpent'] == 70 and b3['lastCost'] == 70 and b3['stock'] == 30, ('premium cost 70 restock 20', b2, b3))
    # save
    pg.evaluate("() => { __HA_M51__.setBudgetLevel('save'); __HA_M51__.setStock(20); }")
    b4 = pg.evaluate("() => __HA_M51__.budget()")
    sim_zero(pg, 121)
    b5 = pg.evaluate("() => __HA_M51__.budget()")
    assert_true(b5['totalSpent'] - b4['totalSpent'] == 20 and b5['lastCost'] == 20 and b5['stock'] == 24, ('save cost 20 restock 6 cap24', b4, b5))
    print('[B6 budget]', json.dumps({'basic': b1['b'], 'premium': b3, 'save': b5}, ensure_ascii=False)[:400])
    report['B6_budget'] = {'basic': b1['b'], 'premium': b3, 'save': b5}

    # 품절 → 저등급 대체 메뉴
    pause_sim(pg)      # 실시간 시뮬레이션 틈새(먹고 있는 주문) 제거
    set_cook_stats(pg, serverStat=52)
    for _ in range(120):
        if not pg.evaluate("() => { __HA.simulateSeconds(0.5); return __HA_M51__.orders().length; }"):
            break
    # 날짜 경계(자동 재충원)를 피해 하루 시작으로 되돌려 품절 상태를 유지
    pg.evaluate("() => { __HA.G.gameTime = (__HA.G.day - 1) * 120 + 0.05; __HA_M51__.setBudgetLevel('basic'); __HA_M51__.setStock(0); __HA_M51__.setFame(50); }")
    sub = None
    served0 = pg.evaluate("() => __HA_M51__.debug().serves")
    for it in range(300):
        d = pg.evaluate("() => { __HA_M51__.setStock(0); __HA.simulateSeconds(0.75); return __HA_M51__.debug(); }")
        if d['serves'] > served0:
            sub = d['lastServe']; break
    assert_true(sub is not None and sub['substitute'] is True and sub['dishStar'] == 1 and sub['quality'] == 'normal', ('out of stock substitute', sub))
    assert_true(pg.evaluate("() => __HA_M51__.budget().stock") == 0, 'stock stays 0 while out')
    report['B6_substitute'] = sub

    # 대시보드 + 메뉴판 UI (스탯 55 → 36/54 해금 혼합)
    set_cook_stats(pg, serverStat=55)
    pg.evaluate("() => { __HA_M51__.setBudgetLevel('basic'); __HA_M51__.openDashboard(); }")
    pg.wait_for_timeout(320)
    dash = pg.evaluate("""() => { const d = document.getElementById('m51Dash'); if (!d) return null; const txt = d.innerText;
        const btns = [...d.querySelectorAll('.m51-bud-btn')].map(b => ({ lv: b.getAttribute('data-m51lv'), t: b.innerText.replace(/\\n/g, ' '), on: b.classList.contains('on') }));
        const mb = d.querySelector('#m51MenuBtn'); const rows = d.querySelectorAll('.m51-d-row').length;
        return { txt: txt, btns: btns, menuBtn: mb ? mb.textContent.trim() : null, rows: rows, title: document.getElementById('modalTitle').textContent }; }""")
    print('[B6 dash]', json.dumps({'title': dash['title'], 'menuBtn': dash['menuBtn'], 'rows': dash['rows'], 'btns': [b['lv'] for b in dash['btns']]}, ensure_ascii=False))
    assert_true(dash is not None, 'dashboard missing')
    for key in ('이번 주 인기 메뉴 Top 3', '이번 주 매출 효자 Top 3', '메뉴판 보기 (36 / 54 해금)', '식자재 자동 구매 예산', '절약', '기본', '프리미엄'):
        assert_true(key in dash['txt'], ('dashboard text', key))
    assert_true(len(dash['btns']) == 3 and [b['lv'] for b in dash['btns']] == ['save', 'basic', 'premium'] and dash['btns'][1]['on'] is True, ('budget level buttons', dash['btns']))
    assert_true(dash['rows'] >= 1, ('top3 rows shown', dash['rows']))
    pg.screenshot(path=os.path.join(SHOTS, 'm51_kitchen_dashboard.png'))
    # 예산 단계 변경 버튼
    click_sel(pg, '.m51-bud-btn[data-m51lv="save"]', 300, 'budget save')
    assert_true(pg.evaluate("() => __HA_M51__.budget().level") == 'save', 'budget level button changes level')
    pg.evaluate("() => { __HA_M51__.setBudgetLevel('basic'); __HA_M51__.openDashboard(); }")
    pg.wait_for_timeout(260)
    # 메뉴판
    click_sel(pg, '#m51MenuBtn', 340, 'menu btn')
    menu = pg.evaluate("""() => { const m = document.getElementById('m51Menu'); if (!m) return null;
        return { title: document.getElementById('modalTitle').textContent, all: m.querySelectorAll('.m51-dish').length,
          on: m.querySelectorAll('.m51-dish.on').length, off: m.querySelectorAll('.m51-dish.off').length,
          cats: m.querySelectorAll('.m51-cat').length, svg: m.querySelectorAll('.m51-dish-svg').length,
          lockedTxt: (m.querySelector('.m51-dish.off .m51-dish-m') || {}).textContent || '',
          unlockedTxt: (m.querySelector('.m51-dish.on .m51-dish-m') || {}).textContent || '',
          back: !!m.querySelector('#m51MenuBack') }; }""")
    print('[B5 menu]', json.dumps(menu, ensure_ascii=False))
    assert_true(menu is not None and menu['all'] == 54 and menu['on'] == 36 and menu['off'] == 18 and menu['cats'] == 6, ('menu 54 mixed unlock', menu))
    assert_true('36 / 54 해금' in menu['title'] and menu['svg'] == 54 and menu['back'] is True, ('menu title/svg', menu))
    assert_true('🔒' in menu['lockedTxt'] and '요리 4★' in menu['lockedTxt'] and '원' in menu['unlockedTxt'], ('menu locked/unlocked labels', menu))
    pg.screenshot(path=os.path.join(SHOTS, 'm51_menu_54.png'))
    click_sel(pg, '#m51MenuBack', 300, 'menu back')
    assert_true(pg.evaluate("() => !!document.getElementById('m51Dash')"), 'back to dashboard')
    pg.evaluate("() => { try { closeModal(); } catch (e) {} }")
    report['B6_dashboard'] = {'menuBtn': dash['menuBtn'], 'rows': dash['rows'], 'budgetBtns': [b['lv'] for b in dash['btns']]}
    report['B5_menu'] = menu

    # ---------- B7 등급별 고용/황금 벨 임팩트 ----------
    tiers = pg.evaluate("() => __HA_M50__.rarityTiers()")
    fx = {}
    for star in (1, 2, 3, 4, 5):
        pg.evaluate("(s) => __HA_M50__.rarityFx(s)", star)
        pg.wait_for_timeout(220)
        st = pg.evaluate("""(s) => { const d = document.getElementById('m50RarFx'); const st = __HA_M50__.rarityState();
            return { cls: d.className, tier: d.getAttribute('data-tier'), particles: d.querySelectorAll('.m50-rf-p').length, beams: d.querySelectorAll('.m50-rf-beam').length,
              aura: d.querySelectorAll('.m50-rf-aura').length, badge: d.querySelectorAll('.m50-rf-badge').length, badgeTxt: (d.querySelector('.m50-rf-badge') || {}).textContent || '',
              state: st }; }""", star)
        fx[str(star)] = st
    print('[B7 rarity]', json.dumps({k: (v['tier'], v['particles'], v['beams'], v['aura'], v['badge'], v['state']['notes'], v['state']['chime']) for k, v in fx.items()}, ensure_ascii=False))
    assert_true(fx['1']['particles'] == 6 and fx['2']['particles'] == 6 and fx['3']['particles'] == 14 and fx['4']['particles'] == 24 and fx['5']['particles'] == 40, ('particle counts 6/6/14/24/40', {k: v['particles'] for k, v in fx.items()}))
    assert_true(fx['1']['tier'] == 'silver' and fx['2']['tier'] == 'silver' and fx['3']['tier'] == 'gold' and fx['4']['tier'] == 'rosegold' and fx['5']['tier'] == 'legendary', ('tiers', {k: v['tier'] for k, v in fx.items()}))
    assert_true(fx['3']['beams'] == 3 and fx['5']['beams'] == 6 and fx['1']['beams'] == 0 and fx['4']['beams'] == 0, 'beams 3/6')
    assert_true(fx['5']['aura'] == 1 and fx['5']['badge'] == 1 and 'LEGENDARY' in fx['5']['badgeTxt'] and fx['4']['aura'] == 0, 'legendary aura/badge')
    assert_true([fx[str(s)]['state']['notes'] for s in (1, 3, 4, 5)] == [1, 2, 3, 5], 'chime notes 1/2/3/5')
    assert_true(fx['4']['state']['shimmer'] is True and fx['1']['state']['shimmer'] is False, '4star card shimmer')
    assert_true(fx['1']['state']['chime'] is True and fx['5']['state']['chime'] is True, 'chimes played')
    # 황금 벨 모달: 5★ 확정(Math.random=0.999) → 돔 오픈 → LEGENDARY 임팩트 + 스크린샷 + 실제 영입 월드 버스트
    pg.evaluate("() => { __HA_M50__.rarityHide(); __HA_M50__.openBell(); window.__m51_rand = Math.random; Math.random = function () { return 0.999; }; }")
    pg.wait_for_timeout(250)
    pg.evaluate("() => { __HA_M50__.ring(); }")
    pg.wait_for_timeout(120)
    pg.evaluate("() => { __HA_M50__.finishReveal(); }")
    pg.wait_for_timeout(120)
    cdp_shot(ctx, pg, os.path.join(SHOTS, 'm51_rarity_fx.png'))
    cand = pg.evaluate("""() => ({ star: __HA_M50__.bellState().star, spId: __HA_M50__.bellState().spId, cand: !!document.getElementById('m50Cand'),
        shimmer: !!(document.getElementById('m50Cand') && document.getElementById('m50Cand').classList.contains('m50-shimmer')),
        rar: __HA_M50__.rarityState(), domCls: (document.getElementById('m50RarFx') || {}).className || '',
        p: document.querySelectorAll('#m50RarFx .m50-rf-p').length, badge: (document.querySelector('#m50RarFx .m50-rf-badge') || {}).textContent || '' })""")
    print('[B7 bell]', json.dumps({k: cand[k] for k in ('star', 'spId', 'cand', 'shimmer', 'p', 'badge', 'domCls')}, ensure_ascii=False))
    assert_true(cand['cand'] is True and cand['star'] == 5, ('bell 5star candidate revealed', cand))
    assert_true(cand['rar']['tier'] == 'legendary' and cand['rar']['particles'] == 40 and cand['rar']['beams'] == 6 and cand['rar']['aura'] == 1 and cand['rar']['badge'] == 1, ('legendary reveal fx', cand['rar']))
    assert_true(cand['p'] == 40 and 'LEGENDARY' in cand['badge'] and 'tier-legendary' in cand['domCls'] and cand['shimmer'] is True, ('legendary fx dom', cand))
    # 4★ 쉬머 실증: 후보 카드에 m50-shimmer 클래스 (골드 테두리 쉬머)
    pg.evaluate("() => { __HA_M50__.rarityFx(4, { noChime: true }); }")
    pg.wait_for_timeout(200)
    sh4 = pg.evaluate("() => ({ shimmer: document.getElementById('m50Cand').classList.contains('m50-shimmer'), cls: document.getElementById('m50RarFx').className })")
    assert_true(sh4['shimmer'] is True and 'tier-rosegold' in sh4['cls'], ('4star shimmer on candidate', sh4))
    pg.evaluate("() => { if (window.__m51_rand) Math.random = window.__m51_rand; __HA_M50__.rarityHide(); }")
    # 실제 영입 → 호텔 화면 월드 버스트 (5★: 링 3겹 · 반짝이 36)
    pg.evaluate("() => { __HA.G.cash = 99999; }")
    click_sel(pg, '#m50HireBtn', 420, 'hire candidate')
    hire = pg.evaluate("() => ({ burst: __HA_M51__.lastBurst(), phase: __HA_M50__.bellState().phase, lastHire: __HA_M50__.bellState().lastHire, staff: __HA.G.staff.length })")
    print('[B7 hire burst]', json.dumps(hire, ensure_ascii=False)[:400])
    assert_true(hire['phase'] == 'hired' and hire['burst'] is not None, ('bell hire world burst', hire))
    assert_true(hire['lastHire']['star'] == 5 and hire['burst']['star'] == 5, ('5star hire burst', hire))
    assert_true(hire['burst']['particles'] == 36 and hire['burst']['rings'] == 3, ('5star burst counts', hire['burst']))
    pg.evaluate("() => { const b = document.getElementById('m50UnlockOk'); if (b) b.click(); }")
    pg.wait_for_timeout(200)
    # 일반 채용도 월드 버스트
    pg.evaluate("() => { __HA.hireStaff('reception'); }")
    pg.wait_for_timeout(150)
    hb = pg.evaluate("() => __HA_M51__.lastBurst()")
    assert_true(hb is not None and hb['star'] >= 1, ('regular hire burst', hb))
    report['B7_rarity'] = {k: {'tier': v['tier'], 'particles': v['particles'], 'beams': v['beams'], 'aura': v['aura'], 'badge': v['badge'], 'notes': v['state']['notes'], 'shimmer': v['state']['shimmer']} for k, v in fx.items()}
    report['B7_hire'] = {'candidate': cand, 'burst': hire['burst'], 'hiredStar': hire['lastHire']['star']}

    # ---------- B8 저장 유지 · 신규 키는 ha_m51_* 뿐 ----------
    pre = pg.evaluate("() => ({ week: __HA_M51__.weekStats(), budget: __HA_M51__.budget(), fame: __HA_M51__.fame(), keys: Object.keys(localStorage).slice() })")
    new_keys = sorted([k for k in pre['keys'] if k not in keys0])
    m51_keys = sorted([k for k in new_keys if k.startswith('ha_m51_')])
    other_new = sorted([k for k in new_keys if not k.startswith('ha_m51_') and not k.startswith(('ha_m50_', 'ha_m40_', 'ha_m48_'))])
    print('[B8 keys]', {'new': new_keys, 'm51': m51_keys, 'other': other_new})
    assert_true(m51_keys == ['ha_m51_budget', 'ha_m51_state', 'ha_m51_week'], ('M5.1 keys are only ha_m51_*', m51_keys))
    assert_true(other_new == [], ('no unexpected new keys from M5.1', other_new))
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1700)
    # 인트로 타이틀 뒤에도 localStorage 값은 그대로
    post = pg.evaluate("() => ({ week: __HA_M51__.weekStats(), budget: __HA_M51__.budget(), fame: __HA_M51__.fame(), build: __HA_DIAG__.build })")
    assert_true(post['build'] == 'M5.1', post['build'])
    assert_true(post['budget']['level'] == pre['budget']['level'] and post['budget']['totalSpent'] == pre['budget']['totalSpent'] and post['fame'] == pre['fame'] and post['week']['served'] == pre['week']['served'], ('ha_m51 persistence', pre, post))
    report['B8_persist'] = {'newKeys': new_keys, 'served': post['week']['served'], 'budgetLevel': post['budget']['level'], 'fame': post['fame']}

    report['B_errors'] = list(errs)
    assert_true(len(errs) == 0, errs)
    ctx.close()


# =============================================================================
# C — 384×369 미니
# =============================================================================
def run_mini(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 369}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1600)
    dblclick_title(pg)
    pg.wait_for_timeout(700)
    setup_scenario(pg)
    pause_sim(pg)
    pg.wait_for_timeout(200)
    # 감상 타임 미니 레이아웃
    pg.evaluate("() => { const G = __HA.G; const z = G.zones.find(z => z.type === 'restaurant'); __HA_M51__.showcaseAfterAuto('restaurant', z); }")
    pg.wait_for_timeout(260)
    sh = pg.evaluate("""() => { const b = document.getElementById('m51NextBtn'); const r = b.getBoundingClientRect(); const vp = document.getElementById('viewport').getBoundingClientRect();
        const gd = document.getElementById('m46Guide'); return { next: { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom }, vp: { x0: vp.left, y0: vp.top, x1: vp.right, y1: vp.bottom }, guideHidden: gd.hidden, active: __HA_M51__.showcaseState().active }; }""")
    print('[C showcase]', json.dumps(sh))
    assert_true(sh['active'] is True and sh['guideHidden'] is True, ('mini showcase active/guide hidden', sh))
    assert_true(sh['next']['x0'] >= sh['vp']['x0'] - 1 and sh['next']['x1'] <= sh['vp']['x1'] + 1 and sh['next']['y0'] >= sh['vp']['y0'] - 1 and sh['next']['y1'] <= sh['vp']['y1'] + 1, ('mini next btn inside viewport', sh))
    assert_true(hit_test(pg, '#m51NextBtn') is True, 'mini next btn hit')
    pg.screenshot(path=os.path.join(SHOTS, 'm51_mini_showcase_384x369.png'))
    click_sel(pg, '#m51NextBtn', 260, 'mini next skip')
    assert_true(pg.evaluate("() => __HA_M51__.showcaseState().active") is False, 'mini skip works')
    # 대시보드 · 메뉴판 가로 넘침 0
    pg.evaluate("() => { __HA_M51__.openDashboard(); }")
    pg.wait_for_timeout(320)
    d = pg.evaluate("""() => { const m = document.getElementById('modalBody'); const root = document.querySelector('.modal-bg.show');
        return { docSW: document.documentElement.scrollWidth, vw: window.innerWidth, bodySW: m.scrollWidth, bodyCW: m.clientWidth, rootSW: root ? root.scrollWidth : 0, rootCW: root ? root.clientWidth : 0, dash: !!document.getElementById('m51Dash') }; }""")
    print('[C dash]', json.dumps(d))
    assert_true(d['dash'] and d['docSW'] <= d['vw'] + 1 and d['bodySW'] <= d['bodyCW'] + 1 and d['rootSW'] <= d['rootCW'] + 1, ('mini dashboard overflow', d))
    pg.screenshot(path=os.path.join(SHOTS, 'm51_mini_dashboard_384x369.png'))
    click_sel(pg, '#m51MenuBtn', 320, 'mini menu')
    mn = pg.evaluate("""() => { const m = document.getElementById('modalBody'); const g = document.getElementById('m51Menu');
        return { docSW: document.documentElement.scrollWidth, vw: window.innerWidth, bodySW: m.scrollWidth, bodyCW: m.clientWidth, gridSW: (g.querySelector('.m51-dish-grid') || {}).scrollWidth, gridCW: (g.querySelector('.m51-dish-grid') || {}).clientWidth, all: g.querySelectorAll('.m51-dish').length }; }""")
    print('[C menu]', json.dumps(mn))
    assert_true(mn['all'] == 54 and mn['docSW'] <= mn['vw'] + 1 and mn['bodySW'] <= mn['bodyCW'] + 1 and mn['gridSW'] <= mn['gridCW'] + 1, ('mini menu overflow', mn))
    report['C_mini'] = {'showcase': sh, 'dash': d, 'menu': mn}
    report['C_errors'] = list(errs)
    assert_true(len(errs) == 0, errs)
    ctx.close()


def main():
    os.makedirs(SHOTS, exist_ok=True)
    os.makedirs(DATA, exist_ok=True)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {}
    run_static(report)
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        run_tutorial_showcase(b, URL, report)
        run_full(b, URL, report)
        run_mini(b, URL, report)
        b.close()
    srv.shutdown()
    report['build'] = 'M5.1'
    out = Path(DATA) / 'm51_qa_report.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M5.1 QA — report:', str(out))


if __name__ == '__main__':
    main()
