#!/usr/bin/env python3
"""M6.9.1 real engine check: independent 5-zone UI, graphics & draft rollback."""
from runner_common import *
from playwright.sync_api import sync_playwright
import pathlib
OUT=Path('/workspace/scratch/8dfaa673cc93/city-qa-runs/m698-visual')
OUT.mkdir(parents=True,exist_ok=True)
srv,port=server();url=f'http://127.0.0.1:{port}/index.html'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CITY_QA_CHROMIUM','/tmp/chromium'),args=WEBGL_OFF)
 ctx=new_ctx(b,244115);pg=ctx.new_page();errs=boot(pg,url)
 pg.wait_for_function('()=>__CITY680__.atlasInfo().industryReady&&__CITY680__.atlasInfo().materialReady&&__CITY680__.atlasInfo().humanReady',timeout=12000)
 # Use actual qA / qB paths for all zone builds & paid reroll/reload.
 p={'type':'quality','seed':244115,'cold':False,'boost':12000000}
 a=pg.evaluate('(p)=>__QA300__.qA(p)',p)
 pg.reload(wait_until='load');pg.wait_for_function('()=>__CITY680__&&__CITY680__.diag.ready');pg.evaluate(AGENT_JS)
 q=pg.evaluate('(p)=>__QA300__.qB(p)',{'type':'quality','seed':244115,'partA':a['checkpoint']})
 assert q['reloadCheck']['ok'] and q['reloadCheck']['candsSame'] and not q['reloadCheck']['freeRerollReset'],q['reloadCheck']
 assert all(q['final']['unlocked']),q['final']
 # Visual snapshots: actual browser rendering on all five zones.
 # Allow normal frame drawing, use timed simulation only in local QA.
 pg.evaluate('()=>__CITY680__.debugFreeze(false)')
 frames={}
 for i in range(5):
  pg.locator(f'#zoneRail [data-zone="{i}"]').click()
  pg.wait_for_timeout(350)
  pg.evaluate('()=>__CITY680__.debugTick(.05,1)')
  pg.wait_for_timeout(350)
  pg.screenshot(path=str(OUT/f'zone{i+1}.png'))
  frames[str(i+1)]=pg.evaluate('()=>({cur:__CITY680__.state().cur,hud:document.getElementById("hudStat").innerText,bar:document.getElementById("whLbl").textContent,truck:document.getElementById("whTruckTxt").textContent,diag:__CITY680__.diag.errors.slice(-8),industry:__CITY680__.atlasInfo().industryDrawn,material:__CITY680__.atlasInfo().materialDrawn,human:__CITY680__.atlasInfo().humanDrawn,groundCached:__CITY680__.atlasInfo().groundCached,canvas:[document.querySelector("#cityCanvas").width,document.querySelector("#cityCanvas").height,document.querySelector("#cityCanvas").clientWidth,document.querySelector("#cityCanvas").clientHeight]})')
 assert not any(x['diag'] for x in frames.values()),frames
 assert all(x['material']>0 and x['canvas'][0]==2*x['canvas'][2] and x['canvas'][1]==2*x['canvas'][3] for x in frames.values()),frames
 # Transaction rollback under storage failure when hiring/rerolling.
 pg.locator('#zoneRail [data-zone="1"]').click();pg.evaluate('()=>__CITY680__.debugFreeze(true)')
 result=pg.evaluate('''()=>{const C=__CITY680__;C.debugSetCash(1e6);C.openDraftModal(null);let before=JSON.stringify(C.draftInfo().cands),cash=C.state().cash,n=C.state().zones[1].staff.length;
 const orig=Storage.prototype.setItem;Storage.prototype.setItem=function(){throw new Error("QA write failure")};
 let r=C.draftReroll(),a=C.draftHire(0);Storage.prototype.setItem=orig;
 return {r,a,cashEqual:C.state().cash===cash,staffEqual:C.state().zones[1].staff.length===n,candsEqual:JSON.stringify(C.draftInfo().cands)===before,open:C.draftInfo().openSeats}
 }''')
 assert result['r'] is False and result['a'] is False and result['cashEqual'] and result['staffEqual'] and result['candsEqual'],result
 report={'build':pg.evaluate('()=>__CITY680__.build'),'reload':q['reloadCheck'],'frames':frames,'rollback':result,'consoleErrors':errs}
 (OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False))
 b.close()
srv.shutdown()
