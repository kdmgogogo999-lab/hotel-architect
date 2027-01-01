from runner_common import *
from playwright.sync_api import sync_playwright
OUT=Path('/workspace/scratch/8dfaa673cc93/city-qa-runs/m6915-business');OUT.mkdir(exist_ok=True)
srv,port=server();url=f'http://127.0.0.1:{port}/index.html'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/tmp/chromium',args=WEBGL_OFF)
 ctx=new_ctx(b,6912);pg=ctx.new_page();errs=boot(pg,url)
 def snap():return pg.evaluate('()=>{let C=__CITY680__,s=C.state();return {cash:s.cash,industry:s.industry,earned:s.zones.map(z=>z.earned),rooms:s.zones.map(z=>z.rooms.length),net:C.networkInfo(),ship:s.zones.map(z=>z.shipped),phase:s.zones[4].truck.st,gamePhase:s.zones[3].truck.st}}')
 seconds=0
 def advance(t):
  global seconds
  pg.evaluate('(t)=>{let C=__CITY680__;for(let i=0;i<Math.round(t/.05);i++){C.tick(.05);let s=C.state(),a=s.industry;if(a.game.gameNet+a.game.serviceNet!==s.zones[3].earned||a.bank.feeNet+a.bank.interestNet!==s.zones[4].earned||a.bank.deposit!==a.bank.loans+a.bank.reserve||!C.networkInfo().balanced||s.cash<0)throw Error("ledger invariant")}C.debugTick(.001,1)}',t);seconds+=t
 def until(pred,label,limit=300):
  for i in range(limit):
   q=snap()
   if pred(q):return q
   advance(5)
  raise AssertionError((label,q))
 def choose(i):pg.locator(f'#zoneRail [data-zone="{i}"]').click()
 def build(fac):
  pg.locator('#buildBtn').click();pg.locator(f'#sheetBody [data-act="build"][data-def="{fac}"]').click()
 def unlock(i,fac,cost):
  until(lambda q:q['cash']>=cost,'afford '+fac);choose(i);pg.locator('#zoneLock [data-act="unlock"]').click();build(fac)
 def worker():
  until(lambda q:q['cash']>=8000,'staff');pg.locator('#hireBtn').click();pg.locator('#sheetBody [data-act="hire"][data-kind="worker"]').click();pg.locator('#sheetClose').click()
 unlock(1,'app',80000);pg.locator('#hireBtn').click();pg.locator('#sheetBody [data-act="draftHire"]:not([disabled])').first.click()
 until(lambda q:q['earned'][1]>0,'software first earned')
 unlock(2,'cargo',115000);worker();until(lambda q:q['net']['fulfilled']>0,'trade contract')
 unlock(3,'studio',160000);worker();first=until(lambda q:q['industry']['game']['totalUnits']>0,'game digital sale')
 assert first['industry']['game']['gameNet']>0 and first['industry']['game']['serviceNet']>0
 pg.locator('#whInfo').click();assert '디지털 판매' in pg.locator('#sheetBody').inner_text();pg.screenshot(path=str(OUT/'game_sales.png'));pg.locator('#sheetClose').click()
 unlock(4,'window',250000);worker();deposits=until(lambda q:q['industry']['bank']['deposit']>0,'bank deposits')
 assert deposits['industry']['bank']['loans']==0 and deposits['industry']['bank']['interestNet']==0
 until(lambda q:q['cash']>=250000,'lending HQ');build('invest')
 after=until(lambda q:q['industry']['bank']['interestNet']>0,'bank interest')
 assert all(n>0 for n in after['earned'])
 pg.locator('#whInfo').click();assert '고객 자금' in pg.locator('#sheetBody').inner_text()
 before_policy=snap();pg.evaluate('()=>{window._si=Storage.prototype.setItem;Storage.prototype.setItem=function(){throw Error("test failure")}}')
 pg.locator('#sheetBody [data-act="bankPolicy"][data-policy="70"]').click()
 pg.evaluate('()=>{Storage.prototype.setItem=window._si;delete window._si}');assert snap()==before_policy
 pg.locator('#sheetBody [data-act="bankPolicy"][data-policy="70"]').click();assert snap()['cash']==before_policy['cash'] and snap()['industry']['bank']['policy']==70
 pg.locator('#sheetClose').click()
 high=until(lambda q:q['ship'][4]>after['ship'][4] and q['industry']['bank']['loans']==min(2000000,int(q['industry']['bank']['deposit']*.7)),'new allocation')
 pg.locator('#whInfo').click();pg.screenshot(path=str(OUT/'bank_interest.png'));pg.locator('#sheetClose').click()
 failures=[]
 for zone in [3,4]:
  pg.evaluate('''(zi)=>{let C=__CITY680__;for(let i=0;i<12000;i++){if(C.state().zones[zi].truck.st==='ready')return;C.tick(.05)}throw Error("ready missing")}''',zone)
  r=pg.evaluate('''(zi)=>{let C=__CITY680__,s=C.state(),a=s.industry,pre={cash:s.cash,earned:s.zones.map(z=>z.earned),bank:JSON.stringify(a.bank),game:[a.game.releaseSeq,a.game.totalUnits,a.game.gameNet,a.game.serviceNet]},orig=Storage.prototype.setItem;Storage.prototype.setItem=function(){throw Error("disk failure")};try{for(let i=0;i<160;i++)C.tick(.05)}finally{Storage.prototype.setItem=orig}let x=C.state(),v=x.industry,post={cash:x.cash,earned:x.zones.map(z=>z.earned),bank:JSON.stringify(v.bank),game:[v.game.releaseSeq,v.game.totalUnits,v.game.gameNet,v.game.serviceNet]};return {pre,post,blocked:JSON.stringify(pre)===JSON.stringify(post),ready:x.zones[zi].truck.st==='ready'}}''',zone)
  assert r['blocked'] and r['ready'],r
  until(lambda x:x['earned'][zone]>r['pre']['earned'][zone],'retry');failures.append({'zone':zone,'blocked':True,'retry':True})
 start=snap();advance(600);end=snap();assert end['cash']-start['cash']==sum(end['earned'])-sum(start['earned']);assert end['industry']['game']['releaseSeq']>first['industry']['game']['releaseSeq']
 assert pg.evaluate('()=>__CITY680__.saveNow()')
 before=snap();pg.reload(wait_until='load');pg.wait_for_function('()=>__CITY680__&&__CITY680__.diag.ready');assert before==snap()
 assert not errs and not pg.evaluate('()=>__CITY680__.diag.errors'),errs
 report={'build':pg.evaluate('()=>__CITY680__.build'),'moneyCheat':False,'simSecondsAtLeast':seconds,'allFiveEarned':end['earned'],'gameFirst':first['industry']['game'],'bankBeforeInvest':deposits['industry']['bank'],'bankAfterInvest':after['industry']['bank'],'bank70':high['industry']['bank'],'long':end,'cashDelta':end['cash']-start['cash'],'earnedDelta':sum(end['earned'])-sum(start['earned']),'failureRollback':failures,'policyFailureRollback':True,'reloadExact':True,'consoleErrors':errs}
 (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False));b.close()
srv.shutdown()
