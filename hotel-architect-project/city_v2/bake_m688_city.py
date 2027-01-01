#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.8.8 — 「나홀로 도시 키우기」 소프트회사 3석 책상(빈자리/착석) 아틀라스 베이크 (city_v2 전용).

  · M6.8.6/M6.8.7 과 동일한 파이프라인(Three.js r160 ortho 2:1 iso · 셀 192×320 · 앵커 96,256 · designW 144 · WebP q86)
  · 셀 18개 (4열 × 5행 = 768×1600) → city_v2/src/city_m688_atlas.webp (SOFT8)
      soft8_<t>_base            공정실 바닥·벽면 설비(책상 제외) — t ∈ app/srv/ai
      soft8_<t>_off             빈 자리: 살짝 삐뚤어진 의자 + 꺼진 어두운 모니터(코드 라인 0 · 전원 LED OFF)
      soft8_<t>_on(+_1.._3)     착석 자리: 책상에 앉아 양손 타이핑 4프레임 + 모니터/키보드/머리 앵커
  · 한 공정실(2×2 타일) 안에 자리 3개(0,1,2)를 한 줄로 배치. 세 자리·베이스 모두 같은 카메라 프레임(frame={px,uc})으로
    렌더해 런타임에서 같은 (cx, cy, sw)에 겹쳐 그리면 정확히 정렬된다.
  · M6.8.7 의 사람 비율(책상·모니터 대비 pc 0.579 · rack 0.618 · tower 0.580배)은 스테이션 전체를 같은 배율 F 로
    축소해 그대로 유지한다(책상·모니터·의자·사람 모두 같은 F).
  · CC0 1.0 GLB 1종 재사용: wave10-3d-scifi-corridors/station-server-rack (서버실).
  · 런타임은 WebGL 미사용 — build_city.py 가 아틀라스를 data URI 로 city_m680.js 에 주입한다.

Run: /workspace/tmp/pw/bin/python hotel-architect-project/city_v2/bake_m688_city.py
     (--draft : 산출물을 덮어쓰지 않음)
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
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright  # noqa: E402
from PIL import Image  # noqa: E402

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
WORK = Path('/workspace/tmp/m688_city')
GLB_DIR = WORK / 'glb'
HARNESS_SRC = HERE / 'bake' / 'harness_m688.html'
HARNESS = WORK / 'harness.html'
VENDOR_SRC = Path('/workspace/tmp/m671_city/vendor')
GLB_SRC_FILES = Path('/workspace/tmp/m671_city/glb')
GLB_META = Path('/workspace/tmp/m671_city/glb_meta.json')
OUT_ATLAS = HERE / 'src' / 'city_m688_atlas.webp'
OUT_META = HERE / 'src' / 'city_m688_meta.json'
OUT_SOURCES = HERE / 'city_m688_atlas_sources.json'
SHEET_OUT = WORK / 'preview' / '_atlas_m688_sheet.png'

CELL_W, CELL_H = 192, 320
DESIGN_W = 144
COLS = 4
GLB_ID = 'wave10-3d-scifi-corridors/station-server-rack'

# =====================================================================================
# M6.8.8 3석 배치 — 스테이션 전체 배율 F (책상·모니터·의자·사람 모두 같은 배율 → M6.8.7 비율 유지)
#   3자리 중심 local x = -LX, 0, +LX (스테이지 로컬 x = 화면 오른쪽), pivot z = SEAT_LZ
# =====================================================================================
F = 0.56
SEAT_LX = [-0.56, 0.0, 0.56]
SEAT_LZ = 0.12
FLOOR_W, FLOOR_D = 1.72, 0.88
TARGET_W = 172

# M6.8.7 캐릭터 스케일(스테이션 배율 1 기준) — F 를 곱해 실제 베이크 스케일이 된다.
SCALE_PC = 0.66
SCALE_RACK = 0.68
SCALE_TOWER = 0.65
POSE_PC = dict(bSh=-1.02, bEl=-0.50, amp=0.72)
POSE_RACK = dict(bSh=-1.18, bEl=-0.55, amp=0.75)
POSE_TOWER = dict(bSh=-1.02, bEl=-0.50, amp=0.72)

