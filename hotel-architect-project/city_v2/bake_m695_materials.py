#!/usr/bin/env python3
"""Pack verified photogrammetric CC0 diffuse maps into an offline texture strip."""
import sys,json,hashlib
from pathlib import Path
from PIL import Image,ImageOps,ImageEnhance
HERE=Path(__file__).resolve().parent
ROOT=Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parents[2]/'city-qa-runs'/'refs'/'polyhaven'
entries=json.loads((ROOT/'manifest.json').read_text())
byid={e['id']:e for e in entries}
rows=[('smooth_concrete_floor',(82,87,90)),('wood_floor',(117,94,70)),('concrete_floor_01',(105,109,109)),('dirty_carpet',(61,65,79)),('terrazzo_tiles',(157,157,150)),('asphalt_floor',(49,52,54))]
size=192;out=Image.new('RGB',(size*len(rows),size))
for i,(id,palette) in enumerate(rows):
 e=byid[id];raw=(ROOT/(id+'.jpg')).read_bytes()
 assert hashlib.sha256(raw).hexdigest()==e['sha256'] and e['license']=='CC0 1.0'
 im=Image.open(ROOT/(id+'.jpg')).convert('RGB')
 im=ImageOps.fit(im,(size,size),method=Image.Resampling.LANCZOS)
 # Keep scanned microstructure and subtle original coloration; consistent project-grade tone.
 g=ImageOps.grayscale(im);g=ImageOps.autocontrast(g,cutoff=1)
 colored=ImageOps.colorize(g,tuple(max(0,v-27) for v in palette),tuple(min(255,v+27) for v in palette))
 im=Image.blend(colored,ImageEnhance.Color(im).enhance(.28),.16)
 out.paste(im,(size*i,0))
p=HERE/'src/city_m695_materials.webp';out.save(p,'WEBP',quality=89,method=6)
(HERE/'city_m695_material_sources.json').write_text(json.dumps({'license':'Poly Haven CC0 1.0 (official asset pages and verified source checksums)','bake':{'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'tileSize':size,'order':[x[0] for x in rows]},'sources':[byid[x[0]] for x in rows]},indent=2))
print('MATERIALS',p.stat().st_size)
