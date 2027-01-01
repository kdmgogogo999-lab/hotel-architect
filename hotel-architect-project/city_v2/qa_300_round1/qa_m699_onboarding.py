#!/usr/bin/env python3
from runner_common import *
from playwright.sync_api import sync_playwright
OUT=Path('/workspace/scratch/8dfaa673cc93/city-qa-runs/m699-onboarding');OUT.mkdir(parents=True,exist_ok=True)
srv,port=server();url=f'http://127.0.0.1:{port}/index.html'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CITY_QA_CHROMIUM','/tmp/chromium'),args=WEBGL_OFF)
 ctx=new_ctx(b,11518);pg=ctx.new_page();errs=boot(pg,url)
 def snap():
  return pg.evaluate('()=>{const C=__CITY680__,s=C.state(),z=s.zones[1],c=z.proj.cur;return {cash:s.cash,phase:c.phase,t:c.t,dev:c.dev,seats:C.seatList(1),draft:z.draft,stats:c.stats,earned:z.earned,done:z.proj.done,stars:c.stars}}')
 def advance(t):pg.evaluate('(t)=>{for(let i=0;i<Math.round(t/.05);i++)__CITY680__.tick(.05);__CITY680__.debugTick(.001,1)}',t)
 pg.locator('#zoneRail [data-zone="1"]').click();pg.locator('#zoneLock [data-act="unlock"]').click()
 pg.locator('#buildBtn').click();pg.locator('#sheetBody [data-act="build"]:not([disabled])').first.click()
 original=snap()
 advance(20);empty=snap();assert empty['phase']==original['phase']=='plan' and empty['t']==original['t']==0 and empty['dev']==0,(original,empty)
 pg.locator('#hireBtn').click();assert '현재 잔액' in pg.locator('.draft-hero').inner_text()
 def best_card():
  cands=pg.evaluate('()=>__CITY680__.draftInfo().cands');cash=snap()['cash']
  ids=[i for i,c in enumerate(cands) if c['cost']<=cash]
  assert ids,(cands,cash)
  return min(ids,key=lambda i:cands[i]['cost'])
 d0=pg.evaluate('()=>__CITY680__.draftInfo()');assert d0['target']['before']==0
 pg.locator('#sheetBody [data-act="draftHire"][data-i="%d"]'%best_card()).click()
 # The previous hire is still walking, but the gain should include the reserved seat.
 pg.locator('#hireBtn').click();d1=pg.evaluate('()=>__CITY680__.draftInfo()');assert d1['target']['before']==1,d1
 pg.screenshot(path=str(OUT/'reserved_draft.png'))
 advance(20);paused=snap();assert paused['phase']=='plan' and paused['dev']==0 and paused['t']==0,paused
 assert '인재 선택 중' in pg.locator('#pjPhaseTxt').inner_text()
 pg.locator('#sheetBody [data-act="draftHire"][data-i="%d"]'%best_card()).click()
 advance(5);dev=snap();assert dev['phase']=='dev' and dev['dev']>0,dev
 pg.locator('#hireBtn').click();advance(20);devheld=snap();assert devheld['dev']==dev['dev'] and devheld['t']==dev['t'],(dev,devheld)
 pg.locator('#sheetClose').click();advance(5);resumed=snap();assert resumed['dev']>dev['dev'],(dev,resumed)
 # Finish actual first project without cash injection; sales still progress even with draft open.
 for _ in range(200):
  if snap()['phase']=='sales':break
  advance(.5)
 assert snap()['phase']=='sales',snap()
 pg.locator('#hireBtn').click();sale0=snap();advance(6);sale1=snap();assert sale1['earned']>sale0['earned'],(sale0,sale1)
 pg.locator('#sheetClose').click()
 advance(60);final=snap();assert final['done']>=1 and final['earned']>0,final
 report={'build':pg.evaluate('()=>__CITY680__.build'),'moneyCheat':False,'initialCashAfterBuild':original['cash'],'empty20Sec':{k:empty[k] for k in ['phase','dev','t']},'reservedGain':d1['target'],'draftPausePlan':paused['t']==0,'developmentPause':devheld['dev']==dev['dev'],'resume':resumed['dev']>dev['dev'],'salesContinue':sale1['earned']>sale0['earned'],'completed':final['done'],'earned':final['earned'],'remainingCash':final['cash'],'consoleErrors':errs,'diagErrors':pg.evaluate('()=>__CITY680__.diag.errors')}
 assert not errs and not report['diagErrors'],report
 (OUT/'onboarding_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False))
 b.close()
srv.shutdown()
