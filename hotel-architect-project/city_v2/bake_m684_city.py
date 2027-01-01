#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.8.4 — 「나홀로 도시 키우기」 살아있는 공장(트럭 자동출고 · 3직군 모션) 3D 스프라이트 베이크 (city_v2 전용).

  · m671/m682 와 100% 동일한 파이프라인:
      Three.js r160 + ortho 카메라(az 45° · el 30° = 2:1 아이소) · 투명 배경 · 셀 192×320 · 앵커(96,256) · designW 144
      헤드리스 Chromium(SwiftShader) 오프스크린 렌더 → WebP(q86, method 6) 아틀라스.
  · M6.8.4 에 새로 굽는 5종 (전부 OpenAssets CC0 1.0 GLB · candidates JSON 의 bytes/sha256 검증):
      truck        — wave16-3d-vehicles-cars-trucks/vehicle-cargo-box-truck   (출고 박스트럭)
      dock_leveler — wave18-3d-industrial-factory-machinery/factory-loading-dock-leveler (출고 도크 램프)
      crate_stack  — wave10-3d-pirate-harbor/harbor-smuggler-crate-stack       (창고 옆 상자 더미)
      tool_chest   — wave24-3d-modern-airport-runway-equipment/tarmacops-hangar-tool-chest-cabinet (정비 공구함)
      mop_cart     — wave24-3d-hospital-asylum-corridor-props/wardhall-janitor-mop-bucket-cart     (청소 대걸레 카트)
  · 런타임은 WebGL 미사용 — build_city.py 가 아틀라스를 data URI 로 city_m680.js 에 주입한다.

Run: /workspace/tmp/pw/bin/python hotel-architect-project/city_v2/bake_m684_city.py
     (--draft : 임시 시트만 렌더하고 산출물을 덮어쓰지 않는다)