SM_CYAN = '@SM.cyan'
SM_MAGENTA = '@SM.magenta'
SM_GREEN = '@SM.green'
SM_BLUE = '@SM.blue'
SM_HOODIE = '@SM.hoodie'
SM_HOODIED = '@SM.hoodieD'
SM_OPS = '@SM.ops'
SM_OPSD = '@SM.opsD'
SM_LAB = '@SM.lab'
SM_LABD = '@SM.labD'


def W_GLB(lx, lz):
    """stage rotY=45 로컬 (lx,lz) → 월드 (x,z)."""
    c = 0.70710678
    return round((lx + lz) * c, 4), round((-lx + lz) * c, 4)


def typing_pose(fi, swap=False, amp=1.0, bSh=None, bEl=None):
    P = [
        dict(lSh=0.02, rSh=-0.02, lEl=0.0, rEl=0.0, headTilt=0.0, headNod=0.0, headYaw=0.0),
        dict(lSh=-0.38, lEl=-0.28, rSh=0.06, rEl=0.08, headTilt=0.06, headNod=-0.004, headYaw=0.05),
        dict(rSh=-0.38, rEl=-0.28, lSh=0.06, lEl=0.08, headTilt=-0.05, headNod=0.002, headYaw=-0.05),
        dict(lSh=-0.24, lEl=-0.14, rSh=-0.32, rEl=-0.22, headTilt=0.04, headNod=0.008, headYaw=0.02),
    ][fi % 4]
    P = dict(P)
    if swap:
        P['lSh'], P['rSh'] = P.get('rSh', 0), P.get('lSh', 0)
        P['lEl'], P['rEl'] = P.get('rEl', 0), P.get('lEl', 0)
    for k in ('lSh', 'rSh', 'lEl', 'rEl'):
        P[k] = P.get(k, 0) * amp
    if bSh is not None:
        P['bSh'] = bSh
    if bEl is not None:
        P['bEl'] = bEl
    return P


# =====================================================================================
# 스테이션(자리 1개) — 원점 = 사람(의자) pivot. 모든 파츠에 scale=F 를 준다.
#   dx = lx + relx*F · dz = lz + relz*F · dy = rely*F
# =====================================================================================
DESK_H = 0.40


