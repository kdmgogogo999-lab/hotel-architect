#!/usr/bin/env python3
"""M5.8 QA — 팀 재검증 보완 (GPT #440 P1 · 뮤즈 #438 P1/P2)

검증 항목 (WebGL 완전 차단 헤드리스 Chromium · 384×824)
 A  정적 검사: BUILD=M5.9 · 6종 핀치 스냅샷/복원 코드 · 라벨 버튼 OFF 대비 CSS ·
      확정 중 목표 알약 숨김 CSS · 말풍선 총합 상한 코드 · ROADMAP/README 최신화
 B  GPT #440 P1 — 6종(벽·문·바닥·가구·철거·구역) 고스트 핀치 복원 1→2→1→0:
      첫 pointerdown 이 고스트를 (4,4) 로 옮긴 뒤 2번째 손가락 → 핀치 전 (8,8) 로 정확히 복원,
      핀치(확대) → 손가락 1개 해제 → 마지막 해제 후에도 고스트 (8,8) 유지 · 세션 유지 · 카메라만 확대
      · 가구는 회전(override)까지 복원
 C  뮤즈 #438 P1 — `라벨` 버튼 OFF 대비 개선(불투명 · WCAG 대비 ≥ 4.5:1) · ON/OFF 구분 유지(골드 + 빨간 점)
      + 확정 바 활성 중 `다음 목표` 알약 자동 숨김 → 취소 시 원복
      → 스크린샷 screenshots/m571_compact_and_label.png
 D  뮤즈 #438 P2 — 말풍선(일반 + 💭 생각) 총합 상한: 라벨 ON ≤ 2 / 클린 뷰 ≤ 1 ·
      실제 말풍선이 뜬 스크린샷 screenshots/m571_bubbles_and_label.png

출력: data/m571_report.json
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


def rect_center(pg, sel):
    return pg.evaluate("""(s) => { const e = document.querySelector(s); if (!e) return null;
        const cs = getComputedStyle(e); if (e.hidden || cs.display === 'none' || cs.visibility === 'hidden') return null;
        const b = e.getBoundingClientRect(); if (b.width < 2 || b.height < 2) return null;
        return { x0: b.left, y0: b.top, x1: b.right, y1: b.bottom, w: b.width, h: b.height }; }""", sel)


def click_sel(pg, sel, wait=320, label=''):
    r = rect_center(pg, sel)
    assert_true(r is not None, 'click_sel: 요소 없음/숨김 ' + sel + ' ' + label)
    pg.mouse.click((r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2)
    pg.wait_for_timeout(wait)
    return r


def fit(pg, tx, ty, tp=36):
    pg.evaluate("""([tx,ty,tp]) => { const v = window.__HA_VIEW3D__; if (!v) return; v.centerOnTile(tx, ty);
        if (v.setCam) v.setCam({ ppuT: tp, snap: true }); }""", [tx, ty, tp])
    pg.wait_for_timeout(430)


def enter_game(pg, URL):
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1500)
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


RESET_JS = """([cash]) => {
    try { __HA_M49__.suppressPending(); } catch (e) {}
    try { __HA_M50__.setLabels(false); } catch (e) {}
    __HA.newGoshiwonGame(); try { __HA_M49__.suppressPending(); } catch (e) {}
    try { __HA_M53__.cutStop(); } catch (e) {}
    const G = __HA.G; G.cash = cash; G.tutDone = true; G.goals.completed = 4; G.goals.achieved = [0,1,2,3,4];
    G.spawnT = 999999; G.guests.length = 0;
    G.m38ui = { previewed: true };
    try { __HA.refreshZones(); } catch (e) {}
    try { __HA_M46__.complete(); __HA_M46__.guide.ok(); } catch (e) {}
    try { __HA_M49__.clearReactions(); __HA_M49__.clearReactionDom(); } catch (e) {}
    try { __HA_M40__.setEasy(false); } catch (e) {}
    try { __HA_M52__.disposeAll(); } catch (e) {}
    try { __HA_M53__.resetStats(); } catch (e) {}
    try { __HA_M41__.bootSnapshot(); __HA_M41__.resetToast(); } catch (e) {}
    try { window.__HA_M55__.resetToast(); window.__HA_M55__.resetStats(); } catch (e) {}
    try { if (window.__HA_M56__) { window.__HA_M56__.reset(); window.__HA_M56__.resetStats(); } } catch (e) {}
    try { if (window.__HA_M43__) { window.__HA_M43__.cancelPreset(); } } catch (e) {}
    return true;
}"""


def run_static(report):
    html = (Path(ROOT) / 'index.html').read_text(encoding='utf-8')
    m56 = (PROJ / 'm2_parts' / 'm56_extras.js').read_text(encoding='utf-8')
    view = (PROJ / 'm2_parts' / 'm3_view.js').read_text(encoding='utf-8')
    css = (PROJ / 'm2_parts' / 'm3_style_extra.css').read_text(encoding='utf-8')
    readme = (PROJ / 'README.md').read_text(encoding='utf-8')
    roadmap_p = PROJ / 'ROADMAP.md'
    roadmap = roadmap_p.read_text(encoding='utf-8') if roadmap_p.exists() else ''
    st = {
        'build_tag': ('BUILD=M6.0' in html or 'BUILD=M6.0.1' in html or 'BUILD=M6.1.1' in html or 'BUILD=M6.1.2' in html or 'BUILD=M6.2.0' in html) and ('data-build-end="M6.0"' in html or 'data-build-end="M6.0.1"' in html or 'data-build-end="M6.1.1"' in html or 'data-build-end="M6.1.2"' in html or 'data-build-end="M6.2.0"' in html),
        'diag_build': ("build: 'M6.0'" in html or "build: 'M6.0.1'" in html or "build: 'M6.1.1'" in html or "build: 'M6.1.2'" in html or "build: 'M6.2.0'" in html),
        'pinch_snapshot_all': ('m56PrePinchGhost = { kind: m56Sess.kind, x: m56Sess.x, y: m56Sess.y' in m56
                               and 'itemOverride:' in m56 and 'm56Sess.x = m56PrePinchGhost.x' in m56
                               and 'm56Sess.anchor = { x: m56PrePinchGhost.anchor.x' in m56),
        'label_contrast_css': ('#m50LabelBtn[data-on="0"]' in css and 'opacity: 1 !important' in css
                               and '#m50LabelBtn[data-on="0"]::after' in css and '#m50LabelBtn[data-on="1"]::before' in css),
        'goal_fold_css': ('#viewport.m571-confirm-on #guidePill' in css and 'm571ConfirmChrome' in m56),
        'bubble_total_cap': ('m571BubbleTotalCap' in view and 'm571ThoughtCap' in view and 'bubbleTotalCap' in view),
        'roadmap_current': (roadmap_p.exists() and ('BUILD=M6.0' in roadmap or 'BUILD=M6.0.1' in roadmap or 'BUILD=M6.1.1' in roadmap or 'BUILD=M6.1.2' in roadmap or 'BUILD=M6.2.0' in roadmap) and ('M6.0' in roadmap or 'M6.0.1' in roadmap or 'M6.1.2' in roadmap) and 'M0 (현재)' not in roadmap),
        'readme_current': ('BUILD=M6.0' in readme or 'BUILD=M6.0.1' in readme or 'BUILD=M6.1.1' in readme or 'BUILD=M6.1.2' in readme or 'BUILD=M6.2.0' in readme) and 'tests/m571_qa.py' in readme,
        'readme_clean': ('backup/' not in readme and 'user_saved_values' not in readme and '@gmail' not in readme),
        'no_external': ('http://' not in m56 and 'https://' not in m56 and 'http://' not in view and 'https://' not in view),
    }
    print('[A static]', json.dumps(st, ensure_ascii=False))
    assert_true(all(st.values()), ('A static fail', {k: v for k, v in st.items() if not v}))
    report['A_static'] = st


KINDS = [
    ('wall', '.mode-btn[data-mode="build"]', '#toolStrip .tool-card[data-tool="wall"]'),
    ('door', '.mode-btn[data-mode="build"]', '#toolStrip .tool-card[data-tool="door"]'),
    ('floor', '.mode-btn[data-mode="build"]', '#toolStrip .tool-card[data-tool="floor:wood"]'),
    ('demolish', '.mode-btn[data-mode="build"]', '#toolStrip .tool-card[data-tool="demolish"]'),
    ('item', '.mode-btn[data-mode="item"]', '#toolStrip .tool-card[data-tool="item:bed_001"]'),
    ('zone', '.mode-btn[data-mode="zone"]', '#m46ZoneToggle'),
]


def scenario_B_pinch_six_kinds(pg, report, errs):
    """GPT #440 P1: 6종 모두 고스트 (8,8) → 첫 터치 (4,4) → 둘째 손가락 핀치 → (8,8) 정확 복원 (1→2→1→0)."""
    out = {}
    for kind, mode_sel, tool_sel in KINDS:
        pg.evaluate(RESET_JS, [60000])
        pg.wait_for_timeout(200)
        fit(pg, 8.0, 8.0, 30)
        click_sel(pg, mode_sel, 300, kind)
        click_sel(pg, tool_sel, 340, kind)
        # 기준 고스트 위치: 구역은 3×3(8,8)~(10,10), 나머지는 (8,8)
        setup = pg.evaluate("""(kind) => {
            if (kind === 'zone') { __HA_M56__.setGhostTile(8, 8); __HA_M56__.setGhostTile(10, 10); }
            else { __HA_M56__.setGhostTile(8, 8); }
            if (kind === 'item') { try { __HA_M43__.rotateItem(); __HA_M43__.rotateItem(); } catch (e) {} }
            const s = __HA_M56__.state();
            return { active: s.active, kind: s.kind, x: s.x, y: s.y, rect: s.rect, anchor: s.anchor,
              rot: (function () { const b = document.getElementById('m43RotBtn'); return b ? b.textContent.trim() : null; })() };
        }""", kind)
        assert_true(setup['active'] is True and setup['kind'] == kind, ('B: 세션 준비 ' + kind, setup))
        if kind == 'zone':
            assert_true(setup['rect'] == {'x1': 8, 'y1': 8, 'x2': 10, 'y2': 10} and setup['anchor'] == {'x': 8, 'y': 8}, ('B: 구역 3×3 준비', setup))
        else:
            assert_true(setup['x'] == 8 and setup['y'] == 8, ('B: 고스트 (8,8) 준비 ' + kind, setup))
        r = pg.evaluate("""(kind) => {
            const vp = document.getElementById('viewport'); const vr = vp.getBoundingClientRect(); const v = __HA_VIEW3D__;
            const p1 = v.projectToScreen(4.5, 0, 4.5);
            const mk = (t, id, X, Y) => new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: id, pointerType: 'touch', isPrimary: id === 91, clientX: vr.left + X, clientY: vr.top + Y });
            const Y1 = p1.y + 36;   /* touch lift 36px → 타일 (4,4) */
            const cam0 = __HA_M56__.cam();
            vp.dispatchEvent(mk('pointerdown', 91, p1.x, Y1));
            const s1 = __HA_M56__.state();
            const cx = vr.width / 2, cy = vr.height / 2;
            vp.dispatchEvent(mk('pointerdown', 92, cx + 30, cy));
            const s2 = __HA_M56__.state(); const l2 = __HA_M56__.last();
            const rot2 = (function () { const b = document.getElementById('m43RotBtn'); return b ? b.textContent.trim() : null; })();
            vp.dispatchEvent(mk('pointermove', 91, p1.x - 30, Y1));
            vp.dispatchEvent(mk('pointermove', 92, cx + 70, cy));
            const s3 = __HA_M56__.state(); const cam1 = __HA_M56__.cam();
            vp.dispatchEvent(mk('pointerup', 91, p1.x - 30, Y1));
            const s3b = __HA_M56__.state();
            vp.dispatchEvent(mk('pointerup', 92, cx + 70, cy));
            const s4 = __HA_M56__.state(); const fs = __HA_M56__.stats();
            return { p1: [Math.round(p1.x), Math.round(p1.y)],
              s1: { x: s1.x, y: s1.y, rect: s1.rect, anchor: s1.anchor },
              s2: { x: s2.x, y: s2.y, rect: s2.rect, anchor: s2.anchor, rot: rot2, prePinch: s2.prePinch },
              s3: { x: s3.x, y: s3.y, rect: s3.rect, anchor: s3.anchor, pinching: s3.pinching },
              s3b: { x: s3b.x, y: s3b.y, rect: s3b.rect, pinching: s3b.pinching },
              s4: { x: s4.x, y: s4.y, rect: s4.rect, anchor: s4.anchor, active: s4.active, kind: s4.kind },
              last2: l2, cam: [cam0.ppuT, cam1.ppuT], stats: { pinchRestores: fs.pinchRestores, pinches: fs.pinches },
              ghost: __HA_M56__.ghost() };
        }""", kind)
        tag = 'B[' + kind + ']'
        # 1) 첫 pointerdown → (4,4) 로 이동 (GPT 재현 출발 상태)
        if kind == 'zone':
            assert_true(r['s1']['rect'] == {'x1': 4, 'y1': 4, 'x2': 4, 'y2': 4}, (tag + ': 첫 터치에서 1×1 (4,4)', r['s1']))
        else:
            assert_true(r['s1']['x'] == 4 and r['s1']['y'] == 4, (tag + ': 첫 터치에서 (4,4)', r['s1']))
        # 2) 2번째 손가락 → 핀치 전 상태 정확 복원
        if kind == 'zone':
            assert_true(r['s2']['rect'] == {'x1': 8, 'y1': 8, 'x2': 10, 'y2': 10} and r['s2']['anchor'] == {'x': 8, 'y': 8}, (tag + ': 2번째 손가락 복원(구역 3×3)', r['s2']))
        else:
            assert_true(r['s2']['x'] == 8 and r['s2']['y'] == 8, (tag + ': 2번째 손가락 복원 (8,8)', r['s2']))
            assert_true(r['s2']['prePinch'] and r['s2']['prePinch']['kind'] == kind and r['s2']['prePinch']['x'] == 8 and r['s2']['prePinch']['y'] == 8, (tag + ': prePinch 스냅샷', r['s2']['prePinch']))
        assert_true(r['last2'].get('pinchRestore') and r['last2']['pinchRestore'].get('kind') == kind, (tag + ': pinchRestore 기록', r['last2']))
        if kind == 'item':
            assert_true(r['s2']['rot'] == setup['rot'] and r['last2']['pinchRestore']['after'].get('itemOverride') is not None, (tag + ': 가구 회전 override 복원', setup['rot'], r['s2']['rot'], r['last2']))
        # 3) 핀치 중 · 1개 해제(1→2→1) · 마지막 해제(→0) 후에도 (8,8) 유지
        assert_true(r['s3']['pinching'] is True and r['cam'][1] > r['cam'][0] * 1.2, (tag + ': 핀치 확대', r['cam']))
        if kind == 'zone':
            assert_true(r['s3']['rect'] == {'x1': 8, 'y1': 8, 'x2': 10, 'y2': 10} and r['s3b']['rect'] == {'x1': 8, 'y1': 8, 'x2': 10, 'y2': 10}, (tag + ': 핀치 중/1개 해제 후 유지', r['s3'], r['s3b']))
            assert_true(r['s4']['rect'] == {'x1': 8, 'y1': 8, 'x2': 10, 'y2': 10}, (tag + ': 0 손가락 후 유지', r['s4']))
        else:
            assert_true(r['s3']['x'] == 8 and r['s3']['y'] == 8 and r['s3b']['x'] == 8 and r['s3b']['y'] == 8, (tag + ': 핀치 중/1개 해제 후 유지', r['s3'], r['s3b']))
            assert_true(r['s4']['x'] == 8 and r['s4']['y'] == 8, (tag + ': 0 손가락 후 유지 (4,4) 잔류 아님', r['s4']))
        assert_true(r['s3b']['pinching'] is False, (tag + ': 1개 해제 시 핀치 종료', r['s3b']))
        assert_true(r['s4']['active'] is True and r['s4']['kind'] == kind, (tag + ': 세션 유지', r['s4']))
        assert_true(r['stats']['pinchRestores'] == 1 and r['stats']['pinches'] == 1, (tag + ': 통계', r['stats']))
        assert_true(r['ghost'] and r['ghost'].get('show') is True, (tag + ': 고스트 렌더 유지', r['ghost']))
        print('[' + tag + ']', json.dumps({'s1': r['s1'], 's2': r['s2'], 's4': r['s4'], 'rot': r['s2'].get('rot'),
                                           'cam': r['cam'], 'stats': r['stats']}, ensure_ascii=False)[:620])
        out[kind] = {'s1': r['s1'], 's2': {k: v for k, v in r['s2'].items() if k != 'prePinch'}, 's3': r['s3'],
                     's3b': r['s3b'], 's4': r['s4'], 'cam': r['cam'], 'stats': r['stats'], 'rot': r['s2'].get('rot')}
    report['B_pinch_six_kinds'] = out


