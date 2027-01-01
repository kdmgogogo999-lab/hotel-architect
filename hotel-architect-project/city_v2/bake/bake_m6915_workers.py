import base64,io,json,functools,http.server,socketserver,threading
from pathlib import Path
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent;W=ROOT/'motion-bake'
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=socketserver.TCPServer(('127.0.0.1',0),functools.partial(H,directory=str(W)));threading.Thread(target=srv.serve_forever,daemon=True).start()
specs=[[kind,d,f] for kind in ['factory','engineer','courier','cleaner','office','banker'] for d in range(8) for f in range(9)]+[['courier',d,f] for d in range(8) for f in range(9,17)]
cells=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
 p=b.new_page();p.goto(f'http://127.0.0.1:{srv.server_address[1]}/harness.html');p.wait_for_function('()=>window.__WORKER_READY__')
 for i in range(0,len(specs),8):
  for r in p.evaluate('(s)=>__WORKERS__(s)',specs[i:i+8]):
   im=Image.open(io.BytesIO(base64.b64decode(r['url'].split(',')[1]))).convert('RGBA');bb=im.getchannel('A').getbbox()
   assert bb and bb[0]>0 and bb[1]>0 and bb[2]<128 and bb[3]<160,(r['kind'],r['dir'],r['fr'],bb)
   cells.append((r,im,bb))
 b.close()
srv.shutdown()

atlas=Image.new('RGBA',(24*128,((len(cells)+23)//24)*160));m={}
for i,(r,im,bb) in enumerate(cells):
 x,y=i%24,i//24;atlas.paste(im,(x*128,y*160));m[f"{r['kind']}_{r['dir']}_{r['fr']}"]=[x,y]
out=ROOT/'city_m6915_workers.webp';atlas.save(out,'WEBP',quality=88,method=4)
import hashlib
(ROOT/'city_m6915_workers.json').write_text(json.dumps({'v':'M6.9.15','cw':128,'ch':160,'ax':64,'ay':138,'fitH':110,'count':len(cells),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'sprites':m},separators=(',',':')))
print(len(cells),'actual 3D rendered frames, all alpha boundaries pass',atlas.size)