def station(t, fi, lx, lz, dark=False, chair_rot=0.0):
    """자리 1개 파츠 목록 (원점 = 책상 중심). 사람은 책상 오른쪽(+0.23) · 모니터는 왼쪽에 두어
    아이소 뷰에서 모니터가 사람을 가리지 않는다(기존 M6.8.7 개발 데스크 배열과 같은 구성).
    t: 'app' | 'srv' | 'ai' , fi: 0..3 (착석 프레임) , dark: 꺼진 모니터(빈자리)."""
    parts = []

    def add(proc, dx, dy, dz, scale=F, **kw):
        p = {'proc': proc, 'dx': round(lx + dx * F, 5), 'dy': round(dy * F, 5), 'dz': round(lz + dz * F, 5), 'scale': scale}
        p.update(kw)
        parts.append(p)

    # 의자 (사람 오른쪽 +0.23) — 빈자리는 살짝 삐뚤어짐
    acc = SM_CYAN if t == 'app' else (SM_GREEN if t == 'srv' else SM_MAGENTA)
    ch = dict(accentMat=acc, backScale=0.62, noHeadrest=True, backAccent=False)
    p = {'proc': 's_chair', 'dx': round(lx + 0.23 * F, 5), 'dy': 0.0, 'dz': round(lz + 0.0, 5), 'scale': F}
    p.update(ch)
    if chair_rot:
        p['rotY'] = chair_rot
    parts.append(p)

    # 책상 + 언더 RGB
    add('s_desk', 0.0, 0.0, 0.145, w=0.88, d=0.26, h=DESK_H, rgbMat=acc)

    # 모니터(메인 + 서브) — 꺼짐/켜짐
    if t == 'app':
        mw, mh, msy, mdx = 0.36, 0.155, 0.062, -0.195
        sw_, sh_, ssy, sdx = 0.14, 0.15, 0.078, 0.048
        l1, l2 = SM_CYAN, SM_MAGENTA
        s1, s2 = SM_GREEN, SM_CYAN
    elif t == 'srv':
        mw, mh, msy, mdx = 0.30, 0.16, 0.055, -0.20
        sw_, sh_, ssy, sdx = 0.12, 0.13, 0.060, 0.02
        l1, l2 = SM_GREEN, SM_CYAN
        s1, s2 = SM_GREEN, SM_CYAN
    else:
        mw, mh, msy, mdx = 0.34, 0.14, 0.055, -0.185
        sw_, sh_, ssy, sdx = 0.12, 0.14, 0.060, 0.045
        l1, l2 = SM_MAGENTA, SM_CYAN
        s1, s2 = SM_MAGENTA, SM_CYAN
    mdy = DESK_H + mh / 2 + msy + 0.012
    sdy = DESK_H + sh_ / 2 + ssy + 0.012
    add('s_monitor', mdx, mdy, 0.055, w=mw, h=mh, standH=msy, anchor='main', seed=3, rows=6,
        lineMat=l1, lineMat2=l2, dark=dark)
    add('s_monitor', sdx, sdy, 0.050, w=sw_, h=sh_, standH=ssy, anchor='sub', seed=8, rows=7,
        lineMat=s1, lineMat2=s2, dark=dark)

    # 포스트잇 · 키보드 · 마우스 · 머그컵 (사람 오른쪽 자리)
    add('s_sticky', mdx - 0.12, mdy + mh / 2 + 0.014, 0.072)
    add('s_keyboard', 0.23, DESK_H + 0.004, 0.100, w=0.21, d=0.07, seed=4 if t == 'app' else (6 if t == 'srv' else 9),
        rgbMat=acc)
    add('s_mouse', 0.375, DESK_H + 0.004, 0.105)
    add('s_mug', -0.32, DESK_H + 0.004, 0.20)

    # 사람 — 착석 프레임 (책상 오른쪽 +0.23)
    if not dark:
        sc = {'app': SCALE_PC, 'srv': SCALE_RACK, 'ai': SCALE_TOWER}[t]
        pose = {'app': POSE_PC, 'srv': POSE_RACK, 'ai': POSE_TOWER}[t]
        person = {'proc': 's_person', 'dx': round(lx + 0.23 * F, 5), 'dy': round(0.348 * F, 5), 'dz': round(lz, 5),
                  'scale': round(sc * F, 5), 'headAnchor': 'head'}
        if t == 'app':
            person.update(dict(glasses=True, headset=True, shirtMat=SM_HOODIE, shirtDMat=SM_HOODIED,
                               pose=typing_pose(fi, **pose)))
        elif t == 'srv':
            person.update(dict(glasses=True, headset=True, shirtMat=SM_OPS, shirtDMat=SM_OPSD,
                               pose=typing_pose(fi, swap=True, **pose)))
        else:
            person.update(dict(glasses=True, labCoat=True, shirtMat=SM_LAB, shirtDMat=SM_LABD, trimMat=SM_MAGENTA,
                               pose=typing_pose(fi, swap=True, **pose)))
        parts.append(person)
    return parts


# =====================================================================================
# 공정실 베이스(바닥 + 벽면 설비) — 책상·사람 없음. 프레임(px,uc)의 기준이 된다.
# =====================================================================================
def base_app():
    return [
        {'proc': 'stage', 'rotY': 45, 'children': [
            {'proc': 's_floor', 'w': FLOOR_W, 'd': FLOOR_D, 'nx': 8, 'nz': 4},
            {'proc': 's_board', 'w': 0.50, 'h': 0.235, 'dx': -0.44, 'dy': 0.80, 'dz': -0.30, 'legH': 0.61, 'anchor': 'wall'},
            {'proc': 's_pctower', 'dx': 0.70, 'dz': -0.24, 'scale': 1.25},
            {'proc': 's_plant', 'dx': -0.81, 'dz': -0.04, 'scale': 0.95},
            {'proc': 's_plant', 'dx': 0.82, 'dz': 0.05, 'scale': 0.8},
        ]},
    ]


