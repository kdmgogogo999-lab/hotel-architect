#!/usr/bin/env python3
from runner_common import *
from playwright.sync_api import sync_playwright
OUT=Path('/workspace/scratch/8dfaa673cc93/city-qa-runs/m6915-visual');OUT.mkdir(exist_ok=True)
srv,port=server();url=f'http://127.0.0.1:{port}/index.html'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CITY_QA_CHROMIUM','/tmp/chromium'),args=WEBGL_OFF)
 ctx=new_ctx(b,6910);pg=ctx.new_page();errs=boot(pg,url)
 a=pg.evaluate('(p)=>__QA300__.qA(p)',{'type':'quality','seed':6910,'cold':False,'boost':12000000})
 pg.reload(wait_until='load');pg.wait_for_function('()=>__CITY680__&&__CITY680__.diag.ready');pg.evaluate(AGENT_JS)
 q=pg.evaluate('(p)=>__QA300__.qB(p)',{'type':'quality','seed':6910,'partA':a['checkpoint']})
 assert q['reloadCheck']['ok'] and q['strict']['ok'],(q['reloadCheck'],q['strict'])
 frames=[]
 for zi in range(5):
  pg.locator(f'#zoneRail [data-zone="{zi}"]').click()
  pg.evaluate('()=>{__CITY680__.debugTick(.001,1);__CITY680__.renderAt(3)}')
  r=pg.evaluate('()=>__CITY680__.diag.corridorRender')
  assert r['zone']==zi,r
  if zi==0:assert r['rollers']>0 and r['roomBelts']>0,r
  else:assert r['rollers']==r['roomBelts']==0,r
  if zi==2:
   assert r['vehicleLane']>0,r
   r=pg.evaluate('''()=>{let C=__CITY680__;for(let i=0;i<240;i++){C.debugTick(.05,1);C.renderAt(3+i*.05);if(C.diag.corridorRender.carts>0)break;}return C.diag.corridorRender;}''')
   assert r['carts']>0,r
  elif zi!=0:assert r['pedestrian']>0,r
  pg.screenshot(path=str(OUT/f'zone{zi+1}.png'))
  frames.append(r)
 assert not errs and not pg.evaluate('()=>__CITY680__.diag.errors'),errs
 report={'build':pg.evaluate('()=>__CITY680__.build'),'allFive':True,'frames':frames,'reload':q['reloadCheck'],'strict':q['strict']['ok'],'network':pg.evaluate('()=>__CITY680__.networkInfo()'),'consoleErrors':errs}
 (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False));b.close()
srv.shutdown()
