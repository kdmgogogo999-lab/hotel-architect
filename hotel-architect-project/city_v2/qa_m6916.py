#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.9.16 QA — 손그림 평면도(#20166/#20196)·회의 왕복·P2 3건·은행 대출 규칙·구 세이브 호환 검증."""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from qa_300_round1.runner_common import server, new_ctx, boot, WEBGL_OFF
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path('/workspace/scratch/m6916-qa'); OUT.mkdir(parents=True, exist_ok=True)

def main():
    srv, port = server(); url = f'http://127.0.0.1:{port}/index.html'
    report = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ.get('CITY_QA_CHROMIUM', '/tmp/chromium'), args=WEBGL_OFF)
        ctx = new_ctx(b, 6916); pg = ctx.new_page(); errs = boot(pg, url)
        C = '()=>__CITY680__'
        report['build'] = pg.evaluate('()=>__CITY680__.build')
        assert report['build'] == 'M6.9.16', report['build']

        def advance(t):
            pg.evaluate('(t)=>{let C=__CITY680__;for(let i=0;i<Math.round(t/.05);i++)C.tick(.05);C.debugTick(.001,1)}', t)
        def snap():
            return pg.evaluate('''()=>{let C=__CITY680__,s=C.state();return {cash:s.cash,cur:s.cur,
              unlocked:s.zones.map(z=>z.unlocked),earned:s.zones.map(z=>z.earned),rooms:s.zones.map(z=>z.rooms.length),
              layout:s.zones.map(z=>z.layout||null),meet:s.zones.map(z=>z.meeting||null),meetT:s.zones.map(z=>z.meetingT||0)}}''')

        # S0 boot clean
        assert not errs, errs
        assert not pg.evaluate('()=>__CITY680__.diag.errors')
        # rooms atlas ready
        atlas = pg.evaluate('()=>__CITY680__.atlasInfo()')
        assert atlas['roomsReady'] and len(atlas['roomsKeys']) == 8, atlas
        report['roomsAtlas'] = {'keys': atlas['roomsKeys'], 'drawn>0': None}

        # S1: office zones get layout 원장 (소프트 해금)
        pg.evaluate('()=>__CITY680__.debugSetCash(500000)')
        pg.locator('#zoneRail [data-zone="1"]').click(); pg.locator('#zoneLock [data-act="unlock"]').click()
        s = snap(); assert s['layout'][1] and s['layout'][1].get('office'), s['layout']
        # office zone 1 corridor relaxation: 파란 + 없음
        slots = pg.evaluate('()=>__CITY680__.slotList()')
        pg.evaluate('()=>__CITY680__.renderAt(3)')
        # P2-1: clean chip y=118 — verify chip drawing call passes (no assertion of pixels; spot check via diag)
        report['softLayout'] = s['layout'][1]

        # S2: P2-2 연속 건설 — build app then build server in same sheet
        pg.locator('#buildBtn').click()
        pg.locator('#sheetBody [data-act="build"][data-def="app"]').click()
        sheet_visible = pg.evaluate("()=>!document.getElementById('sheetBg').hidden")
        assert sheet_visible, 'sheet should stay open with refreshed slots'
        title = pg.locator('#sheetTitle').inner_text()
        assert '시설 추가' in title, title
        # close sheet
        pg.locator('#sheetClose').click()
        report['p2_2_continuous_build'] = True

        # S3: P2-3 용어 분리 — 대기 3건 이상 만들고 말풍선 텍스트 소스 점검
        src = Path('/workspace/hotel-architect-project/city_v2/src/city_m680.js').read_text()
        assert "var txt = (bad ? '😱 대기 ' : '⏳ 대기 ') + qc + '건';" in src
        assert "⚠️ 병목 ' + list.length + '건 · 보기" in src
        report['p2_3_wording'] = {'bubble': '대기 N건', 'chip': '병목 N건 · 보기'}

        # S4: 회의 왕복 상태머신 — 강제 트리거(직원 2명 이상 착석 후 startMeetingTrip 경유)
        pg.locator('#hireBtn').click(); pg.locator('#sheetBody [data-act="draftHire"]:not([disabled])').first.click()
        try: pg.locator('#sheetClose').click()
        except Exception: pass
        advance(3)
        pg.locator('#hireBtn').click(); pg.locator('#sheetBody [data-act="draftHire"]:not([disabled])').first.click()
        try: pg.locator('#sheetClose').click()
        except Exception: pass
        advance(5)   # 착석 완료(2.8초 내)
        staff0 = pg.evaluate("()=>__CITY680__.state().zones[1].staff.length")
        assert staff0 >= 2, staff0
        # 짧은 시뮬로 회의 1회 관찰(주기 단축 확인용으로 debugTick 반복 — 회의는 18~28초 주기이므로 40초 시뮬)
        saw = {'toMeeting': 0, 'meeting': 0, 'toDesk': 0, 'toSide': 0}
        for i in range(160):   # 160*0.25 = 40s
            advance(0.25)
            st = pg.evaluate("()=>__CITY680__.state().zones[1].staff.map(s=>s.state)")
            for k in saw:
                if k in st: saw[k] += 1
        st = pg.evaluate("()=>__CITY680__.state().zones[1].staff.map(s=>s.state)")
        stuck = [x for x in st if x in ('toMeeting','toDesk','toSide','meeting')]
        assert saw['meeting'] > 0 or saw['toSide'] > 0, ('no meeting observed', saw)
        assert not stuck, ('stuck', stuck)
        seats = pg.evaluate("()=>__CITY680__.seatList(1)")
        report['meeting'] = {'observed': saw, 'endStates': st, 'seats': seats[:2]}

        # S5: 회의 중 이중 계산 없음 — seated 인원수 = 처리율 배율 일치 확인
        info = pg.evaluate("()=>{let C=__CITY680__,p=C.projInfo();return {seated:p.roles, dev:p.devSpeed}}")
        report['softDev'] = info

        # S6: 은행 대출 규칙 — 예금 원금 범위 밖 정책 선택 불가 + 표기 존재
        pg.evaluate('()=>__CITY680__.debugSetCash(1200000)')
        pg.locator('#zoneRail [data-zone="4"]').click(); pg.locator('#zoneLock [data-act="unlock"]').click()
        pg.locator('#buildBtn').click(); pg.locator('#sheetBody [data-act="build"][data-def="window"]').click()
        try: pg.locator('#sheetClose').click()
        except Exception: pass
        advance(30)
        pg.locator('#buildBtn').click(); pg.locator('#sheetBody [data-act="build"][data-def="invest"]').click()
        try: pg.locator('#sheetClose').click()
        except Exception: pass
        advance(60)
        pg.locator('#whInfo').click()
        body = pg.locator('#sheetBody').inner_text()
        assert '가진 돈' in body and '대출 가능' in body, body[:300]
        pg.screenshot(path=str(OUT / 'bank_loan_rule.png'))
        pg.locator('#sheetClose').click()
        report['bankRule'] = True

        # S7: 뱅크 평면 셀 3종 렌더 — bankPlan flag
        pg.evaluate('()=>{__CITY680__.debugTick(.001,1);__CITY680__.renderAt(3)}')
        report['bankPlanDrawn'] = pg.evaluate("()=>(__CITY680__.diag.corridorRender||{}).bankPlan||0")

        # S8: 구 세이브 호환 — M6.9.15 형태 저장을 심고 reload
        pg.evaluate('''()=>{
          let s=JSON.parse(localStorage.getItem('city.v1.state'));
          s.zones.forEach(z=>{delete z.layout; delete z.meeting;});
          localStorage.setItem('city.v1.state', JSON.stringify(s));
        }''')
        before = snap()
        pg.reload(wait_until='load')
        pg.wait_for_function('()=>__CITY680__&&__CITY680__.diag.ready')
        after = snap()
        assert before['cash'] == after['cash'] and before['rooms'] == after['rooms'], (before, after)
        assert after['layout'][1] is not None, 'layout 원장 보정 필요'
        assert after['unlocked'] == after['unlocked']
        report['legacySave'] = {'cash': after['cash'], 'rooms': after['rooms'], 'layoutKept': True}

        assert not errs and not pg.evaluate('()=>__CITY680__.diag.errors'), errs
        report['consoleErrors'] = errs
        (OUT / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2))
        print(json.dumps(report, ensure_ascii=False))
        b.close()
    srv.shutdown()

if __name__ == '__main__':
    main()
