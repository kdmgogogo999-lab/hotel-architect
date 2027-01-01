#!/usr/bin/env python3
from runner_common import *
from playwright.sync_api import sync_playwright
OUT=Path('/workspace/scratch/8dfaa673cc93/city-qa-runs/m6915-network');OUT.mkdir(parents=True,exist_ok=True)
srv,port=server();url=f'http://127.0.0.1:{port}/index.html'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CITY_QA_CHROMIUM','/tmp/chromium'),args=WEBGL_OFF)
 ctx=new_ctx(b,69611);pg=ctx.new_page();errs=boot(pg,url)
 def snap():
  return pg.evaluate('()=>{const C=__CITY680__,s=C.state();return {cash:s.cash,net:C.networkInfo(),z:s.zones.map(z=>({earned:z.earned,shipped:z.shipped,tr:z.truck.id,settled:z.truck.settledId,state:z.truck.st,ids:z.tokens.map(t=>t.id)}))}}')
 def advance(t):
  return pg.evaluate('(t)=>{const C=__CITY680__;let max=0;for(let i=0;i<Math.round(t/.05);i++){C.tick(.05);if(!C.networkInfo().balanced)throw new Error("order conservation");}C.debugTick(.001,1);return C.networkInfo()}',t)
 def until(pred,limit=800):
  for i in range(limit):
   q=snap()
   if pred(q):return q
   advance(1)
  raise AssertionError(q)
 # Accumulate 15k organically from 100k new-game starting cash.
 initial=until(lambda q:q['cash']>=115000)
 pg.locator('#zoneRail [data-zone="2"]').click();pg.locator('#zoneLock [data-act="unlock"]').click()
 pg.locator('#buildBtn').click();pg.locator('#sheetBody [data-act="build"][data-def="cargo"]').click()
 first=until(lambda q:q['net']['fulfilled']>=3,limit=600)
 assert first['net']['issued']>=first['net']['fulfilled'] and first['net']['feeNet']>0
 assert first['net']['feeNet']<=first['z'][2]['earned']
 pg.locator('#whInfo').click();assert '공장 → 무역 운송 계약' in pg.locator('#sheetBody').inner_text()
 pg.screenshot(path=str(OUT/'contract.png'));pg.locator('#sheetClose').click()
 # Save/reload at actual in-flight network work. Atomic cash, exact order count and token identifiers.
 before=until(lambda q:q['net']['moving']+q['net']['stock']+q['net']['loaded']>0)
 assert pg.evaluate('()=>__CITY680__.saveNow()')
 pg.reload(wait_until='load');pg.wait_for_function('()=>__CITY680__&&__CITY680__.diag.ready')
 after=snap()
 assert before['net']==after['net'] and before['cash']==after['cash'],(before,after)
 advance(120);p= snap()
 ids=sum([z['ids'] for z in p['z']],[]);assert len(ids)==len(set(ids)),ids
 # Failure injection while actual factory/trade transactions are ready.
 ready=until(lambda q:q['z'][0]['state']=='ready' or q['z'][2]['state']=='ready',limit=150)
 check=pg.evaluate('''()=>{const C=__CITY680__,s=C.state(),before=C.networkInfo(),cash=s.cash,earned=s.zones.map(z=>z.earned),orig=Storage.prototype.setItem;Storage.prototype.setItem=function(){throw new Error("network failure injection")};
 for(let i=0;i<160;i++)C.tick(.05);const a=C.networkInfo(),blocked=(s.cash===cash&&s.zones.every((z,i)=>z.earned===earned[i])&&a.issued===before.issued&&a.fulfilled===before.fulfilled&&a.feeNet===before.feeNet&&a.balanced);
 Storage.prototype.setItem=orig;return {blocked,before,after:a}}''')
 assert check['blocked'],check
 resumed=until(lambda q:q['net']['fulfilled']>check['before']['fulfilled'] and q['net']['issued']>check['before']['issued'],limit=160)
 assert resumed['net']['balanced'] and resumed['net']['feeNet']<=resumed['z'][2]['earned']
 report={'build':pg.evaluate('()=>__CITY680__.build'),'moneyCheat':False,'initialOrganicCash':initial['cash'],'first':first['net'],'reloadExact':before['net']==after['net'],'tokenIdsUnique':True,'storageFailure':check,'resumed':resumed['net'],'earnedFactory':resumed['z'][0]['earned'],'earnedTrade':resumed['z'][2]['earned'],'consoleErrors':errs,'diagErrors':pg.evaluate('()=>__CITY680__.diag.errors')}
 assert not errs and not report['diagErrors'],report
 (OUT/'network_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False));b.close()
srv.shutdown()
