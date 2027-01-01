#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.8.2 — 「나홀로 도시 키우기」 로봇공장 4종 산업용 3D 설비 스프라이트 베이크 (city_v2 전용).

  · m671_city_atlas.webp 와 100% 동일한 파이프라인:
      Three.js r160 + ortho 카메라(az 45° · el 30° = 2:1 아이소) · 투명 배경 · 셀 192×320 · 앵커(96,256) · designW 144
      헤드리스 Chromium(SwiftShader) 오프스크린 렌더 → WebP(q86, method 6) 아틀라스.
  · 새 산업용 설비는 **OpenAssets CC0 1.0 글리프(GL B)** + 절차적 3D 파츠(강철 프레임·안전 띠·스캐너 아치·상태등·로봇팔·유리 캡슐)를 조립해 만든다.
      (동화풍 과자집 `casual-models/workshop` 은 일절 사용하지 않는다 → meta['models'] 에 0건)
  · 4종 × 4프레임(스윙/스캔 애니메이션) = 16셀 → city_v2/src/city_m682_atlas.webp (OVERLAY, 같은 키 우선)
      robot_workshop(+_1.._3) 조립 라인   · 강철 프레임 갠트리 + 롤러 컨베이어 + 소형 로봇팔 + 부품 상자 적재대
      robot_arm(+_1.._3)      로봇 암실   · 이중 로봇 암(용접 토치) + 오렌지 안전 펜스 부스 + 작업등
      robot_inspect(+_1.._3)  AI 검수실   · 시안 LED 스캐너 아치 + 컨베이어 터널 + 카메라 센서 + 판독 콘솔
      robot_auto(+_1.._3)     풀오토 라인 · 유리/금속 클린룸 캡슐 + 다중 로봇팔 + 컨베이어 + 상태등 타워
  · 런타임은 WebGL 미사용 — build_city.py 가 아틀라스를 data URI 로 city_m680.js 에 주입한다.

Run: /workspace/tmp/pw/bin/python hotel-architect-project/city_v2/bake_m682_city.py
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
import time
import urllib.request
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

HERE = Path(__file__).resolve().parent           # hotel-architect-project/city_v2
WORK = Path('/workspace/tmp/m682_city')
GLB_DIR = WORK / 'glb'
HARNESS_SRC = HERE / 'bake' / 'harness_m682.html'
HARNESS = WORK / 'harness.html'
VENDOR_SRC = Path('/workspace/tmp/m671_city/vendor')
OUT_ATLAS = HERE / 'src' / 'city_m682_atlas.webp'
OUT_META = HERE / 'src' / 'city_m682_meta.json'
OUT_SOURCES = HERE / 'city_m682_atlas_sources.json'
SHEET_OUT = WORK / 'preview' / '_atlas_m682_sheet.png'

CELL_W, CELL_H = 192, 320
DESIGN_W = 144
COLS = 4

# =====================================================================================
# 1) 설계도 — 정규화 단위(발자국 1.0 = max(dx,dz)). 원점 = 발자국 중심 · 바닥 y=0
# =====================================================================================
M = 'wave18-3d-industrial-factory-machinery/'
M16 = 'wave16-3d-mechs-robots/'
GLB = {
    'conveyor': M + 'factory-roller-conveyor-belt',      # 롤러 컨베이어 벨트 (상자 1개 포함)
    'rack': M + 'factory-pallet-racking-bay',           # 부품 상자 적재대 (파렛트 랙)
    'booth': M + 'factory-welding-cell-booth',          # 오렌지 안전 펜스 부스 (용접 셀)
    'welding_arm': M16 + 'robot-factory-welding-arm',   # 노란 용접 로봇팔 (시안 토치)
    'console': M + 'factory-control-room-console',      # 판독 콘솔 (컬러 스크린)
}
PACK_OF = {v: k for k, v in GLB.items()}

# 로봇팔 스윙 프레임 (shoulder, elbow, wrist) — yaw 135° = 카메라 정면 프로파일 실루엣
ARM_SWING = [(-30, 95, 25), (-42, 103, 18), (-22, 87, 30), (-38, 99, 8)]
ARM_SWING_B = [(-28, 92, 22), (-40, 100, 14), (-20, 84, 28), (-36, 97, 6)]


