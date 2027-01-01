#!/usr/bin/env python3
"""Bake verified CC0 industry models into 2:1 isometric transparent sprites.
No runtime WebGL/network. No 1st-hotel files modified."""
import os,json,hashlib,base64,io,functools,http.server,threading,socketserver,shutil
from pathlib import Path
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]; WORK=ROOT/'city-qa-runs'/'refs'; SRC=HERE/'src'
RUNTIME=ROOT/'.city-qa-runtime'/'node_modules'/'three'
records=json.loads((WORK/'selected.json').read_text())
ASSETS={r['key']:r for r in records}
for r in records:
 p=WORK/'glb'/(r['id'].replace('/','__')+'.glb')
 assert r['licenseId']=='cc0-1.0' and p.stat().st_size==r['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'],r['key']
def model(k,s=1,dx=0,dz=0,rot=0,dy=0):
 return {'model':ASSETS[k]['id'],'s':s,'dx':dx,'dz':dz,'rotY':rot,'dy':dy}
def proc(k,dx=0,dz=0,**kw):return {'proc':k,'dx':dx,'dz':dz,**kw}
specs=[]
def add(k,parts,target=148):specs.append({'key':k,'targetW':target,'parts':parts})
# Individual work props where the simulation needs spatially separate moving/working objects.
for k in ASSETS: add('z345_'+k,[model(k)],162 if k in ('cargo_plane','barge','tugboat','bank_car') else 144)
# Room equipment composites positioned on the same base as the original room sprites.
add('trade_cargo',[model('cargo_pallet',.54,-.33,-.12),model('cargo_pallet',.40,.30,-.15,90),model('cargo_dolly',.48,.16,.32),proc('stack_light',-.40,-.36)],155) # no roller loading deck outside factory
add('trade_container_red',[proc('cargo_container',-.33,-.12,color='#a55842'),proc('cargo_container',.29,-.12,color='#306978'),model('cargo_dolly',.35,.1,.42),proc('gantry',0,-.25,w=.95,h=.78,d=.45)],158)
add('trade_gantry',[proc('gantry',0,-.16,w=1.05,h=.94,d=.5),model('cargo_dolly',.53,.18,.22),model('guidance',.26,-.38,.30),proc('stack_light',.4,-.28)],160)
add('game_cabinet',[proc('game_desk',0,-.06),model('arcade_pad',.38,.35,.35),model('arcade_case',.26,-.40,.29)],153)
add('game_arch',[proc('game_cabinet',-.29,-.15,color='#386887'),proc('game_cabinet',.25,-.15,color='#6f497c'),model('arcade_token',.30,.32,.32),model('arcade_pad',.33,-.28,.34)],158)
add('game_trophy',[proc('game_desk',0,-.15),model('arcade_trophy',.27,.33,.34),model('arcade_case',.36,-.35,.33),model('arcade_halo',.62,0,-.14,0,.62)],152)
add('bank_hall',[proc('bank_counter',0,-.13),model('bank_kiosk',.38,-.38,.28),model('bank_gate',.43,.40,.32)],155)
add('bank_vault',[proc('bank_safe',0,-.10),model('bank_gold',.40,.34,.25),model('bank_scale',.3,-.30,.26)],153)
add('bank_exchange',[proc('bank_counter',0,-.17),model('bank_scale',.26,-.31,.24),model('bank_gold',.32,.25,.25),model('bank_kiosk',.35,.40,-.10)],158)
# Existing render pipeline, adding original industrial bank geometry (no model/source copying).
html=(HERE/'bake'/'harness_m684.html').read_text()
inject="""
function procCargoContainer(o){
 const g=new THREE.Group(),mat=P(o.color||'#425a64',.68,.36),rib=P('#79858a',.6,.5),d=.57,w=.48,h=.36;
 g.add(box(w,h,d,mat,0,h/2,0));for(let j=0;j<10;j++){let z=-d/2+.035+j*(d-.07)/9;for(const x of [-w/2-.007,w/2+.007])g.add(box(.014,h*.93,.015,rib,x,h*.5,z));}
 g.add(box(w,.028,d,rib,0,.02,0));for(const x of [-w*.46,w*.46])g.add(box(.025,h,.035,rib,x,h/2,d/2+.015));
 for(const x of [-w*.22,w*.22]){g.add(box(.017,h*.89,.022,rib,x,h/2,d/2+.014));g.add(box(.1,.025,.025,rib,x,.17,d/2+.03));}
 return g;
}
function procGameDesk(o){
 const g=new THREE.Group(),top=P('#636e7a',.62,.25),metal=P('#212832',.48,.65),lcd=P('#16415b',.36,.1,0x1e8bc8,.7),white=P('#d7e5ed',.4,.1,0x96c6ed,.2),seat=P('#303c49',.8,.05);
 g.add(box(1.10,.055,.51,top,0,.52,-.03));
 for(const x of [-.50,.50])for(const z of [-.24,.18])g.add(box(.055,.49,.055,metal,x,.25,z));
 for(const x of [-.28,.28]){
   g.add(box(.36,.24,.05,metal,x,.73,-.16));g.add(box(.32,.20,.056,lcd,x,.73,-.126));
   for(let i=0;i<3;i++)g.add(box(.235-i*.045,.012,.002,white,x-.035,.79-i*.045,-.095));
   g.add(box(.045,.085,.045,metal,x,.57,-.16));g.add(box(.14,.025,.11,metal,x,.555,-.16));
   g.add(box(.23,.025,.10,metal,x,.555,.13));for(let k=0;k<5;k++)g.add(box(.035,.006,.065,white,x-.09+k*.045,.57,.13));
   g.add(box(.055,.022,.08,metal,x+.155,.557,.13));g.add(box(.17,.38,.28,metal,x+.19,.19,-.12));g.add(box(.012,.20,.03,lcd,x+.20,.19,.025));
   g.add(box(.23,.06,.24,seat,x,.29,.34));g.add(box(.23,.29,.055,seat,x,.43,.46));g.add(box(.045,.25,.045,metal,x,.14,.34));g.add(box(.25,.035,.22,metal,x,.035,.34));
 }return g;
}
function procGameCabinet(o){
 const g=new THREE.Group(),side=P(o.color||'#355a76',.55,.2),dark=P('#202632',.48,.5),screen=P('#185a76',.33,.05,0x35c9ef,.80),light=P('#c2ebf3',.45,.1,0x65d7ff,.8),warm=P('#e0a04a',.48,.14);
 g.add(box(.41,.68,.38,side,0,.34,0));g.add(box(.37,.20,.055,dark,0,.49,.194));g.add(box(.32,.155,.061,screen,0,.49,.228));
 for(let i=0;i<4;i++){g.add(box(.035,.035,.004,light,-.11+i*.072,.47+Math.sin(i)*.04,.261));}
 g.add(box(.42,.055,.25,dark,0,.33,.28));g.add(box(.037,.08,.037,dark,-.12,.39,.29));
 for(const x of [.01,.08,.15]){let b=new THREE.Mesh(new THREE.SphereGeometry(.023,10,7),warm);b.position.set(x,.37,.32);g.add(b);}
 g.add(box(.40,.085,.04,light,0,.66,.195));g.add(box(.22,.08,.03,dark,0,.17,.207));g.add(box(.055,.035,.04,warm,-.07,.17,.23));return g;
}
function procBankCounter(o){
 const g=new THREE.Group();const wood=P('#8d7157',.7,.0),marble=P('#d9dedc',.55,.1),steel=P('#495b66',.36,.65),screen=P('#163e4f',.35,.15,0x268cc4,.65);
 g.add(box(1.05,.10,.45,marble,0,.59,0));g.add(box(1.05,.49,.39,wood,0,.29,0));g.add(box(1.08,.06,.44,steel,0,.03,0));
 for(const x of [-.30,.30]){g.add(box(.32,.20,.04,steel,x,.77,-.11));g.add(box(.28,.15,.046,screen,x,.78,-.075));g.add(box(.05,.12,.05,steel,x,.66,-.1));g.add(box(.22,.025,.12,steel,x,.655,.12));g.add(box(.16,.024,.11,marble,x+.12,.655,.12));g.add(box(.06,.22,.04,steel,x+.21,.74,.18));}
 g.add(box(.06,.35,.45,marble,0,.80,0));g.add(box(.19,.15,.20,steel,.43,.70,-.19));g.add(box(.12,.018,.12,marble,.43,.79,-.19));return g;
}
function procBankSafe(o){
 const g=new THREE.Group(),steel=P('#697883',.35,.76),frame=P('#444e57',.48,.70),door=P('#a7b1b7',.31,.75),gold=P('#af8644',.33,.75);
 g.add(box(.90,.86,.52,frame,0,.43,-.04));g.add(box(.83,.78,.07,steel,0,.43,.24));
 const d=new THREE.Mesh(new THREE.CylinderGeometry(.30,.30,.055,32),door);d.rotation.x=Math.PI/2;d.position.set(0,.43,.299);g.add(d);
 const ring=new THREE.Mesh(new THREE.TorusGeometry(.19,.016,8,32),gold);ring.position.set(0,.43,.337);g.add(ring);
 for(let i=0;i<6;i++){let a=i*Math.PI/3;let beam=box(.026,.36,.025,steel,0,.43,.343);beam.rotation.z=a;g.add(beam);let riv=new THREE.Mesh(new THREE.SphereGeometry(.025,8,6),frame);riv.position.set(Math.cos(a)*.28,.43+Math.sin(a)*.28,.35);g.add(riv)}
 for(const y of [.19,.68])g.add(box(.11,.13,.10,gold,.36,y,.291));g.add(box(.84,.05,.55,door,0,.87,-.02));return g;
}
"""
html=html.replace('const PROC = {',inject+'\nconst PROC = {\n  bank_counter: procBankCounter, bank_safe: procBankSafe, cargo_container:procCargoContainer, game_desk:procGameDesk, game_cabinet:procGameCabinet,',1)
(workhtml:=WORK/'harness691.html').write_text(html)
vendor=WORK/'vendor';vendor.mkdir(exist_ok=True)
if not (vendor/'three.module.js').exists():shutil.copyfile(RUNTIME/'build'/'three.module.js',vendor/'three.module.js')
if not (vendor/'addons').exists():shutil.copytree(RUNTIME/'examples'/'jsm',vendor/'addons')
class Server(socketserver.TCPServer):allow_reuse_address=True
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=Server(('127.0.0.1',0),functools.partial(Handler,directory=str(WORK)));threading.Thread(target=srv.serve_forever,daemon=True).start()
cells=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CITY_QA_CHROMIUM','/tmp/chromium'),args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
 pg=b.new_page(viewport={'width':600,'height':600});errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/harness691.html',wait_until='load')
 try:pg.wait_for_function('()=>window.__M684_READY__===true',timeout=15000)
 except Exception:raise RuntimeError(errors)
 for spec in specs:
  r=pg.evaluate('(s)=>window.__M684_BAKE__(s)',[spec])[0]
  if r.get('error'):raise RuntimeError(spec['key']+r['error'])
  im=Image.open(io.BytesIO(base64.b64decode(r['url'].split(',',1)[1]))).convert('RGBA')
  box=im.getchannel('A').getbbox();assert box and box[0]>0 and box[1]>0 and box[2]<192 and box[3]<320,(r['key'],box)
  cells.append((r['key'],im,box));print(r['key'],box,flush=True)
 b.close()