CONTRAST_JS = """() => {
    const parse = (s) => (String(s).match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)/g) || []).map(x => x.match(/\\d+/g).slice(0, 3).map(Number));
    const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
    const ratio = (a, b) => { const l1 = lum(a), l2 = lum(b); return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05); };
    const b = document.getElementById('m50LabelBtn'); const cs = getComputedStyle(b); const af = getComputedStyle(b, '::after'); const bf = getComputedStyle(b, '::before');
    const bgs = parse(cs.backgroundImage); if (!bgs.length) bgs.push(parse(cs.backgroundColor)[0] || [255, 255, 255]);
    const fg = parse(cs.color)[0], afg = parse(af.color)[0];
    let minRatio = 99;
    for (const bg of bgs) { minRatio = Math.min(minRatio, ratio(fg, bg), ratio(afg, bg)); }
    return { on: b.getAttribute('data-on'), pressed: b.getAttribute('aria-pressed'), cls: b.className, opacity: cs.opacity, filter: cs.filter,
      bg: cs.backgroundImage, border: cs.borderTopColor, color: cs.color, afterColor: af.color, afterContent: af.content,
      dot: bf.content !== 'none' && bf.backgroundColor !== 'rgba(0, 0, 0, 0)', dotColor: bf.backgroundColor,
      minContrast: Math.round(minRatio * 100) / 100, w: Math.round(b.getBoundingClientRect().width), h: Math.round(b.getBoundingClientRect().height) };
}"""