def _arm(dx, dz, dy, fi, pose, **kw):
    sh, el, wr = pose[fi % len(pose)]
    d = dict(proc='robot_arm', dx=dx, dz=dz, dy=dy, baseR=0.18, baseH=0.10, upper=0.31, fore=0.27,
             yaw=135, shoulder=sh, elbow=el, wrist=wr)
    d.update(kw)
    return d


def workshop(fi):
    """조립 라인 — 강철 프레임(안전 띠 기둥) + 노란 크레인 빔 + 롤러 컨베이어 + 소형 로봇팔 + 부품 상자 적재대 + 작업등"""
    return [
        {'proc': 'steel_plate', 'w': 0.98, 'd': 0.98, 't': 0.07},
        {'proc': 'gantry', 'w': 0.95, 'd': 0.42, 'h': 0.92, 'post': 0.07, 'dy': 0.07},
        {'proc': 'work_lamp', 'dx': -0.22, 'dz': -0.16, 'dy': 0.90, 'drop': 0.10, 'shade': 0.085},
        {'model': GLB['rack'], 's': 0.40, 'dx': -0.32, 'dz': 0.16, 'dy': 0.075},
        {'model': GLB['conveyor'], 's': 0.74, 'dx': 0.06, 'dz': 0.26, 'dy': 0.075},
        _arm(0.14, -0.02, 0.075, fi, ARM_SWING, grip=True),
    ]


def arm_room(fi):
    """로봇 암실 — 이중 로봇 암(노란 용접팔 + 오렌지 토치팔) + 오렌지 안전 펜스 부스 + 작업등"""
    return [
        {'proc': 'steel_plate', 'w': 1.0, 'd': 1.0, 't': 0.07},
        {'model': GLB['booth'], 's': 0.72, 'dx': 0.0, 'dz': -0.30, 'dy': 0.075},
        {'model': GLB['welding_arm'], 's': 0.60, 'dx': -0.27, 'dz': 0.02, 'dy': 0.075,
         'rotY': [0, 12, -6, 6][fi % 4]},
        {'proc': 'gantry', 'w': 0.95, 'd': 0.42, 'h': 1.0, 'post': 0.065, 'dy': 0.07},
        {'proc': 'work_lamp', 'dx': -0.34, 'dz': -0.16, 'dy': 0.98, 'drop': 0.14, 'shade': 0.085},
        _arm(0.25, 0.07, 0.075, fi, ARM_SWING_B, torch=True),
    ]


SCAN_Y = [0.22, 0.44, 0.66, 0.88]


def inspect_room(fi):
    """AI 검수실 — 시안 LED 스캐너 아치 + 롤러 컨베이어 터널 + 카메라 센서(아치 상단 2기 + 폴 카메라) + 판독 콘솔"""
    return [
        {'proc': 'steel_plate', 'w': 1.0, 'd': 1.0, 't': 0.07},
        {'model': GLB['conveyor'], 's': 0.86, 'dx': 0.0, 'dz': 0.16, 'dy': 0.075},
        {'proc': 'scanner_arch', 'w': 0.56, 'd': 0.24, 'h': 0.90, 'pil': 0.10, 'dx': -0.04, 'dz': 0.06, 'dy': 0.075,
         'rotY': 90, 'scanY': SCAN_Y[fi % 4]},
        {'model': GLB['console'], 's': 0.42, 'dx': 0.28, 'dz': -0.32, 'dy': 0.075},
        {'proc': 'cam_pole', 'dx': -0.36, 'dz': -0.28, 'dy': 0.075, 'h': 0.62, 'yaw': -45},
        {'proc': 'cam_pole', 'dx': -0.30, 'dz': 0.32, 'dy': 0.075, 'h': 0.50, 'yaw': 45},
    ]


