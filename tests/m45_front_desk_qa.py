#!/usr/bin/env python3
"""M4.5 프런트 직원 데스크 자동 상주 + 레벨 상한 확장/레벨업 스탯 + 로비 BGM QA.

검증 항목 (WebGL 완전 차단 헤드리스 Chromium)
 A1  부팅 BUILD=M4.5 · __HA_M45__ API · haBgm 요소(loop) · 콘솔/페이지 오류 0
 A2  새 고시원 스타터: 프런트 직원이 LOB01 인접(데스크 직원석 (8,12))에 스폰 · 입구 앞 (7,13)/(7,14) 방치 아님
 A3  입구 앞 (7,13)으로 옮겨 놓아도 다음 틱부터 데스크로 길찾기 이동 → 도착 · 손님 방향(+y, dir 0) 바라봄
 A4  데스크 뒤가 열린 배치(자유 배치·rot 0 / rot 1)에서는 rot 방향의 '반대편(데스크 뒤)' 타일로 이동 · 스크린샷
 A5  레벨 상한 9→99: xp360 → Lv.10 · Lv.10→11 상승 시 주력 +2/나머지 +1 · syncLevelStats 중복 적용 0
 A6  호텔 로비 BGM: loop · 볼륨 0.28~0.35 · 첫 터치 재생 · 음소거 ON/OFF · 백그라운드 일시정지/복귀
 B   동명님 실제 저장값 45키(4일차 활성 슬롯 f292290f…): 1회 소급(Lv.20 프런트 kind 57→95 등) · 두 리셉션 데스크 상주 · 저장값 보존 · 스크린샷
스크린샷: screenshots/m45_front_desk.png (실제 저장값 — 프런트 2명이 데스크에 상주) ·
          screenshots/m45_front_desk_behind.png (데스크 뒤 직원석에서 손님 방향 응대)
출력: data/m45_front_desk_report.json
"""
import os
import sys
import re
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


def jsclick(pg, sel):
    pg.evaluate("(s) => { const e = document.querySelector(s); if (e) e.click(); }", sel)


def assert_true(cond, msg):
    if not cond:
        raise AssertionError(msg)


def enter_play(pg):
    if pg.evaluate("() => window.__HA_M34__ && window.__HA_M34__.isIntroOpen()"):
        jsclick(pg, '#m34StartBtn')
        pg.wait_for_timeout(500)
    for sel in ('#m40OffLater', '#modalClose'):
        if pg.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            jsclick(pg, sel)
            pg.wait_for_timeout(200)


def fit(pg, tx, ty, tp=44):
    pg.evaluate(
        "([tx,ty,tp]) => { const v = window.__HA_VIEW3D__; if (!v) return; v.setCam({ ppuT: tp, snap: true }); v.centerOnTile(tx, ty); }",
        [tx, ty, tp])
    pg.wait_for_timeout(420)


def wait_rec_desk(pg, target=None, timeout=6000):
    pg.wait_for_function(
        """(t) => { const r = __HA_M45__.reception(); if (!r.length) return false;
                   return r.every(x => x.atDesk === true && (!t || (x.target && x.target[0] === t[0] && x.target[1] === t[1]))); }""",
        arg=target, timeout=timeout)
    pg.wait_for_timeout(650)


RESET_GOSHI = """
(opt) => {
  opt = opt || {};
  __HA.newGoshiwonGame(); const G = __HA.G; G.tutDone = true; G.cash = opt.cash || 3000;
  G.goals.completed = opt.goals || 0; G.m38ui = { previewed: true };
  __HA.refreshZones(); __HA_M41__.bootSnapshot(); __HA_M41__.resetToast();
  window.__HA_M40__.setEasy(opt.easy !== false);
  if (opt.easy === false) { const b = document.querySelector('.mode-btn[data-mode="build"]'); if (b) b.click(); }
  try { __HA_M44__.sync(); } catch (e) {}
  return { cash: G.cash, easy: window.__HA_M40__.isEasy(), stage: __HA.cityStage() };
}"""