def scenario_C_label_and_goal(pg, report, errs):
    """뮤즈 #438 P1: 라벨 버튼 OFF 대비 개선 · 확정 중 다음 목표 알약 자동 숨김/원복 · 스크린샷."""
    out = {}
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(260)
    fit(pg, 14.5, 10.5, 42)
    click_sel(pg, '.mode-btn[data-mode="build"]', 300)

    # 라벨 OFF 상태 스타일
    off = pg.evaluate(CONTRAST_JS)
    print('[C label OFF]', json.dumps(off, ensure_ascii=False)[:600])
    assert_true(off['on'] == '0' and off['pressed'] == 'false', ('C: 라벨 OFF 기본', off))
    assert_true(off['opacity'] == '1' and off['filter'] == 'none', ('C: OFF 반투명/회색 필터 제거', off))
    assert_true(off['minContrast'] >= 4.5, ('C: OFF 글자/아이콘 대비 ≥ 4.5', off))
    assert_true(off['afterContent'].find('라벨') >= 0 and off['dot'] is False, ('C: OFF 라벨 배지 표시·빨간 점 없음', off))
    assert_true(off['w'] >= 34 and off['h'] >= 36, ('C: 라벨 버튼 터치 크기 유지', off))

    # 다음 목표 알약(guidePill) 이 먼저 보이는지 확인
    pill0 = pg.evaluate("""() => { const gp=document.getElementById('guidePill'); const cs=getComputedStyle(gp); const r=gp.getBoundingClientRect();
        return { cls: gp.className, display: cs.display, shown: r.width > 1 && r.height > 1, top: Math.round(r.top), h: Math.round(r.height) }; }""")
    assert_true(pill0['shown'] is True, ('C: 시작 시 다음 목표 알약 표시', pill0))

    # 벽 도구 선택 → 확정 바 활성 → 목표 알약 자동 숨김
    click_sel(pg, '#toolStrip .tool-card[data-tool="wall"]', 340)
    pg.evaluate("() => __HA_M56__.setGhostTile(16, 11)")
    pg.wait_for_timeout(260)
    compact = pg.evaluate("""() => { const ts=document.getElementById('toolStrip'); const c=ts.querySelector('.tool-card');
        const dock=document.querySelector('.dock'); const gp=document.getElementById('guidePill'); const gcs=getComputedStyle(gp); const gr=gp.getBoundingClientRect();
        const vp=document.getElementById('viewport');
        return { dockClass: dock.className, vpClass: vp.className, stripH: ts.getBoundingClientRect().height, cardH: c.getBoundingClientRect().height,
          cost: getComputedStyle(c.querySelector('.tool-cost')).display, barHidden: document.getElementById('m43Bar').hidden,
          pillDisplay: gcs.display, pillShown: gr.width > 1 && gr.height > 1, confirmChrome: __HA_M56__.state().confirmChrome,
          label: (function () { const b = document.getElementById('m50LabelBtn'); const cs = getComputedStyle(b); return { on: b.getAttribute('data-on'), opacity: cs.opacity, w: Math.round(b.getBoundingClientRect().width), h: Math.round(b.getBoundingClientRect().height) }; })() }; }""")
    print('[C compact+goal]', json.dumps(compact, ensure_ascii=False))
    assert_true('m56-on' in compact['dockClass'] and compact['barHidden'] is False, ('C: 확정 바 활성', compact))
    assert_true(compact['cost'] == 'none' and compact['cardH'] <= 30 and compact['stripH'] <= 60, ('C: 카드 줄 압축', compact))
    assert_true(compact['pillShown'] is False and compact['pillDisplay'] == 'none', ('C: 확정 중 다음 목표 알약 숨김', compact))
    assert_true(compact['confirmChrome'] is True, ('C: confirm chrome 플래그', compact))
    pg.screenshot(path=f'{SHOTS}/m571_compact_and_label.png')
    out['labelOff'] = off
    out['compact'] = compact
    out['shot_compact'] = 'screenshots/m571_compact_and_label.png'

    # 취소 → 확정 바 해제 → 목표 알약 원복
    click_sel(pg, '#m43BarX', 320)
    pill1 = pg.evaluate("""() => { const gp=document.getElementById('guidePill'); const cs=getComputedStyle(gp); const r=gp.getBoundingClientRect();
        const vp=document.getElementById('viewport');
        return { display: cs.display, shown: r.width > 1 && r.height > 1, top: Math.round(r.top), h: Math.round(r.height),
          vpClass: vp.className, confirmChrome: __HA_M56__.state().confirmChrome }; }""")
    print('[C pill restored]', json.dumps(pill1, ensure_ascii=False))
    assert_true(pill1['shown'] is True and pill1['display'] == 'flex' and pill1['confirmChrome'] is False, ('C: 해제 후 다음 목표 알약 원복', pill1))
    assert_true(abs(pill1['top'] - pill0['top']) <= 2 and abs(pill1['h'] - pill0['h']) <= 2, ('C: 원래 위치/크기로 원복', pill0, pill1))
    out['pillRestored'] = {'before': pill0, 'during': compact['pillDisplay'], 'after': pill1}

    # 라벨 ON → 골드 + 빨간 점, 대비 유지 · OFF로 되돌리면 원래 상태
    pg.evaluate("() => { __HA_M50__.setLabels(true); }")
    pg.wait_for_timeout(300)
    on = pg.evaluate(CONTRAST_JS)
    print('[C label ON]', json.dumps(on, ensure_ascii=False)[:600])
    assert_true(on['on'] == '1' and on['pressed'] == 'true', ('C: 라벨 ON 상태', on))
    assert_true(on['minContrast'] >= 4.5, ('C: ON 대비 유지', on))
    assert_true(on['dot'] is True, ('C: ON 빨간 점 표시', on))
    assert_true(on['bg'] != off['bg'] and on['dot'] is True and off['dot'] is False, ('C: ON/OFF 구분 유지', off['bg'], on['bg']))
    pg.evaluate("() => { __HA_M50__.setLabels(false); }")
    pg.wait_for_timeout(250)
    off2 = pg.evaluate(CONTRAST_JS)
    assert_true(off2['on'] == '0' and off2['dot'] is False and off2['opacity'] == '1', ('C: OFF 재전환', off2))
    out['labelOn'] = on
    report['C_label_and_goal'] = out