def base_srv():
    gx, gz = W_GLB(-0.60, -0.27)
    return [
        {'proc': 'stage', 'rotY': 45, 'children': [
            {'proc': 's_floor', 'w': FLOOR_W, 'd': FLOOR_D, 'nx': 8, 'nz': 4},
            {'proc': 's_tray', 'w': 1.30, 'y': 0.80, 'dx': 0.03, 'dz': -0.29, 'hang': 0.16},
            {'proc': 's_rack', 'w': 0.28, 'h': 0.66, 'd': 0.22, 'dx': -0.25, 'dz': -0.29, 'fi': 0, 'seed': 2,
             'panel': {'x': 0.0, 'y': 0.045 + 0.66 * 0.80, 'w': 0.19, 'h': 0.11, 'anchor': 'wall'}},
            {'proc': 's_rack', 'w': 0.26, 'h': 0.60, 'd': 0.21, 'dx': 0.07, 'dz': -0.30, 'fi': 0, 'seed': 5, 'accentMat': SM_BLUE},
            {'proc': 's_rack', 'w': 0.22, 'h': 0.52, 'd': 0.20, 'dx': 0.34, 'dz': -0.30, 'fi': 0, 'seed': 7, 'accentMat': SM_GREEN},
            {'proc': 's_cooler', 'w': 0.18, 'h': 0.30, 'd': 0.16, 'dx': 0.62, 'dz': -0.24, 'fi': 0},
            {'proc': 's_plant', 'dx': 0.82, 'dz': 0.08, 'scale': 0.8},
        ]},
        {'model': GLB_ID, 's': 0.26, 'dx': gx, 'dz': gz, 'dy': 0.0, 'rotY': 45},
    ]


def base_ai():
    return [
        {'proc': 'stage', 'rotY': 45, 'children': [
            {'proc': 's_floor', 'w': FLOOR_W, 'd': FLOOR_D, 'nx': 8, 'nz': 4, 'accentMat': SM_MAGENTA, 'accent2Mat': SM_CYAN},
            {'proc': 's_gpupod', 'w': 0.14, 'h': 0.50, 'd': 0.16, 'dx': -0.64, 'dz': -0.30, 'fi': 0, 'seed': 1},
            {'proc': 's_gpupod', 'w': 0.14, 'h': 0.56, 'd': 0.16, 'dx': -0.47, 'dz': -0.31, 'fi': 0, 'seed': 2},
            {'proc': 's_gpupod', 'w': 0.14, 'h': 0.47, 'd': 0.16, 'dx': -0.30, 'dz': -0.30, 'fi': 0, 'seed': 3},
            {'proc': 's_holo', 'w': 0.46, 'h': 0.235, 'dx': 0.22, 'dy': 0.84, 'dz': -0.31, 'legH': 0.345, 'anchor': 'wall'},
            {'proc': 's_holobase', 'dx': 0.70, 'dz': -0.16, 'fi': 0, 'cone': 0xff5fd0, 'chipMat': SM_MAGENTA, 'scale': 0.9},
            {'proc': 's_plant', 'dx': -0.82, 'dz': 0.05, 'scale': 0.8},
        ]},
    ]


BASES = {'app': base_app, 'srv': base_srv, 'ai': base_ai}
ROOM_LABELS = {
    'app': '앱 개발룸 — 3석 개발 데스크(빈자리/착석 4프레임) + 유리 아키텍처 보드 + RGB PC',
    'srv': '서버실 — 3석 운영 콘솔(빈자리/착석 4프레임) + 서버 랙 LED + CC0 GLB 랙 + 냉각 유닛',
    'ai': 'AI 연구실 — 3석 연구 워크스테이션(빈자리/착석 4프레임) + GPU 타워 + 홀로그램 디스플레이',
}


def used_models():
    used = set()
    for t in ('srv',):
        for part in BASES[t]():
            if part.get('model'):
                used.add(part['model'])
    return sorted(used)


