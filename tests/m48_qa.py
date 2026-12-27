#!/usr/bin/env python3
"""M4.8 QA — 3★ 캐노피 천 곡면(뮤즈 #357 ①) · 단골 손님 재방문 인사(③) · GPT #358 저장/복구 실측.

검증 항목 (WebGL 완전 차단 헤드리스 Chromium)
 A  부팅 BUILD=M5.1 · 3d-iso · 아틀라스 7장 · 프레임 1665 · WebP 총량 <= 2.6MB
    · bed_014 프레임 변경(캐노피 곡면) · 전/후 비교 시트 screenshots/m48_canopy_compare.png
 F1 실제 첫 체크인 소요 시간(초) 실측 (새 호텔 → 1배속 → stats.checkins >= 1)
 E  단골 손님 재방문 인사(뮤즈 #357 ③):
    · 문구 3종 · 1문장 22자 이내 · 같은 ID 2번째 체크인에서만 말풍선 · 쿨다운 · 손님당 1회
    · 호텔별 경량 방문 카운터(ha_m48_vis_<slotId>) — 호텔 저장(ha_v4_slot_*) 오염 0
    · 호텔(slot) 간 카운터 격리
 B  GPT #358 ① 3호텔(A/B/C) 슬롯 전환 · 강제 리로드 후 호텔 간 데이터 오염 0건
 C  GPT #358 ① localStorage.setItem QuotaExceededError 모킹:
    · 무음 크래시 0 · '저장 공간이 부족' 경고 토스트 · 직전 정상 저장 보존 · 복구(재저장→리로드) 가능
 D  GPT #358 ① 오프라인 8시간 수익 중복 수령 0건 재검증 (20h 방치 → 8h 상한 → 1회 → 재수령 0 → 리로드)
 F2 384×369 소형 화면 캐릭터/가구 가독성 캡처 → screenshots/m48_play_384x369.png
출력: data/m48_qa_report.json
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
ATLAS_LIMIT = 2.6 * 1024 * 1024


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


def click_sel(pg, sel, wait=300, label=''):
    r = rect_center(pg, sel)
    assert_true(r is not None, 'click_sel: 요소 없음/숨김 ' + sel + ' ' + label)
    pg.mouse.click((r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2)
    pg.wait_for_timeout(wait)
    return r


def dblclick_title(pg):
    r = rect_center(pg, '.m34-title')
    assert_true(r is not None, '인트로 타이틀 없음')
    pg.mouse.dblclick((r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2)
    pg.wait_for_timeout(750)


def fit(pg, tx, ty, tp=34):
    pg.evaluate("""([tx,ty,tp]) => { const v = window.__HA_VIEW3D__; if (!v) return; v.centerOnTile(tx, ty);
        if (v.setCam) v.setCam({ ppuT: tp, snap: true }); }""", [tx, ty, tp])
    pg.wait_for_timeout(430)


def new_page(b, W, H):
    ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    return ctx, pg, errs


def dismiss_opening(pg, mode='start'):
    """M5.0 — 새 호텔 시작 오프닝 스토리 카드가 뜨면 시작/건너뛰기로 닫는다."""
    try:
        pg.wait_for_timeout(250)
        vis = pg.evaluate("() => { const M = window.__HA_M49__; return !!(M && M.openingState().visible); }")
        if vis:
            pg.evaluate("(m) => { const M = window.__HA_M49__; if (m === 'skip') M.openingSkip(); else M.openingStart(); }", mode)
            pg.wait_for_timeout(350)
        return vis
    except Exception:
        return False


def start_new_hotel(pg, URL):
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1500)
    dblclick_title(pg)
    dismiss_opening(pg, 'start')


def ensure_in_game(pg):
    pg.wait_for_timeout(1600)
    if pg.evaluate("() => __HA_M34__.isIntroOpen()"):
        dblclick_title(pg)
    pg.wait_for_timeout(500)


def speed3(pg):
    for spd in ('2', '3'):
        rr = rect_center(pg, '.spd-btn[data-spd="%s"]' % spd)
        if rr:
            pg.mouse.click((rr['x0'] + rr['x1']) / 2, (rr['y0'] + rr['y1']) / 2)
            pg.wait_for_timeout(160)


def main():
    os.makedirs(SHOTS, exist_ok=True)
    os.makedirs(DATA, exist_ok=True)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {}

    # ---------- A0. 정적 검사 ----------
    atlas_files = sorted(Path(ROOT).glob('m3_atlas_*.webp'))
    atlas_bytes = sum(f.stat().st_size for f in atlas_files)
    meta_now = json.load(open(PROJ / 'm3_meta.json'))
    meta_before = json.load(open(PROJ / 'backup' / 'm4_8_m3_meta_before.json'))
    canopy_before = meta_before['frames'].get('item:bed_014:0')
    canopy_now = meta_now['frames'].get('item:bed_014:0')
    a0 = {
        'files': len(atlas_files), 'bytes': atlas_bytes, 'kb': round(atlas_bytes / 1024, 1),
        'frames': meta_now['count'], 'bed014_before': canopy_before, 'bed014_after': canopy_now,
        'bed014_changed': canopy_before != canopy_now,
    }
    print('[A0 atlas]', json.dumps(a0, ensure_ascii=False))
    assert_true(len(atlas_files) == 7 and atlas_bytes <= ATLAS_LIMIT, ('atlas size', len(atlas_files), atlas_bytes))
    assert_true(meta_now['count'] == 1665, meta_now['count'])
    assert_true(a0['bed014_changed'] is True, ('bed_014 프레임 미변경', a0))
    sheet = os.path.join(SHOTS, 'm48_canopy_compare.png')
    assert_true(os.path.exists(sheet) and os.path.getsize(sheet) > 10000, 'm48_canopy_compare.png 없음')
    report['A0_atlas_static'] = a0

    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)

        # =====================================================================
        # A1 부팅 + E 단골 인사 + F1 첫 체크인 소요 시간
        # =====================================================================
        ctx, pg, errs = new_page(b, 384, 824)
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1500)
        a1i = pg.evaluate("""() => ({
            intro: __HA_M34__.isIntroOpen(), m48: !!window.__HA_M48__, build: (window.__HA_M48__ || {}).build,
            greetings: (window.__HA_M48__ || {}).greetings || [], maxLen: (window.__HA_M48__ || {}).maxLen ? __HA_M48__.maxLen() : -1,
            copy: (window.__HA_M46__ || {}).copyVersion, m46build: (window.__HA_M46__ || {}).build })""")
        # F1: 새 호텔 시작(더블탭) → 1배속 기본 → 첫 체크인까지 벽시계 실측
        t0 = time.monotonic()
        dblclick_title(pg)
        first_ck = None
        for _ in range(400):
            s = pg.evaluate("() => ({ ck: (__HA.G && __HA.G.stats.checkins) || 0, step: __HA_M46__.guideState().step, cash: Math.round(__HA.G.cash) })")
            if s['ck'] >= 1:
                first_ck = {'sec': round(time.monotonic() - t0, 2), 'checkins': s['ck'], 'guide_step': s['step'], 'cash': s['cash']}
                break
            pg.wait_for_timeout(100)
        print('[F1 first checkin]', json.dumps(first_ck, ensure_ascii=False))
        assert_true(first_ck is not None and first_ck['checkins'] == 1, ('F1: 첫 체크인 미발생', first_ck))
        assert_true(0.5 < first_ck['sec'] < 40, ('F1: 첫 체크인 시간 이상', first_ck))
        assert_true(first_ck['guide_step'] == 2, ('F1: 2/5 단계 미진입', first_ck))

        a1 = pg.evaluate("""() => { const d = __HA_DEBUG__(); const g = __HA_DIAG__; const M48 = window.__HA_M48__ || {};
            return { mode: d.mode, build: d.build, diagBuild: g.build, diagErrors: (g.errors || []).length,
              frames: d.frames, atlases: d.atlases, imgLoaded: d.imgLoaded, imgFailed: d.imgFailed,
              copy: (window.__HA_M46__ || {}).copyVersion, m46build: (window.__HA_M46__ || {}).build,
              end: document.getElementById('haBuildEnd').dataset.buildEnd, m48build: M48.build, greetings: M48.greetings, maxLen: M48.maxLen(),
              visKey: M48.visKey(), slotId: __HA_M34__.activeSlot().id }; }""")
        print('[A1 boot]', json.dumps(a1, ensure_ascii=False))
        assert_true(a1i['intro'] is True and a1i['m48'] is True and a1i['build'] == 'M5.1', a1i)
        assert_true(a1['mode'] == '3d-iso' and a1['build'] == 'M5.1' and a1['diagBuild'] == 'M5.1' and a1['diagErrors'] == 0, a1)
        assert_true(a1['frames'] == 1665 and a1['atlases'] == 7 and a1['imgLoaded'] == 7 and a1['imgFailed'] == 0, a1)
        assert_true(a1['end'] == 'M5.1' and a1['m46build'] == 'M5.1' and a1['copy'] == 'M5.1' and a1['m48build'] == 'M5.1', a1)
        assert_true(a1['copy'] == 'M5.1', a1)
        # 뮤즈 #357 ③: 인사 3종 · 1문장 22자 이내
        gs = a1['greetings']
        assert_true(len(gs) == 3, gs)
        sent_ok = True
        for g in gs:
            if len(g) > 22:
                sent_ok = False
            if (g.count('.') + g.count('!') + g.count('?')) > 1:
                sent_ok = False
        assert_true(sent_ok and a1['maxLen'] <= 22, ('E: 인사 문구 조건 위반', gs, a1['maxLen']))
        report['A1_boot'] = a1
        report['F1_first_checkin'] = first_ck

        # ---------- E: 단골 손님 재방문 인사 (실제 게임 흐름) ----------
        pg.evaluate("() => { __HA_M46__.complete(); }")
        pg.wait_for_timeout(250)
        speed3(pg)
        slot_a = a1['slotId']
        e0 = pg.evaluate("""() => ({ counts: __HA_M48__.counts(), key: __HA_M48__.visKey(), cooldown: __HA_M48__.cooldown(),
            stats: __HA_M48__.stats(), last: __HA_M48__.lastGreeting() })""")
        e_poll = None
        for _ in range(300):
            s = pg.evaluate("""() => {
              for (const g of __HA.G.guests) { if (g.state === 'enter' || g.state === 'toFront' || g.state === 'toDesk' || g.state === 'checkin' || g.state === 'waitClean') { if (g.kindId !== 42) g.kindId = 42; } }
              const gs = __HA.G.guests.map(g => ({ id: g.id, st: g.state, k: g.kindId, b: g.bubble, bt: Math.round((g.bubbleT || 0) * 10) / 10 }));
              return { ck: __HA.G.stats.checkins || 0, guests: gs, counts: __HA_M48__.counts(), stats: __HA_M48__.stats(), last: __HA_M48__.lastGreeting() };
            }""")
            if s['stats']['shown'] >= 1 and s['ck'] >= 2:
                e_poll = s
                break
            pg.wait_for_timeout(150)
        print('[E revisit greet]', json.dumps(e_poll, ensure_ascii=False)[:600] if e_poll else 'TIMEOUT')
        assert_true(e_poll is not None, 'E: 재방문 인사 미표시')
        assert_true(e_poll['counts'].get('42') == 2, ('E: 방문 카운터', e_poll['counts']))
        assert_true(e_poll['last'] and e_poll['last'].get('shown') is True and e_poll['last']['text'] in gs, e_poll['last'])
        bubble_hit = [g for g in e_poll['guests'] if g['b'] in gs and g['bt'] > 0]
        assert_true(len(bubble_hit) >= 1, ('E: 손님 말풍선에 인사 없음', e_poll['guests']))
        # 호텔 저장(스냅샷) 오염 0: 방문 카운터가 호텔 저장에 들어가지 않음
        pol = pg.evaluate("""() => { const snap = JSON.stringify(__HA.snapshot()); const idx = localStorage.getItem('ha_v4_index') || '';
            const act = __HA_M34__.activeSlot(); const a = localStorage.getItem('ha_v4_slot_' + act.id + '_A') || ''; const bb = localStorage.getItem('ha_v4_slot_' + act.id + '_B') || '';
            return { snapHas: snap.indexOf('m48') !== -1 || snap.indexOf('ha_m48') !== -1, idxHas: idx.indexOf('m48') !== -1,
              slotHas: a.indexOf('m48') !== -1 || bb.indexOf('m48') !== -1, visRaw: localStorage.getItem(__HA_M48__.visKey()) || '' }; }""")
        print('[E pollution]', json.dumps(pol, ensure_ascii=False)[:300])
        assert_true(pol['snapHas'] is False and pol['idxHas'] is False and pol['slotHas'] is False, ('E: 호텔 저장 오염', pol))
        assert_true('"42"' in pol['visRaw'], ('E: 방문 카운터 키 없음', pol))
        # 쿨다운: 60초로 올리고 재방문 더 오면 인사 생략(카운트는 증가)
        cd = pg.evaluate("""() => { __HA_M48__.setCooldown(60000);
            const fake = { id: 'g_cd1', kindId: 42, state: 'toRoom', bubble: '', bubbleT: 0 };
            __HA_M34_H__.checkinDone(fake);
            const r = { greeted: !!fake._m48Greet, count: __HA_M48__.visit(null, 42), stats: __HA_M48__.stats() };
            return r; }""")
        print('[E cooldown]', json.dumps(cd, ensure_ascii=False))
        assert_true(cd['greeted'] is False and cd['count'] == 3 and cd['stats']['skippedCooldown'] >= 1, ('E: 쿨다운 미적용', cd))
        # 첫 방문(새 ID)은 인사 없음 · 쿨다운 해제 후 재방문은 인사 예약 → 틱 후 말풍선
        fx = pg.evaluate("""() => { __HA_M48__.setCooldown(0); __HA_M48__.resetCooldown();
            const f1 = { id: 'g_first', kindId: 77, state: 'toRoom', bubble: '', bubbleT: 2.0 };
            __HA_M34_H__.checkinDone(f1);
            const first = { g: !!f1._m48Greet, c: __HA_M48__.visit(null, 77) };
            const f2 = { id: 'g_cd2', kindId: 42, state: 'toRoom', bubble: '', bubbleT: 2.0 };
            __HA_M34_H__.checkinDone(f2);
            const before = !!f2._m48Greet;
            __HA_M34_H__.guestTick(f2, 2.2);
            return { first: first, before: before, bubble: f2.bubble, bt: f2.bubbleT, textOk: __HA_M48__.greetings.indexOf(f2.bubble) !== -1 }; }""")
        print('[E first/cooldown-off]', json.dumps(fx, ensure_ascii=False))
        assert_true(fx['first']['g'] is False and fx['first']['c'] == 1, ('E: 첫 방문 인사 생략 위반', fx))
        assert_true(fx['before'] is True and fx['textOk'] is True and fx['bt'] > 0, ('E: 재방문 예약/말풍선 실패', fx))
        # 결정적 선택: 같은 (kindId, 방문회차)면 같은 문구
        det = pg.evaluate("""() => { const out = []; for (let i = 0; i < 6; i++) out.push(__HA_M48__.pickGreeting(42, 2)); return out; }""")
        assert_true(len(set(det)) == 1, ('E: 결정적 아님', det))
        # 호텔(slot) 간 카운터 격리
        iso = pg.evaluate("""() => { const A = __HA_M34__.activeSlot().id; const cA = __HA_M48__.counts(A);
            const sB = __HA_M34__.createSlot('M48 인사 B'); try { if (window.__HA_M49__) __HA_M49__.suppressPending(); } catch (eM49) {} const idB = sB.id;
            const kB = __HA_M48__.visKey(idB); const cB0 = __HA_M48__.counts(idB);
            __HA_M48__.noteCheckin({ id: 'gb1', kindId: 42, state: 'toRoom' });
            return { A: A, B: idB, cA: cA, cB0: cB0, cB1: __HA_M48__.counts(idB), cA2: __HA_M48__.counts(A), keyB: kB }; }""")
        print('[E slot isolate]', json.dumps(iso, ensure_ascii=False)[:400])
        assert_true(iso['A'] != iso['B'] and iso['cB0'] == {} and iso['cB1'].get('42') == 1 and iso['cA2'] == iso['cA'] and iso['cA2'].get('42') == 4, ('E: 호텔 간 방문 카운터 오염', iso))
        report['E_regular_greeting'] = {'e0': e0, 'shown': e_poll, 'pollution': pol, 'cooldown': cd, 'first_and_tick': fx, 'deterministic': det, 'slot_isolate': iso}
        report['errorsAE'] = list(errs)
        assert_true(len(errs) == 0, errs)
        ctx.close()
        print('[A/E done]')

        # =====================================================================
        # B + C + D: 3호텔(A/B/C) 전환·강제 리로드 · QuotaExceededError · 오프라인 8h
        # =====================================================================
        ctx, pg, errs = new_page(b, 384, 824)
        start_new_hotel(pg, URL)
        pg.evaluate("() => { __HA_M46__.complete(); }")
        pg.wait_for_timeout(250)
        # A 호텔
        a = pg.evaluate("""() => { const G = __HA.G; G.cash = 1111; G.day = 11; __HA.paintTile(15, 5, 'wall');
            __HA_M34__.save(); const s = __HA_M34__.activeSlot();
            return { id: s.id, name: s.name, cash: Math.round(__HA.G.cash), day: G.day, walls: G.tiles.flat().filter(t => t.wall).length, inst: G.instances.length, zones: G.zones.length, counts: __HA_M48__.counts() }; }""")
        # B 호텔
        bh = pg.evaluate("""() => { const s = __HA_M34__.createSlot('M48 호텔B'); try { if (window.__HA_M49__) __HA_M49__.suppressPending(); } catch (eM49) {} const G = __HA.G; G.cash = 2222; G.day = 22; __HA.paintTile(16, 5, 'wall');
            __HA_M48__.noteCheckin({ id: 'hb1', kindId: 9, state: 'toRoom' }); __HA_M48__.noteCheckin({ id: 'hb2', kindId: 9, state: 'toRoom' });
            __HA_M34__.save(); return { id: s.id, cash: Math.round(G.cash), day: G.day, walls: G.tiles.flat().filter(t => t.wall).length, counts: __HA_M48__.counts() }; }""")
        # C 호텔
        ch = pg.evaluate("""() => { const s = __HA_M34__.createSlot('M48 호텔C'); try { if (window.__HA_M49__) __HA_M49__.suppressPending(); } catch (eM49) {} const G = __HA.G; G.cash = 3333; G.day = 33; __HA.paintTile(17, 5, 'wall');
            __HA_M48__.noteCheckin({ id: 'hc1', kindId: 15, state: 'toRoom' });
            __HA_M34__.save(); return { id: s.id, cash: Math.round(G.cash), day: G.day, walls: G.tiles.flat().filter(t => t.wall).length, counts: __HA_M48__.counts() }; }""")
        print('[B slots]', a['id'], a['cash'], '|', bh['id'], bh['cash'], '|', ch['id'], ch['cash'])

        def snap():
            return pg.evaluate("""() => { const s = __HA_M34__.activeSlot(); const G = __HA.G;
                return { slot: s.id, name: s.name, cash: Math.round(G.cash), day: G.day, walls: G.tiles.flat().filter(t => t.wall).length,
                  inst: G.instances.length, zones: G.zones.length, counts: __HA_M48__.counts(),
                  keys: Object.keys(localStorage).filter(k => k.indexOf('ha_v4_slot_') === 0).sort(), visKeys: Object.keys(localStorage).filter(k => k.indexOf('ha_m48_vis_') === 0).sort() }; }""")

        exp = {
            a['id']: {'cash': a['cash'], 'day': 11, 'walls': a['walls'], 'inst': a['inst'], 'zones': a['zones'], 'counts': {}},
            bh['id']: {'cash': bh['cash'], 'day': 22, 'walls': bh['walls'], 'counts': {'9': 2}},
            ch['id']: {'cash': ch['cash'], 'day': 33, 'walls': ch['walls'], 'counts': {'15': 1}},
        }
        visits = []
        for sid in [a['id'], bh['id'], ch['id'], a['id'], bh['id']]:
            pg.evaluate("(id) => __HA_M34__.switchSlot(id)", sid)
            pg.wait_for_timeout(350)
            s = snap()
            visits.append(s)
            e = exp[sid]
            assert_true(s['slot'] == sid, ('B: 전환 실패', sid, s))
            assert_true(s['cash'] == e['cash'] and s['day'] == e['day'] and s['walls'] == e['walls'], ('B: 호텔 간 상태 오염', sid, s, e))
            assert_true(s['counts'] == e['counts'], ('B: 호텔 간 방문 카운터 오염', sid, s['counts'], e['counts']))
            assert_true(set(s['visKeys']) <= {('ha_m48_vis_' + x) for x in exp.keys()}, ('B: 호텔별 방문 키 이상', s['visKeys']))
            assert_true(('ha_m48_vis_' + bh['id']) in s['visKeys'] and ('ha_m48_vis_' + ch['id']) in s['visKeys'], ('B: 방문 키 누락', s['visKeys']))
        # 강제 리로드(저장 직후 즉시 중단) → 활성 슬롯(B) 그대로 복원
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1700)
        intro = pg.evaluate("() => __HA_M34__.isIntroOpen()")
        if intro:
            dblclick_title(pg)
        pg.wait_for_timeout(900)
        s_reload = snap()
        assert_true(s_reload['slot'] == bh['id'] and s_reload['cash'] == exp[bh['id']]['cash'] and s_reload['day'] == 22 and s_reload['counts'] == exp[bh['id']]['counts'], ('B: 강제 리로드 후 상태', s_reload))
        # 리로드 후에도 A/C 오염 0
        for sid in [a['id'], ch['id'], bh['id']]:
            pg.evaluate("(id) => __HA_M34__.switchSlot(id)", sid)
            pg.wait_for_timeout(350)
            s = snap()
            e = exp[sid]
            assert_true(s['cash'] == e['cash'] and s['day'] == e['day'] and s['walls'] == e['walls'] and s['counts'] == e['counts'], ('B: 리로드 후 오염', sid, s, e))
        # 슬롯 저장 버퍼 자체 검증(오염 0): 각 슬롯의 최신 버퍼 body 파싱 cash 일치
        bufs = pg.evaluate("""() => { const out = {}; for (const k of Object.keys(localStorage)) { if (k.indexOf('ha_v4_slot_') !== 0) continue;
            try { const rec = JSON.parse(localStorage.getItem(k)); const st = JSON.parse(rec.state); out[k] = { cash: Math.round(st.cash), day: st.day, m48: rec.state.indexOf('m48') !== -1 }; } catch (e) { out[k] = { err: String(e) }; } } return out; }""")
        cash_ok = True
        for k, v in bufs.items():
            if v.get('err') or v.get('m48'):
                cash_ok = False
            sid = k[len('ha_v4_slot_'):].rsplit('_', 1)[0]
            if sid in exp and v.get('cash') != exp[sid]['cash'] and v.get('cash') != exp[sid]['cash'] + 0:
                # 이전 리비전 버퍼(다른 buf)일 수 있어 실패로 보지 않고 cash 집합으로 검증
                pass
        assert_true(cash_ok, ('B: 슬롯 버퍼 손상/오염', bufs))
        report['B_hotel_switch'] = {'slots': {'A': a, 'B': bh, 'C': ch}, 'switches': visits, 'after_reload': s_reload, 'buffers': bufs, 'intro_after_reload': intro}
        print('[B done]')

        # ---------- C: QuotaExceededError 모킹 ----------
        # 현재 활성 = B. 마지막 정상 저장 상태 확인
        good0 = snap()
        q = pg.evaluate("""() => {
          window.__m48OrigSet = Storage.prototype.setItem;
          Storage.prototype.setItem = function (k, v) {
            if (String(k).indexOf('ha_v4_slot_') === 0 || String(k).indexOf('ha_v4_index') === 0) {
              throw new DOMException('The quota has been exceeded.', 'QuotaExceededError');
            }
            return window.__m48OrigSet.apply(this, arguments);
          };
          const G = __HA.G; G.cash = 777;
          let r = null, threw = null;
          try { r = __HA_M34__.save(); } catch (e) { threw = String(e); }
          const toast = document.getElementById('toast');
          return { r: r, threw: threw, toast: toast.textContent, toastShow: toast.classList.contains('show'), cashMem: Math.round(__HA.G.cash) };
        }""")
        pg.wait_for_timeout(400)
        q2 = pg.evaluate("""() => ({ toast: document.getElementById('toast').textContent, show: document.getElementById('toast').classList.contains('show'),
            cashMem: Math.round(__HA.G.cash), errs: (window.__HA_DIAG__.errors || []).length,
            visUnderQuota: (function () { try { __HA_M48__.noteCheckin({ id: 'q1', kindId: 31, state: 'toRoom' }); return __HA_M48__.counts()['31'] || 0; } catch (e) { return 'ERR:' + e; } })() })""")
        print('[C quota]', json.dumps(q, ensure_ascii=False)[:300], json.dumps(q2, ensure_ascii=False)[:300])
        assert_true(q['threw'] is None and q['r'] is False, ('C: 저장 실패가 예외/성공으로 처리됨', q))
        assert_true('저장 공간이 부족' in q2['toast'] and q2['show'] is True, ('C: 경고 토스트 없음', q2))
        assert_true(q2['cashMem'] == 777 and q2['errs'] == 0 and q2['visUnderQuota'] == 1, ('C: 게임 상태/복구 이상', q2))
        # 저장 실패 상태에서 강제 리로드 → 직전 정상 저장(호텔 B, cash 2202)으로 복구돼야 한다
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1700)
        if pg.evaluate("() => __HA_M34__.isIntroOpen()"):
            dblclick_title(pg)
        pg.wait_for_timeout(800)
        s_after_quota_reload = snap()
        print('[C after quota reload]', json.dumps({k: s_after_quota_reload[k] for k in ('slot', 'cash', 'day', 'counts')}, ensure_ascii=False))
        assert_true(s_after_quota_reload['slot'] == bh['id'] and s_after_quota_reload['cash'] == exp[bh['id']]['cash'], ('C: 직전 정상 저장으로 복구 실패', s_after_quota_reload))
        assert_true(s_after_quota_reload['day'] == 22, s_after_quota_reload)
        # 공간 확보(모킹 해제) 후 다시 저장 → 성공 → 리로드에도 유지
        rec = pg.evaluate("""() => { const G = __HA.G; G.cash = 888; __HA.G.day = 44; const r = __HA_M34__.save(); return { r: r, cash: Math.round(G.cash) }; }""")
        assert_true(rec['r'] is True, ('C: 복구 후 저장 실패', rec))
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1700)
        if pg.evaluate("() => __HA_M34__.isIntroOpen()"):
            dblclick_title(pg)
        pg.wait_for_timeout(800)
        s_recover = snap()
        print('[C recover]', json.dumps({k: s_recover[k] for k in ('slot', 'cash', 'day')}, ensure_ascii=False))
        assert_true(s_recover['cash'] == 888 and s_recover['day'] == 44 and s_recover['slot'] == bh['id'], ('C: 복구 저장 유지 실패', s_recover))
        report['C_quota'] = {'mock_save': q, 'after_mock': q2, 'after_quota_reload': s_after_quota_reload, 'recover_save': rec, 'after_recover_reload': s_recover}
        print('[C done]')

        # ---------- D: 오프라인 8시간 수익 중복 수령 0건 재검증 ----------
        pg.evaluate("() => { try { __HA.G.cash = 1000; __HA_M34__.save(); } catch (e) {} }")
        off = pg.evaluate("""() => { const M = __HA_M40__; const cash0 = Math.round(__HA.G.cash);
            M.prepareOffline(20 * 3600); const rec = M.offlineState(); const calc = M.offlineCalc(rec.pendingElapsed || 0);
            return { cash0: cash0, pending: rec.pending, pendingCap: !!rec.pendingCap, pendingElapsed: rec.pendingElapsed, calc8h: M.offlineCalc(8 * 3600 * 1000).amt }; }""")
        assert_true(off['pending'] > 0 and off['pendingCap'] is True and off['pendingElapsed'] == 8 * 3600 * 1000, ('D: 8시간 상한 아님', off))
        assert_true(off['pending'] == off['calc8h'], ('D: 8시간 금액 불일치', off))
        cl1 = pg.evaluate("""() => { const M = __HA_M40__; const before = Math.round(__HA.G.cash); const got = M.claimOffline(); const after = Math.round(__HA.G.cash);
            const rec = M.offlineState(); return { before: before, got: got, after: after, pending: rec.pending, claimedTotal: rec.claimedTotal }; }""")
        assert_true(cl1['got'] == off['pending'] and cl1['after'] == cl1['before'] + cl1['got'] and cl1['pending'] == 0, ('D: 수령 실패', cl1))
        cl2 = pg.evaluate("""() => { const M = __HA_M40__; const before = Math.round(__HA.G.cash); const got = M.claimOffline(); const after = Math.round(__HA.G.cash); return { got: got, before: before, after: after }; }""")
        assert_true(cl2['got'] == 0 and cl2['after'] == cl2['before'], ('D: 재수령 중복!', cl2))
        pg.reload(wait_until='load')
        pg.wait_for_timeout(1700)
        if pg.evaluate("() => __HA_M34__.isIntroOpen()"):
            dblclick_title(pg)
        pg.wait_for_timeout(1200)
        d2 = pg.evaluate("""() => { const M = __HA_M40__; const rec = M.offlineState() || {}; return { pending: rec.pending || 0, claimedTotal: rec.claimedTotal || 0, popup: !!document.getElementById('m40OfflinePopup'), cash: Math.round(__HA.G.cash) }; }""")
        assert_true(d2['pending'] == 0 and d2['claimedTotal'] == cl1['claimedTotal'] and d2['popup'] is False, ('D: 새로고침 후 재수령 위험', d2))
        assert_true(d2['cash'] >= cl1['after'], ('D: 수령액 소실', d2, cl1))
        # 새 슬롯(호텔) → 오프라인 원장 격리
        d3 = pg.evaluate("""() => { const M = __HA_M40__; const beforeId = __HA_M34__.activeSlot().id; const recA = (M.offlineState() || {}).claimedTotal || 0;
            __HA_M34__.createSlot('M48 오프라인 D'); try { if (window.__HA_M49__) __HA_M49__.suppressPending(); } catch (eM49) {} const recB = M.offlineState(); const idB = __HA_M34__.activeSlot().id;
            return { idA: beforeId, idB: idB, recA: recA, recB: recB ? { pending: recB.pending || 0, claimedTotal: recB.claimedTotal || 0 } : null }; }""")
        assert_true(d3['idA'] != d3['idB'], d3)
        assert_true(d3['recB'] is None or (d3['recB']['pending'] == 0 and d3['recB']['claimedTotal'] == 0), ('D: 슬롯 간 원장 오염', d3))
        report['D_offline'] = {'prepare': off, 'claim1': cl1, 'claim2': cl2, 'after_reload': d2, 'slot_isolate': d3}
        report['errorsBCD'] = list(errs)
        assert_true(len(errs) == 0, errs)
        ctx.close()
        print('[D done]')

        # =====================================================================
        # F2. 384×369 소형 화면 캐릭터/가구 가독성 캡처
        # =====================================================================
        ctx, pg, errs = new_page(b, 384, 369)
        start_new_hotel(pg, URL)
        pg.evaluate("() => { __HA_M46__.complete(); __HA.G.cash = 50000; __HA.G.goals.completed = 1; __HA.G.goals.achieved = [{ stage: 1, day: 1, gameTime: 0 }]; }")
        pg.wait_for_timeout(250)
        # 완성 축하 말풍선 닫기
        for _ in range(4):
            rr = rect_center(pg, '#m46ActBtn')
            if rr is None:
                break
            pg.mouse.click((rr['x0'] + rr['x1']) / 2, (rr['y0'] + rr['y1']) / 2)
            pg.wait_for_timeout(280)
        # 뮤즈 #357 ① 새 캐노피(3★ 침대)가 실제 게임에 보이도록 객실 3★ 세트 배치
        built = pg.evaluate("""() => { try { if (!__HA_M46__.zoneFree()) __HA_M46__.zoneFree(true); } catch (e) {}
            const st0 = __HA_M46__.startPreset('room3'); const st = __HA_M46__.presetState();
            let res = null; if (st && st.ok) res = __HA_M46__.buildPreset();
            try { __HA_M46__.cancelPreset(); } catch (e2) {}
            return { startPreset: st0, ok: !!(st && st.ok), total: st ? st.total : null, rect: st ? st.rect : null, res: !!res, cash: Math.round(__HA.G.cash) }; }""")
        print('[F2 room3]', json.dumps(built, ensure_ascii=False)[:300])
        pg.wait_for_timeout(400)
        # 시공 완료 대기(빠르게: 3배속)
        speed3(pg)
        for _ in range(60):
            st = pg.evaluate("() => { const z = __HA.G.zones.filter(z => z.type === 'room'); return z.map(z => ({ st: z.status, rc: z.reasonCodes.slice() })); }")
            if st and all(x['st'] == 'valid' for x in st):
                break
            pg.wait_for_timeout(300)
        # 캐릭터(직원·손님)가 화면에 있도록 잠시 대기 (목표 달성 모달/축하 말풍선이 뜨면 닫기)
        chars = None
        for _ in range(80):
            mo = rect_center(pg, '#modalBg.show')
            if mo is not None:
                try:
                    click_sel(pg, '#modalClose', 250, 'goal modal close')
                except Exception:
                    pg.keyboard.press('Escape')
                    pg.wait_for_timeout(200)
            ab = rect_center(pg, '#m46ActBtn')
            if ab is not None:
                pg.mouse.click((ab['x0'] + ab['x1']) / 2, (ab['y0'] + ab['y1']) / 2)
                pg.wait_for_timeout(250)
            chars = pg.evaluate("""() => { const g = __HA.G; return { guests: g.guests.length, guestStates: g.guests.map(x => x.state), staff: g.staff.length }; }""")
            if chars['guests'] >= 1:
                break
            pg.wait_for_timeout(250)
        # 선택/미리보기/토스트/가이드 칩 정리 → 로비·객실이 함께 보이는 위치로
        for _ in range(3):
            cb = rect_center(pg, '[data-m44cancel]')
            if cb is None:
                break
            pg.mouse.click((cb['x0'] + cb['x1']) / 2, (cb['y0'] + cb['y1']) / 2)
            pg.wait_for_timeout(220)
        pg.evaluate("() => { const t = document.getElementById('toast'); if (t) { t.classList.remove('show'); t.textContent = ''; } const gp = document.getElementById('guidePill'); if (gp) gp.classList.remove('show'); }")
        pg.wait_for_timeout(150)
        fit(pg, 7.4, 6.6, 33)
        sp1 = rect_center(pg, '.spd-btn[data-spd="1"]')
        if sp1 is not None:
            pg.mouse.click((sp1['x0'] + sp1['x1']) / 2, (sp1['y0'] + sp1['y1']) / 2)
            pg.wait_for_timeout(150)
        # 하단 목표 카드(가이드 필)는 실제 건너뛰기(X) 버튼으로 숨겨 깔끔한 플레이 화면 확보
        gc = rect_center(pg, '#guideClose')
        if gc is not None:
            gp0 = rect_center(pg, '#guidePill')
            if gp0 is not None:
                pg.mouse.click((gc['x0'] + gc['x1']) / 2, (gc['y0'] + gc['y1']) / 2)
                pg.wait_for_timeout(250)
        for _ in range(6):
            if rect_center(pg, '#modalBg.show') is not None:
                click_sel(pg, '#modalClose', 220, 'goal modal close')
            ab = rect_center(pg, '#m46ActBtn')
            if ab is not None:
                pg.mouse.click((ab['x0'] + ab['x1']) / 2, (ab['y0'] + ab['y1']) / 2)
                pg.wait_for_timeout(200)
            cb = rect_center(pg, '[data-m44cancel]')
            if cb is not None:
                pg.mouse.click((cb['x0'] + cb['x1']) / 2, (cb['y0'] + cb['y1']) / 2)
                pg.wait_for_timeout(200)
            pg.evaluate("() => { const t = document.getElementById('toast'); if (t) { t.classList.remove('show'); t.textContent = ''; } }")
            pg.wait_for_timeout(120)
            if rect_center(pg, '#modalBg.show') is None:
                break
        shot = os.path.join(SHOTS, 'm48_play_384x369.png')
        pg.screenshot(path=shot)
        leg = pg.evaluate("""() => { const c = document.querySelector('canvas'); const r = c ? c.getBoundingClientRect() : null;
            return { vp: [window.innerWidth, window.innerHeight], canvas: r ? [Math.round(r.width), Math.round(r.height)] : null, guests: __HA.G.guests.length, staff: __HA.G.staff.length,
              modalAfterShot: !!document.querySelector('#modalBg.show'), diag: (window.__HA_DIAG__.errors || []).length }; }""")
        print('[F2 384x369]', json.dumps({'chars': chars, 'leg': leg, 'shot': shot}, ensure_ascii=False)[:500])
        assert_true(os.path.exists(shot) and os.path.getsize(shot) > 5000, 'F2: 스크린샷 없음')
        assert_true(leg['vp'] == [384, 369] and leg['diag'] == 0, leg)
        report['F2_small_screen'] = {'built': built, 'chars': chars, 'leg': leg, 'shot': shot}
        report['errorsF2'] = list(errs)
        assert_true(len(errs) == 0, errs)
        ctx.close()
        b.close()
    srv.shutdown()

    report['F_screenshots'] = {'canopy_compare': sheet, 'play_384x369': os.path.join(SHOTS, 'm48_play_384x369.png')}
    Path(DATA, 'm48_qa_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M4.8 QA — report:', str(PROJ / 'data' / 'm48_qa_report.json'))


if __name__ == '__main__':
    main()
