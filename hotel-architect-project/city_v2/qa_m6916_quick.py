#!/usr/bin/env python3
"""M6.9.16 빠른 핵심 QA — 부팅·평면 렌더·회의 상태머신 1사이클·은행 규칙·구세이브."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
from qa_300_round1.runner_common import server, new_ctx, boot, WEBGL_OFF
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path('/workspace/scratch/m6916-qa'); OUT.mkdir(parents=True, exist_ok=True)
def main():
    srv, port = server(); url = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ.get('CITY_QA_CHROMIUM','/tmp/chromium'), args=WEBGL_OFF)
        ctx = new_ctx(b, 6916); pg = ctx.new_page(); errs = boot(pg, url)
        rep = {'build': pg.evaluate('()=>__CITY680__.build')}
        assert rep['build'] == 'M6.9.16'
        atlas = pg.evaluate('()=>__CITY680__.atlasInfo()')
        assert atlas['roomsReady'] and len(atlas['roomsKeys']) == 8
        pg.evaluate('()=>__CITY680__.debugSetCash(900000)')
        # 소프트 해금 + 직원 2명
        pg.locator('#zoneRail [data-zone="1"]').click(); pg.locator('#zoneLock [data-act="unlock"]').click()
        for _ in range(2):
            pg.locator('#hireBtn').click(); pg.locator('#sheetBody [data-act="draftHire"]:not([disabled])').first.click()
            try: pg.locator('#sheetClose').click()
            except Exception: pass
            pg.evaluate('(t)=>{let C=__CITY680__;for(let i=0;i<Math.round(t/.05);i++)C.tick(.05);C.debugTick(.001,1)}', 3)
        n = pg.evaluate("()=>__CITY680__.state().zones[1].staff.length")
        assert n >= 2, n
        # 회의 관찰(최대 40초 시뮬 — 상태머신 주기 18~28초)
        saw = {'toMeeting':0,'meeting':0,'toDesk':0,'toSide':0}
        for i in range(160):
            pg.evaluate('(t)=>{let C=__CITY680__;for(let i=0;i<Math.round(t/.05);i++)C.tick(.05);C.debugTick(.001,1)}', 0.25)
            st = pg.evaluate("()=>__CITY680__.state().zones[1].staff.map(s=>s.state)")
            for k in saw:
                if k in st: saw[k] += 1
        st = pg.evaluate("()=>__CITY680__.state().zones[1].staff.map(s=>s.state)")
        stuck = [x for x in st if x in ('toMeeting','toDesk','toSide','meeting')]
        assert saw['meeting'] > 0 or saw['toSide'] > 0, ('no meeting', saw)
        assert not stuck, ('stuck', stuck)
        rep['meeting'] = {'observed': saw, 'endStates': st}
        # P2-2 연속 건설
        pg.locator('#buildBtn').click(); pg.locator('#sheetBody [data-act="build"][data-def="app"]').click()
        vis = pg.evaluate("()=>!document.getElementById('sheetBg').hidden")
        assert vis; pg.locator('#sheetClose').click()
        rep['p2_2'] = True
        # 은행: 해금 + 창구/대출 본부 + 규칙 문구
        pg.locator('#zoneRail [data-zone="4"]').click(); pg.locator('#zoneLock [data-act="unlock"]').click()
        pg.locator('#buildBtn').click(); pg.locator('#sheetBody [data-act="build"][data-def="window"]').click()
        try: pg.locator('#sheetClose').click()
        except Exception: pass
        pg.evaluate('(t)=>{let C=__CITY680__;for(let i=0;i<Math.round(t/.05);i++)C.tick(.05);C.debugTick(.001,1)}', 20)
        pg.locator('#buildBtn').click(); pg.locator('#sheetBody [data-act="build"][data-def="invest"]').click()
        try: pg.locator('#sheetClose').click()
        except Exception: pass
        pg.evaluate('(t)=>{let C=__CITY680__;for(let i=0;i<Math.round(t/.05);i++)C.tick(.05);C.debugTick(.001,1)}', 40)
        pg.locator('#whInfo').click()
        body = pg.locator('#sheetBody').inner_text()
        assert '가진 돈' in body, body[:200]
        pg.locator('#sheetClose').click()
        rep['bankRule'] = True
        # 구 세이브(reload 동일성)
        s0 = pg.evaluate("()=>{let C=__CITY680__,s=C.state();return {cash:s.cash,rooms:s.zones.map(z=>z.rooms.length)}}")
        pg.reload(wait_until='load'); pg.wait_for_function('()=>__CITY680__&&__CITY680__.diag.ready')
        s1 = pg.evaluate("()=>{let C=__CITY680__,s=C.state();return {cash:s.cash,rooms:s.zones.map(z=>z.rooms.length)}}")
        assert s0 == s1, (s0, s1)
        rep['legacy'] = s1
        assert not errs and not pg.evaluate('()=>__CITY680__.diag.errors'), errs
        rep['errs'] = errs
        (OUT/'report.json').write_text(json.dumps(rep, ensure_ascii=False, indent=2))
        print(json.dumps(rep, ensure_ascii=False))
        b.close()
    srv.shutdown()
if __name__ == '__main__':
    main()
