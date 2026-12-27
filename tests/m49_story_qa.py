#!/usr/bin/env python3
"""M5.1 QA — 몽실 지배인 스토리 튜토리얼 (여성 타깃 · 아기자기 에피소드).

검증 항목 (WebGL 완전 차단 헤드리스 Chromium)
 A  정적: BUILD=M5.1 · m49_extras.js 주입 · 인라인 SVG(외부 에셋 0) · 운영 탭 ops:m49replay 카드
 B  오프닝 스토리 카드 (384×824): 새 호텔 시작 최초 1회 · 대본 3줄 순차 재생(탭 다음/즉시 완료)
    · 몽실 초상화 표정 3종(환영/깜짝/축하, SVG data-mood) · ✨ 좋아요, 시작해요! / 건너뛰기
    · 카드 레이아웃(viewport 내부 · 내부 겹침 0 · 버튼 hit) · 스크린샷 m49_opening_mongsil.png
 C  1/5~5/5 실제 클릭 E2E (384×824): 시작 버튼 실제 클릭 → 가이드가 가리키는 DOM 버튼만 실제 클릭 완주
    · 단계별 뮤즈 대본 2줄 + 팁 + 표정 변화 · 완료 순간 반응(손님/직원/요리사) + 몽실 축하 1줄 표시
    · 5/5 피날레 축하 카드(콘페티 CSS · 손님 반응 + 몽실 축하 · 🎉 확인) · 스크린샷 m49_finale_card.png
    · 스크린샷 m49_step_episode.png (1/5 에피소드 말풍선 + 👇 여기!)
 D  운영 탭 [🌸 스토리 튜토리얼 다시 보기]: 오프닝 카드 다시 보기 → 3줄 → 시작 → 다시보기 1/5~5/5 리플레이
 E  건너뛰기: 오프닝 '건너뛰기' 실제 클릭 → 닫힘 + 가이드 1/5 유지 + opened 기록
 F  기존 저장 호텔 오프닝 비노출: 새로고침 '이어하기' · 옛 저장(m49 없음) → 자동 팝업 0
    · 새 호텔 시작(인트로 ＋ 새 호텔 만들기 → 시작하기) → 오프닝 다시 표시
 G  384×369 미니: 오프닝 카드 · 1/5 말풍선+👇 여기! · 반응 스트립 · 피날레 카드 겹침 0 및 버튼 hit
출력: data/m49_qa_report.json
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

OPENING_LINES = [
    "안녕하세요, 여기 몽실 지배인이에요, 사장님!",
    "지금부터 이 작은 고시원은 사장님의 호텔이에요.",
    "포근하고 반짝이는 최고의 호텔로 만들어 볼까요?",
]
STORY = {
    1: {"key": "welcome", "mood": "welcome",
        "start": ["첫 단골손님이 오늘 밤 방을 꼭 예약하고 싶대요!", "객실 세트부터 차근차근 지어 손님을 맞이해요."],
        "who": "손님", "emoji": "🛏️",
        "reaction": "와, 침대가 구름처럼 포근하고 예뻐 보여요!",
        "cheer": "첫 객실 완성! 사장님의 다정한 손길이 빛나네요."},
    2: {"key": "room", "mood": "surprise",
        "start": ["손님이 조금 더 예쁘고 포근한 방을 원하신대요.", "파스텔 소품으로 방 분위기를 살짝 바꿔 볼까요?"],
        "who": "손님", "emoji": "📸",
        "reaction": "사진 찍고 싶을 만큼 아기자기하고 예뻐요!",
        "cheer": "업그레이드 성공! 방이 한층 더 사랑스러워졌어요."},
    3: {"key": "corridor", "mood": "welcome",
        "start": ["예약이 늘어나 로비가 북적북적해지고 있어요.", "복도를 넓혀 손님들이 편하게 오가게 해 주세요."],
        "who": "직원", "emoji": "🧳",
        "reaction": "이제 짐을 들고 지나가기 훨씬 편해졌어요!",
        "cheer": "복도 확장 완료! 호텔다운 여유와 품격이 생겼어요."},
    4: {"key": "restaurant", "mood": "surprise",
        "start": ["조식 냄새를 맡은 손님들이 배고파하고 있어요.", "레스토랑을 지어 달콤한 디저트도 준비해 볼까요?"],
        "who": "요리사", "emoji": "🥐",
        "reaction": "갓 구운 빵 냄새가 복도까지 솔솔 나요!",
        "cheer": "레스토랑 완성! 맛있고 달콤한 행복이 가득해요."},
    5: {"key": "upgrade", "mood": "celebrate",
        "start": ["첫날밤, 호텔 창마다 따뜻한 불빛이 반짝이고 있어요.", "사장님 덕분에 작은 고시원이 멋진 호텔이 됐어요."],
        "who": "손님", "emoji": "🌙",
        "reaction": "오늘 밤은 꿈속처럼 포근하게 잘 것 같아요!",
        "cheer": "1층 완성 축하해요! 최고의 시작이에요, 사장님."},
}
EXPECTED_CLICKS = ['.spd-btn[data-spd="2"]', '.spd-btn[data-spd="3"]', '#m40Easy [data-m40="room"]', '#m43BuildBtn',
                   '#m40Easy [data-m40="cor"]', '#m40Easy [data-m40="fac"]', '#modalBody [data-m40zone="restaurant"]',
                   '#m43BuildBtn', '#m40Easy [data-m40="up"]', '#m46ActBtn']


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


def dblclick_title(pg):
    r = rect_of(pg, '.m34-title')
    assert_true(r is not None, '인트로 타이틀 없음')
    pg.mouse.dblclick((r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2)


def wait_opening(pg, want=True, timeout_ms=4000):
    n = int(timeout_ms / 60)
    s = None
    for _ in range(n):
        s = pg.evaluate("() => { const M = window.__HA_M49__; return M ? M.openingState() : null; }")
        if s and bool(s.get('visible')) == bool(want):
            return s
        pg.wait_for_timeout(60)
    return s


def wait_opening_typing_done(pg, timeout_ms=4000):
    n = int(timeout_ms / 60)
    for _ in range(n):
        s = pg.evaluate("() => __HA_M49__.openingState()")
        if s and s['visible'] and not s['typing']:
            return s
        pg.wait_for_timeout(60)
    return pg.evaluate("() => __HA_M49__.openingState()")


def opening_geom(pg):
    return pg.evaluate("""() => {
        const g = (id) => { const e = document.getElementById(id); if (!e) return null; const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return null; return { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom, w: r.width, h: r.height }; };
        const card = document.getElementById('m49OpenCard');
        const cr = card.getBoundingClientRect();
        return { vw: window.innerWidth, vh: window.innerHeight, docSW: document.documentElement.scrollWidth,
          card: { x0: cr.left, y0: cr.top, x1: cr.right, y1: cr.bottom, w: cr.width, h: cr.height },
          cardSW: card.scrollWidth, cardCW: card.clientWidth, cardSH: card.scrollHeight, cardCH: card.clientHeight,
          portrait: g('m49OpenPortrait'), dialog: g('m49Dialog'), dots: g('m49Dialog') ? (function(){ const d = document.querySelector('.m49-dots'); const r = d.getBoundingClientRect(); return { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom, w: r.width, h: r.height }; })() : null,
          start: g('m49StartBtn'), skip: g('m49SkipBtn'), ribbon: g('m49OpenCard') ? (function(){ const d = document.querySelector('.m49-ribbon'); const r = d.getBoundingClientRect(); return { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom, w: r.width, h: r.height }; })() : null,
          hitStart: (function(){ const e = document.getElementById('m49StartBtn'); const r = e.getBoundingClientRect(); const h = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!(h && (h === e || e.contains(h))); })(),
          hitSkip: (function(){ const e = document.getElementById('m49SkipBtn'); const r = e.getBoundingClientRect(); const h = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!(h && (h === e || e.contains(h))); })(),
          lines: [0,1,2].map(i => { const e = document.getElementById('m49Line' + i); return { text: e.textContent, cls: e.className, op: getComputedStyle(e).opacity }; }),
          mood: (function(){ const s = document.querySelector('#m49OpenPortrait [data-mood]'); return s ? s.getAttribute('data-mood') : null; })()
        }; }""")


def assert_opening_layout_ok(g, W, H, tag):
    assert_true(g['docSW'] <= W + 1, (tag, 'opening overflow_x', g['docSW'], W))
    assert_true(g['cardSW'] <= g['cardCW'] + 1 and g['cardSH'] <= g['cardCH'] + 1, (tag, 'card clipped', g))
    c = g['card']
    assert_true(c['x0'] >= -0.5 and c['y0'] >= -0.5 and c['x1'] <= W + 0.5 and c['y1'] <= H + 0.5, (tag, 'card offscreen', c, W, H))
    for nm in ('portrait', 'dialog', 'dots', 'start', 'skip', 'ribbon'):
        r = g[nm]
        assert_true(r is not None, (tag, 'missing ' + nm, g))
        assert_true(r['x0'] >= -0.5 and r['y0'] >= -0.5 and r['x1'] <= W + 0.5 and r['y1'] <= H + 0.5, (tag, nm + ' offscreen', r, W, H))
    assert_true(overlap(g['portrait'], g['dialog']) == 0, (tag, 'portrait/dialog overlap'))
    assert_true(overlap(g['portrait'], g['ribbon']) == 0, (tag, 'portrait/ribbon overlap'))
    assert_true(overlap(g['dialog'], g['dots']) == 0, (tag, 'dialog/dots overlap'))
    assert_true(overlap(g['dots'], g['start']) == 0 and overlap(g['dots'], g['skip']) == 0, (tag, 'dots/buttons overlap'))
    assert_true(overlap(g['start'], g['skip']) == 0, (tag, 'start/skip overlap'))
    assert_true(overlap(g['dialog'], g['start']) == 0 and overlap(g['dialog'], g['skip']) == 0, (tag, 'dialog/buttons overlap'))
    assert_true(overlap(g['ribbon'], g['dialog']) == 0, (tag, 'ribbon/dialog overlap'))
    assert_true(g['hitStart'] is True and g['hitSkip'] is True, (tag, 'opening buttons not hit', g['hitStart'], g['hitSkip']))


def check_guide_step1_layout(pg, W, H, tag):
    s = pg.evaluate("() => { const s = __HA_M46__.guideState(); return { active: s.active, mode: s.mode, step: s.step, head: s.head, text: s.text, tip: s.tip, mood: s.mood, key: s.key, sel: s.target.selector, found: s.target.found, visible: s.target.visible, hit: s.target.hit, rect: s.target.rect, bubble: s.bubble, here: s.here, ring: s.ring }; }")
    assert_true(s['active'] is True and s['mode'] == 'tutorial' and s['step'] == 1 and s['head'] == '1/5', (tag, s))
    t = s['rect']
    assert_true(s['visible'] and s['found'] and s['hit'], (tag, 'target not hit', s))
    assert_true(t['x0'] >= -1 and t['y0'] >= -1 and t['x1'] <= W + 1 and t['y1'] <= H + 1, (tag, 'target offscreen', t))
    assert_true(s['bubble'] is not None and s['here'] is not None and s['ring'] is not None, (tag, 'bubble/here/ring missing', s))
    b = s['bubble']
    assert_true(overlap(b, t) == 0, (tag, 'bubble covers target', b, t))
    assert_true(overlap(s['here'], t) == 0, (tag, 'here covers target', s['here'], t))
    assert_true(overlap(b, s['here']) == 0, (tag, 'bubble covers here', b, s['here']))
    assert_true(overlap(s['ring'], t) > 0, (tag, 'ring not around target', s['ring'], t))
    assert_true(b['x0'] >= -1 and b['y0'] >= -1 and b['x1'] <= W + 1 and b['y1'] <= H + 1, (tag, 'bubble offscreen', b))
    dock = pg.evaluate("() => { const r = document.querySelector('.dock').getBoundingClientRect(); return { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom }; }")
    assert_true(overlap(b, dock) == 0, (tag, 'bubble covers dock', b, dock))
    return s


def read_guide(pg):
    return pg.evaluate("""() => { const g = __HA_M46__.guideState(); const M = window.__HA_M49__;
        const rd = (function () { const e = document.getElementById('m49Reaction'); if (!e || e.hidden) return null; const r = e.getBoundingClientRect(); if (r.height < 4) return null;
          const tb = document.querySelector('.topbar').getBoundingClientRect(); const dk = document.querySelector('.dock').getBoundingClientRect(); const st = document.querySelector('.side-tools');
          const sr = st ? st.getBoundingClientRect() : null;
          return { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom, w: r.width, h: r.height, text: e.innerText.replace(/\\s+/g, ' ').trim(),
            topbar: { x0: tb.left, y0: tb.top, x1: tb.right, y1: tb.bottom }, dock: { x0: dk.left, y0: dk.top, x1: dk.right, y1: dk.bottom },
            side: sr ? { x0: sr.left, y0: sr.top, x1: sr.right, y1: sr.bottom } : null }; })();
        return { active: g.active, mode: g.mode, step: g.step, key: g.key, head: g.head, text: g.text, tip: g.tip, mood: g.mood, finale: g.finale,
          sel: g.target.selector, found: g.target.found, visible: g.target.visible, hit: g.target.hit, rect: g.target.rect,
          bubble: g.bubble, here: g.here, ring: g.ring, tutDone: g.tutDone, done: g.done, celebrated: g.celebrated,
          reactions: M.reactions(), lastReaction: M.lastReaction(), reactDom: rd,
          avaMood: (function () { const e = document.querySelector('#m46Ava [data-mood]'); return e ? e.getAttribute('data-mood') : null; })(),
          role: (document.getElementById('m46Role') || {}).textContent || '',
          bubbleCls: (document.getElementById('m46Bubble') || {}).className || '',
          conf: (function () { const e = document.getElementById('m49Confetti'); if (!e) return null; return { hidden: !!e.hidden, n: e.querySelectorAll('i').length, rect: (function(){ const r = e.getBoundingClientRect(); return { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom }; })() }; })(),
          foldHidden: !!(document.getElementById('m46FoldBtn') || {}).hidden, skipHidden: !!(document.getElementById('m46SkipBtn') || {}).hidden,
          vw: window.innerWidth, vh: window.innerHeight,
          dock: (function () { const r = document.querySelector('.dock').getBoundingClientRect(); return { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom }; })(),
          topbar: (function () { const r = document.querySelector('.topbar').getBoundingClientRect(); return { x0: r.left, y0: r.top, x1: r.right, y1: r.bottom }; })() }; }""")


def assert_reaction_dom(rd, step, W, H, tag):
    st = STORY[step]
    assert_true(rd is not None, (tag, 'reaction strip not visible', step))
    assert_true(st['reaction'] in rd['text'] and st['cheer'] in rd['text'], (tag, 'reaction text mismatch', step, rd['text']))
    assert_true(st['who'] in rd['text'], (tag, 'reaction who missing', step, rd['text']))
    assert_true(rd['x0'] >= -1 and rd['y0'] >= -1 and rd['x1'] <= W + 1 and rd['y1'] <= H + 1, (tag, 'reaction offscreen', rd, W, H))
    assert_true(overlap(rd, rd['topbar']) == 0, (tag, 'reaction overlaps topbar', step, rd))
    assert_true(overlap(rd, rd['dock']) == 0, (tag, 'reaction overlaps dock', step, rd))
    if rd['side'] is not None:
        assert_true(overlap(rd, rd['side']) == 0, (tag, 'reaction overlaps side-tools', step, rd))
    return True


def blind_e2e_with_story(pg, W, H, report, take_shots=False):
    """1/5 → 5/5 실제 클릭 완주. 단계별 대본·표정·반응·피날레를 전수 검증."""
    clicked = []
    step_log = []
    reactions_seen = []
    last_key = None
    finale_info = None
    shot_finale = False
    for it in range(140):
        s = read_guide(pg)
        # ---- 새 반응(단계 완료 순간) 검증 ----
        if len(s['reactions']) > len(reactions_seen):
            for rec in s['reactions'][len(reactions_seen):]:
                n = rec.get('step')
                st = STORY[n]
                assert_true(rec.get('reaction') == st['reaction'] and rec.get('cheer') == st['cheer'] and rec.get('who') == st['who'], ('reaction record mismatch', n, rec))
                if not rec.get('finale'):
                    assert_true(s['reactDom'] is not None, ('reaction DOM missing', n, s))
                    assert_reaction_dom(s['reactDom'], n, W, H, 'e2e')
                reactions_seen.append(rec)
        if s['mode'] == 'celebrate' and finale_info is None:
            # ---- 5/5 1층 완성 피날레 카드 ----
            assert_true(s['finale'] is True, ('finale flag', s))
            assert_true('m49-finale' in s['bubbleCls'], ('finale class', s['bubbleCls']))
            assert_true(s['text'] == STORY[5]['reaction'] + '\n' + STORY[5]['cheer'], ('finale text', s['text']))
            assert_true(s['head'] == '🎉 1층 완성!', ('finale head', s['head']))
            assert_true(s['avaMood'] == 'celebrate' and s['role'] == '몽실 지배인', ('finale avatar/role', s['avaMood'], s['role']))
            assert_true(s['conf'] is not None and s['conf']['hidden'] is False and s['conf']['n'] >= 10, ('finale confetti', s['conf']))
            assert_true(s['foldHidden'] is True and s['skipHidden'] is True, ('finale fold/skip should hide', s))
            b = s['bubble']
            assert_true(b is not None and b['x0'] >= -1 and b['y0'] >= -1 and b['x1'] <= W + 1 and b['y1'] <= H + 1, ('finale bubble offscreen', b, W, H))
            assert_true(overlap(b, s['topbar']) == 0 and overlap(b, s['dock']) == 0, ('finale bubble overlaps', b, s['topbar'], s['dock']))
            assert_true(s['sel'] == '#m46ActBtn' and s['visible'] and s['hit'], ('finale confirm not hit', s['sel'], s['visible'], s['hit']))
            assert_true(len(reactions_seen) == 5 and reactions_seen[-1].get('finale') is True, ('finale reaction record', reactions_seen))
            if take_shots and not shot_finale:
                pg.wait_for_timeout(450)
                pg.screenshot(path=os.path.join(SHOTS, 'm49_finale_card.png'))
                shot_finale = True
            finale_info = {'head': s['head'], 'text': s['text'], 'bubble': b, 'rect': s['rect']}
        if (s['tutDone'] and s['mode'] != 'celebrate') or s['mode'] is None:
            break
        t = s['rect']
        key = (s['mode'], s['step'], s['sel'])
        if key != last_key:
            last_key = key
            if s['mode'] == 'tutorial':
                st = STORY[s['step']]
                assert_true(s['text'] == st['start'][0] + '\n' + st['start'][1], ('step text mismatch', s['step'], s['text']))
                assert_true(s['mood'] == st['mood'] and s['avaMood'] == st['mood'], ('step mood', s['step'], s['mood'], s['avaMood']))
                assert_true(s['role'] == '몽실 지배인', ('role', s['role']))
                assert_true(s['tip'] and s['tip'].strip() != '', ('tip empty', s['step'], s['tip']))
                step_log.append({'step': s['step'], 'key': s['key'], 'sel': s['sel'], 'head': s['head'], 'text': s['text'], 'tip': s['tip'], 'mood': s['mood'], 'moodSvg': s['avaMood']})
        if s['sel'] is None or not s['visible']:
            pg.wait_for_timeout(220)
            continue
        rc = t
        cx = (rc['x0'] + rc['x1']) / 2
        cy = (rc['y0'] + rc['y1']) / 2
        pg.mouse.click(cx, cy)
        clicked.append(s['sel'])
        pg.wait_for_timeout(320)
    else:
        raise AssertionError(('E2E timeout', W, H))
    assert_true(finale_info is not None, ('finale never shown', W, H))
    assert_true(len(clicked) == len(EXPECTED_CLICKS) and clicked == EXPECTED_CLICKS, ('click sequence', clicked))
    assert_true(len(reactions_seen) == 5 and [r['step'] for r in reactions_seen] == [1, 2, 3, 4, 5], ('reactions sequence', [r['step'] for r in reactions_seen]))
    fin = pg.evaluate("() => ({ tutDone: !!__HA.G.tutDone, st: __HA_M46__.state(), gs: (() => { const s = __HA_M46__.guideState(); return { active: s.active, mode: s.mode }; })() })")
    assert_true(fin['tutDone'] is True and fin['st']['done'] is True and fin['st']['celebrated'] is True and fin['gs']['active'] is False, ('tutorial finish state', fin))
    return {'clicked': clicked, 'step_log': step_log, 'reactions': reactions_seen, 'finale': finale_info, 'finish': fin}


def run_skip_ctx(b, URL, report):
    ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1500)
    dblclick_title(pg)
    op = wait_opening(pg, True)
    assert_true(op and op['visible'] is True, ('E: opening not shown', op))
    click_sel(pg, '#m49SkipBtn', 500, 'skip opening')
    e = pg.evaluate("() => ({ vis: __HA_M49__.openingState().visible, st: __HA_M49__.state(), gs: (() => { const s = __HA_M46__.guideState(); return { active: s.active, step: s.step, skipped: s.skipped }; })() })")
    assert_true(e['vis'] is False, ('E: opening still visible', e))
    assert_true(e['st'].get('opened') is True and e['st'].get('lastResult') == 'skip', ('E: opened state', e['st']))
    assert_true(e['gs']['active'] is True and e['gs']['step'] == 1 and e['gs']['skipped'] is False, ('E: guide should start 1/5', e))
    report['E_skip'] = e
    report['errorsE'] = list(errs)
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
    m49_src = (PROJ / 'm2_parts' / 'm49_extras.js').read_text(encoding='utf-8')
    a = {
        'build_tag': 'BUILD=M5.1' in html, 'has_api': '__HA_M49__' in html, 'has_ops_card': 'ops:m49replay' in html,
        'has_finale_css': '.m46-bubble.m49-finale' in html, 'has_opening_css': '.m49-open-card' in html,
        'svg_moods': all(("data-mood=" in m49_src) for _ in [0]) and m49_src.count('data-mood') == 1,
        'webp_data_uris': m49_src.count('data:image/webp;base64,'),
        'external_asset_refs': len(re.findall(r'https?://(?!www\.w3\.org/2000/svg)', m49_src)),
    }
    print('[A static]', json.dumps(a, ensure_ascii=False))
    assert_true(a['build_tag'] and a['has_api'] and a['has_ops_card'] and a['has_finale_css'] and a['has_opening_css'], a)
    assert_true(a['external_asset_refs'] == 0, ('A: 외부 에셋 참조', a['external_asset_refs']))
    assert_true(a['webp_data_uris'] == 3, ('A: 몽실 webp data URI 3표정 인라인', a['webp_data_uris']))
    report['A_static'] = a

    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)

        # =====================================================================
        # B + C + D + F: 384×824 — 오프닝 → 1/5~5/5 실제 클릭 E2E → 다시 보기 → 기존 저장 비노출
        # =====================================================================
        ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1500)
        boot = pg.evaluate("() => ({ intro: __HA_M34__.isIntroOpen(), build: __HA_DIAG__.build, mode: __HA_DEBUG__().mode, m49: !!window.__HA_M49__ })")
        assert_true(boot['intro'] is True and boot['build'] == 'M5.1' and boot['mode'] == '3d-iso' and boot['m49'] is True, boot)

        # intro double-tap → new hotel → opening
        dblclick_title(pg)
        op = wait_opening(pg, True)
        assert_true(op is not None and op['visible'] is True and op['mode'] == 'new', ('B: opening not shown after intro double-tap', op))
        assert_true(op['lines'] == OPENING_LINES and op['total'] == 3, ('B: opening lines', op['lines']))
        # 즉시 완료: 타이핑 중 탭(API 동기) → 그 줄 전체 표시
        imm = pg.evaluate("() => { const r = __HA_M49__.openingTap(); const s = __HA_M49__.openingState(); return { r: r, typing: s.typing, shown: s.shown, t0: document.getElementById('m49Line0').textContent, mood: (document.querySelector('#m49OpenPortrait svg') || {}).getAttribute ? document.querySelector('#m49OpenPortrait svg').getAttribute('data-mood') : null }; }")
        assert_true(imm['r'] == 'complete' and imm['typing'] is False and imm['t0'] == OPENING_LINES[0] and imm['shown'] == 1, ('B: 즉시 완료 실패', imm))
        # 탭 → 다음 줄 (실제 마우스 탭)
        card_pt = pg.evaluate("() => { const r = document.getElementById('m49Dialog').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
        pg.mouse.click(card_pt[0], card_pt[1]); pg.wait_for_timeout(120)
        op1 = pg.evaluate("() => __HA_M49__.openingState()")
        assert_true(op1['shown'] == 2 and op1['line'] == 1, ('B: tap → 2nd line', op1))
        wait_opening_typing_done(pg)
        pg.mouse.click(card_pt[0], card_pt[1]); pg.wait_for_timeout(120)
        op2 = pg.evaluate("() => __HA_M49__.openingState()")
        assert_true(op2['shown'] == 3 and op2['line'] == 2, ('B: tap → 3rd line', op2))
        wait_opening_typing_done(pg)
        # 한 번 더 탭해도 3줄 완료 상태 유지
        pg.mouse.click(card_pt[0], card_pt[1]); pg.wait_for_timeout(120)
        op3 = pg.evaluate("() => { const s = __HA_M49__.openingState(); return { shown: s.shown, complete: s.complete, typing: s.typing, vis: s.visible }; }")
        assert_true(op3['shown'] == 3 and op3['complete'] is True and op3['typing'] is False and op3['vis'] is True, ('B: 3rd line complete state', op3))
        g = opening_geom(pg)
        assert_true(g['mood'] == 'celebrate', ('B: opening mood at line 3 should be celebrate', g['mood']))
        assert_true(all(g['lines'][i]['text'] == OPENING_LINES[i] and float(g['lines'][i]['op']) > 0.9 for i in range(3)), ('B: 3 lines text/opacity', g['lines']))
        assert_opening_layout_ok(g, 384, 824, 'B')
        # 표정 3종 SVG 존재 확인 (환영/깜짝/축하)
        moods = pg.evaluate("() => ({ w: __HA_M49__.portraitSvg('welcome').indexOf('data-mood=\"welcome\"') >= 0 && __HA_M49__.portraitSvg('welcome').indexOf('data:image/webp;base64,') >= 0, s: __HA_M49__.portraitSvg('surprise').indexOf('data-mood=\"surprise\"') >= 0, c: __HA_M49__.portraitSvg('celebrate').indexOf('data-mood=\"celebrate\"') >= 0, imgs: document.querySelectorAll('#m49OpenPortrait img.m49-img').length, nw: (document.querySelector('#m49OpenPortrait img.m49-img') || {}).naturalWidth })")
        assert_true(moods['w'] and moods['s'] and moods['c'] and moods['imgs'] == 1 and moods['nw'] == 256, moods)
        pg.screenshot(path=os.path.join(SHOTS, 'm49_opening_mongsil.png'))
        report['B_opening'] = {'state': op3, 'geom': g, 'imm': imm}

        # '✨ 좋아요, 시작해요!' 실제 클릭 → 오프닝 닫힘 → 1/5 에피소드 말풍선
        click_sel(pg, '#m49StartBtn', 550, 'opening start')
        opd = pg.evaluate("() => ({ vis: __HA_M49__.openingState().visible, st: __HA_M49__.state() })")
        assert_true(opd['vis'] is False and opd['st'].get('opened') is True and opd['st'].get('lastResult') == 'start', ('B: start did not close opening', opd))
        s1 = check_guide_step1_layout(pg, 384, 824, 'C-step1')
        st1 = STORY[1]
        assert_true(s1['text'] == st1['start'][0] + '\n' + st1['start'][1], ('C: step1 text', s1['text']))
        assert_true(s1['tip'] == '💡 [2x]를 누르면 손님이 더 빨리 와요!', ('C: step1 tip', s1['tip']))
        assert_true(s1['mood'] == 'welcome', ('C: step1 mood', s1['mood']))
        pg.screenshot(path=os.path.join(SHOTS, 'm49_step_episode.png'))
        report['C_step_episode'] = {'text': s1['text'], 'tip': s1['tip'], 'mood': s1['mood'], 'sel': s1['sel']}

        # 1/5 → 5/5 실제 클릭 완주 + 반응 + 피날레
        e2e = blind_e2e_with_story(pg, 384, 824, report, take_shots=True)
        print('[C E2E] clicks=%d reactions=%s finale=%s' % (len(e2e['clicked']), [(r['step'], r['who']) for r in e2e['reactions']], e2e['finale']['head']))
        report['C_e2e_full'] = e2e

        # ---------- D. 운영 탭 [🌸 스토리 튜토리얼 다시 보기] ----------
        click_sel(pg, '#m40Easy [data-m40="edit"]', 340)
        click_sel(pg, '.mode-btn[data-mode="ops"]', 340)
        card = pg.evaluate("() => { const c = document.querySelector('.tool-card[data-tool=\"ops:m49replay\"]'); return c ? { found: true, txt: c.innerText.replace(/\\s+/g, ' ').trim() } : { found: false }; }")
        assert_true(card['found'] and '스토리' in card['txt'] and '다시' in card['txt'], ('D: ops card', card))
        click_sel(pg, '.tool-card[data-tool="ops:m49replay"]', 450, 'ops m49 replay')
        opp = wait_opening(pg, True)
        assert_true(opp is not None and opp['visible'] is True and opp['mode'] == 'replay', ('D: ops replay opening', opp))
        rp_geom = opening_geom(pg)
        assert_opening_layout_ok(rp_geom, 384, 824, 'D-replay')
        # 3줄 완료 (첫 줄 즉시 완료 + 실제 탭 2번)
        rp_imm = pg.evaluate("() => { const r = __HA_M49__.openingTap(); const s = __HA_M49__.openingState(); return { r: r, typing: s.typing, shown: s.shown, t0: document.getElementById('m49Line0').textContent }; }")
        assert_true(rp_imm['t0'] == OPENING_LINES[0] and (rp_imm['typing'] is False or rp_imm['shown'] == 2), ('D: replay first line complete', rp_imm))
        for _ in range(8):
            st = pg.evaluate("() => __HA_M49__.openingState()")
            if st['complete']:
                break
            if st['typing']:
                wait_opening_typing_done(pg)
                continue
            pg.mouse.click(card_pt[0], card_pt[1]); pg.wait_for_timeout(100)
        rp_st = pg.evaluate("() => __HA_M49__.openingState()")
        assert_true(rp_st['shown'] == 3 and rp_st['complete'] is True, ('D: replay 3 lines', rp_st))
        click_sel(pg, '#m49StartBtn', 550, 'replay start')
        r0 = pg.evaluate("() => { const s = __HA_M46__.guideState(); return { mode: s.mode, head: s.head, text: s.text, active: s.active, replay: s.replay, act: (document.getElementById('m46ActBtn') || {}).textContent, mood: s.mood }; }")
        assert_true(r0['mode'] == 'replay' and r0['head'] == '다시보기 1/5' and r0['text'] == STORY[1]['start'][0] and r0['active'] is True and r0['act'] == '다음 ▶', ('D: replay 1/5', r0))
        heads = []
        for _ in range(5):
            click_sel(pg, '#m46ActBtn', 280, 'replay next')
            heads.append(pg.evaluate("() => { const s = __HA_M46__.guideState(); return s.replay ? { head: s.head, text: s.text } : 'end'; }"))
        assert_true(heads[:4] == [{'head': '다시보기 2/5', 'text': STORY[2]['start'][0]}, {'head': '다시보기 3/5', 'text': STORY[3]['start'][0]}, {'head': '다시보기 4/5', 'text': STORY[4]['start'][0]}, {'head': '다시보기 5/5', 'text': STORY[5]['start'][0]}] and heads[4] == 'end', ('D: replay heads', heads))
        assert_true(pg.evaluate("() => __HA_M46__.guideState().active") is False, 'D: replay end guide hidden')
        # 즉시 완료(동기 타이핑 중 탭): openReplay 직후 같은 tick 에서 탭 → 첫 줄 전체 표시
        imm2 = pg.evaluate("() => { __HA_M49__.openReplay(); const r = __HA_M49__.openingTap(); const s = __HA_M49__.openingState(); const out = { r: r, typing: s.typing, shown: s.shown, t0: document.getElementById('m49Line0').textContent, mode: s.mode, vis: s.visible }; __HA_M49__.openingSkip(); return out; }")
        assert_true(imm2['vis'] is True and imm2['mode'] == 'replay' and imm2['r'] == 'complete' and imm2['typing'] is False and imm2['t0'] == OPENING_LINES[0] and imm2['shown'] == 1, ('D: replay immediate complete', imm2))
        report['D_replay'] = {'card': card, 'imm': imm2, 'first': r0, 'heads': heads}

        # ---------- F. 기존 저장 호텔 오프닝 비노출 ----------
        pg.evaluate("() => { __HA.G.cash = 4321; __HA.saveState(true); }")
        before = pg.evaluate("() => ({ slot: __HA_M34__.activeSlot().id, cash: Math.round(__HA.G.cash), zones: __HA.G.zones.length })")
        pg.reload(wait_until='load'); pg.wait_for_timeout(1700)
        assert_true(pg.evaluate("() => __HA_M34__.isIntroOpen()") is True, 'F: intro after reload')
        dblclick_title(pg)
        pg.wait_for_timeout(900)
        f1 = pg.evaluate("() => ({ vis: __HA_M49__.openingState().visible, intro: __HA_M34__.isIntroOpen(), cash: Math.round(__HA.G.cash), slot: __HA_M34__.activeSlot().id, zones: __HA.G.zones.length, tut: !!__HA.G.tutDone })")
        assert_true(f1['vis'] is False, ('F: 기존 저장 호텔 이어하기에서 오프닝 자동 팝업!', f1))
        assert_true(f1['intro'] is False and f1['slot'] == before['slot'] and 4321 <= f1['cash'] < 5000 and f1['zones'] == before['zones'] and f1['tut'] is True, ('F: continue state', f1, before))

        # 옛 저장(m49 없음) 시뮬레이션: G.m49 삭제 후 저장 → 새로고침 → 이어하기 → 팝업 0
        pg.evaluate("() => { delete __HA.G.m49; __HA.saveState(true); }")
        pg.reload(wait_until='load'); pg.wait_for_timeout(1700)
        dblclick_title(pg)
        pg.wait_for_timeout(900)
        f2 = pg.evaluate("() => ({ vis: __HA_M49__.openingState().visible, intro: __HA_M34__.isIntroOpen(), m49: JSON.parse(JSON.stringify(__HA.G.m49 || null)), opened: __HA_M49__.state().opened })")
        assert_true(f2['vis'] is False and f2['intro'] is False, ('F: 옛 저장(no m49) 오프닝 자동 팝업!', f2))
        report['F_no_popup_existing'] = {'reload_continue': f1, 'old_save': f2}

        # 새 호텔 시작(인트로 ＋ 새 호텔 만들기 → 시작하기) → 오프닝 다시 표시
        click_sel(pg, '#m34HomeBtn', 550)
        assert_true(pg.evaluate("() => __HA_M34__.isIntroOpen()") is True, 'F: home → intro')
        pg.fill('#m34HotelName', '몽실 새 호텔')
        pg.wait_for_timeout(120)
        click_sel(pg, '#m34NewSlot', 450, 'new slot')
        click_sel(pg, '#m34StartBtn', 550, 'start new hotel')
        opn = wait_opening(pg, True)
        assert_true(opn is not None and opn['visible'] is True and opn['mode'] == 'new' and opn['opened'] is False, ('F: 새 호텔 시작 오프닝 미표시', opn))
        # 스냅샷에 m49 저장 확인
        snapHas = pg.evaluate("() => JSON.stringify(__HA.snapshot()).indexOf('\"m49\"') !== -1")
        assert_true(snapHas is True, 'F: snapshot missing m49')
        report['F_new_hotel_opening'] = {'opening': opn, 'snapHasM49': snapHas}
        report['errorsBCDF'] = list(errs)
        assert_true(len(errs) == 0, errs)
        ctx.close()
        print('[B/C/D/F done]')

        # =====================================================================
        # G. 384×369 미니 — 오프닝·1/5 말풍선·반응 스트립·피날레 겹침 0
        # =====================================================================
        ctxm = b.new_context(viewport={"width": 384, "height": 369}, device_scale_factor=2, locale="ko-KR")
        pgm = ctxm.new_page()
        errsm = []
        pgm.on('console', lambda m: errsm.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pgm.on('pageerror', lambda e: errsm.append('pageerror:' + str(e)[:500]))
        pgm.goto(URL, wait_until='load'); pgm.wait_for_timeout(1500)
        dblclick_title(pgm)
        opm = wait_opening(pgm, True)
        assert_true(opm is not None and opm['visible'] is True, ('G: mini opening not shown', opm))
        gm = opening_geom(pgm)
        assert_opening_layout_ok(gm, 384, 369, 'G-mini')
        # 탭 2번 + 즉시완료 → 3줄 (타이밍 무관하게 완료될 때까지)
        card_pt_m = pgm.evaluate("() => { const r = document.getElementById('m49Dialog').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
        for _ in range(10):
            st = pgm.evaluate("() => __HA_M49__.openingState()")
            if st['complete']:
                break
            if st['typing']:
                wait_opening_typing_done(pgm)
                continue
            pgm.mouse.click(card_pt_m[0], card_pt_m[1]); pgm.wait_for_timeout(100)
        opm3 = pgm.evaluate("() => { const s = __HA_M49__.openingState(); const el = document.getElementById('m49Line2'); return { shown: s.shown, complete: s.complete, typing: s.typing, t2: el.textContent }; }")
        assert_true(opm3['shown'] == 3 and opm3['complete'] is True and opm3['t2'] == OPENING_LINES[2], ('G: mini 3 lines', opm3))
        click_sel(pgm, '#m49StartBtn', 550, 'mini start')
        gm1 = check_guide_step1_layout(pgm, 384, 369, 'G-mini-step1')
        assert_true(gm1['text'] == STORY[1]['start'][0] + '\n' + STORY[1]['start'][1], ('G: mini step1 text', gm1['text']))
        # 반응 스트립 표시 + 겹침 0
        pgm.evaluate("() => __HA_M49__.showReaction(2)")
        pgm.wait_for_timeout(350)
        rd = read_guide(pgm)
        assert_true(rd['reactDom'] is not None, ('G: mini reaction not visible', rd))
        assert_reaction_dom(rd['reactDom'], 2, 384, 369, 'G-mini')
        assert_true(overlap(rd['reactDom'], rd['bubble']) == 0, ('G: mini reaction overlaps bubble', rd['reactDom'], rd['bubble']))
        if rd['here'] is not None:
            assert_true(overlap(rd['reactDom'], rd['here']) == 0, ('G: mini reaction overlaps here', rd['reactDom'], rd['here']))
        if rd['rect'] is not None:
            assert_true(overlap(rd['reactDom'], rd['rect']) == 0, ('G: mini reaction overlaps target', rd['reactDom'], rd['rect']))
        pgm.screenshot(path=os.path.join(SHOTS, 'm49_mini_reaction_384x369.png'))
        pgm.evaluate("() => __HA_M49__.clearReactionDom()")
        pgm.wait_for_timeout(150)
        # 피날레 카드 (complete API 로 5/5 완성 상태 진입)
        pgm.evaluate("() => { __HA_M46__.complete(); __HA_M46__.guide.refresh(); }")
        pgm.wait_for_timeout(450)
        fm = read_guide(pgm)
        assert_true(fm['mode'] == 'celebrate' and fm['finale'] is True and 'm49-finale' in fm['bubbleCls'], ('G: mini finale state', fm['mode'], fm['finale'], fm['bubbleCls']))
        assert_true(fm['text'] == STORY[5]['reaction'] + '\n' + STORY[5]['cheer'], ('G: mini finale text', fm['text']))
        bm = fm['bubble']
        assert_true(bm is not None and bm['x0'] >= -1 and bm['y0'] >= -1 and bm['x1'] <= 385 and bm['y1'] <= 370, ('G: mini finale bubble offscreen', bm))
        assert_true(overlap(bm, fm['topbar']) == 0 and overlap(bm, fm['dock']) == 0, ('G: mini finale overlaps', bm, fm['topbar'], fm['dock']))
        assert_true(fm['sel'] == '#m46ActBtn' and fm['visible'] and fm['hit'], ('G: mini finale confirm not hit', fm['sel'], fm['visible'], fm['hit']))
        assert_true(fm['conf'] is not None and fm['conf']['hidden'] is False, ('G: mini confetti', fm['conf']))
        pgm.screenshot(path=os.path.join(SHOTS, 'm49_finale_384x369.png'))
        click_sel(pgm, '#m46ActBtn', 350, 'mini finale confirm')
        fmd = pgm.evaluate("() => ({ tut: !!__HA.G.tutDone, gs: __HA_M46__.guideState().active, celebrated: __HA_M46__.state().celebrated })")
        assert_true(fmd['tut'] is True and fmd['gs'] is False and fmd['celebrated'] is True, ('G: mini finale confirm', fmd))
        report['G_mini'] = {'opening': gm, 'opening_state': opm3, 'step1': {'text': gm1['text'], 'tip': gm1['tip'], 'bubble': gm1['bubble'], 'here': gm1['here']}, 'reaction': rd['reactDom'], 'finale': {'bubble': bm, 'text': fm['text'], 'conf': fm['conf'], 'rect': fm['rect']}}
        report['errorsG'] = list(errsm)
        assert_true(len(errsm) == 0, errsm)
        ctxm.close()
        print('[G mini done]')

        # =====================================================================
        # E. 건너뛰기 (별도 컨텍스트)
        # =====================================================================
        run_skip_ctx(b, URL, report)
        print('[E skip done]')

        b.close()
    srv.shutdown()

    report['screenshots'] = {
        'opening': os.path.join(SHOTS, 'm49_opening_mongsil.png'),
        'step_episode': os.path.join(SHOTS, 'm49_step_episode.png'),
        'finale': os.path.join(SHOTS, 'm49_finale_card.png'),
        'mini_reaction': os.path.join(SHOTS, 'm49_mini_reaction_384x369.png'),
        'mini_finale': os.path.join(SHOTS, 'm49_finale_384x369.png'),
    }
    for k, v in report['screenshots'].items():
        assert_true(os.path.exists(v) and os.path.getsize(v) > 8000, ('screenshot missing', k, v))
    Path(DATA, 'm49_qa_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M5.0 STORY TUTORIAL QA — report:', str(PROJ / 'data' / 'm49_qa_report.json'))


if __name__ == '__main__':
    main()