def auto_line(fi):
    """풀오토 라인 — 유리/금속 클린룸 캡슐 + 다중 로봇팔 + 컨베이어 + 상태등 타워(적/황/녹)"""
    return [
        {'proc': 'steel_plate', 'w': 1.0, 'd': 1.0, 't': 0.07},
        {'proc': 'gantry', 'w': 0.95, 'd': 0.42, 'h': 1.05, 'post': 0.07, 'dy': 0.07},
        {'proc': 'glass_capsule', 'dx': -0.02, 'dz': -0.22, 'dy': 0.075, 'r': 0.21, 'h': 0.56},
        {'model': GLB['conveyor'], 's': 0.82, 'dx': 0.0, 'dz': 0.30, 'dy': 0.075},
        {'proc': 'stack_light', 'dx': 0.44, 'dz': -0.16, 'dy': 1.12, 'noPole': True, 'r': 0.05},
        {'model': GLB['welding_arm'], 's': 0.44, 'dx': 0.28, 'dz': 0.05, 'dy': 0.075,
         'rotY': [0, 10, -6, 4][fi % 4]},
        _arm(-0.30, 0.05, 0.075, fi, ARM_SWING, grip=True),
    ]


SPRITES = [
    {'base': 'robot_workshop', 'frames': 4, 'build': workshop, 'targetW': 150,
     'label': '조립 라인 — 강철 프레임 갠트리 + 롤러 컨베이어 + 소형 로봇팔 + 부품 상자 적재대'},
    {'base': 'robot_arm', 'frames': 4, 'build': arm_room, 'targetW': 150,
     'label': '로봇 암실 — 이중 로봇 암 + 오렌지 안전 펜스 부스 + 작업등'},
    {'base': 'robot_inspect', 'frames': 4, 'build': inspect_room, 'targetW': 150,
     'label': 'AI 검수실 — 시안 LED 스캐너 아치 + 컨베이어 터널 + 카메라 센서 + 판독 콘솔'},
    {'base': 'robot_auto', 'frames': 4, 'build': auto_line, 'targetW': 150,
     'label': '풀오토 라인 — 유리/금속 클린룸 캡슐 + 다중 로봇팔 + 컨베이어 + 상태등 타워'},
]


# =====================================================================================
# 2) 에셋 준비 (OpenAssets CC0 1.0 GLB — sha256 · bytes 매니페스트 검증)
# =====================================================================================
def used_models():
    used = set()
    for sp in SPRITES:
        for fi in range(sp['frames']):
            for part in sp['build'](fi):
                if part.get('model'):
                    used.add(part['model'])
    return sorted(used)


def ensure_assets():
    packs = sorted({m.split('/')[0] for m in used_models()})
    man = {}
    for pk in packs:
        fn = WORK / ('manifest_' + pk + '.json')
        if not fn.exists():
            req = urllib.request.Request('https://openvfx.ai/assets/%s/index.json' % pk, headers={'User-Agent': 'city-asset-bake/1.0'})
            fn.write_bytes(urllib.request.urlopen(req, timeout=90).read())
        d = json.loads(fn.read_text(encoding='utf-8'))
        for a in d['assets']:
            man[a['id']] = a
    GLB_DIR.mkdir(parents=True, exist_ok=True)
    recs = []
    for mid in used_models():
        a = man.get(mid)
        if not a:
            raise SystemExit('[bake] model not in manifest: ' + mid)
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
    if not (WORK / 'vendor').exists():
        os.symlink(str(VENDOR_SRC), str(WORK / 'vendor'))
    shutil.copyfile(HARNESS_SRC, HARNESS)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Q(socketserver.TCPServer):
    allow_reuse_address = True


