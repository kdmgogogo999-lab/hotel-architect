#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Round 1 — 3유형 × 100회 모의플레이 실행기 (실제 게임 코드 구동 · Playwright)

  --type story|quality|critic|all   (100회 = 각 유형)
  스토리/평론가: 1세션 = 새 컨텍스트(시드 고정) → 게임 부팅 → 런타임 주입(자금 부스트·시간 배속)
                 → 실제 게임 tick/DOM 클릭으로 플레이 → 세션 로그 JSON
  품질(QA)     : qA(세션 A: 저장 체크포인트까지) → page.reload() → qB(복원 검증 + 전수 플레이)
  산출: sessions_{type}.json
"""
import argparse, json, random, time, traceback
from runner_common import *

ZONE_UNLOCK = {1: 50000, 2: 80000, 3: 120000, 4: 200000}


def params_for(typ, i, seed):
    r = random.Random(seed * 7919 + 13)
    p = {'type': typ, 'seed': seed, 'index': i, 'cold': False, 'boost': None}
    if typ == 'story':
        p['boost'] = r.randrange(1_000_000, 6_000_001, 10_000)
    elif typ == 'quality':
        p['boost'] = r.randrange(5_000_000, 12_000_001, 10_000)
    else:  # critic
        if i < 30:
            p['cold'] = True
            p['coldVariant'] = i % 3
        else:
            p['boost'] = r.randrange(1_500_000, 6_000_001, 10_000)
    return p


def run_one(b, URL, typ, i, seed):
    p = params_for(typ, i, seed)
    ctx = new_ctx(b, seed)
    pg = ctx.new_page()
    errs = []
    rec = {'index': i, 'seed': seed, 'params': p, 'consoleErrors': errs, 'failed': False}
    t0 = time.time()
    try:
        errs = boot(pg, URL)
        rec["consoleErrors"] = errs
        if typ == 'quality':
            a = pg.evaluate("(p) => window.__QA300__.qA(p)", p)
            pg.reload(wait_until='load')
            pg.wait_for_function("() => window.__CITY680__ && window.__CITY680__.diag && window.__CITY680__.diag.ready === true", timeout=9000)
            pg.evaluate(AGENT_JS)
            bb = pg.evaluate("(p) => window.__QA300__.qB(p)", {'type': typ, 'seed': seed, 'cold': False, 'boost': p['boost'], 'partA': a['checkpoint']})
            # 세션 A/B 로그 병합 (비용·실패·토스트 등)
            merged = bb
            merged['phaseA'] = {'checkpoint': a['checkpoint'], 'fails': a['fails'], 'costCheck': a['costCheck'],
                                'actions': a['actions'], 'toasts': a['toasts'], 'events': a['events'], 'drafts': a['drafts'],
                                'rerolls': a['rerolls'], 'rerollPaid': a['rerollPaid'], 'bugsTapped': a['bugsTapped']}
            # 비용 검증 합산
            cc = {'checked': a['costCheck']['checked'] + bb['costCheck']['checked'],
                  'mismatch': a['costCheck']['mismatch'] + bb['costCheck']['mismatch'],
                  'samples': a['costCheck']['samples'][:4] + bb['costCheck']['samples'][:4]}
            merged['costCheck'] = cc
            merged['fails'] = a['fails'] + bb['fails']
            merged['drafts'] = a['drafts'] + bb['drafts']
            merged['rerolls'] = a['rerolls'] + bb['rerolls']
            merged['rerollPaid'] = a['rerollPaid'] + bb['rerollPaid']
            merged['bugsTapped'] = a['bugsTapped'] + bb['bugsTapped']
            merged['actions'] = dict(a['actions'])
            for k, v in bb['actions'].items():
                merged['actions'][k] = merged['actions'].get(k, 0) + v
            rec['log'] = merged
        else:
            log = pg.evaluate("(p) => window.__QA300__.full(p)", p)
            rec['log'] = log
    except Exception as e:
        rec['failed'] = True
        rec['error'] = str(e)[:800]
        rec['trace'] = traceback.format_exc()[-1200:]
    rec['sec'] = round(time.time() - t0, 2)
    try:
        rec['diagErrors'] = pg.evaluate("() => (__CITY680__ && __CITY680__.diag) ? __CITY680__.diag.errors.slice(0,10) : []")
    except Exception:
        rec['diagErrors'] = []
    ctx.close()
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--type', default='all')
    ap.add_argument('--n', type=int, default=100)
    ap.add_argument('--start', type=int, default=0, help='시작 index(포함)')
    ap.add_argument('--seed-base', type=int, default=1000)
    args = ap.parse_args()
    types = ['story', 'quality', 'critic'] if args.type == 'all' else [args.type]
    from playwright.sync_api import sync_playwright
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ.get("CITY_QA_CHROMIUM") or None,args=WEBGL_OFF)
        for typ in types:
            t_start = time.time()
            out = HERE / f'sessions_{typ}.json'
            sessions = []
            base = {'story': args.seed_base + 100000, 'quality': args.seed_base + 200000, 'critic': args.seed_base + 300000}[typ]
            for i in range(args.start, args.start + args.n):
                seed = base + i + 1
                rec = run_one(b, URL, typ, i, seed)
                sessions.append(rec)
                if (i - args.start + 1) % 10 == 0 or i == args.start:
                    ok = sum(1 for x in sessions if not x['failed'])
                    print(f'[{typ}] {i - args.start + 1}/{args.n} ok={ok} fail={len(sessions) - ok} elapsed={round(time.time() - t_start, 1)}s', flush=True)
            out.write_text(json.dumps({'type': typ, 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'n': len(sessions),
                                       'elapsedSec': round(time.time() - t_start, 1), 'sessions': sessions}, ensure_ascii=False), encoding='utf-8')
            fails = [x for x in sessions if x['failed']]
            print(f'[{typ}] DONE n={len(sessions)} failed={len(fails)} elapsed={round(time.time() - t_start, 1)}s -> {out}', flush=True)
            if fails:
                print('  sample fail:', fails[0].get('error', '')[:300], flush=True)
        b.close()
    srv.shutdown()


if __name__ == '__main__':
    main()
