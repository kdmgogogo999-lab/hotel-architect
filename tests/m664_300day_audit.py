#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.6.4 — 「나홀로 호텔 키우기」 300게임일 무치트 장기 건강검진 (읽기 전용 감사)

  · 배포본(mini-apps/hotel-tycoon/index.html · BUILD=M6.6.4)을 헤드리스 Chromium으로 열어
    실제 신규 게임(카운터만 시작 · 3,000원)에서 시작해 300게임일을 진행한다.
  · 돈·평점·체크인·수요 수식·저장값은 절대 직접 조작하지 않는다.
  · 시간 진행은 __HA.simulateSeconds(게임 자체 고정틱)로 프레임 스텝만 당긴다.
  · 플레이어 정책(정상 게임 액션만):
      - 뜬 모달은 [나중에]/닫기. 마이너스 잔액 구제 모달은 게임이 띄웠을 때만 '지원금 받기' 버튼과 같은 함수 호출.
      - 다음 층 해금 가드(unlockGuard)가 통과하면 해금(__HA_M61__.unlock).
      - 청사진 슬롯(__HA_M63__.slots) → 견적 통과+잔액 충분 시 건설(__HA_M63__.buildKindAt).
      - 열린 퀘스트 시설이 어느 층에도 추천 슬롯이 없으면(예: 바) m64StartBuild 와 같은 bestAny 폴백.
      - 해금 전에는 파생(복도 연장·추천 방) 증축을 미루고 본 목표를 먼저. 5개 층 해금 후 추천 자리 방을 층당 1실(총 5실)만 추가 증축하고 확장을 멈춘다(총 16실).
      - 첫 방 완성 후 m62 첫 계절 미션의 실제 90초 대기(wall-clock)는 실제로 기다린다.
  · 7/31/100/300일차 스냅샷, 매일 기록, 100·300일차 reload 보존 검증.
  · 셸 호출 시간 한도 때문에 --max-seconds 마다 체크포인트(localStorage 덤프 포함)를 저장하고
    다음 호출에서 --resume 으로 이어서 진행한다(앱을 껐다 켜는 것과 동일한 경로).