def main():
    os.makedirs(SHOTS, exist_ok=True)
    os.makedirs(DATA, exist_ok=True)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {}

    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)

        # =====================================================================
        # A. 기능 검증 (384×824)
        # =====================================================================
        ctx = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1600)
        enter_play(pg)

        # ---------- A1 부팅 · API · BGM 요소 ----------
        a1 = pg.evaluate("""() => { const d = __HA_DEBUG__(); const g = window.__HA_DIAG__;
          const a = document.getElementById('haBgm');
          return { mode: d.mode, build: d.build, diagBuild: g.build, diagErrors: (g.errors || []).length, api: !!window.__HA_M45__,
                   apiKeys: window.__HA_M45__ ? Object.keys(window.__HA_M45__) : [], end: (document.getElementById('haBuildEnd') || {}).dataset || null,
                   bgmEl: a ? { exists: true, loopAttr: a.getAttribute('loop') !== null, loopProp: !!a.loop, hasControls: a.hasAttribute('controls'), vol: a.volume } : { exists: false },
                   bgm: __HA_M45__.bgm() }; }""")
        print('[A1 boot]', json.dumps(a1, ensure_ascii=False)[:500])
        _bv = lambda x: tuple(int(n) for n in re.search(r'M(\d+)\.(\d+)', x or 'M0.0').groups())
        assert_true(a1['mode'] == '3d-iso' and _bv(a1['build']) >= (4, 5) and a1['diagBuild'] == a1['build'] and a1['diagErrors'] == 0, a1)
        assert_true(a1['api'] and 'reception' in a1['apiKeys'] and 'deskPlan' in a1['apiKeys'] and a1['end'] and str(a1['end'].get('buildEnd', '')).startswith('M4.'), a1)
        assert_true(a1['bgmEl']['exists'] and a1['bgmEl']['loopAttr'] and a1['bgmEl']['loopProp'] and not a1['bgmEl']['hasControls'], a1['bgmEl'])
        assert_true(0.28 <= a1['bgm']['volume'] <= 0.35 and a1['bgm']['loop'] is True, a1['bgm'])
        report['A1_boot'] = a1

        # ---------- A2 새 고시원 스타터: 프런트가 데스크 직원석에 스폰 ----------
        pg.evaluate(RESET_GOSHI, {'cash': 3000, 'easy': True})
        pg.wait_for_timeout(250)
        a2 = pg.evaluate("""() => { const G = __HA.G; const rec = __HA_M45__.reception(); const plan = __HA_M45__.deskPlan();
          const fd = G.instances.find(i => i.itemId === 'LOB01');
          const staff = G.staff.find(s => s.role === 'reception');
          return { rec: rec, plan: { uid: plan.uid, front: plan.front, spots: plan.spots.map(p => [p.x, p.y]) }, desk: [fd.x, fd.y, fd.rot],
                   staff0: [staff.x, staff.y], others: G.staff.filter(s => s.role !== 'reception').map(s => [s.role, s.x, s.y]) }; }""")
        print('[A2 starter]', json.dumps(a2, ensure_ascii=False))
        assert_true(a2['plan']['front'] == [0, 1] and a2['plan']['spots'][0] == [8, 12], a2['plan'])
        assert_true(len(a2['rec']) == 1 and a2['rec'][0]['atDesk'] is True and a2['rec'][0]['target'] == [8, 12], a2['rec'])
        assert_true(a2['rec'][0]['x'] == 8 and a2['rec'][0]['y'] == 12, a2['rec'])
        assert_true(not (a2['staff0'] in ([7, 13], [7, 14])), a2['staff0'])
        report['A2_starter'] = a2

        # ---------- A3 입구 앞으로 옮겨도 데스크로 걸어와 서고, 손님 방향(+y → dir 0)을 바라봄 ----------
        m0 = pg.evaluate("""() => { const s = __HA.G.staff.find(x => x.role === 'reception'); s.x = 7; s.y = 13; s.path = []; return [s.x, s.y]; }""")
        pg.wait_for_timeout(420)
        mid = pg.evaluate("""() => ({ rec: __HA_M45__.reception(), dirs: __HA_DEBUG__().charDirs.filter(c => c.kind === 'staff').map(c => ({ id: c.id, dir: c.dir, tile: c.tile, moving: c.moving })) })""")
        wait_rec_desk(pg, [8, 12])
        a3 = pg.evaluate("""() => ({ rec: __HA_M45__.reception(),
            dirs: __HA_DEBUG__().charDirs.filter(c => c.kind === 'staff').map(c => ({ id: c.id, dir: c.dir, tile: c.tile, moving: c.moving })) })""")
        print('[A3 walk start]', m0)
        print('[A3 walk mid]', json.dumps(mid, ensure_ascii=False))
        print('[A3 walk end]', json.dumps(a3, ensure_ascii=False))
        moved = (mid['rec'][0]['x'] != 7 or mid['rec'][0]['y'] != 13)
        assert_true(moved, ('A3: 자리로 걸어오지 않음', mid['rec']))
        assert_true(a3['rec'][0]['atDesk'] is True and a3['rec'][0]['x'] == 8 and a3['rec'][0]['y'] == 12 and a3['rec'][0]['pathLen'] == 0, a3['rec'])
        rd = [d for d in a3['dirs'] if d['id'] == a3['rec'][0]['id']][0]
        assert_true(rd['dir'] == 0 and rd['moving'] is False, rd)   # +y(손님 방향) = CHAR_DIR 0
        report['A3_walk'] = {'start': m0, 'mid': mid, 'end': a3}

        # ---------- A4 데스크 뒤가 열린 배치: rot 0 → 뒤(북) (8,11) / rot 1 → 뒤(동) (8,12) ----------
        # 데스크를 로비 가운데 (8,12) rot 0 으로 옮긴다 → 뒤 칸 (8,11),(9,11) 이 열려 있음
        pg.evaluate("""() => { const G = __HA.G; const fd = G.instances.find(i => i.itemId === 'LOB01');
            window.__m45Tiles = G.tiles.map(r => r.map(t => ({ floor: t.floor, wall: t.wall, door: t.door })));
            fd.x = 8; fd.y = 12; fd.rot = 0; __HA_M45__.reindex(); __HA.refreshZones();
            const s = G.staff.find(x => x.role === 'reception'); s.x = 7; s.y = 13; s.path = []; }""")
        wait_rec_desk(pg, [8, 11])
        a4a = pg.evaluate("""() => ({ rec: __HA_M45__.reception(), plan: (function(){ const p = __HA_M45__.deskPlan(); return { front: p.front, spots: p.spots.map(q => [q.x, q.y]) }; })(),
            dirs: __HA_DEBUG__().charDirs.filter(c => c.kind === 'staff').map(c => ({ id: c.id, dir: c.dir, tile: c.tile })) })""")
        print('[A4a behind rot0]', json.dumps(a4a, ensure_ascii=False))
        assert_true(a4a['plan']['front'] == [0, 1] and a4a['plan']['spots'][0] == [8, 11], a4a['plan'])
        assert_true(a4a['rec'][0]['atDesk'] is True and a4a['rec'][0]['x'] == 8 and a4a['rec'][0]['y'] == 11, a4a['rec'])
        assert_true(a4a['rec'][0]['facing'] == [0, 1], a4a['rec'])
        # 스크린샷: 데스크 뒤에서 손님 방향 응대 (게이지·손님 정리 후)
        pg.evaluate("() => { try { __HA.G.guests.length = 0; __HA.G.spawnT = 99999; } catch (e) {} }")
        fit(pg, 8.5, 12, 62)
        pg.wait_for_timeout(600)
        pg.screenshot(path=f'{SHOTS}/m45_front_desk_behind.png')

        # rot 1: (6,11) 세로 데스크(로비 왼쪽 벽) → 손님 쪽(-x=서)의 반대(동) (7,11) 이 직원석
        pg.evaluate("""() => { const G = __HA.G; const fd = G.instances.find(i => i.itemId === 'LOB01');
            fd.x = 6; fd.y = 11; fd.rot = 1; __HA_M45__.reindex(); __HA.refreshZones();
            const s = G.staff.find(x => x.role === 'reception'); s.x = 8; s.y = 13; s.path = []; }""")
        wait_rec_desk(pg, [7, 11])
        a4b = pg.evaluate("""() => ({ rec: __HA_M45__.reception(), plan: (function(){ const p = __HA_M45__.deskPlan(); return { front: p.front, spots: p.spots.map(q => [q.x, q.y]) }; })() })""")
        print('[A4b behind rot1]', json.dumps(a4b, ensure_ascii=False))
        assert_true(a4b['plan']['front'] == [-1, 0] and a4b['plan']['spots'][0] == [7, 11], a4b['plan'])
        assert_true(a4b['rec'][0]['atDesk'] is True and a4b['rec'][0]['x'] == 7 and a4b['rec'][0]['y'] == 11 and a4b['rec'][0]['facing'] == [-1, 0], a4b['rec'])
        report['A4_behind'] = {'rot0': a4a, 'rot1': a4b}

        # ---------- A5 레벨 상한 9→99 · 레벨업 스탯(+2/+1) · 중복 적용 0 ----------
        a5 = pg.evaluate("""() => {
            const G = __HA.G; const s = G.staff.find(x => x.role === 'reception');
            const out = {};
            out.maxLevel = __HA_M34__.maxLevel; out.xpPer = __HA_M34__.xpPerLevel;
            // Lv.9 상한 확인: xp 320 → 9, xp 360 → 10 (9에 막히지 않음)
            s.xp = 320; out.lv9 = __HA_M34__.level(s);
            s.xp = 360; out.lv10 = __HA_M34__.level(s);
            // 1회 소급: Lv.1 기준(적용 레벨 1)으로 두고 스탯 고정 → Lv.10 까지 9레벨 상승분
            s.role = 'reception'; s.stats = { cook: 20, kind: 50, clean: 20, repair: 20, manage: 20 }; s.appliedLv = 1;
            out.gain1 = __HA_M34__.syncLevelStats(s);
            out.statsAfter1 = Object.assign({}, s.stats); out.applied1 = s.appliedLv;
            out.gain2 = __HA_M34__.syncLevelStats(s);   // 중복 적용 없음
            out.statsAfter2 = Object.assign({}, s.stats);
            // Lv.10 → 11 (m34AddXp 40) : 주력 kind +2, 나머지 +1
            s.xp = 360; s.appliedLv = 10; s.stats = { cook: 30, kind: 50, clean: 30, repair: 30, manage: 30 };
            __HA_M34__.addXp(s, 40);
            out.lv11 = __HA_M34__.level(s); out.applied11 = s.appliedLv; out.stats11 = Object.assign({}, s.stats);
            out.toast11 = document.getElementById('toast').textContent.replace(/\\s+/g, ' ').trim();
            // 만렙 근처: xp 3960 = Lv.100 → 99 상한
            s.xp = 3960; out.lvCap = __HA_M34__.level(s);
            return out; }""")
        print('[A5 level]', json.dumps(a5, ensure_ascii=False))
        assert_true(a5['maxLevel'] == 99 and a5['xpPer'] == 40, a5)
        assert_true(a5['lv9'] == 9 and a5['lv10'] == 10, a5)
        assert_true(a5['gain1'] == 9 and a5['applied1'] == 10, a5)
        assert_true(a5['statsAfter1'] == {'cook': 29, 'kind': 68, 'clean': 29, 'repair': 29, 'manage': 29}, a5['statsAfter1'])
        assert_true(a5['gain2'] == 0 and a5['statsAfter2'] == a5['statsAfter1'], a5)
        assert_true(a5['lv11'] == 11 and a5['applied11'] == 11, a5)
        assert_true(a5['stats11'] == {'cook': 31, 'kind': 52, 'clean': 31, 'repair': 31, 'manage': 31}, a5['stats11'])
        assert_true('Lv.11' in a5['toast11'] and '스탯 ↑' in a5['toast11'], a5['toast11'])
        assert_true(a5['lvCap'] == 99, a5['lvCap'])
        report['A5_level'] = a5

        # ---------- A6 호텔 로비 BGM: 터치 재생 · 음소거/해제 · 백그라운드 ----------
        a6 = {}
        a6['now'] = pg.evaluate("() => __HA_M45__.bgm()")
        jsclick(pg, '#muteBtn'); pg.wait_for_timeout(120)
        a6['muted'] = pg.evaluate("() => __HA_M45__.bgm()")
        jsclick(pg, '#muteBtn'); pg.wait_for_timeout(150)
        a6['unmuted'] = pg.evaluate("() => __HA_M45__.bgm()")
        pg.evaluate("""() => { try { Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' }); document.dispatchEvent(new Event('visibilitychange')); } catch (e) {} }""")
        pg.wait_for_timeout(650)
        a6['hidden'] = pg.evaluate("() => __HA_M45__.bgm()")
        pg.evaluate("""() => { try { Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'visible' }); document.dispatchEvent(new Event('visibilitychange')); } catch (e) {} }""")
        pg.wait_for_timeout(160)
        a6['visible'] = pg.evaluate("() => __HA_M45__.bgm()")
        print('[A6 bgm]', json.dumps(a6, ensure_ascii=False))
        assert_true(a6['now']['started'] is True and a6['now']['paused'] is False, a6['now'])
        assert_true(a6['muted']['muted'] is True and a6['muted']['paused'] is True, a6['muted'])
        assert_true(a6['unmuted']['muted'] is False and a6['unmuted']['paused'] is False, a6['unmuted'])
        assert_true(a6['hidden']['paused'] is True and a6['visible']['paused'] is False, (a6['hidden'], a6['visible']))
        report['A6_bgm'] = a6
        report['errorsA'] = list(errs)
        assert_true(len(errs) == 0, errs)
        ctx.close()

        # =====================================================================
        # B. 동명님 실제 저장값 49→45키: 소급 1회 · 두 리셉션 데스크 상주 · 저장값 보존 · 스크린샷
        # =====================================================================
        snap_path = PROJ / 'data' / 'm45_user_saved_values.json'
        snapdoc = json.loads(snap_path.read_text(encoding='utf-8'))
        uvals = snapdoc['values']; umeta = snapdoc['meta']
        ctx2 = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
        ctx2.add_init_script("(() => { const V = " + json.dumps(uvals, ensure_ascii=False) + "; try { for (const k in V) localStorage.setItem(k, V[k]); } catch (e) {} })();")
        pg2 = ctx2.new_page()
        errs2 = []
        pg2.on('console', lambda m: errs2.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg2.on('pageerror', lambda e: errs2.append('pageerror:' + str(e)[:600]))
        pg2.goto(URL, wait_until='load')
        pg2.wait_for_timeout(1800)
        intro = pg2.evaluate("""() => ({ intro: window.__HA_M34__.isIntroOpen(), activeSlot: (window.__HA_M34__.activeSlot() || {}).id || null,
            slots: window.__HA_M34__.slots().length })""")
        print('[B intro]', json.dumps(intro, ensure_ascii=False))
        assert_true(intro['intro'] is True and intro['activeSlot'] == 'f292290f-af56-3685' and intro['slots'] >= 1, intro)
        saved_state = json.loads(json.loads(uvals['ha_v4_slot_f292290f-af56-3685_B'])['state'])
        saved_staff = {s['id']: s for s in saved_state['staff']}
        b1 = pg2.evaluate("""() => { const G = __HA.G; const snap = __HA.snapshot();
            const ls = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); ls[k] = localStorage.getItem(k); }
            return { cash: Math.round(G.cash), day: G.day, zones: G.zones.length, instances: G.instances.length, goals: G.goals.completed,
              staff: G.staff.map(s => ({ id: s.id, role: s.role, x: s.x, y: s.y, xp: s.xp, lv: __HA_M34__.level(s), applied: s.appliedLv, stats: s.stats })),
              tiles: snap.tiles, lsKeys: Object.keys(ls), ls: ls, rec: __HA_M45__.reception() }; }""")
        print('[B at intro]', json.dumps({k: b1[k] for k in ('cash', 'day', 'zones', 'instances', 'goals', 'rec')}, ensure_ascii=False))
        print('[B staff]', json.dumps(b1['staff'], ensure_ascii=False))
        assert_true(b1['cash'] == saved_state['cash'] and b1['day'] == saved_state['day'] and b1['instances'] == len(saved_state['instances']), b1['cash'])
        assert_true(b1['tiles'] == saved_state['tiles'], 'tile encoding changed')
        st = {s['id']: s for s in b1['staff']}
        # ── 레벨 9 상한 해제 + 1회 소급 스탯 (원본 저장값 xp 그대로)
        assert_true(saved_staff['s_11']['xp'] == 768 and st['s_11']['lv'] == 20 and st['s_11']['applied'] == 20, st['s_11'])
        assert_true(st['s_11']['stats'] == {'cook': 41, 'kind': 95, 'clean': 46, 'repair': 35, 'manage': 56}, st['s_11']['stats'])
        assert_true(saved_staff['s_12']['xp'] == 288 and st['s_12']['lv'] == 8 and st['s_12']['applied'] == 8, st['s_12'])
        assert_true(st['s_12']['stats'] == {'cook': 21, 'kind': 35, 'clean': 79, 'repair': 25, 'manage': 22}, st['s_12']['stats'])
        assert_true(st['s_13']['lv'] == 1 and st['s_13']['applied'] == 1 and st['s_115']['lv'] == 1, (st['s_13'], st['s_115']))
        # ── 두 리셉션 모두 데스크 자리(인접 로비 칸)에 상주 · 손님 방향(+y)
        recs = b1['rec']
        assert_true(len(recs) == 2 and recs[0]['atDesk'] is True and recs[1]['atDesk'] is True, recs)
        assert_true(recs[0]['target'] == [8, 12] and recs[1]['target'] == [9, 12], recs)
        assert_true(all(r['facing'] == [0, 1] for r in recs), recs)
        # ── 저장값 보존 (42→45키: 새 슬롯 3키 포함)
        kept = 0; app_saved = []; changed = []
        for k, v in uvals.items():
            if b1['ls'].get(k) == v:
                kept += 1
            elif k == 'ha_v4_index' or k.startswith('ha_v4_slot_') or k.startswith('ha_m40_off_') or k == 'ha3d_lastSaved' or k == 'ht_lastSaved':
                app_saved.append(k)
            else:
                changed.append(k)
        print('[B saved values]', kept, '/', len(uvals), 'appSaved:', app_saved, 'changed:', changed, 'lsKeys:', len(b1['lsKeys']))
        assert_true(len(changed) == 0 and kept + len(app_saved) == len(uvals) and len(b1['lsKeys']) == len(uvals), changed)

        jsclick(pg2, '#m34StartBtn'); pg2.wait_for_timeout(900)
        enter_play(pg2)
        pg2.wait_for_timeout(300)
        fit(pg2, 8, 12, 64)
        pg2.wait_for_timeout(900)
        b2 = pg2.evaluate("""() => ({ rec: __HA_M45__.reception(),
            dirs: __HA_DEBUG__().charDirs.filter(c => c.kind === 'staff').map(c => ({ id: c.id, dir: c.dir, tile: c.tile, key: c.key })) })""")
        print('[B after enter]', json.dumps(b2, ensure_ascii=False))
        assert_true(all(r['atDesk'] for r in b2['rec']), b2['rec'])
        rdirs = {d['id']: d for d in b2['dirs']}
        for r in b2['rec']:
            assert_true(rdirs[r['id']]['dir'] == 0, rdirs[r['id']])   # 손님 방향(+y) 바라봄
        pg2.screenshot(path=f'{SHOTS}/m45_front_desk.png')

        # ── 새로고침(재로드) 후에도 스탯 중복 소급 0
        stats_before = {s['id']: s['stats'] for s in b1['staff']}
        # 앱이 저장한 슬롯을 그대로 들고 재로드
        cur_ls = pg2.evaluate("() => { const o = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); o[k] = localStorage.getItem(k); } return o; }")
        ctx3 = b.new_context(viewport={"width": 384, "height": 824}, device_scale_factor=2, locale="ko-KR")
        ctx3.add_init_script("(() => { const V = " + json.dumps(cur_ls, ensure_ascii=False) + "; try { for (const k in V) localStorage.setItem(k, V[k]); } catch (e) {} })();")
        pg3 = ctx3.new_page()
        errs3 = []
        pg3.on('console', lambda m: errs3.append('console:' + m.text[:300]) if m.type == 'error' else None)
        pg3.on('pageerror', lambda e: errs3.append('pageerror:' + str(e)[:500]))
        pg3.goto(URL, wait_until='load'); pg3.wait_for_timeout(1800)
        b3 = pg3.evaluate("""() => __HA.G.staff.map(s => ({ id: s.id, lv: __HA_M34__.level(s), applied: s.appliedLv, stats: s.stats }))
            .map(x => ({ id: x.id, lv: x.lv, applied: x.applied, stats: x.stats }))""")
        print('[B reload]', json.dumps(b3, ensure_ascii=False))
        assert_true(len(b3) >= 4, b3)
        for s in b3:
            if s['id'] in stats_before:
                assert_true(s['stats'] == stats_before[s['id']], ('double apply', s['id'], s['stats'], stats_before[s['id']]))
        report['B_saved_real'] = {'keys': len(uvals), 'kept': kept, 'appSaved': app_saved, 'changed': changed, 'total_chars': umeta.get('total_chars'),
                                  'staff': b1['staff'], 'rec': b1['rec'], 'afterEnter': b2, 'reload': b3}
        report['errorsB'] = list(errs2) + list(errs3)
        assert_true(len(report['errorsB']) == 0, report['errorsB'])
        ctx3.close(); ctx2.close()
        b.close()

    report['ok'] = True
    (PROJ / 'data' / 'm45_front_desk_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M4.5 FRONT DESK / LEVEL / BGM QA — report:', str(PROJ / 'data' / 'm45_front_desk_report.json'))


if __name__ == '__main__':
    main()