def scenario_D_bubbles_total(pg, report, errs):
    """뮤즈 #438 P2: 말풍선(일반 + 💭 생각) 총합 상한 ≤ 2(라벨 ON) / ≤ 1(클린 뷰) + 실제 말풍선 스크린샷."""
    out = {}
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(220)
    fit(pg, 14.5, 10.5, 42)
    pg.evaluate("() => { __HA_M50__.setLabels(true); }")
    pg.wait_for_timeout(250)
    # A) 말풍선 4개 + 생각 1개 → 총합 상한 2 (일반 말풍선 2개만)
    pg.evaluate("""() => {
        const G = __HA.G; G.spawnT = 0.01; __HA.simulateSeconds(0.25);
        const src = G.guests[0];
        for (let i = 0; i < 3; i++) {
          const c = JSON.parse(JSON.stringify(src));
          c.id = 'g_m571_a' + i; c.x = 13.5 + i * 0.6; c.y = 10.2 + (i % 2) * 0.5;
          c.path = []; c.bubble = ['맛있어요!', '방이 포근해요', '또 오고 싶어요'][i]; c.bubbleT = 8;
          if (i === 1) { c.m34Thought = '욕조가 있으면 좋겠다…'; c.m34ThoughtT = 8; }
          G.guests.push(c);
        }
        if (G.staff && G.staff[0]) { G.staff[0].bubble = '청소 완료!'; G.staff[0].bubbleT = 8; }
    }""")
    pg.wait_for_timeout(650)
    a = pg.evaluate("() => { const d=__HA_DEBUG__(); return { bubbles:d.bubbles, thoughts:d.thoughts, total:d.bubbleTotal, cap:d.bubbleTotalCap, m50:d.m50, labels:d.labelOverlaps, drops:d.labelDrops }; }")
    print('[D full speech]', json.dumps(a, ensure_ascii=False)[:700])
    assert_true(a['cap'] == 2 and a['m50']['bubbleTotalCap'] == 2, ('D: 라벨 ON 총합 상한 2', a))
    assert_true(a['total'] == len(a['bubbles']) + len(a['thoughts']) and a['total'] <= 2, ('D: 일반+생각 총합 ≤ 2', a))
    assert_true(len(a['bubbles']) == 2 and len(a['thoughts']) == 0, ('D: 일반 말풍선이 슬롯 우선(2개)', a))
    assert_true(all(b.get('size', 0) >= 11 for b in a['bubbles']), ('D: 최소 글자 ≥ 11', a['bubbles']))
    assert_true(a['labels'] == 0, ('D: 라벨 겹침 0', a['labels'], a['drops']))
    out['fullSpeech'] = a

    # B) 말풍선 1개 + 생각 1개 → 총합 2 (일반 1 + 💭 1) → 스크린샷
    pg.evaluate(RESET_JS, [60000])
    pg.wait_for_timeout(220)
    fit(pg, 14.5, 10.5, 42)
    pg.evaluate("""() => {
        try { __HA_M50__.setLabels(true); } catch (e) {}
        const G = __HA.G; G.spawnT = 0.01; __HA.simulateSeconds(0.25);
        const src = G.guests[0];
        if (!src) return;
        src.id = 'g_m571_v0'; src.x = 14.2; src.y = 10.4; src.path = [];
        src.bubble = '방이 정말 포근해요!'; src.bubbleT = 9; src.m34Thought = ''; src.m34ThoughtT = 0;
        const c = JSON.parse(JSON.stringify(src));
        c.id = 'g_m571_v1'; c.x = 15.4; c.y = 10.9; c.bubble = ''; c.bubbleT = 0;
        c.m34Thought = '다음엔 욕조도 있으면…'; c.m34ThoughtT = 9; c.path = [];
        G.guests.push(c);
        /* 생각 말풍선만 뜨는 손님 하나 더 (상한 밖) */
        const c2 = JSON.parse(JSON.stringify(src));
        c2.id = 'g_m571_v2'; c2.x = 12.8; c2.y = 10.9; c2.bubble = ''; c2.bubbleT = 0;
        c2.m34Thought = '창밖 풍경이 좋네'; c2.m34ThoughtT = 9; c2.path = [];
        G.guests.push(c2);
    }""")
    pg.wait_for_timeout(700)
    b = pg.evaluate("""() => { const d=__HA_DEBUG__(); const lb=document.getElementById('m50LabelBtn'); const cs=getComputedStyle(lb);
        return { bubbles:d.bubbles, thoughts:d.thoughts, total:d.bubbleTotal, cap:d.bubbleTotalCap, labels:d.labelOverlaps, drops:d.labelDrops,
          labelOn: lb.getAttribute('data-on'), labelMinContrast: 0 }; }""")
    print('[D speech+thought]', json.dumps(b, ensure_ascii=False)[:800])
    assert_true(b['total'] == len(b['bubbles']) + len(b['thoughts']) and b['total'] <= 2, ('D: 총합 ≤ 2 (일반+💭)', b))
    assert_true(len(b['bubbles']) == 1 and len(b['thoughts']) == 1, ('D: 일반 1 + 생각 1 = 총합 2', b))
    assert_true(b['labelOn'] == '1' and b['labels'] == 0, ('D: 라벨 ON · 겹침 0', b))
    pg.screenshot(path=f'{SHOTS}/m571_bubbles_and_label.png')
    out['speechPlusThought'] = b
    out['shot_bubbles'] = 'screenshots/m571_bubbles_and_label.png'

    # C) 클린 뷰(라벨 OFF) → 총합 상한 1
    pg.evaluate("() => { __HA_M50__.setLabels(false); }")
    pg.wait_for_timeout(450)
    c = pg.evaluate("() => { const d=__HA_DEBUG__(); return { bubbles:d.bubbles, thoughts:d.thoughts, total:d.bubbleTotal, cap:d.bubbleTotalCap, labels:d.labelOverlaps }; }")
    print('[D clean view]', json.dumps(c, ensure_ascii=False)[:600])
    assert_true(c['cap'] == 1 and c['total'] <= 1 and len(c['bubbles']) + len(c['thoughts']) <= 1, ('D: 클린 뷰 총합 ≤ 1', c))
    assert_true(c['labels'] == 0, ('D: 클린 뷰 겹침 0', c['labels']))
    out['cleanView'] = c
    report['D_bubbles_total'] = out