srv.shutdown()
cols=7;rows=(len(cells)+cols-1)//cols;W,H=cols*192,rows*320
atlas=Image.new('RGBA',(W,H));sprites={};sheet=Image.new('RGB',(W,rows*270),(17,22,35));d=ImageDraw.Draw(sheet)
for i,(k,im,box) in enumerate(cells):
 x=i%cols*192;y=i//cols*320;atlas.paste(im,(x,y));sprites[k]=[i%cols,i//cols]
 thumb=im.crop(box);thumb.thumbnail((182,224));xx=x+(192-thumb.width)//2;yy=i//cols*270+(230-thumb.height)//2;sheet.paste(thumb,(xx,yy),thumb);d.text((x+4,i//cols*270+238),k,fill='#b4e0fd')
out=SRC/'city_m691_atlas.webp';atlas.save(out,'WEBP',quality=88,method=6);sheet.save(WORK/'city_m691_sheet.png')
meta={'v':'M6.9.1','file':out.name,'w':W,'h':H,'cw':192,'ch':320,'ax':96,'ay':256,'designW':144,'cols':cols,'rows':rows,'sprites':sprites,'count':len(cells),'license':'CC0 1.0 Universal and original procedural bank meshes','models':[x['id'] for x in records]}
(SRC/'city_m691_meta.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1))
(HERE/'city_m691_atlas_sources.json').write_text(json.dumps({'license':'CC0 1.0 Universal + original procedural bank geometry','atlas_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'atlas_bytes':out.stat().st_size,'models':records,'used_composites':specs},ensure_ascii=False,indent=2))
print('BAKED',len(cells),out.stat().st_size,'bytes')
