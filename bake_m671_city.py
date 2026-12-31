#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.1 — OpenAssets CC0 도시 3D 에셋 18종(+대안 5종) → 2:1 아이소메트릭 스프라이트 아틀라스 베이크.

  · Three.js r160 (module) + GLTFLoader 를 헤드리스 Chromium(SwiftShader) 에서 오프스크린 렌더
  · 직교 카메라 az 45° · el 30° (정확한 2:1 아이소메트릭) · 투명 배경 · 192×320 셀 · 앵커 (96,256)
  · 산출물: hotel-architect-project/m671_city_atlas.webp (6열 그리드 · 29종)
            hotel-architect-project/m671_city_meta.json (스프라이트 셀 맵 · 앵커 · 출처)
  · 런타임은 WebGL 미사용 — 빌드(build_m3.py)가 atlas 를 data URI 로 m67_city_branch.js 에 주입한다.

Run: /workspace/tmp/pw/bin/python hotel-architect-project/bake_m671_city.py
"""
import base64
import functools
import hashlib
import http.server
import io
import json
import os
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

PROJ = Path(__file__).resolve().parent
WORK = Path('/workspace/tmp/m671_city')
GLB_DIR = WORK / 'glb'
HARNESS = WORK / 'harness.html'
CAND_JSON = PROJ / 'assets' / 'openassets_city_candidates' / 'openassets_city_candidates.json'
OUT_ATLAS = PROJ / 'm671_city_atlas.webp'
OUT_ALIVE = PROJ / 'm671_alive_atlas.webp'
OUT_META = PROJ / 'm671_city_meta.json'
OUT_SOURCES = PROJ / 'data' / 'm671_city_atlas_sources.json'
SHEET_OUT = WORK / 'bake_out' / '_sheet.png'

CELL_W, CELL_H = 192, 320
DESIGN_W = 144          # 384 뷰포트에서 타일 폭(72 CSS px) × dpr2 = 144 px 에 맞춘 스프라이트 기준 폭
COLS = 6

EXTRA_IDS = [
    'casual-models/workshop',
    'wave10-3d-factory-lab/factory-conveyor-straight',
    'wave15-3d-harbor-nautical/harbor-gantry-crane',
    'wave16-3d-modern-city-buildings/city-art-deco-highrise',
]

# 29종 — 1순위 18종(로봇×3·소프트×3·무역×3·게임×3·은행×3·도심×3) + 대안 4종 + 합성 4종(로봇 라인·풀오토·화물 터미널·증권 거래소)
SPECS = [
    {"key": "robot_workshop", "model": "casual-models/workshop", "targetW": 150},
    {"key": "robot_arm", "model": "wave18-3d-industrial-factory-machinery/factory-articulated-robot-arm", "targetW": 128},
    {"key": "robot_butler", "model": "wave16-3d-mechs-robots/robot-domestic-butler-bot", "targetW": 112},
    {"key": "robot_bot", "model": "casual-models/robot", "targetW": 120},
    {"key": "robot_conveyor", "model": "wave10-3d-factory-lab/factory-conveyor-straight", "targetW": 136},
    {"key": "robot_line", "targetW": 150, "parts": [
        {"model": "wave10-3d-factory-lab/factory-conveyor-straight", "s": 1.15, "dx": -0.15, "dz": 0.0},
        {"model": "wave18-3d-industrial-factory-machinery/factory-articulated-robot-arm", "s": 0.5, "dx": 0.38, "dz": -0.28},
        {"model": "wave16-3d-mechs-robots/robot-domestic-butler-bot", "s": 0.42, "dx": -0.42, "dz": 0.42}]},
    {"key": "robot_auto", "targetW": 150, "parts": [
        {"model": "casual-models/workshop", "s": 1.05, "dx": -0.05, "dz": -0.05},
        {"model": "casual-models/robot", "s": 0.4, "dx": 0.45, "dz": 0.45}]},
    {"key": "soft_tower", "model": "wave16-3d-modern-city-buildings/city-glass-skyscraper-tower", "targetW": 120},
    {"key": "soft_pc", "model": "wave9-3d-home-office-furniture/furn-monitor-pc-setup", "targetW": 124},
    {"key": "soft_rack", "model": "wave10-3d-scifi-corridors/station-server-rack", "targetW": 104},
    {"key": "trade_barge", "model": "wave18-3d-vehicles-aircraft-boats/veh-container-river-barge", "targetW": 150},
    {"key": "trade_container_red", "model": "wave18-3d-industrial-factory-machinery/factory-cargo-shipping-container", "targetW": 124},
    {"key": "trade_container_blue", "model": "wave18-3d-industrial-factory-machinery/factory-cargo-shipping-container", "targetW": 124, "variant": {"hue": 0.58, "satMul": 1.15, "lightMul": 1.3, "lightAdd": 0.04}},
    {"key": "trade_container_green", "model": "wave18-3d-industrial-factory-machinery/factory-cargo-shipping-container", "targetW": 124, "variant": {"hue": 0.36, "satMul": 1.1, "lightMul": 1.25, "lightAdd": 0.03}},
    {"key": "trade_container_yellow", "model": "wave18-3d-industrial-factory-machinery/factory-cargo-shipping-container", "targetW": 124, "variant": {"hue": 0.13, "satMul": 1.35, "lightMul": 1.75, "lightAdd": 0.13}},
    {"key": "trade_cargo", "targetW": 150, "parts": [
        {"model": "wave18-3d-industrial-factory-machinery/factory-cargo-shipping-container", "s": 0.78, "dx": -0.28, "dz": 0.22},
        {"model": "wave18-3d-industrial-factory-machinery/factory-cargo-shipping-container", "s": 0.78, "dx": 0.22, "dz": -0.22, "variant": {"hue": 0.58, "satMul": 1.15, "lightMul": 1.3, "lightAdd": 0.04}},
        {"model": "wave18-3d-industrial-factory-machinery/factory-cargo-shipping-container", "s": 0.74, "dx": 0.05, "dz": 0.05, "variant": {"hue": 0.13, "satMul": 1.35, "lightMul": 1.75, "lightAdd": 0.13}}]},
    {"key": "trade_crane", "model": "wave10-3d-pirate-harbor/harbor-cargo-crane", "targetW": 124},
    {"key": "trade_gantry", "model": "wave15-3d-harbor-nautical/harbor-gantry-crane", "targetW": 130},
    {"key": "game_cabinet", "model": "wave22-3d-arcade-cabinets-pinball/coinop-classic-upright-cabinet", "targetW": 106},
    {"key": "game_arch", "model": "wave22-3d-arcade-cabinets-pinball/coinop-neon-arcade-marquee-arch", "targetW": 136},
    {"key": "game_trophy", "model": "wave22-3d-arcade-cabinets-pinball/coinop-glowing-trophy-case", "targetW": 106},
    {"key": "bank_hall", "model": "wave16-3d-modern-city-buildings/city-downtown-bank-hall", "targetW": 148},
    {"key": "bank_vault", "model": "wave24-3d-western-frontier-saloon-rail/dustspur-bank-iron-safe-vault", "targetW": 122},
    {"key": "bank_bullion", "model": "wave10-3d-loot-alchemy-food/loot-gold-bullion-stack", "targetW": 112},
    {"key": "bank_exchange", "targetW": 150, "parts": [
        {"model": "wave16-3d-modern-city-buildings/city-downtown-bank-hall", "s": 0.95, "dx": -0.08, "dz": -0.08},
        {"model": "wave10-3d-loot-alchemy-food/loot-gold-bullion-stack", "s": 0.42, "dx": 0.42, "dz": 0.42}]},
    {"key": "city_road", "model": "wave10-3d-modular-roads/road-asphalt-crossroad", "targetW": 144},
    {"key": "city_lantern", "model": "casual-models/brass-lantern-post", "targetW": 72},
    {"key": "city_tree", "model": "wave9-3d-trees-foliage/tree-cherry-blossom", "targetW": 98},
    {"key": "city_highrise", "model": "wave16-3d-modern-city-buildings/city-art-deco-highrise", "targetW": 132},
]


ALIVE_CW, ALIVE_CH, ALIVE_AX, ALIVE_AY = 72, 96, 36, 80
ALIVE_COLS = 8


def build_alive_specs():
    """살아 움직이는 도시 — 작업자(안전모 노랑/주황) 8방향×4보행프레임 + 미니 지게차 8방향."""
    specs = []
    variants = (('wy', {'helmet': '#ffd23f', 'vest': '#ff8a2a'}), ('wo', {'helmet': '#ff8a2a', 'vest': '#ffd23f'}),
                ('wc', {'civ': True, 'vest': '#6fc9c2', 'hair': '#5b3a26'}), ('wk', {'civ': True, 'vest': '#ff9ec4', 'hair': '#3e2c20'}))
    for vkey, kw in variants:
        for d in range(8):
            for f in range(4):
                sp = {'key': f'{vkey}_{d}_{f}', 'char': 'worker', 'yaw': d * 45, 'frame': f, 'fitH': 68,
                      'cell': {'CW': ALIVE_CW, 'CH': ALIVE_CH, 'AX': ALIVE_AX, 'AY': ALIVE_AY}}
                sp.update(kw)
                specs.append(sp)
    for d in range(8):
        specs.append({'key': f'fk_{d}', 'char': 'forklift', 'yaw': d * 45, 'fitH': 60,
                      'cell': {'CW': ALIVE_CW, 'CH': ALIVE_CH, 'AX': ALIVE_AX, 'AY': ALIVE_AY}})
    return specs


def alive_angles():
    import math
    out = []
    for d in range(8):
        yaw = math.radians(d * 45)
        sx, sz = math.sin(yaw), math.cos(yaw)
        dx = 0.7071 * (sx - sz)
        dy = 0.3536 * (sx + sz)
        out.append(round(math.degrees(math.atan2(dy, dx)), 1))
    return out


def ensure_assets():
    """1순위 18종 + 대안 4종 GLB 를 내려받고 sha256·bytes 검증(※ 원본 GLB 는 저장소에 넣지 않는다)."""
    cand = json.loads(CAND_JSON.read_text(encoding='utf-8'))
    src = {}
    for z in cand['zones']:
        for c in z['primary']:
            src[c['id']] = c
        for c in z['alternatives']:
            if c['id'] in EXTRA_IDS and c.get('url'):
                src[c['id']] = c
    GLB_DIR.mkdir(parents=True, exist_ok=True)
    used = {}
    for sp in SPECS:
        for part in (sp.get('parts') or [{'model': sp.get('model')}]):
            mid = part.get('model')
            if not mid or mid in used:
                continue
            c = src.get(mid)
            if not c:
                raise SystemExit('[bake] unknown model id ' + str(mid))
            fn = GLB_DIR / (mid.replace('/', '__') + '.glb')
            if not fn.exists():
                req = urllib.request.Request(c['url'], headers={'User-Agent': 'city-asset-bake/1.0'})
                fn.write_bytes(urllib.request.urlopen(req, timeout=90).read())
            data = fn.read_bytes()
            sha = hashlib.sha256(data).hexdigest()
            ok = (len(data) == c.get('bytes')) and (sha == c.get('sha256'))
            if not ok:
                raise SystemExit('[bake] hash/size mismatch ' + mid)
            used[mid] = {'id': mid, 'name': c.get('name'), 'pack': c.get('pack'), 'url': c.get('url'),
                         'page': c.get('page'), 'bytes': len(data), 'sha256': sha, 'licenseId': c.get('licenseId', 'cc0-1.0'),
                         'licenseName': c.get('licenseName', 'CC0 1.0 Universal'), 'triangles': c.get('triangles')}
    return used


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Q(socketserver.TCPServer):
    allow_reuse_address = True


ROT_BASES = [('robot_arm', 'robot_arm'), ('trade_gantry', 'trade_gantry'), ('game_trophy', 'game_trophy')]


def build_rot_specs():
    rot = []
    base = {sp['key']: sp for sp in SPECS}
    for key, _ in ROT_BASES:
        sp0 = base[key]
        for ri, deg in enumerate((90, 180, 270), start=1):
            sp = json.loads(json.dumps(sp0))
            sp['key'] = key + '_' + str(ri)
            sp['rotY'] = deg
            rot.append(sp)
    return rot


def main():
    used = ensure_assets()
    srv = Q(('127.0.0.1', 0), functools.partial(H, directory=str(WORK)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{srv.server_address[1]}/harness.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = b.new_page(viewport={'width': 600, 'height': 600})
        logs = []
        pg.on('console', lambda m: logs.append((m.type, m.text[:300])))
        pg.on('pageerror', lambda e: logs.append(('pageerror', str(e)[:500])))
        pg.goto(url, wait_until='load')
        pg.wait_for_timeout(3000)
        st = pg.evaluate('() => ({ready: !!window.__M671_READY__, bake: !!window.__M671_BAKE__})')
        if not (st.get('ready') and st.get('bake')):
            for t, m in logs[-10:]:
                print('[log]', t, m)
            raise SystemExit('[bake] harness failed ' + json.dumps(st))
        all_specs = SPECS + build_rot_specs()
        res = pg.evaluate('(specs) => window.__M671_BAKE__(specs)', all_specs)
        alive_res = pg.evaluate('(specs) => window.__M671_BAKE__(specs)', build_alive_specs())
        b.close()
    srv.shutdown()

    out_dir = WORK / 'bake_out'
    out_dir.mkdir(exist_ok=True)
    for old in out_dir.glob('*.png'):
        old.unlink()
    cells = []
    for r in res:
        if r.get('error'):
            raise SystemExit('[bake] render error ' + r['key'] + ' ' + r['error'])
        raw = base64.b64decode(r['url'].split(',', 1)[1])
        im = Image.open(io.BytesIO(raw)).convert('RGBA')
        im.save(out_dir / (r['key'] + '.png'))
        cells.append((r['key'], im))
        print(f"[bake] {r['key']:22s} projW={r['projW']:5.1f} top={r['projTop']:5.1f} bot={r['projBot']:4.1f}")
    rows = (len(cells) + COLS - 1) // COLS
    W, Hh = COLS * CELL_W, rows * CELL_H
    atlas = Image.new('RGBA', (W, Hh), (0, 0, 0, 0))
    sprites = {}
    for i, (key, im) in enumerate(cells):
        col, row = i % COLS, i // COLS
        atlas.paste(im, (col * CELL_W, row * CELL_H))
        sprites[key] = [col, row]
    atlas.save(OUT_ATLAS, 'WEBP', quality=86, method=6)
    sheet = Image.new('RGB', (W, Hh), (18, 24, 44))
    sheet.paste(atlas, (0, 0), atlas)
    sheet.save(SHEET_OUT)

    # ---- alive atlas (작업자·지게차) ----
    acells = []
    for r in alive_res:
        if r.get('error'):
            raise SystemExit('[bake] alive render error ' + r['key'] + ' ' + r['error'])
        raw = base64.b64decode(r['url'].split(',', 1)[1])
        im = Image.open(io.BytesIO(raw)).convert('RGBA')
        acells.append((r['key'], im))
    arows = (len(acells) + ALIVE_COLS - 1) // ALIVE_COLS
    AW, AH = ALIVE_COLS * ALIVE_CW, arows * ALIVE_CH
    aatlas = Image.new('RGBA', (AW, AH), (0, 0, 0, 0))
    asprites = {}
    for i, (key, im) in enumerate(acells):
        col, row = i % ALIVE_COLS, i // ALIVE_COLS
        aatlas.paste(im, (col * ALIVE_CW, row * ALIVE_CH))
        asprites[key] = [col, row]
    aatlas.save(OUT_ALIVE, 'WEBP', quality=86, method=6)
    asheet = Image.new('RGB', (AW, AH), (18, 24, 44))
    asheet.paste(aatlas, (0, 0), aatlas)
    asheet.save(WORK / 'bake_out' / '_alive_sheet.png')

    meta = {
        'v': 'M6.7.1', 'file': 'm671_city_atlas.webp', 'w': W, 'h': Hh, 'cw': CELL_W, 'ch': CELL_H,
        'ax': 96, 'ay': 256, 'designW': DESIGN_W, 'cols': COLS, 'rows': rows, 'sprites': sprites,
        'count': len(cells), 'license': 'CC0 1.0 Universal (OpenVFX OpenAssets) + 자체 제작 작업자/지게차',
        'models': sorted(used.keys()),
        'alive': {
            'file': 'm671_alive_atlas.webp', 'w': AW, 'h': AH, 'cw': ALIVE_CW, 'ch': ALIVE_CH,
            'ax': ALIVE_AX, 'ay': ALIVE_AY, 'cols': ALIVE_COLS, 'rows': arows, 'dirs': 8, 'frames': 4,
            'angles': alive_angles(), 'sprites': asprites, 'count': len(acells),
            'cssH': {'worker': 30, 'forklift': 20}, 'fitH': {'worker': 68, 'forklift': 60},
        },
    }
    OUT_META.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
    OUT_SOURCES.write_text(json.dumps({
        'generated_by': 'bake_m671_city.py', 'catalog': 'openvfx.ai OpenAssets', 'license': 'CC0 1.0 Universal',
        'note': 'CC0 1.0 — 상업 이용·수정·재배포 가능, 출처 표기 의무 없음. 원본 GLB 는 저장소에 넣지 않고 베이크 산출물(WebP 아틀라스)만 포함.',
        'atlas': {'file': 'm671_city_atlas.webp', 'bytes': OUT_ATLAS.stat().st_size, 'sha256': hashlib.sha256(OUT_ATLAS.read_bytes()).hexdigest(), 'w': W, 'h': Hh, 'sprites': len(cells)},
        'alive_atlas': {'file': 'm671_alive_atlas.webp', 'bytes': OUT_ALIVE.stat().st_size, 'sha256': hashlib.sha256(OUT_ALIVE.read_bytes()).hexdigest(), 'w': AW, 'h': AH, 'sprites': len(acells), 'note': '작업자(안전모)·지게차 — 자체 프로시저럴 3D 모델을 동일 Three.js 하네스로 베이크'}, 
        'models': list(used.values()),
    }, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'[bake] atlas {W}x{Hh} -> {OUT_ATLAS} ({OUT_ATLAS.stat().st_size} bytes) sprites={len(cells)}')
    print(f'[bake] alive atlas {AW}x{AH} -> {OUT_ALIVE} ({OUT_ALIVE.stat().st_size} bytes) sprites={len(acells)}')
    print(f'[bake] meta {OUT_META} ({OUT_META.stat().st_size} bytes) · sources {OUT_SOURCES}')
    print('[bake] OK')


if __name__ == '__main__':
    main()
