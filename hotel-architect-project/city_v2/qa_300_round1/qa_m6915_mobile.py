#!/usr/bin/env python3
from runner_common import *
from playwright.sync_api import sync_playwright
import statistics
OUT=Path('/workspace/scratch/8dfaa673cc93/city-qa-runs/m6915-mobile');OUT.mkdir(parents=True,exist_ok=True)
srv,port=server();url=f'http://127.0.0.1:{port}/index.html'
def taps(pg,sel):
 el=pg.locator(sel).first;el.scroll_into_view_if_needed();box=el.bounding_box();assert box,(sel,box)
 pg.touchscreen.tap(box['x']+box['width']/2,box['y']+box['height']/2)
def check(pg):
 return pg.evaluate('''()=>{let c=document.getElementById("cityCanvas"),v=c.getBoundingClientRect(),r=document.getElementById("zoneRail").getBoundingClientRect(),d=document.getElementById("dock").getBoundingClientRect(),b=[...document.querySelectorAll(".zone-btn")].map(e=>e.getBoundingClientRect());return {canvas:[c.width,c.height,c.clientWidth,c.clientHeight],viewport:[v.width,v.height],rail:[r.x,r.right,r.top,r.bottom],zoneButtons:b.map(x=>[x.x,x.right,x.width,x.height]),dock:[d.top,d.bottom],body:[document.documentElement.clientWidth,document.documentElement.clientHeight,document.documentElement.scrollWidth,document.documentElement.scrollHeight],diag:__CITY680__.diag.errors.slice()}}''')
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CITY_QA_CHROMIUM','/tmp/chromium'),args=WEBGL_OFF)
 reports=[]
 for width,height,dpr in [(360,640,3),(384,824,2),(412,915,2.625)]:
  ctx=b.new_context(viewport={'width':width,'height':height},device_scale_factor=dpr,locale='ko-KR',has_touch=True,is_mobile=True)
  ctx.add_init_script(seed_init_script(width*height));ctx.add_init_script("(()=>{let h;Object.defineProperty(window,'__CITY680__',{configurable:true,get(){return h},set(v){h=v;if(v&&v.debugFreeze)v.debugFreeze(true)}})})()")
  pg=ctx.new_page();errs=boot(pg,url)
  # Real touchscreen cold opening to first purchase, then QA-only boost to inspect all zones.
  taps(pg,'#zoneRail [data-zone="1"]');taps(pg,'#zoneLock [data-act="unlock"]');taps(pg,'#buildBtn');taps(pg,'#sheetBody [data-act="build"][data-def="app"]')
  assert pg.evaluate('()=>__CITY680__.state().cash')==20000
  taps(pg,'#hireBtn');assert pg.locator('.draft-hero').is_visible()
  pg.screenshot(path=str(OUT/f'{width}x{height}-draft.png'));taps(pg,'#sheetClose')
  pg.evaluate('()=>{__CITY680__.debugSetCash(20000000)}')
  # Use touch to unlock each zone and build first distinct facility.
  for i,fac in [(2,'cargo'),(3,'studio'),(4,'window')]:
   taps(pg,f'#zoneRail [data-zone="{i}"]');taps(pg,'#zoneLock [data-act="unlock"]');taps(pg,'#buildBtn');taps(pg,f'#sheetBody [data-act="build"][data-def="{fac}"]')
  pg.evaluate('()=>{__CITY680__.debugFreeze(false)}')
  results=[]
  for i in range(5):
   taps(pg,f'#zoneRail [data-zone="{i}"]');pg.wait_for_timeout(180)
   q=check(pg);assert q['canvas'][0]==2*q['canvas'][2] and q['canvas'][1]==2*q['canvas'][3],q
   assert q['canvas'][2]==width and q['viewport'][1]>240 and q['body'][2]==q['body'][0] and q['body'][3]==q['body'][1],q
   assert all(x[2]>=44 and x[3]>=44 and x[0]>=0 and x[1]<=width for x in q['zoneButtons']),q
   if width==360:
    pg.screenshot(path=str(OUT/f'{width}x{height}-zone{i+1}.png'))
   timing=pg.evaluate('''()=>new Promise(resolve=>{let a=[],last=performance.now(),begin=last;function f(t){a.push(t-last);last=t;if(t-begin>1400){let x=a.slice(3).sort((a,b)=>a-b);resolve({n:x.length,median:x[Math.floor(x.length*.5)],p95:x[Math.floor(x.length*.95)],max:x[x.length-1]});}else requestAnimationFrame(f);}requestAnimationFrame(f);})''')
   results.append({'zone':i+1,'layout':q,'frameMs':timing})
  taps(pg,'#watchBtn');assert not pg.locator('#zoneRail').is_visible();taps(pg,'#watchBtn');assert pg.locator('#zoneRail').is_visible()
  assert not errs,errs
  reports.append({'viewport':[width,height,dpr],'freshTouchPurchase':True,'allFive':True,'zones':results,'errors':errs})
  ctx.close()
 b.close()
 report={'build':'M6.9.15','note':'Chromium mobile device emulation, actual touchscreen events, not Android physical FPS; RAF timings are host only','reports':reports}
 (OUT/'mobile_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps([{'viewport':r['viewport'],'frameMs':[z['frameMs'] for z in r['zones']]} for r in reports],ensure_ascii=False))
srv.shutdown()
