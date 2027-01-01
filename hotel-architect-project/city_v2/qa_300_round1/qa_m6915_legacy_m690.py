#!/usr/bin/env python3
"""Old published M690 -> M699 actual browser migration; synthetic hotel keys only."""
from runner_common import *
from playwright.sync_api import sync_playwright
import shutil
R=Path('/workspace/scratch/8dfaa673cc93/city-qa-runs')
OUT=R/'m6915-legacy-m690';OUT.mkdir(parents=True,exist_ok=True)
web=OUT/'web';web.mkdir(exist_ok=True)
old=R/'baseline-engine'/'dist'/'index.html'
shutil.copy2(old,web/'legacy.html');shutil.copy2(DIST/'index.html',web/'new.html')
srv=Q(('127.0.0.1',0),functools.partial(H,directory=str(web)));threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_address[1]}'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CITY_QA_CHROMIUM','/tmp/chromium'),args=WEBGL_OFF)
 ctx=new_ctx(b,699690);pg=ctx.new_page();errs=boot(pg,url+'/legacy.html')
 oldagent=(R/'baseline-engine'/'qa_300_round1'/'sim_agent.js').read_text();pg.evaluate(oldagent)
 a=pg.evaluate('(p)=>__QA300__.qA(p)',{'type':'quality','seed':699690,'cold':False,'boost':12000000})
 # Synthetic non-city keys, not actual player data. Exact preservation proves namespace separation in this environment.
 pg.evaluate('()=>{for(let i=0;i<171;i++)localStorage.setItem("hotel.qa.sentinel."+i,JSON.stringify({i,val:"old-data-"+i}));__CITY680__.saveNow()}')
 before=pg.evaluate('()=>JSON.parse(localStorage.getItem("city.v1.state"))')
 assert before['gameId']=='solo-city' and before['saveVersion']==1
 def shape(s):
  return {'cash':s['cash'],'zones':[{'unlocked':z['unlocked'],'rooms':[(r['uid'],r['defId'],r['lv'],r.get('tier',0),r['bx'],r['by']) for r in z['rooms']], 'staff':[(q['uid'],q['kind'],q.get('role')) for q in z['staff']], 'wh':[z['wh']['lv'],z['wh']['n'],z['wh']['val']], 'earned':z['earned'],'shipped':z['shipped']} for z in s['zones']]}
 pg.goto(url+'/new.html',wait_until='load');pg.wait_for_function('()=>__CITY680__&&__CITY680__.diag.ready')
 after=pg.evaluate('()=>__CITY680__.state()')
 assert shape(before)==shape(after),(shape(before),shape(after))
 assert after['industry']['game']['serviceNet']==before['zones'][3]['earned'] and after['industry']['bank']['feeNet']==before['zones'][4]['earned']
 all_keys=pg.evaluate('''()=>Array.from({length:171},(_,i)=>localStorage.getItem("hotel.qa.sentinel."+i)===JSON.stringify({i,val:"old-data-"+i})).every(Boolean)''')
 assert all_keys
 p0=before['zones'][1]['proj'];p1=after['zones'][1]['proj']
 assert p0['done']==p1['done'] and p0['cur']['sales']['paidTicks']==p1['cur']['sales']['paidTicks'] and p0['cur']['sales']['earned']==p1['cur']['sales']['earned']
 assert pg.evaluate('()=>__CITY680__.networkInfo().balanced')
 pg.evaluate('()=>{for(let i=0;i<2400;i++)__CITY680__.tick(.05);__CITY680__.saveNow()}')
 assert pg.evaluate('()=>{let C=__CITY680__,ids=C.state().zones.flatMap(z=>z.tokens.map(t=>t.id));return ids.length===new Set(ids).size&&C.networkInfo().balanced}')
 assert pg.evaluate('''()=>Array.from({length:171},(_,i)=>localStorage.getItem("hotel.qa.sentinel."+i)===JSON.stringify({i,val:"old-data-"+i})).every(Boolean)''')
 report={'source':'published M6.9.0 dist','target':pg.evaluate('()=>__CITY680__.build'),'oldCash':before['cash'],'exactCashRoomsStaffWarehouseEarnedShipped':True,'projectPaidTicks':p0['cur']['sales']['paidTicks'],'projectSalesBefore':p0['cur']['sales']['earned'],'namespaceSentinels':171,'namespacePreserved':True,'oldDraftUnavailable':'M690 did not persist candidate or free flag; no speculative reconstruction','networkBalancedAfter120Sec':True,'consoleErrors':errs,'diagErrors':pg.evaluate('()=>__CITY680__.diag.errors')}
 assert not errs and not report['diagErrors'],report
 (OUT/'legacy_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False));b.close()
srv.shutdown()