# =====================================================================================
# 3) 렌더 → 아틀라스 → 메타/출처
# =====================================================================================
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
        st = pg.evaluate('() => ({ready: !!window.__M682_READY__, bake: !!window.__M682_BAKE__})')
        if not (st.get('ready') and st.get('bake')):
            for t, m in logs[-12:]:
                print('[log]', t, m)
            raise SystemExit('[bake] harness failed ' + json.dumps(st))
        for sp in SPRITES:
            base = sp['base']
            r0 = pg.evaluate('(s) => window.__M682_BAKE__(s)', [{'key': base, 'targetW': sp['targetW'], 'parts': sp['build'](0)}])[0]
            if r0.get('error'):
                raise SystemExit('[bake] frame0 error ' + base + ' ' + r0['error'])
            nb = r0['bbox']
            fr = [r0]
            for fi in range(1, sp['frames']):
                rr = pg.evaluate('(s) => window.__M682_BAKE__(s)', [{'key': '%s_%d' % (base, fi), 'targetW': sp['targetW'], 'parts': sp['build'](fi), 'normBox': nb}])[0]
                if rr.get('error'):
                    raise SystemExit('[bake] frame error ' + rr['key'] + ' ' + rr['error'])
                fr.append(rr)
            for r in fr:
                raw = base64.b64decode(r['url'].split(',', 1)[1])
                im = Image.open(io.BytesIO(raw)).convert('RGBA')
                cells.append((r['key'], im))
                print('[bake] %-20s px=%5.1f projW=%5.1f top=%5.1f bot=%4.1f  bbox w=%.2f h=%.2f d=%.2f' % (
                    r['key'], r['px'], r['projW'], r['projTop'], r['projBot'], r['w'], r['h'], r['d']))
            fps.append({'base': base, 'frames': [r['key'] for r in fr], 'px': r0['px'], 'targetW': sp['targetW'],
                        'label': sp['label'], 'bbox': nb, 'projW': r0['projW'], 'projTop': r0['projTop'], 'projBot': r0['projBot']})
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
        'v': 'M6.8.2', 'file': 'city_m682_atlas.webp', 'w': W, 'h': Hh, 'cw': CELL_W, 'ch': CELL_H,
        'ax': 96, 'ay': 256, 'designW': DESIGN_W, 'cols': COLS, 'rows': rows, 'sprites': sprites,
        'count': len(cells), 'overrides': [sp['base'] for sp in SPRITES], 'frames': fps,
        'license': 'CC0 1.0 Universal (OpenVFX OpenAssets GLB) + 자체 제작 절차적 3D 산업 파츠',
        'models': [r['id'] for r in recs],
        'bake': 'city_v2/bake_m682_city.py + bake/harness_m682.html (Three.js r160 ortho 2:1 iso · cell 192×320 · anchor 96,256)',
        'note': '로봇공장 4종 전용 오버레이 아틀라스. 동화풍 과자집(casual-models/workshop) 0건.',
    }
    atlas_bytes = None
    tmp_atlas = WORK / 'city_m682_atlas.webp'
    atlas.save(tmp_atlas, 'WEBP', quality=86, method=6)
    atlas_bytes = tmp_atlas.read_bytes()
    if not draft:
        OUT_ATLAS.write_bytes(atlas_bytes)
        OUT_META.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
        OUT_SOURCES.write_text(json.dumps({
            'generated_by': 'city_v2/bake_m682_city.py',
            'catalog': 'openvfx.ai OpenAssets (live index)', 'license': 'CC0 1.0 Universal',
            'note': 'CC0 1.0 — 상업 이용·수정·재배포 가능, 출처 표기 의무 없음. 원본 GLB 는 저장소에 넣지 않고 베이크 산출물(WebP 아틀라스)만 포함.',
            'atlas': {'file': 'city_v2/src/city_m682_atlas.webp', 'bytes': len(atlas_bytes),
                      'sha256': hashlib.sha256(atlas_bytes).hexdigest(), 'w': W, 'h': Hh, 'sprites': len(cells)},
            'excluded': {'casual-models/workshop': '동화풍 과자집 — M6.8.2 에서 로봇공장 스프라이트로 사용 금지(0건)'},
            'models': recs,
        }, ensure_ascii=False, indent=1), encoding='utf-8')
    print('[bake] atlas %dx%d %d sprites -> %s (%d bytes, %s)' % (W, Hh, len(cells), OUT_ATLAS, len(atlas_bytes),
                                                                 'DRAFT' if draft else 'written'))
    print('[bake] sheet ->', SHEET_OUT)
    print('[bake] models:', ', '.join(m.split('/')[-1] for m in meta['models']))
    print('[bake] OK')


if __name__ == '__main__':
    main()
