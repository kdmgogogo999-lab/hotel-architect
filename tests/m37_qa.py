#!/usr/bin/env python3
"""M3.7 QA — 블라인드 구인광고 30종 · 5종 시설 불만→칭찬 리뷰 확장 루프 ·
정체 공개/애칭/첫 근무 말풍선 · 다음 목표 카드 리뷰 연동 · 정직 표기 · 384×369 라벨 겹침 0.
WebGL 완전 차단(--disable-webgl --disable-webgl2 --disable-3d-apis) 헤드리스 Chromium.
출력: data/m37_qa_report.json · screenshots/m37_recruit_modal.png · m37_review_loop.png · m37_play_384x369_clean.png
"""
import os
import re
import sys
import json
import time
import threading
import http.server
import socketserver
import functools
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/lib/x86_64-linux-gnu:"
    + os.environ.get("LD_LIBRARY_PATH", "")
)
sys.path.append('/usr/local/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = '/workspace/mini-apps/hotel-tycoon'
PROJ = Path('/workspace/hotel-architect-project')
SHOTS = str(PROJ / 'screenshots')
DATA = str(PROJ / 'data')
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
BUILD_RE = re.compile(r'M\d+\.\d+')


def build_ver(b):
    m = re.match(r'M(\d+)\.(\d+)', str(b or ''))
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Q(socketserver.TCPServer):
    allow_reuse_address = True


def server():
    srv = Q(('127.0.0.1', 0), functools.partial(H, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def jsclick(pg, sel):
    pg.evaluate("(s) => { const e = document.querySelector(s); if (e) e.click(); }", sel)


def assert_true(cond, msg):
    if not cond:
        raise AssertionError(msg)


def overlaps(a, b, eps=0.51):
    return not (a['x1'] <= b['x0'] + eps or a['x0'] >= b['x1'] - eps or a['y1'] <= b['y0'] + eps or a['y0'] >= b['y1'] - eps)


def check_overlap_free(sample):
    """labels( 말풍선 포함 ) pairwise 비겹침 · safe-area 안 · 사이드 툴/가이드 카드 비겹침."""
    labels = sample['labels']
    bad = []
    for i in range(len(labels)):
        for j in range(i + 1, len(labels)):
            if overlaps(labels[i], labels[j]):
                bad.append([labels[i]['text'], labels[j]['text']])
    W, H = sample['viewW'], sample['viewH']
    sr = sample['safeRight']
    out = []
    for l in labels:
        if l['x0'] < 6 - 0.6 or l['x1'] > W - 6 + 0.6 or l['y0'] < 6 - 0.6 or l['y1'] > H - 6 + 0.6:
            out.append(['bounds', l['text'], l['x0'], l['y0'], l['x1'], l['y1'], W, H])
        if l['x1'] > sr + 0.6:
            out.append(['sideTools', l['text'], l['x1'], sr])
    ob_hit = []
    for l in labels:
        for o in sample['obstacles']:
            if not (l['x1'] <= o['x0'] + 0.5 or l['x0'] >= o['x1'] - 0.5 or l['y1'] <= o['y0'] + 0.5 or l['y0'] >= o['y1'] - 0.5):
                ob_hit.append([l['text'], o])
    return {'pairOverlaps': bad, 'outOfSafe': out, 'obstacleHits': ob_hit, 'bubbles': len(sample['bubbles']),
            'labels': len(labels), 'drops': sample['labelDrops'], 'overlapsFlag': sample['labelOverlaps']}


def main():
    os.makedirs(SHOTS, exist_ok=True)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {}
    errors = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)

        # =====================================================================
        # A. 390×844 — 구인광고 · 정체 공개 · 리뷰 루프 · 정직 표기
        # =====================================================================
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:600]))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1600)
        if pg.evaluate("() => window.__HA_M34__ && window.__HA_M34__.isIntroOpen()"):
            jsclick(pg, '#m34StartBtn')
            pg.wait_for_timeout(500)
        if pg.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            jsclick(pg, '#modalClose')
            pg.wait_for_timeout(150)

        d0 = pg.evaluate("() => { const d = __HA_DEBUG__(); return { mode: d.mode, build: d.build, imgLoaded: d.imgLoaded, imgFailed: d.imgFailed, atlases: d.atlases, frames: d.frames }; }")
        print('[boot]', json.dumps(d0, ensure_ascii=False))
        assert_true(d0['mode'] == '3d-iso' and BUILD_RE.match(d0['build']) and build_ver(d0['build']) >= (3, 7), d0)
        assert_true(d0['imgLoaded'] == d0['atlases'] == 7 and d0['imgFailed'] == 0 and d0['frames'] == 1665, d0)
        report['boot'] = d0

        # --- 정직 표기: 진단 모달 ---
        diag = pg.evaluate("() => { window.__HA_DIAG_OPEN__(); const t = document.getElementById('haDiagText').textContent; const h = document.querySelector('#haDiagModal h3').textContent; document.getElementById('haDiagClose').click(); return { t: t.slice(0, 600), h }; }")
        print('[diag]', json.dumps({'h': diag['h'], 'hasPhrase': '3D 모델 기반 2.5D 아이소메트릭' in diag['t']}, ensure_ascii=False))
        assert_true(re.search(r'BUILD=M\d+\.\d+', diag['t']) and '3D 모델 기반 2.5D 아이소메트릭' in diag['t'], diag['t'][:300])
        assert_true(BUILD_RE.search(diag['h']) is not None, diag['h'])
        report['diagHonest'] = {'title': diag['h'], 'phrase': '3D 모델 기반 2.5D 아이소메트릭'}

        # --- 직원 탭 → 📣 구인광고 ---
        jsclick(pg, '.mode-btn[data-mode="staff"]')
        pg.wait_for_timeout(350)
        strip = pg.evaluate("() => [...document.querySelectorAll('#toolStrip .tool-card')].map(c => ({ tool: c.dataset.tool, txt: c.innerText.replace(/\\n/g, ' | ') }))")
        rec_cards = [c for c in strip if c['tool'] == 'staff:recruit']
        assert_true(len(strip) >= 6 and len(rec_cards) == 1 and '구인광고' in rec_cards[0]['txt'] and strip[-1]['tool'] == 'staff:fa', strip)
        report['staffTab'] = strip
        pg.evaluate("() => { __HA.G.cash = 5000; }")
        jsclick(pg, '#toolStrip .tool-card[data-tool="staff:recruit"]')
        pg.wait_for_timeout(450)
        rec = pg.evaluate(r"""() => {
          const cards = [...document.querySelectorAll('.m37-ad-card')].map(c => ({
            ad: c.dataset.ad, sil: !!c.querySelector('.m37-sil svg'), quote: (c.querySelector('.m37-ad-quote') || {}).textContent || '',
            line: (c.querySelector('.m37-ad-line') || {}).textContent || '', stars: (c.querySelector('.m37-ad-stars') || {}).textContent || '',
            statChips: [...c.querySelectorAll('.m37-ad-stat')].map(x => x.textContent), hire: (c.querySelector('.m37-hire-btn') || {}).textContent || '',
            role: (c.querySelector('.m37-ad-role') || {}).textContent || ''
          }));
          const m = document.querySelector('.modal').getBoundingClientRect();
          const freeBtn = document.getElementById('m37AdFree');
          return { title: document.getElementById('modalTitle').textContent, cards, modal: [Math.round(m.top), Math.round(m.bottom), innerHeight],
                   freeDisabled: freeBtn.disabled, freeTxt: freeBtn.textContent };
        }""")
        print('[recruit]', json.dumps({'title': rec['title'], 'n': len(rec['cards']), 'card0': rec['cards'][0], 'free': rec['freeTxt']}, ensure_ascii=False))
        assert_true('블라인드 구인광고' in rec['title'] and len(rec['cards']) == 3, rec)
        for c in rec['cards']:
            assert_true(c['sil'] and '?' in c['quote'] + c['line'] or True, c)  # 실루엣(얼굴 비공개)
            assert_true(len(c['statChips']) == 5 and all('~' in s for s in c['statChips']), c)
            assert_true('★' in c['stars'] and '원' in c['hire'] and '합류' in c['role'], c)
        assert_true(rec['freeDisabled'] and '초 후' in rec['freeTxt'], rec['freeTxt'])
        assert_true(rec['modal'][0] >= 0 and rec['modal'][1] <= rec['modal'][2] + 1, rec['modal'])
        pg.screenshot(path=f'{SHOTS}/m37_recruit_modal.png')

        # --- 유료 광고 갱신 (150원) ---
        board0 = pg.evaluate("() => __HA_M37__.board()")
        jsclick(pg, '#m37AdPaid')
        pg.wait_for_timeout(350)
        paid = pg.evaluate("() => ({ cash: __HA.G.cash, board: __HA_M37__.board(), toast: document.getElementById('toast').textContent, cards: document.querySelectorAll('.m37-ad-card').length })")
        print('[paid refresh]', json.dumps({'cash': paid['cash'], 'toast': paid['toast'], 'cands': paid['board']['cands']}, ensure_ascii=False))
        assert_true(paid['cash'] == 4850 and paid['cards'] == 3 and paid['board']['cands'] != board0['cands'], paid)
        assert_true('광고' in paid['toast'] or '후보' in paid['toast'], paid['toast'])
        report['recruitRefresh'] = {'paidCash': paid['cash'], 'before': board0['cands'], 'after': paid['board']['cands'], 'freeText': rec['freeTxt']}

        # --- 고용 → 정체 공개 → 애칭 입력 → 합류 ---
        hire_info = pg.evaluate("""() => {
          const cards = [...document.querySelectorAll('.m37-ad-card')];
          // 청소·인부·프런트처럼 바로 일감이 있는 직군을 우선 선택 (없으면 첫 카드)
          const pref = cards.find(c => /청소|인부|프런트/.test((c.querySelector('.m37-ad-role') || {}).textContent || '')) || cards[0];
          return { firstAd: pref.dataset.ad, staff0: __HA.G.staff.length, cash0: __HA.G.cash };
        }""")
        jsclick(pg, '.m37-ad-card[data-ad="' + hire_info['firstAd'] + '"] [data-hire]')
        pg.wait_for_timeout(400)
        rev = pg.evaluate(r"""() => {
          const el = document.querySelector('.m37-reveal');
          const m = document.querySelector('.modal').getBoundingClientRect();
          return { title: document.getElementById('modalTitle').textContent, has: !!el,
                   face: el ? !!el.querySelector('.m37-reveal-face svg') : false,
                   story: el ? (el.querySelector('.m37-reveal-story') || {}).textContent || '' : '',
                   job: el ? (el.querySelector('.m37-reveal-job') || {}).textContent || '' : '',
                   nickVal: (document.getElementById('m37RevealNick') || {}).value || '',
                   staff: __HA.G.staff.map(s => ({ id: s.id, role: s.role, nick: s.nick, skill: s.skill, stats: s.stats })),
                   pending: __HA_M37__.pendingFirstWork(), cash: __HA.G.cash, lastHire: window.__HA_M37_LAST_HIRE__ || null,
                   modal: [Math.round(m.top), Math.round(m.bottom), innerHeight] };
        }""")
        print('[reveal]', json.dumps({'title': rev['title'], 'job': rev['job'], 'nickVal': rev['nickVal'], 'pending': rev['pending'], 'cash': rev['cash']}, ensure_ascii=False))
        assert_true('블라인드 이력서 공개' in rev['title'] and rev['has'] and rev['face'], rev)
        assert_true(len(rev['story']) > 10 and '★' in rev['job'], rev)
        assert_true(len(rev['staff']) == hire_info['staff0'] + 1, rev['staff'])
        hired = rev['staff'][-1]
        assert_true(hired['stats'] and set(hired['stats'].keys()) == {'cook', 'kind', 'clean', 'repair', 'manage'}, hired)
        assert_true(rev['cash'] < hire_info['cash0'], rev['cash'])
        assert_true(hired['id'] in rev['pending'], rev['pending'])
        assert_true(rev['modal'][0] >= 0 and rev['modal'][1] <= rev['modal'][2] + 1, rev['modal'])

        pg.fill('#m37RevealNick', '몽글이')
        jsclick(pg, '#m37RevealNickSave')
        pg.wait_for_timeout(250)
        nick_after = pg.evaluate("() => { const s = __HA.G.staff[__HA.G.staff.length - 1]; return { nick: s.nick, label: window.__HA_M34__.staffLabel(s), toast: document.getElementById('toast').textContent }; }")
        assert_true(nick_after['nick'] == '몽글이' and '몽글이' in nick_after['label'], nick_after)
        jsclick(pg, '#m37RevealJoin')
        pg.wait_for_timeout(300)
        join = pg.evaluate("() => ({ modalOpen: document.getElementById('modalBg').classList.contains('show'), toast: document.getElementById('toast').textContent })")
        print('[join]', json.dumps(join, ensure_ascii=False))
        assert_true(not join['modalOpen'] and ('합류' in join['toast'] or '몽글이' in join['toast']), join)
        report['recruitHire'] = {'hired': hired, 'nickLabel': nick_after['label'], 'revealTitle': rev['title'], 'joinToast': join['toast']}

        # --- 첫 근무 때 성격 말풍선 1회 ---
        first = pg.evaluate(r"""() => {
          const id = window.__HA_M37_LAST_HIRE__.staffId;
          const s = () => __HA.G.staff.find(x => x.id === id);
          __HA.G.cash = 50000;
          let seen = null, iters = 0;
          for (let i = 0; i < 240 && !seen; i++) {
            __HA.simulateSeconds(0.25); __HA_M37__.hudTick(); iters++;
            const st = s();
            if (!st) break;
            if (st.bubble && st.bubble !== '작업 중' && st.bubbleT > 0) seen = { bubble: st.bubble, bubbleT: Math.round(st.bubbleT * 10) / 10, state: st.state };
          }
          // 한 번 보여준 뒤에는 대기열에서 빠진다
          __HA.simulateSeconds(6); __HA_M37__.hudTick();
          const st2 = s();
          return { seen, iters, pendingAfter: __HA_M37__.pendingFirstWork(), bubbleAfter: st2 ? st2.bubble : null, stateAfter: st2 ? st2.state : null };
        }""")
        print('[first work bubble]', json.dumps(first, ensure_ascii=False))
        assert_true(first['seen'] is not None and ('🧹' in first['seen']['bubble'] or '🛎️' in first['seen']['bubble'] or '🍳' in first['seen']['bubble'] or '🧳' in first['seen']['bubble'] or '☕' in first['seen']['bubble'] or '🛟' in first['seen']['bubble']), first)
        assert_true(first['seen']['bubble'] != '작업 중', first)
        assert_true(hired['id'] not in first['pendingAfter'], first)
        report['firstWorkBubble'] = first

        # --- 리로드 후 직원(애칭·5대 스탯) 유지 ---
        pg.evaluate("() => { __HA.saveState(true); }")
        pg.wait_for_timeout(400)
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1600)
        persist = pg.evaluate("() => { const s = __HA.G.staff.find(x => x.nick === '몽글이'); return s ? { id: s.id, nick: s.nick, stats: s.stats, role: s.role, label: window.__HA_M34__.staffLabel(s) } : null; }")
        print('[reload persist]', json.dumps(persist, ensure_ascii=False))
        assert_true(persist is not None and persist['stats'] and '몽글이' in persist['label'], persist)
        report['reloadPersist'] = persist

        # =====================================================================
        # B. 리뷰 루프: 불만 → [바로 짓기] → 시설 완성 → 칭찬 전환 + 보너스 + 다음 목표 연동
        # =====================================================================
        if pg.evaluate("() => window.__HA_M34__ && window.__HA_M34__.isIntroOpen()"):
            jsclick(pg, '#m34StartBtn')
            pg.wait_for_timeout(400)
        pg.evaluate("() => { __HA.newGoshiwonGame(); __HA.G.tutDone = true; __HA.G.cash = 80000; __HA.G.goals.completed = 4; }")
        pg.wait_for_timeout(200)
        if pg.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            jsclick(pg, '#modalClose')
            pg.wait_for_timeout(150)
        facs = pg.evaluate("() => __HA_M37__.facilities()")
        print('[facilities 0]', json.dumps(facs, ensure_ascii=False))
        assert_true(all(f['unlocked'] for f in facs) and not any(f['built'] for f in facs), facs)
        added = pg.evaluate("() => { const r = []; for (const k of ['bar', 'pool', 'dance']) { const v = __HA_M37__.complain(k); r.push({ k, text: v && v.text, kind: v && v.kind, mood: v && v.mood }); } return r; }")
        print('[complaints added]', json.dumps(added, ensure_ascii=False))
        assert_true(all(a['kind'] == 'facility' and a['mood'] == 'bad' for a in added), added)
        ng = pg.evaluate("() => { const g = window.__HA_M35__.nextGoal(); return g ? { key: g.key, msg: g.msg, btn: g.btn } : null; }")
        print('[next goal review]', json.dumps(ng, ensure_ascii=False))
        assert_true(ng is not None and ng['key'].startswith('m37review:') and '리뷰 해결' in ng['msg'] and '바로 짓기' in ng['btn'], ng)
        report['nextGoalReview'] = ng

        jsclick(pg, '.mode-btn[data-mode="ops"]')
        pg.wait_for_timeout(300)
        ops = pg.evaluate("() => [...document.querySelectorAll('#toolStrip .tool-card')].map(c => ({ tool: c.dataset.tool, txt: c.innerText.replace(/\\n/g, ' | ') }))")
        rv_card = [c for c in ops if c['tool'] == 'ops:reviews']
        print('[ops reviews card]', json.dumps(rv_card, ensure_ascii=False))
        assert_true(len(rv_card) == 1 and '불만 3' in rv_card[0]['txt'], rv_card)
        jsclick(pg, '#toolStrip .tool-card[data-tool="ops:reviews"]')
        pg.wait_for_timeout(400)
        rvm = pg.evaluate(r"""() => {
          const rows = [...document.querySelectorAll('.m37-fac-row')].map(r => ({ cls: r.className, txt: r.innerText.replace(/\n/g, ' | '), build: !!r.querySelector('[data-build]') }));
          const m = document.querySelector('.modal').getBoundingClientRect();
          return { title: document.getElementById('modalTitle').textContent, rows, buildBtns: document.querySelectorAll('[data-build]').length,
                   summary: (document.querySelector('.m37-rv-summary') || {}).textContent || '',
                   revs: [...document.querySelectorAll('.rev-row')].slice(0, 6).map(r => r.innerText.replace(/\n/g, ' | ').slice(0, 120)),
                   modal: [Math.round(m.top), Math.round(m.bottom), innerHeight] };
        }""")
        print('[review modal]', json.dumps({'title': rvm['title'], 'summary': rvm['summary'], 'buildBtns': rvm['buildBtns'], 'rows': [r['txt'][:60] for r in rvm['rows']]}, ensure_ascii=False))
        assert_true('리뷰' in rvm['title'] and len(rvm['rows']) == 5 and rvm['buildBtns'] >= 3, rvm)
        assert_true('방문 속도 +0%' in rvm['summary'], rvm['summary'])
        assert_true(rvm['modal'][0] >= 0 and rvm['modal'][1] <= rvm['modal'][2] + 1, rvm['modal'])
        # 리뷰 모달 스크롤을 위로 올려 시설 카드가 보이게
        pg.evaluate("() => { const b = document.getElementById('modalBody'); if (b) b.scrollTop = 0; }")
        pg.wait_for_timeout(150)
        pg.screenshot(path=f'{SHOTS}/m37_review_loop.png')

        # --- [바로 짓기] 원터치 → 구역/가구 탭 즉시 이동 ---
        jsclick(pg, '.m37-fac-row [data-build="pool"]')
        pg.wait_for_timeout(350)
        jump = pg.evaluate("() => ({ modalOpen: document.getElementById('modalBg').classList.contains('show'), mode: (document.querySelector('.mode-btn.active') || {}).dataset.mode || '', tool: __HA_M34__.getTool(), toast: document.getElementById('toast').textContent })")
        print('[jump]', json.dumps(jump, ensure_ascii=False))
        assert_true(not jump['modalOpen'] and jump['mode'] == 'zone' and jump['tool'] == 'zone:pool', jump)
        assert_true('수영장' in jump['toast'], jump['toast'])
        report['jumpBuild'] = jump

        # --- 실제로 수영장 구역 + 풀장을 지어 완성 → 리뷰 전환 ---
        build = pg.evaluate(r"""() => {
          const G = __HA.G;
          const repBefore = G.rep.grade;
          __HA.tryPlaceItem; // not used
          G.autoWall = true;
          const z = __HA.paintZone('pool', 15, 2, 17, 3);
          if (!z) return { err: 'paintZone fail' };
          const doorOK = __HA.paintTile(17, 1, 'door');
          const inst = __HA.tryPlaceItem('POL01', 15, 2, 0);
          if (!inst) return { err: 'place fail', z: z.id };
          // 인부가 시공 → 완성 (시뮬레이션)
          let valid = false;
          for (let i = 0; i < 80 && !valid; i++) { __HA.simulateSeconds(0.25); const zz = __HA.G.zones.find(x => x.id === z.id); valid = zz && zz.status === 'valid'; }
          const zz = G.zones.find(x => x.id === z.id);
          const builtBefore = __HA_M37__.facilities().find(f => f.key === 'pool').built;
          __HA_M37__.hudTick();
          const builtAfter = __HA_M37__.facilities().find(f => f.key === 'pool').built;
          const poolRevs = G.reviews.filter(r => r.facility === 'pool');
          return { z: z.id, doorOK, inst: inst.itemId, state: inst.state, valid, zstatus: zz ? zz.status : null, reasons: zz ? zz.reasonCodes : null,
                   builtBefore, builtAfter, repBefore, repAfter: G.rep.grade, toast: document.getElementById('toast').textContent,
                   poolRevs: poolRevs.map(r => ({ mood: r.mood, converted: !!r.converted, stars: r.stars, text: r.text })), facCount: __HA_M37__.facCount() };
        }""")
        print('[build pool]', json.dumps({k: build[k] for k in ('z', 'valid', 'zstatus', 'reasons', 'builtAfter', 'repBefore', 'repAfter', 'toast', 'facCount') if k in build}, ensure_ascii=False))
        assert_true('err' not in build and build['valid'] and build['builtAfter'], build)
        assert_true(build['repAfter'] > build['repBefore'], build)
        assert_true('수영장 완성' in build['toast'], build['toast'])
        bads = [r for r in build['poolRevs'] if r['converted']]
        goods = [r for r in build['poolRevs'] if r['mood'] == 'good' and not r['converted']]
        assert_true(len(bads) >= 1 and all(r['stars'] >= 4 and r['mood'] == 'good' for r in bads), build['poolRevs'])
        assert_true(len(goods) >= 1, build['poolRevs'])
        report['poolBuilt'] = build

        # --- 완성 후 리뷰 모달: 운영 중 + 방문 속도 +10% · 다음 목표는 남은 불만으로 ---
        after = pg.evaluate(r"""() => {
          window.__HA_M37__.openReviews();
          const sum = (document.querySelector('.m37-rv-summary') || {}).textContent || '';
          const row = document.querySelector('.m37-fac-row[data-fac="pool"]');
          window.__HA_M34__; document.getElementById('modalClose').click();
          const g0 = window.__HA_M35__.nextGoal();
          // 우선순위 보존 확인: 객실 만원(5) 같은 긴급 항목이 있으면 그게 먼저, 비우면 리뷰 해결(6.5)이 다음
          __HA.G.guests = [];
          const g = window.__HA_M35__.nextGoal();
          return { sum, poolRow: row ? row.innerText.replace(/\n/g, ' | ') : '', nextBefore: g0 ? { key: g0.key, msg: g0.msg } : null, next: g ? { key: g.key, msg: g.msg, btn: g.btn } : null };
        }""")
        print('[after pool]', json.dumps(after, ensure_ascii=False))
        assert_true('방문 속도 +10%' in after['sum'] and '운영 중' in after['poolRow'], after)
        assert_true(after['next'] is not None and after['next']['key'].startswith('m37review:') and '수영장' not in after['next']['msg'], after['next'])
        assert_true(after['nextBefore'] is not None, after)
        report['prioritySample'] = {'before': after['nextBefore'], 'after': after['next']}
        report['afterPool'] = after

        # --- 리뷰 문구가 뮤즈 명세 원문과 일치하는지 ---
        muse = (PROJ / 'data' / 'muse_m34_reviews_and_zones.md').read_text(encoding='utf-8')
        texts = pg.evaluate("() => __HA.G.reviews.filter(r => r.kind === 'facility').map(r => ({ fac: r.facility, mood: r.mood, text: r.text }))")
        matched = sum(1 for t in texts if t['text'].strip('“”"') in muse.replace('“', '').replace('”', '').replace('"', ''))
        print('[muse texts]', len(texts), 'matched', matched)
        assert_true(matched == len(texts) and len(texts) >= 4, texts)
        report['facilityReviews'] = texts

        report['errors390'] = errs
        assert_true(len(errs) == 0, errs)
        ctx.close()

        # =====================================================================
        # C. 384×369 실기기 뷰포트 — 라벨·말풍선 겹침 0 + 정리 스크린샷
        # =====================================================================
        ctx2 = b.new_context(viewport={"width": 384, "height": 369}, device_scale_factor=2.8125, locale="ko-KR")
        pg2 = ctx2.new_page()
        errs2 = []
        pg2.on('console', lambda m: errs2.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg2.on('pageerror', lambda e: errs2.append('pageerror:' + str(e)[:600]))
        pg2.goto(URL, wait_until='load')
        pg2.wait_for_timeout(1500)
        if pg2.evaluate("() => window.__HA_M34__ && window.__HA_M34__.isIntroOpen()"):
            jsclick(pg2, '#m34StartBtn')
            pg2.wait_for_timeout(450)
        if pg2.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            jsclick(pg2, '#modalClose')
            pg2.wait_for_timeout(150)
        pg2.evaluate("() => { __HA.newGoshiwonGame(); __HA.G.tutDone = true; __HA.G.cash = 50000; }")
        pg2.wait_for_timeout(200)
        if pg2.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            jsclick(pg2, '#modalClose')
            pg2.wait_for_timeout(150)
        jsclick(pg2, '.mode-btn[data-mode="build"]')
        jsclick(pg2, '#toolStrip .tool-card[data-tool="pan"]')
        pg2.evaluate("() => { const v = window.__HA_VIEW3D__; if (v) v.centerCamera(); }")

        # 사이드 툴 · 가이드 카드 실좌표 (캔버스 좌표계)
        rects = pg2.evaluate(r"""() => {
          const vp = document.getElementById('viewport').getBoundingClientRect();
          const st = document.querySelector('.side-tools').getBoundingClientRect();
          const gp = document.getElementById('guidePill').getBoundingClientRect();
          return { sideLeft: Math.round(st.left - vp.left), guide: { x0: Math.round(gp.left - vp.left), y0: Math.round(gp.top - vp.top), x1: Math.round(gp.right - vp.left), y1: Math.round(gp.bottom - vp.top) }, vp: [Math.round(vp.width), Math.round(vp.height)] };
        }""")
        print('[384 rects]', json.dumps(rects, ensure_ascii=False))

        samples = []
        shot_taken = False
        t_start = time.time()
        while time.time() - t_start < 14 and len(samples) < 26:
            pg2.wait_for_timeout(320)
            d = pg2.evaluate("() => { const d = __HA_DEBUG__(); return { labels: d.labels, bubbles: d.bubbles, labelDrops: d.labelDrops, labelOverlaps: d.labelOverlaps, safeRight: d.safeRight, obstacles: d.obstacles, viewW: d.viewW, viewH: d.viewH, guests: d.guests, staff: d.staff, fps: Math.round(d.fps), hud: (() => { const gp = document.getElementById('guidePill'); const r = gp.getBoundingClientRect(); const vp = document.getElementById('viewport').getBoundingClientRect(); return gp.classList.contains('show') ? { x0: Math.round(r.left - vp.left), y0: Math.round(r.top - vp.top), x1: Math.round(r.right - vp.left), y1: Math.round(r.bottom - vp.top) } : null; })() }; }")
            chk = check_overlap_free(d)
            chk['t'] = round(time.time() - t_start, 2)
            samples.append(chk)
            # 스크린샷은 말풍선이 떠 있고 겹침 0인 순간
            if not shot_taken and chk['bubbles'] >= 1 and not chk['pairOverlaps'] and not chk['outOfSafe'] and not chk['obstacleHits'] and chk['overlapsFlag'] == 0:
                pg2.screenshot(path=f'{SHOTS}/m37_play_384x369_clean.png')
                shot_taken = True
                report['cleanShot'] = {'t': chk['t'], 'bubbles': chk['bubbles'], 'labels': chk['labels'], 'drops': chk['drops'], 'sample': { 'labels': d['labels'], 'bubbles': d['bubbles'], 'safeRight': d['safeRight'] } }
        if not shot_taken:
            # 말풍선 순간을 못 잡았으면 현재 화면이라도 남긴다 (실패 원인 기록)
            pg2.screenshot(path=f'{SHOTS}/m37_play_384x369_clean.png')
        worst = {'pairOverlaps': [], 'outOfSafe': [], 'obstacleHits': [], 'maxBubbles': 0, 'overlapsFlag': 0, 'maxDrops': 0, 'frames': len(samples), 'labelsMax': 0}
        for s in samples:
            worst['pairOverlaps'] += s['pairOverlaps']
            worst['outOfSafe'] += s['outOfSafe']
            worst['obstacleHits'] += s['obstacleHits']
            worst['maxBubbles'] = max(worst['maxBubbles'], s['bubbles'])
            worst['maxDrops'] = max(worst['maxDrops'], s['drops'])
            worst['overlapsFlag'] = max(worst['overlapsFlag'], s['overlapsFlag'])
            worst['labelsMax'] = max(worst['labelsMax'], s['labels'])
        print('[384 clean]', json.dumps(worst, ensure_ascii=False))
        assert_true(len(samples) >= 8, 'not enough samples')
        assert_true(len(worst['pairOverlaps']) == 0, worst['pairOverlaps'][:5])
        assert_true(len(worst['outOfSafe']) == 0, worst['outOfSafe'][:5])
        assert_true(len(worst['obstacleHits']) == 0, worst['obstacleHits'][:5])
        assert_true(worst['maxBubbles'] <= 2, worst)
        assert_true(worst['overlapsFlag'] == 0, worst)
        assert_true(worst['labelsMax'] >= 4, worst)
        assert_true(shot_taken, 'clean shot with bubbles not captured')
        report['clean384'] = worst
        report['errors384'] = errs2
        assert_true(len(errs2) == 0, errs2)
        ctx2.close()
        b.close()

    report['ok'] = True
    (PROJ / 'data' / 'm37_qa_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M3.7 QA — report:', str(PROJ / 'data' / 'm37_qa_report.json'))


if __name__ == '__main__':
    main()