"""
import os, sys, json, threading, http.server, socketserver, functools, hashlib, time, argparse
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright

PROJ = Path('/workspace/hotel-architect-project')
ROOT = Path('/workspace/mini-apps/hotel-tycoon')
HELP = PROJ / 'tests' / 'm664_300day_audit_helpers.js'
DATA = PROJ / 'data'
INDEX = ROOT / 'index.html'


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Q(socketserver.TCPServer):
    allow_reuse_address = True


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def skip_opening(pg):
    r = pg.evaluate("() => { const e=document.querySelector('.m34-title'); if(!e) return null; const b=e.getBoundingClientRect(); return [b.left+b.width/2, b.top+b.height/2]; }")
    if r:
        pg.mouse.dblclick(r[0], r[1])
        pg.wait_for_timeout(400)
    pg.evaluate("() => { try { for (let i=0;i<8;i++) __HA_M49__.openingTap(); } catch(e){} }")
    pg.wait_for_timeout(100)
    pg.evaluate("() => { try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} }")
    pg.wait_for_timeout(150)


def install(pg, variant='A'):
    pg.add_script_tag(content=HELP.read_text(encoding='utf-8'))
    ok = pg.evaluate("() => !!window.__AUDIT__")
    if not ok:
        raise RuntimeError('audit helpers failed to install')
    pg.evaluate("(v) => __AUDIT__.setVariant(v)", variant)


def drain(pg):
    return pg.evaluate("() => __AUDIT__.drain()")


def dump_ls(pg):
    return pg.evaluate("() => { const o={}; for (let i=0;i<localStorage.length;i++){ const k=localStorage.key(i); o[k]=localStorage.getItem(k); } return o; }")


def restore_ls(pg, ls):
    pg.evaluate("""(ls) => { try { localStorage.clear(); } catch(e) {}
      for (const k in ls) { try { localStorage.setItem(k, ls[k]); } catch(e) {} } return localStorage.length; }""", ls)


def reload_check(pg, label, variant='A'):
    """저장 → 새로고침 → 보존 비교 (게임 자체 saveState/loadState 경로만 사용)"""
    pre = pg.evaluate("""() => {
      const okSave = (typeof __HA.saveState === 'function') ? __HA.saveState(true) : null;
      const s = __AUDIT__.state();
      let lsKeys = 0, lsBytes = 0;
      try { for (let i=0;i<localStorage.length;i++){ const k=localStorage.key(i); lsKeys++; lsBytes += (localStorage.getItem(k)||'').length; } } catch(e){}
      return { saveOk: okSave, state: s, lsKeys: lsKeys, lsBytes: lsBytes };
    }""")
    pg.reload(wait_until='load')
    pg.wait_for_timeout(1500)
    pg.evaluate("""() => { try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} }""")
    pg.wait_for_timeout(200)
    install(pg, variant)
    pg.evaluate("() => __AUDIT__.accInit()")
    post = pg.evaluate("""() => { const s = __AUDIT__.state(); let lsKeys = 0, lsBytes = 0;
      try { for (let i=0;i<localStorage.length;i++){ const k=localStorage.key(i); lsKeys++; lsBytes += (localStorage.getItem(k)||'').length; } } catch(e){}
      return { state: s, lsKeys: lsKeys, lsBytes: lsBytes }; }""")
    a, b = pre['state'], post['state']
    diffs = {}
    for k in ['day', 'cash', 'rep', 'reviewsTotal', 'checkins', 'totalRevenue', 'floorsUnlocked', 'totalInst', 'totalRooms',
              'validRooms', 'totalZones', 'validZones', 'staff', 'staffRoles', 'floors', 'goals', 'quests', 'uniqueKinds',
              'restaurantServed', 'barServed', 'gymUsed', 'dancehallUsed', 'skyloungeUsed', 'seq', 'broken']:
        if a.get(k) != b.get(k):
            diffs[k] = {'pre': a.get(k), 'post': b.get(k)}
    return {
        'label': label, 'dayPre': a['day'], 'dayPost': b['day'], 'saveOk': pre['saveOk'],
        'lsKeysPre': pre['lsKeys'], 'lsKeysPost': post['lsKeys'], 'lsBytesPre': pre['lsBytes'], 'lsBytesPost': post['lsBytes'],
        'pre': a, 'post': b, 'diffs': diffs, 'preserved': len(diffs) == 0, 'diffKeys': list(diffs.keys())
    }


def brief_state(s):
    return {k: s.get(k) for k in ['day', 'gameTime', 'cash', 'rep', 'repParts', 'reviewsTotal', 'checkins', 'totalRevenue',
                                  'returnGuests', 'uniqueKinds', 'restaurantServed', 'barServed', 'gymUsed', 'spaUsed',
                                  'dancehallUsed', 'skyloungeUsed', 'guests', 'staff', 'staffRoles', 'floorsUnlocked',
                                  'totalRooms', 'validRooms', 'totalInst', 'totalZones', 'validZones', 'goals',
                                  'goalsAchieved', 'quests', 'broken', 'blockedJobs', 'jobs']}


def full_brief(s):
    d = brief_state(s)
    d['floors'] = [{'f': x['f'], 'unlocked': x['unlocked'], 'zones': x['zones'], 'validZones': x['validZones'],
                    'zonesByType': x['zonesByType'], 'instances': x['instances'], 'rooms': x['rooms'], 'validRooms': x['validRooms']} if x else None
                   for x in (s.get('floors') or [])]
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--days', type=int, default=300)
    ap.add_argument('--tag', default='')
    ap.add_argument('--max-seconds', type=float, default=240.0)
    ap.add_argument('--resume', action='store_true')
    ap.add_argument('--variant', default='A')
    args = ap.parse_args()
    variant = args.variant
    days = args.days
    suffix = f'_{args.tag}' if args.tag else ''
    state_path = DATA / f'm664_300day_audit{suffix}_state.json'
    jpath = DATA / f'm664_300day_audit{suffix}.json'

    md5_before = md5(INDEX)
    size_before = INDEX.stat().st_size

    if args.resume and state_path.exists():
        stt = json.loads(state_path.read_text(encoding='utf-8'))
        mode = 'resume'
    else:
        stt = {
            'meta': {
                'build': 'M6.6.4', 'target': 'mini-apps/hotel-tycoon/index.html',
                'index_md5_before': md5_before, 'index_size_before': size_before,
                'started_at': time.strftime('%Y-%m-%d %H:%M:%S'), 'days_target': days,
                'policy': '무치트: 정상 게임 액션(슬롯 건설·층 해금·퀘스트 시설·구제 모달 버튼)만. 돈/평점/체크인/수요 수식/저장값 직접 조작 0. 게임 자체 고정틱(__HA.simulateSeconds)으로 프레임 스텝만 진행. 5F 해금 후 추천 자리 방은 층당 1실(총 5실, 합 16실)까지 추가 증축 후 확장 중단.',
            },
            'snapshots': {}, 'daily': [], 'events': [], 'reloads': {}, 'dom': {}, 'notes': [],
            'errors': [], 'ls': None, 'last_day': None, 'resumes': 0, 'done': False,
        }
        mode = 'fresh'

    stt['meta']['variant'] = variant

    snap_days = [d for d in [7, 31, 100, 300] if d <= days]
    final_day = days + 1

    srv = Q(('127.0.0.1', 0), functools.partial(H, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    URL = f'http://127.0.0.1:{srv.server_address[1]}/index.html'

    t0 = time.time()
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--disable-webgl', '--disable-webgl2', '--disable-3d-apis'])
        ctx = b.new_context(viewport={'width': 384, 'height': 824}, device_scale_factor=2, locale='ko-KR')
        pg = ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)

        if mode == 'fresh':
            pg.goto(URL, wait_until='load')
            pg.wait_for_timeout(1500)
            skip_opening(pg)
            install(pg, variant)
            pg.evaluate("() => __AUDIT__.accInit()")
            diag = pg.evaluate("() => ({ build: (window.__HA_DIAG__ || {}).build || null, diagLine: (document.getElementById('haDiagLine') || {}).textContent || null, introOpen: !!(window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) })")
            stt['meta']['diag_boot'] = diag
            st1 = pg.evaluate("() => __AUDIT__.state()")
            stt['snapshots']['day1'] = {'state': full_brief(st1), 'dom': pg.evaluate("() => __AUDIT__.dom()"), 'occ': None}
            stt['snapshots']['day1_start'] = {'state': full_brief(st1)}
            print('[day1]', json.dumps(brief_state(st1), ensure_ascii=False)[:300], flush=True)
            stt['last_day'] = st1['day']
        else:
            # 새 브라우저 세션에서 껐다 켜기: 첫 내비게이션 스크립트로 저장 덤프를 localStorage에 심은 뒤 앱이 부팅하며 loadState 경로로 읽게 한다.
            # (부팅 후 setItem→reload 하면 이전 페이지의 unload 저장이 덮어쓸 수 있어 init script 로 심는다. sessionStorage 플래그로 이후 새로고침은 재주입하지 않음)
            seed = ("(() => { try { if (sessionStorage.getItem('__audit_seeded')) return; localStorage.clear(); var d = "
                    + json.dumps(stt['ls']) + "; for (var k in d) localStorage.setItem(k, d[k]); sessionStorage.setItem('__audit_seeded', '1'); } catch(e) {} })();")
            ctx.add_init_script(seed)
            pg.goto(URL, wait_until='load')
            pg.wait_for_timeout(1500)
            pg.evaluate("""() => { try { if (window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen()) __HA_M34__.enterGame(); } catch(e){} try { __HA_M49__.suppressPending(); } catch(e){} }""")
            pg.wait_for_timeout(200)
            install(pg, variant)
            pg.evaluate("() => __AUDIT__.accInit()")
            stt['resumes'] = stt.get('resumes', 0) + 1
            st_res = pg.evaluate("() => __AUDIT__.state()")
            stt['notes'].append({'resume': stt['resumes'], 'saved_day': stt.get('last_day'), 'loaded_day': st_res['day'],
                                 'loaded_gameTime': st_res['gameTime'], 'loaded_cash': st_res['cash'], 'at': time.strftime('%H:%M:%S')})
            print(f'[resume #{stt["resumes"]}] saved_day={stt.get("last_day")} loaded_day={st_res["day"]} gt={st_res["gameTime"]} cash={st_res["cash"]}', flush=True)
            stt['last_day'] = st_res['day']

        def save_state_file():
            state_path.write_text(json.dumps(stt, ensure_ascii=False), encoding='utf-8')

        def capture_snapshot(day):
            st = pg.evaluate("() => __AUDIT__.state()")
            dom = pg.evaluate("() => __AUDIT__.dom()")
            prev_occ = None
            if stt['daily']:
                last = stt['daily'][-1]
                prev_occ = {'day': last['day'], 'avg': last['occAvg'], 'max': last['occMax'], 'min': last['occMin']}
            stt['snapshots'][f'day{day}'] = {'state': full_brief(st), 'dom': dom, 'prev_day_occ': prev_occ,
                                             'gold': {'repStars': st['rep'], 'repParts': st['repParts']}}
            print(f'[day{day}] cash={st["cash"]} rep={st["rep"]} reviews={st["reviewsTotal"]} checkins={st["checkins"]} floors={st["floorsUnlocked"]} rooms={st["validRooms"]}/{st["totalRooms"]} staff={st["staff"]} goals={st["goals"]} quests={st["quests"]} t={time.time()-t0:.1f}s', flush=True)

        def rest_wait():
            """m62 첫 계절 미션 90초 실제 대기 — 실제 플레이처럼 wall-clock 으로 기다린다."""
            t_waited = 0
            st = None
            while t_waited < 110000:
                pg.wait_for_timeout(5000)
                t_waited += 5000
                st = pg.evaluate("() => __AUDIT__.poll()")
                d = drain(pg)
                if d['records']:
                    stt['daily'].extend(d['records'])
                if d['events']:
                    stt['events'].extend(d['events'])
                if st.get('day', 0) >= final_day:
                    break
                if not st.get('restPending'):
                    break
            stt['events'].append({'a': 'm62_rest_waited_real_ms', 'waited': t_waited, 'missionShown': (st or {}).get('missionShown'), 'day': (st or {}).get('day'), 'gt': round((st or {}).get('gameTime', 0), 1)})
            print(f'  .. m62 rest real-wait {t_waited}ms missionShown={(st or {}).get("missionShown")}', flush=True)

        # ---------- 진행 루프 ----------
        paused = False
        while True:
            st = pg.evaluate("() => __AUDIT__.status()")
            day = st['day']
            if day in snap_days and f'day{day}' not in stt['snapshots']:
                capture_snapshot(day)
                if day in (100, 300):
                    rc = reload_check(pg, f'day{day}', variant)
                    stt['reloads'][f'day{day}'] = rc
                    print(f'[reload day{day}] preserved={rc["preserved"]} diffs={rc["diffKeys"]} dayPre={rc["dayPre"]} dayPost={rc["dayPost"]} cashPre={rc["pre"]["cash"]} cashPost={rc["post"]["cash"]}', flush=True)
                    stt['snapshots'][f'day{day}_after_reload'] = {'state': full_brief(rc['post'])}
                save_state_file()
                continue
            if day >= final_day:
                break
            if time.time() - t0 > args.max_seconds:
                paused = True
                break
            st = pg.evaluate("() => __AUDIT__.step(60)")
            d = drain(pg)
            if d['records']:
                stt['daily'].extend(d['records'])
            if d['events']:
                stt['events'].extend(d['events'])
            if st.get('restPending'):
                rest_wait()
            if len(errs) > 300:
                errs = errs[-300:]
            stt['last_day'] = st['day']
            # 주기적으로 체크포인트 저장 (15일마다)
            if len(stt['daily']) and len(stt['daily']) % 15 == 0 and stt.get('_saved_len') != len(stt['daily']):
                stt['_saved_len'] = len(stt['daily'])
                pg.evaluate("() => { try { __HA.saveState(true); } catch(e){} }")
                stt['ls'] = dump_ls(pg)
                save_state_file()

        stt['errors'] = errs[:60]
        stt['error_count'] = len(errs)

        if not paused:
            st_final = pg.evaluate("() => __AUDIT__.state()")
            dom_final = pg.evaluate("() => __AUDIT__.dom()")
            stt['final'] = {'state': full_brief(st_final), 'dom': dom_final}
            stt['done'] = True
        else:
            # 체크포인트 저장
            pg.evaluate("() => { try { __HA.saveState(true); } catch(e){} }")
            stt['ls'] = dump_ls(pg)
            stt['dom'] = pg.evaluate("() => __AUDIT__.dom()")
            stt['paused_day'] = day
            save_state_file()
            print(f'[paused] day={day} daily={len(stt["daily"])} events={len(stt["events"])} t={time.time()-t0:.1f}s -> checkpoint saved', flush=True)

        b.close()

    srv.shutdown()
    stt['meta']['index_md5_after'] = md5(INDEX)
    stt['meta']['index_size_after'] = INDEX.stat().st_size
    stt['meta']['readonly_ok'] = (stt['meta']['index_md5_before'] == stt['meta']['index_md5_after'])
    stt['meta']['finished_at'] = time.strftime('%Y-%m-%d %H:%M:%S')
    stt['meta']['daily_count'] = len(stt['daily'])
    stt['meta']['event_count'] = len(stt['events'])

    if stt.get('done'):
        out = {k: v for k, v in stt.items() if k not in ('ls',)}
        jpath.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
        print('DONE WROTE', jpath, 'daily', len(out['daily']), 'events', len(out['events']), 'errors', out.get('error_count'),
              'readonly_ok', out['meta']['readonly_ok'], 'final day', out['final']['state']['day'], 'cash', out['final']['state']['cash'], flush=True)
    else:
        print('PAUSED state saved', state_path, flush=True)
    return stt


if __name__ == '__main__':
    main()
