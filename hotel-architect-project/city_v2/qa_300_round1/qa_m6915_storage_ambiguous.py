#!/usr/bin/env python3
from runner_common import *
from playwright.sync_api import sync_playwright
OUT=Path('/workspace/scratch/8dfaa673cc93/city-qa-runs/m6915-atomic');OUT.mkdir(exist_ok=True)
srv,port=server();url=f'http://127.0.0.1:{port}/index.html'
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CITY_QA_CHROMIUM','/tmp/chromium'),args=WEBGL_OFF)
 ctx=new_ctx(b,999991);pg=ctx.new_page();errs=boot(pg,url)
 report=pg.evaluate('''()=>{const C=__CITY680__,P=Storage.prototype,get=P.getItem,set=P.setItem;
 C.saveNow();const previous=localStorage.getItem('city.v1.state');let wrote=false;
 P.setItem=function(k,v){let x=set.call(this,k,v);if(k==='city.v1.state')wrote=true;return x;};
 P.getItem=function(k){if(k==='city.v1.state'&&wrote)throw new Error('cannot confirm write or restore');return get.call(this,k);};
 let ret=C.upgradeRoom(C.state().zones[0].rooms[0].uid,true);P.getItem=get;P.setItem=set;
 let before=JSON.stringify(C.state());C.tick(15);let frozen=JSON.stringify(C.state())===before;
 return {ret,frozen,restored:localStorage.getItem('city.v1.state')===previous,subsequentSave:C.saveNow(),toast:document.getElementById('toast').textContent};
 }''')
 assert report['ret'] is False and report['frozen'] and report['restored'] and report['subsequentSave'] is False,report
 pg.reload(wait_until='load');pg.wait_for_function('()=>__CITY680__&&__CITY680__.diag.ready')
 assert pg.evaluate('()=>__CITY680__.saveNow()')
 report['reloadRecovered']=True;report['consoleErrors']=errs
 assert not errs
 (OUT/'ambiguous_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False));b.close()
srv.shutdown()
