from runner_common import *
from playwright.sync_api import sync_playwright
OUT=Path('/workspace/scratch/8dfaa673cc93/city-qa-runs/m6915-ux');OUT.mkdir(exist_ok=True)
srv,port=server();url=f'http://127.0.0.1:{port}/index.html'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/tmp/chromium',args=WEBGL_OFF)
 ctx=new_ctx(b,6911);pg=ctx.new_page();errs=boot(pg,url)
 pg.wait_for_function('()=>__CITY680__.atlasInfo().humanReady')
 pg.locator('#zoneRail [data-zone="1"]').click();pg.locator('#zoneLock [data-act="unlock"]').click()
 assert '서버실' in pg.locator('#buildBtn').inner_text()
 pg.locator('#buildBtn').click();assert '시설 추가' in pg.locator('#sheetTitle').inner_text()
 pg.locator('#sheetBody [data-act="build"][data-def="app"]').click()
 pg.locator('#hireBtn').click();pg.locator('#sheetBody [data-act="draftHire"]:not([disabled])').first.click()
 def advance(t):pg.evaluate('(t)=>{let C=__CITY680__;for(let i=0;i<Math.round(t/.05);i++)C.tick(.05);C.debugTick(.001,1)}',t)
 def snap():return pg.evaluate('()=>{let C=__CITY680__,s=C.state(),p=C.projInfo();return{cash:s.cash,server:p.server,phase:p.phase,earned:s.zones.map(z=>z.earned),sale:p.sales,receipts:C.receiptInfo(),rooms:s.zones[1].rooms.length}}')
 assert snap()['server']['cap']==20
 for i in range(1000):
  s=snap()
  if s['cash']>=60000 and s['phase']=='sales':break
  advance(2)
 else:raise AssertionError('server unreachable')
 pg.locator('#serverQuick').click();assert '총 서버 용량' in pg.locator('#sheetBody').inner_text()
 pg.locator('#sheetBody [data-act="openBuild"]').click();card=pg.locator('#sheetBody [data-act="build"][data-def="server"]');assert '+10칸' in card.inner_text()
 old=snap();card.click();new=snap();assert old['cash']-new['cash']==60000 and new['server']['cap']==30
 advance(2);cap=snap();assert cap['sale']['cap']==1800 and cap['server']['tickCap']==1800
 pg.locator('#serverQuick').click();assert '중앙 20 + 시설 10' in pg.locator('#sheetBody').inner_text();pg.screenshot(path=str(OUT/'server_management.png'));pg.locator('#sheetClose').click()
 r0=snap();advance(100);r1=snap();earned=sum(r1['earned'])-sum(r0['earned']);assert r1['receipts']['sumIn']-r0['receipts']['sumIn']==earned,(r0,r1,earned)
 assert r1['receipts']['sumShown']==r1['receipts']['sumIn'] and r1['receipts']['active']<=5
 pg.evaluate('()=>__CITY680__.debugSetCash(100000000)')
 reached=pg.evaluate('''()=>{let C=__CITY680__,guard=0;while(C.slotList().room.length&&guard++<100){let k=C.slotList().room[0].key;if(!C.buildRoom(k,'app'))break;}return{slots:C.slotList().room.length,corr:C.slotList().corridor.length}}''')
 assert reached['slots']==0 and reached['corr']>0,reached
 pg.locator('#buildBtn').click();c0=snap()['cash'];pg.locator('#sheetBody [data-act="extendNearest"]').click();assert c0-snap()['cash']==300
 if pg.locator('#sheetBg').is_visible():pg.locator('#sheetClose').click()
 pg.locator('#zoneRail [data-zone="0"]').click();pg.evaluate('()=>__CITY680__.debugFreeze(false)');pg.wait_for_timeout(500)
 atlas=pg.evaluate('()=>__CITY680__.atlasInfo()');assert atlas['humanCount']==496 and atlas['humanDrawn']>0,atlas
 assert not errs and not pg.evaluate('()=>__CITY680__.diag.errors'),errs
 report={'build':pg.evaluate('()=>__CITY680__.build'),'serverMoneyCheat':False,'serverBuildCash':old['cash'],'serverCapBefore':20,'serverCapAfter':30,'salesCapAfter':1800,'receiptEarned':earned,'receiptRecorded':r1['receipts']['sumIn']-r0['receipts']['sumIn'],'receiptMerged':r1['receipts']['merged']-r0['receipts']['merged'],'noSpaceCTA':True,'animationFrames':496,'errors':errs}
 (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False));b.close()
srv.shutdown()
