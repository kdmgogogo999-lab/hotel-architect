#!/usr/bin/env python3
"""MakeHuman CC0 head geometry + original articulated uniform models, offline 8-way sprite bake."""
import sys,json,hashlib,io,base64,functools,http.server,threading,socketserver,shutil
from pathlib import Path
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];WORK=ROOT/'city-qa-runs'/'refs'/'makehuman'
SOURCE=WORK/'base.obj'
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()=='8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c'
assert 'released under CC0 1.0 Universal' in (WORK/'LICENSE.md').read_text()
v=[];f=[];group=''
for l in SOURCE.read_text().splitlines():
 if l.startswith('v '):v.append([float(t) for t in l.split()[1:4]])
 elif l.startswith('g '):group=l[2:].strip()
 elif l.startswith('f ') and group=='body':
  ids=[int(x.split('/')[0])-1 for x in l.split()[1:]]
  if all(v[i][1]>=6.05 for i in ids):f.append(ids)
a=np.array(v);used=sorted(set(sum(f,[])));mapping={v:i for i,v in enumerate(used)};p=a[used]
# Real anatomical geometry, positive Z faces forward. Scale head width/length uniformly to adult 1.76m body.
s=.25/(p[:,1].max()-p[:,1].min());p=(p-np.array([0,p[:,1].min(),(p[:,2].max()+p[:,2].min())/2]))*s;p[:,1]+=1.49
tri=[]
for row in f:
 rr=[mapping[i] for i in row]
 for j in range(1,len(rr)-1):tri.extend([rr[0],rr[j],rr[j+1]])
(WORK/'head.json').write_text(json.dumps({'vertices':p.flatten().tolist(),'indices':tri},separators=(',',':')))
shutil.copy2(HERE/'bake'/'harness_m698_workers.html',WORK/'harness.html')
(WORK/'vendor').mkdir(exist_ok=True);shutil.copy2(ROOT/'.city-qa-runtime'/'node_modules'/'three'/'build'/'three.module.js',WORK/'vendor'/'three.module.js')
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=socketserver.TCPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(WORK)))
threading.Thread(target=srv.serve_forever,daemon=True).start();port=srv.server_address[1]
kinds=['factory','engineer','courier','cleaner','office','banker'];specs=[[k,d,f] for k in kinds for d in range(8) for f in (range(9) if k=='courier' else range(5))]
cells=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/tmp/chromium',args=['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
 page=b.new_page();page.goto(f'http://127.0.0.1:{port}/harness.html');page.wait_for_function('()=>window.__WORKER_READY__',timeout=20000)
 for i in range(0,len(specs),8):
  for row in page.evaluate('(s)=>window.__WORKERS__(s)',specs[i:i+8]):
   im=Image.open(io.BytesIO(base64.b64decode(row['url'].split(',')[1]))).convert('RGBA')
   bb=im.getchannel('A').getbbox();assert bb and bb[0]>0 and bb[1]>0 and bb[2]<128 and bb[3]<160,(row['kind'],row['dir'],row['fr'],bb)
   cells.append((row['kind'],row['dir'],row['fr'],im,bb))
  if i%40==0:print('baked',i+8,'/',len(specs),flush=True)
 b.close()
srv.shutdown()
cols=16;rows=(len(cells)+cols-1)//cols;atlas=Image.new('RGBA',(cols*128,rows*160));sprites={};sheet=Image.new('RGB',(8*128,len(kinds)*180),(36,45,51));draw=ImageDraw.Draw(sheet)
for i,(k,d,f,im,bb) in enumerate(cells):
 x=i%cols;y=i//cols;atlas.paste(im,(x*128,y*160));sprites[f'{k}_{d}_{f}']=[x,y]
 if f==4:
  si=kinds.index(k);sheet.paste(im,(d*128,si*180),im);draw.text((d*128+3,si*180+160),f'{k} {d}',fill='#f1f2f4')
p=HERE/'src/city_m698_workers.webp';atlas.save(p,'WEBP',quality=87,method=5);sheet.save(WORK/'worker_sheet.png')
m={'v':'M6.9.8','cw':128,'ch':160,'ax':64,'ay':138,'fitH':110,'sprites':sprites,'count':len(cells),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
(HERE/'src/city_m698_workers.json').write_text(json.dumps(m,separators=(',',':')))
(HERE/'city_m698_worker_sources.json').write_text(json.dumps({'head':{'source':'https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/3dobjs/base.obj','sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'license':'CC0 1.0 Universal','license_url':'https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/LICENSE.md','mesh_vertices':len(used),'triangle_count':len(tri)//3},'body':'Original anatomically proportioned articulated uniforms, 6 roles, 8 directions, 4-frame walk + idle + courier carrying walk','sprite_count':len(cells),'sprite_sha256':m['sha256'],'sprite_bytes':p.stat().st_size},indent=2))
print('DONE',len(cells),p.stat().st_size,'bytes',flush=True)