def human_metrics():
    """스테이션 배율 1 기준(설계값) 사람 비율 — M6.8.7 과 같은 산식. 실제 베이크에는 ×F."""
    HAIR = 0.465
    out = {}
    for t, sc, mh, msy in (('soft_pc', SCALE_PC, 0.155, 0.062), ('soft_rack', SCALE_RACK, 0.16, 0.055), ('soft_tower', SCALE_TOWER, 0.14, 0.055)):
        head_top = 0.348 + sc * HAIR
        mon_top = (DESK_H + mh / 2 + msy + 0.012) + mh / 2 + 0.016
        out[t] = {'scale': sc, 'stationFactor': F, 'bakedScale': round(sc * F, 5), 'stand': False,
                  'headTop': round(head_top, 4), 'monitorTop': round(mon_top, 4), 'vsMonitorTop': round(head_top - mon_top, 4)}
    return out


def ensure_assets():
    meta = json.loads(GLB_META.read_text(encoding='utf-8'))
    GLB_DIR.mkdir(parents=True, exist_ok=True)
    recs = []
    for mid in used_models():
        a = meta.get(mid)
        if not a:
            raise SystemExit('[bake] GLB not in glb_meta: ' + mid)
        src = GLB_SRC_FILES / (mid.replace('/', '__') + '.glb')
        if not src.exists():
            raise SystemExit('[bake] GLB missing: ' + str(src))
        dst = GLB_DIR / (mid.replace('/', '__') + '.glb')
        shutil.copyfile(src, dst)
        data = dst.read_bytes()
        sha = hashlib.sha256(data).hexdigest()
        if len(data) != a.get('bytes') or sha != a.get('sha256'):
            raise SystemExit('[bake] hash/size mismatch ' + mid)
        recs.append({'id': mid, 'url': a.get('url'), 'bytes': len(data), 'sha256': sha,
                     'licenseId': 'cc0-1.0', 'licenseName': 'CC0 1.0 Universal'})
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
    anchors_all = {}
    rooms_meta = {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        pg = b.new_page(viewport={'width': 600, 'height': 600})
        logs = []
        pg.on('console', lambda m: logs.append((m.type, m.text[:300])))
        pg.on('pageerror', lambda e: logs.append(('pageerror', str(e)[:500])))
        pg.goto(url, wait_until='load')
        pg.wait_for_timeout(2500)
        st = pg.evaluate('() => ({ready: !!window.__M686_READY__, bake: !!window.__M686_BAKE__})')
        if not (st.get('ready') and st.get('bake')):
            for t, m in logs[-12:]:
                print('[log]', t, m)
            raise SystemExit('[bake] harness failed ' + json.dumps(st))

        def bake(spec):
            r = pg.evaluate('(s) => window.__M686_BAKE__(s)', [spec])[0]
            if r.get('error'):
                raise SystemExit('[bake] error ' + json.dumps(r, ensure_ascii=False))
            raw = base64.b64decode(r['url'].split(',', 1)[1])
            im = Image.open(io.BytesIO(raw)).convert('RGBA')
            cells.append((r['key'], im))
            anchors_all[r['key']] = r.get('anchors') or {}
            print('[bake] %-18s px=%5.1f uc=%6.2f projW=%5.1f top=%5.1f bot=%5.1f anchors=%s' % (
                r['key'], r['px'], r.get('uc', 0.0), r['projW'], r['projTop'], r['projBot'],
                ','.join('%s(%d)' % (k, len(v)) for k, v in (r.get('anchors') or {}).items())))
            return r

        for t in ('app', 'srv', 'ai'):
            rbase = bake({'key': 'soft8_%s_base' % t, 'targetW': TARGET_W, 'parts': BASES[t]()})
            frame = {'px': rbase['px'], 'uc': rbase['uc']}
            bake({'key': 'soft8_%s_off' % t, 'frame': frame, 'worldPos': True, 'parts': station(t, 0, SEAT_LX[0], SEAT_LZ, dark=True, chair_rot=17)})
            on_keys = []
            for fi in range(4):
                key = 'soft8_%s_on' % t if fi == 0 else 'soft8_%s_on_%d' % (t, fi)
                on_keys.append(key)
                bake({'key': key, 'frame': frame, 'worldPos': True, 'parts': station(t, fi, SEAT_LX[0], SEAT_LZ)})
            rooms_meta[t] = {'base': 'soft8_%s_base' % t, 'off': 'soft8_%s_off' % t, 'on': on_keys,
                             'px': round(frame['px'], 3), 'uc': round(frame['uc'], 3), 'f': F,
                             'seats': [[SEAT_LX[0], SEAT_LZ], [SEAT_LX[1], SEAT_LZ], [SEAT_LX[2], SEAT_LZ]]}
        b.close()
    srv.shutdown()

    for key, im in cells:
        im.save(WORK / 'preview' / (key + '.png'))
    n = len(cells)
    rows = (n + COLS - 1) // COLS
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
        'v': 'M6.8.8', 'file': 'city_m688_atlas.webp', 'w': W, 'h': Hh, 'cw': CELL_W, 'ch': CELL_H,
        'ax': 96, 'ay': 256, 'designW': DESIGN_W, 'cols': COLS, 'rows': rows, 'sprites': sprites, 'count': n,
        'models': [r['id'] for r in recs], 'rooms': rooms_meta, 'anchors': anchors_all,
        'seatCount': 3, 'stationFactor': F,
        'humanScale': {'pc': SCALE_PC, 'rack': SCALE_RACK, 'tower': SCALE_TOWER, 'stationFactor': F,
                       'prev': {'pc': 1.14, 'rack': 1.10, 'tower': 1.12},
                       'ratio': {'pc': round(SCALE_PC / 1.14, 3), 'rack': round(SCALE_RACK / 1.10, 3), 'tower': round(SCALE_TOWER / 1.12, 3)},
                       'baked': {'pc': round(SCALE_PC * F, 4), 'rack': round(SCALE_RACK * F, 4), 'tower': round(SCALE_TOWER * F, 4)}},
        'humanMetrics': human_metrics(),
        'bake': 'city_v2/bake_m688_city.py + bake/harness_m688.html (Three.js r160 ortho 2:1 iso · cell 192×320 · anchor 96,256)',
        'note': '소프트회사(2구역) 3석 책상 오버레이 아틀라스 — 공정실 베이스 3 · 빈자리(꺼진 모니터+삐뚠 의자) 3 · 착석 타이핑 4프레임×3. M6.8.7 인물 비율 유지(스테이션 배율 F=0.56 공통).',
    }
    tmp_atlas = WORK / 'city_m688_atlas.webp'
    atlas.save(tmp_atlas, 'WEBP', quality=86, method=6)
    atlas_bytes = tmp_atlas.read_bytes()
    if not draft:
        OUT_ATLAS.write_bytes(atlas_bytes)
        OUT_META.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
        OUT_SOURCES.write_text(json.dumps({
            'generated_by': 'city_v2/bake_m688_city.py',
            'catalog': 'openvfx.ai OpenAssets', 'license': 'CC0 1.0 Universal + 자체 제작 절차적 3D',
            'note': 'CC0 1.0 — 상업 이용·수정·재배포 가능, 출처 표기 의무 없음. 원본 GLB 는 저장소에 넣지 않고 베이크 산출물(WebP 아틀라스)만 포함.',
            'atlas': {'file': 'city_v2/src/city_m688_atlas.webp', 'bytes': len(atlas_bytes),
                      'sha256': hashlib.sha256(atlas_bytes).hexdigest(), 'w': W, 'h': Hh, 'sprites': n},
            'models': recs,
        }, ensure_ascii=False, indent=1), encoding='utf-8')
    print('[bake] atlas %dx%d %d sprites -> %s (%d bytes, %s)' % (W, Hh, n, OUT_ATLAS, len(atlas_bytes), 'DRAFT' if draft else 'written'))
    print('[bake] sheet ->', SHEET_OUT)
    print('[bake] OK')


if __name__ == '__main__':
    main()