def main():
    os.makedirs(SHOTS, exist_ok=True)
    os.makedirs(DATA, exist_ok=True)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {}
    run_static(report)

    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
        enter_game(pg, URL)
        boot = pg.evaluate("() => { const d = __HA_DEBUG__(); const g = window.__HA_DIAG__; return { mode: d.mode, build: d.build, diag: g.build, errs: (g.errors || []).length, m55: !!window.__HA_M55__, m56: !!window.__HA_M56__ }; }")
        print('[boot]', json.dumps(boot, ensure_ascii=False)[:400])
        assert_true(boot['mode'] == '3d-iso' and boot['build'] in ('M6.0', 'M6.0.1', 'M6.1.1', 'M6.1.2', 'M6.1.3', 'M6.2.0') and boot['diag'] in ('M6.0', 'M6.0.1', 'M6.1.1', 'M6.1.2', 'M6.1.3', 'M6.2.0') and boot['errs'] == 0, boot)
        report['boot'] = boot

        scenario_B_pinch_six_kinds(pg, report, errs)
        scenario_C_label_and_goal(pg, report, errs)
        scenario_D_bubbles_total(pg, report, errs)

        print('[errors]', errs[:8])
        report['errors'] = list(errs)
        assert_true(len(errs) == 0, ('콘솔/페이지 오류', errs[:8]))
        ctx.close()
        b.close()

    (PROJ / 'data' / 'm571_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M5.8 QA — report:', str(PROJ / 'data' / 'm571_report.json'))


if __name__ == '__main__':
    main()
