#!/usr/bin/env python3
from runner_common import *
from playwright.sync_api import sync_playwright
OUT=Path('/workspace/scratch/8dfaa673cc93/city-qa-runs/m692-visual');OUT.mkdir(parents=True,exist_ok=True)
srv,port=server();url=f'http://127.0.0.1:{port}/index.html'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CITY_QA_CHROMIUM','/tmp/chromium'),args=WEBGL_OFF)
 ctx=new_ctx(b,384824);pg=ctx.new_page();errs=boot(pg,url)
 a=pg.evaluate('(p)=>__QA300__.qA(p)',{'type':'quality','seed':384824,'cold':False,'boost':12000000})
 pg.reload(wait_until='load');pg.wait_for_function('()=>__CITY680__&&__CITY680__.diag.ready');pg.evaluate(AGENT_JS)
 q=pg.evaluate('(p)=>__QA300__.qB(p)',{'type':'quality','seed':384824,'partA':a['checkpoint']})
 assert q['reloadCheck']['ok'] and q['strict']['ok'],(q['reloadCheck'],q['strict'])
 profits=pg.evaluate('()=>[2,3,4].map(i=>{let z=__CITY680__.state().zones[i],t=z.truck;return {i,earned:z.earned,gross:t.lastGross,cost:t.lastCost,net:t.lastPay,mode:t.mode}})')
 assert all(x['earned']>0 and x['gross']-x['cost']==x['net'] and x['cost']>0 for x in profits),profits
 # The journal either shows every milestone already reached or no fabricated story
 pg.locator('#newsBtn').click();assert pg.locator('#sheetTitle').inner_text().find('도시 일지')>=0
 news=pg.evaluate('()=>__CITY680__.state().news.map(x=>x.id)')
 assert len(news)==len(set(news)) and 'network-all' in news and 'first-settle-2' in news,news
 pg.screenshot(path=str(OUT/'journal.png'));pg.locator('#sheetClose').click()
 pg.locator('#zoneRail [data-zone="2"]').click();pg.locator('#whInfo').click()
 assert pg.locator('.profit-card').is_visible();pg.screenshot(path=str(OUT/'settlement.png'));pg.locator('#sheetClose').click()
 # Failure injection on a REAL ready trade shipment. No successful write may count as revenue.
 check=pg.evaluate('''()=>{const C=__CITY680__,z=C.state().zones[2];let guard=0;while(z.truck.st!=="ready"&&guard++<10000)C.tick(.05);
 if(z.truck.st!=="ready")return {found:false};
 let before=z.earned,id=z.truck.id,gross=z.truck.val,prevId=z.truck.settledId,orig=Storage.prototype.setItem;
 Storage.prototype.setItem=function(){throw new Error("simulated storage failure")};
 for(let i=0;i<100;i++)C.tick(.05);
 const rollback=(z.earned===before&&z.truck.id===id&&z.truck.settledId===prevId&&z.truck.st==="ready");
 Storage.prototype.setItem=orig;guard=0;while(z.truck.settledId!==id&&guard++<200)C.tick(.05);
 const once=(z.truck.settledId===id&&z.earned-before===z.truck.lastPay&&z.truck.lastGross===gross);
 return {found:true,rollback,once,net:z.truck.lastPay,expense:z.truck.lastCost,gross}
 }''')
 assert check['found'] and check['rollback'] and check['once'],check
 # Observe mode UI not altering state
 pg.evaluate('()=>__CITY680__.debugFreeze(false)');pg.locator('#watchBtn').click();pg.wait_for_timeout(700)
 assert pg.locator('#viewport').evaluate('e=>e.classList.contains("watching")')
 assert not pg.locator('#zoneRail').is_visible();pg.screenshot(path=str(OUT/'observe.png'));pg.locator('#watchBtn').click();assert pg.locator('#zoneRail').is_visible()
 # Journal exact milestone ids survive reload; no duplicated story.
 pg.evaluate('()=>{__CITY680__.debugFreeze(true);__CITY680__.saveNow()}')
 pg.reload(wait_until='load');pg.wait_for_function('()=>__CITY680__&&__CITY680__.diag.ready')
 news2=pg.evaluate('()=>__CITY680__.state().news.map(x=>x.id)')
 assert set(news).issubset(set(news2)) and len(news2)==len(set(news2)),(news,news2)
 report={'build':pg.evaluate('()=>__CITY680__.build'),'profit':profits,'settlementWriteFailure':check,'news':news2,'watch':True,'consoleErrors':errs,'diagErrors':pg.evaluate('()=>__CITY680__.diag.errors')}
 (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False));b.close()
srv.shutdown()
