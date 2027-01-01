from runner_common import *
from playwright.sync_api import sync_playwright
OUT=Path('/workspace/scratch/8dfaa673cc93/city-qa-runs/m6915-qa10-report');OUT.mkdir(exist_ok=True)
srv,port=server();url=f'http://127.0.0.1:{port}/index.html'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/tmp/chromium',args=WEBGL_OFF)
 ctx=new_ctx(b,95100);pg=ctx.new_page();errs=boot(pg,url)
 assert pg.locator('#qaSpeedBtn').inner_text()=='10×'
 pg.evaluate('()=>__CITY680__.debugFreeze(false)');pg.locator('#qaSpeedBtn').click()
 def ratio(t):
  s0=pg.evaluate('()=>__CITY680__.diag.qaSimSeconds');t0=time.monotonic();pg.wait_for_timeout(t);s1=pg.evaluate('()=>__CITY680__.diag.qaSimSeconds');return(s1-s0)/(time.monotonic()-t0)
 one=ratio(1700);pg.locator('#qaSpeedBtn').click();ten=ratio(1700);assert .75<one<1.3 and 7.5<ten<12.5,(one,ten)
 pg.evaluate('()=>__CITY680__.debugFreeze(true)')
 a=pg.evaluate('(p)=>__QA300__.qA(p)',{'type':'quality','seed':95100,'cold':False,'boost':12000000})
 pg.reload(wait_until='load');pg.wait_for_function('()=>__CITY680__&&__CITY680__.diag.ready');pg.evaluate(AGENT_JS)
 q=pg.evaluate('(p)=>__QA300__.qB(p)',{'type':'quality','seed':95100,'partA':a['checkpoint']});assert q['strict']['ok'] and q['reloadCheck']['ok']
 def snap():return pg.evaluate('()=>{let C=__CITY680__,s=C.state();return{cash:s.cash,earned:s.zones.map(z=>z.earned),net:C.networkInfo(),sim:C.diag.qaSimSeconds,diag:C.diag.errors}}')
 pg.evaluate('()=>__CITY680__.debugFreeze(false)');s0=snap()
 for i in range(5):pg.locator(f'#zoneRail [data-zone="{i}"]').click();pg.wait_for_timeout(1200)
 s1=snap();delta=[a-b for a,b in zip(s1['earned'],s0['earned'])]
 assert s1['cash']-s0['cash']==sum(delta) and all(n>0 for n in delta) and s1['net']['balanced'] and not errs and not s1['diag'],(s0,s1,delta)
 report={'one':one,'ten':ten,'ratio_10_to_1':ten/one,'allFiveIncome':delta,'cashDelta':s1['cash']-s0['cash'],'simulatedSeconds':s1['sim']-s0['sim'],'boostForFiveZoneQA':12000000,'networkBalanced':True,'errors':errs};(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False));b.close()
srv.shutdown()