"""
import base64
import functools
import hashlib
import http.server
import io
import json
import os
import shutil
import socketserver
import sys
import threading
import urllib.request
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright  # noqa: E402
from PIL import Image  # noqa: E402

HERE = Path(__file__).resolve().parent           # hotel-architect-project/city_v2
PROJ = HERE.parent
WORK = Path('/workspace/tmp/m684_city')
GLB_DIR = WORK / 'glb'
HARNESS_SRC = HERE / 'bake' / 'harness_m684.html'
HARNESS = WORK / 'harness.html'
VENDOR_SRC = Path('/workspace/tmp/m671_city/vendor')
OUT_ATLAS = HERE / 'src' / 'city_m684_atlas.webp'
OUT_META = HERE / 'src' / 'city_m684_meta.json'
OUT_SOURCES = HERE / 'city_m684_atlas_sources.json'
CAND_JSON = PROJ / 'assets' / 'openassets_factory_m684' / 'openassets_factory_m684_candidates.json'
SHEET_OUT = WORK / 'preview' / '_atlas_m684_sheet.png'

CELL_W, CELL_H = 192, 320
DESIGN_W = 144
COLS = 4

GLB = {
    'truck': 'wave16-3d-vehicles-cars-trucks/vehicle-cargo-box-truck',
    'dock': 'wave18-3d-industrial-factory-machinery/factory-loading-dock-leveler',
    'crate': 'wave10-3d-pirate-harbor/harbor-smuggler-crate-stack',
    'chest': 'wave24-3d-modern-airport-runway-equipment/tarmacops-hangar-tool-chest-cabinet',
    'mop': 'wave24-3d-hospital-asylum-corridor-props/wardhall-janitor-mop-bucket-cart',
}


def single(model, s=1.0, dy=0.0):
    return [{'model': model, 's': s, 'dx': 0, 'dz': 0, 'dy': dy}]


SPRITES = [
    {'base': 'truck',        'frames': 1, 'build': lambda fi: single(GLB['truck'], 1.0), 'targetW': 172,
     'label': '출고 박스트럭 — Vehicle cargo box truck (OpenAssets CC0 1.0)'},
    {'base': 'dock_leveler', 'frames': 1, 'build': lambda fi: single(GLB['dock'], 1.0),  'targetW': 150,
     'label': '출고 도크 레벨러 — Loading Dock Leveler (OpenAssets CC0 1.0)'},
    {'base': 'crate_stack',  'frames': 1, 'build': lambda fi: single(GLB['crate'], 1.0), 'targetW': 140,
     'label': '화물 상자 더미 — Harbor smuggler crate stack (OpenAssets CC0 1.0)'},
    {'base': 'tool_chest',   'frames': 1, 'build': lambda fi: single(GLB['chest'], 1.0), 'targetW': 122,
     'label': '정비 공구함 — Hangar Tool Chest Cabinet (OpenAssets CC0 1.0)'},
    {'base': 'mop_cart',     'frames': 1, 'build': lambda fi: single(GLB['mop'], 1.0),   'targetW': 122,
     'label': '청소 대걸레 카트 — Janitor Mop Bucket Cart (OpenAssets CC0 1.0)'},
]


def used_models():
    used = set()
    for sp in SPRITES:
        for fi in range(sp['frames']):
            for part in sp['build'](fi):
                if part.get('model'):
                    used.add(part['model'])
    return sorted(used)


def ensure_assets():
    cand = json.loads(CAND_JSON.read_text(encoding='utf-8'))
    man = {}
    for c in cand.get('categories', []):
        for key in ('primary', 'alternates'):
            for a in c.get(key, []) or []:
                man[a['id']] = a
    GLB_DIR.mkdir(parents=True, exist_ok=True)
    recs = []
    for mid in used_models():
        a = man.get(mid)
        if not a:
            raise SystemExit('[bake] model not in candidates json: ' + mid)
        fn = GLB_DIR / (mid.replace('/', '__') + '.glb')
        if not fn.exists():
            req = urllib.request.Request(a['url'], headers={'User-Agent': 'city-asset-bake/1.0'})
            fn.write_bytes(urllib.request.urlopen(req, timeout=90).read())
        data = fn.read_bytes()
        sha = hashlib.sha256(data).hexdigest()
        if len(data) != a.get('bytes') or sha != a.get('sha256'):
            raise SystemExit('[bake] hash/size mismatch ' + mid)
        recs.append({'id': mid, 'name': a.get('name'), 'url': a.get('url'), 'page': a.get('page'),
                     'bytes': len(data), 'sha256': sha, 'triangles': a.get('triangles'),
                     'licenseId': a.get('licenseId', 'cc0-1.0'), 'licenseName': a.get('licenseName', 'CC0 1.0 Universal')})
    return recs


def prepare_work():
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / 'preview').mkdir(parents=True, exist_ok=True)
    if not (WORK / 'vendor').exists():
        os.symlink(str(VENDOR_SRC), str(WORK / 'vendor'))
    shutil.copyfile(HARNESS_SRC, HARNESS)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Q(socketserver.TCPServer):
    allow_reuse_address = True


def main():
    draft = '--draft' in sys.argv
    prepare_work()
    recs = ensure_assets()
    srv = Q(('127.0.0.1', 0), functools.partial(H, directory=str(WORK)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = 'http://127.0.0.1:%d/harness.html' % srv.server_address[1]
    cells = []
    fps = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = b.new_page(viewport={'width': 600, 'height': 600})
        logs = []
        pg.on('console', lambda m: logs.append((m.type, m.text[:300])))
        pg.on('pageerror', lambda e: logs.append(('pageerror', str(e)[:500])))
        pg.goto(url, wait_until='load')
        pg.wait_for_timeout(2500)
        st = pg.evaluate('() => ({ready: !!window.__M684_READY__, bake: !!window.__M684_BAKE__})')
        if not (st.get('ready') and st.get('bake')):
            for t, m in logs[-12:]:
                print('[log]', t, m)
            raise SystemExit('[bake] harness failed ' + json.dumps(st))
        for sp in SPRITES:
            base = sp['base']
            r0 = pg.evaluate('(s) => window.__M684_BAKE__(s)', [{'key': base, 'targetW': sp['targetW'], 'parts': sp['build'](0)}])[0]
            if r0.get('error'):
                raise SystemExit('[bake] error ' + base + ' ' + r0['error'])
            raw = base64.b64decode(r0['url'].split(',', 1)[1])
            im = Image.open(io.BytesIO(raw)).convert('RGBA')
            cells.append((r0['key'], im))
            print('[bake] %-14s px=%5.1f projW=%5.1f top=%5.1f bot=%4.1f  bbox w=%.2f h=%.2f d=%.2f' % (
                r0['key'], r0['px'], r0['projW'], r0['projTop'], r0['projBot'], r0['w'], r0['h'], r0['d']))
            fps.append({'base': base, 'frames': [r0['key']], 'px': r0['px'], 'targetW': sp['targetW'],
                        'label': sp['label'], 'bbox': r0['bbox'], 'projW': r0['projW'], 'projTop': r0['projTop'], 'projBot': r0['projBot']})
        b.close()
    srv.shutdown()

    for key, im in cells:
        im.save(WORK / 'preview' / (key + '.png'))
    rows = (len(cells) + COLS - 1) // COLS
    W, Hh = COLS * CELL_W, rows * CELL_H
    atlas = Image.new('RGBA', (W, Hh), (0, 0, 0, 0))
    sprites = {}
    for i, (key, im) in enumerate(cells):
        col, row = i % COLS, i // COLS
        atlas.paste(im, (col * CELL_W, row * CELL_H))
        sprites[key] = [col, row]
    sheet = Image.new('RGB', (W, Hh), (18, 24, 44))
    sheet.paste(atlas, (0, 0), atlas)
    sheet.save(SHEET_OUT)

    meta = {
        'v': 'M6.8.4', 'file': 'city_m684_atlas.webp', 'w': W, 'h': Hh, 'cw': CELL_W, 'ch': CELL_H,
        'ax': 96, 'ay': 256, 'designW': DESIGN_W, 'cols': COLS, 'rows': rows, 'sprites': sprites,
        'count': len(cells), 'overrides': [sp['base'] for sp in SPRITES], 'frames': fps,
        'license': 'CC0 1.0 Universal (OpenVFX OpenAssets GLB)',
        'models': [r['id'] for r in recs],
        'bake': 'city_v2/bake_m684_city.py + bake/harness_m684.html (Three.js r160 ortho 2:1 iso · cell 192×320 · anchor 96,256)',
        'note': 'M6.8.4 살아있는 공장 — 출고 박스트럭·도크 레벨러·상자 더미·정비 공구함·청소 대걸레 카트 5종.',
    }
    tmp_atlas = WORK / 'city_m684_atlas.webp'
    atlas.save(tmp_atlas, 'WEBP', quality=86, method=6)
    atlas_bytes = tmp_atlas.read_bytes()
    if not draft:
        OUT_ATLAS.write_bytes(atlas_bytes)
        OUT_META.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
        OUT_SOURCES.write_text(json.dumps({
            'generated_by': 'city_v2/bake_m684_city.py',
            'catalog': 'openvfx.ai OpenAssets (live index)',
            'license': 'CC0 1.0 Universal',
            'note': 'CC0 1.0 — 상업 이용·수정·재배포 가능, 출처 표기 의무 없음. 원본 GLB 는 저장소에 넣지 않고 베이크 산출물(WebP 아틀라스)만 포함.',
            'atlas': {'file': 'city_v2/src/city_m684_atlas.webp', 'bytes': len(atlas_bytes),
                      'sha256': hashlib.sha256(atlas_bytes).hexdigest(), 'w': W, 'h': Hh, 'sprites': len(cells)},
            'models': recs,
        }, ensure_ascii=False, indent=1), encoding='utf-8')
    print('[bake] atlas %dx%d %d sprites -> %s (%d bytes, %s)' % (W, Hh, len(cells), OUT_ATLAS, len(atlas_bytes),
                                                                 'DRAFT' if draft else 'written'))
    print('[bake] sheet ->', SHEET_OUT)
    print('[bake] models:', ', '.join(m.split('/')[-1] for m in meta['models']))
    print('[bake] OK')


if __name__ == '__main__':
    main()
