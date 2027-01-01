#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.8.6 — 「나홀로 도시 키우기」 소프트회사(2구역) 3D 오피스 설비 + 개발자 타이핑 스프라이트 베이크 (city_v2 전용).

  · m671/m682/m684 와 100% 동일한 파이프라인:
      Three.js r160 + ortho 카메라(az 45° · el 30° = 2:1 아이소) · 투명 배경 · 셀 192×320 · 앵커(96,256) · designW 144
      헤드리스 Chromium(SwiftShader) 오프스크린 렌더 → WebP(q86, method 6) 아틀라스.
  · 3종 × 4프레임 = 12셀 → city_v2/src/city_m686_atlas.webp (SOFT, 같은 키 우선):
      soft_pc(+_1.._3)    앱 개발룸 · 듀얼 모니터 개발 데스크 + 개발자 양손 타이핑 4프레임 + 유리 아키텍처 보드 + RGB PC
      soft_rack(+_1.._3)  서버실    · 서버 랙 LED 점멸(프레임별) + 상태 패널 + 콘솔에서 입력하는 엔지니어 + 냉각 유닛 + 케이블 트레이
      soft_tower(+_1.._3) AI 연구실 · GPU 컴퓨트 타워 + 홀로그램 대형 디스플레이 + 연구원 타이핑 + 홀로그램 프로젝터
  · CC0 1.0 GLB 1종 재사용: wave10-3d-scifi-corridors/station-server-rack (서버실 좌측 랙 · sha256/bytes 검증)
    + 자체 제작 절차적 3D 오피스 파츠(데스크·모니터·의자·캐릭터·키보드·서버랙·GPU 타워·홀로그램 등).
  · 각 프레임의 화면(모니터/패널/보드) 4모서리·키보드·머리 앵커를 카메라 투영으로 뽑아 meta['anchors'] 에 기록
    → 런타임 Canvas 2D 오버레이(코드 스크롤·터미널·빌드 바·그래프·뉴럴넷)가 정확히 그 사각형 위에 그려진다.
  · 런타임은 WebGL 미사용 — build_city.py 가 아틀라스를 data URI 로 city_m680.js 에 주입한다.

Run: /workspace/tmp/pw/bin/python hotel-architect-project/city_v2/bake_m686_city.py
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
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright  # noqa: E402
from PIL import Image  # noqa: E402

HERE = Path(__file__).resolve().parent           # hotel-architect-project/city_v2
PROJ = HERE.parent
WORK = Path('/workspace/tmp/m686_city')
GLB_DIR = WORK / 'glb'
HARNESS_SRC = HERE / 'bake' / 'harness_m686.html'
HARNESS = WORK / 'harness.html'
VENDOR_SRC = Path('/workspace/tmp/m671_city/vendor')
GLB_SRC_FILES = Path('/workspace/tmp/m671_city/glb')
GLB_META = Path('/workspace/tmp/m671_city/glb_meta.json')
OUT_ATLAS = HERE / 'src' / 'city_m686_atlas.webp'
OUT_META = HERE / 'src' / 'city_m686_meta.json'
OUT_SOURCES = HERE / 'city_m686_atlas_sources.json'
SHEET_OUT = WORK / 'preview' / '_atlas_m686_sheet.png'

CELL_W, CELL_H = 192, 320
DESIGN_W = 144
COLS = 4
GLB_ID = 'wave10-3d-scifi-corridors/station-server-rack'


# =====================================================================================
# 1) 소프트회사 3종 × 4프레임 설계도 — stage rotY=45 (로컬: x=화면 오른쪽 · y=위 · z=카메라 쪽)
# =====================================================================================
def W_GLB(lx, lz):
    """stage rotY=45 로컬 (lx,lz) → 월드 (x,z)."""
    c = 0.70710678
    return round((lx + lz) * c, 4), round((-lx + lz) * c, 4)


def typing_pose(fi, swap=False, amp=1.0, bSh=None, bEl=None):
    """개발자 양손 타닥타닥 4프레임 — 좌/우 손 번갈아 들썩 + 고개 끄덕임.
    M6.8.7: 인물 축소(0.58~0.62배)에 맞춰 팔 기본각(bSh·bEl)과 들썩 진폭(amp)을 조정 — 손이 키보드 위에 머문다."""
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
    if bSh is not None: P['bSh'] = bSh
    if bEl is not None: P['bEl'] = bEl
    return P

# M6.8.7 — 소프트회사 사람 비율 축소(자연스러운 실물 비율): 기존 1.14/1.10/1.12 → 아래 값(0.58~0.62배).
#   기준: 앉은 자세 머리(머리카락) 높이 ≈ 듀얼/워크스테이션 모니터 상단~약간 위,
#         선 자세 머리 높이 ≈ 서버랙 높이의 약 65~75%, 도크 운송·청소직원과 이질감 없는 크기.
SCALE_PC = 0.66      # 1.14 대비 0.579배
SCALE_RACK = 0.68    # 1.10 대비 0.618배
SCALE_TOWER = 0.65   # 1.12 대비 0.580배
# 손이 키보드 위에 머무는 팔 기본각(어깨·팔꿈치 x회전) · 타이핑 들썩 진폭
POSE_PC = dict(bSh=-1.02, bEl=-0.50, amp=0.72)
POSE_RACK = dict(bSh=-1.18, bEl=-0.55, amp=0.75)
POSE_TOWER = dict(bSh=-1.02, bEl=-0.50, amp=0.72)


def app_room(fi):
    """앱 개발룸 — 듀얼 모니터(울트라와이드+세로 서브) 개발 데스크 · 개발자 타이핑 · 유리 아키텍처 보드 · RGB PC 타워."""
    desk_h = 0.40
    main_w, main_h, main_sy = 0.375, 0.155, 0.062
    sub_w, sub_h, sub_sy = 0.152, 0.150, 0.078
    main_dy = desk_h + main_h / 2 + main_sy + 0.012
    sub_dy = desk_h + sub_h / 2 + sub_sy + 0.012
    return [
        {'proc': 'stage', 'rotY': 45, 'children': [
            {'proc': 's_floor', 'w': 1.10, 'd': 0.84},
            # 벽면 유리 아키텍처 보드 (뒤·왼쪽 위)
            {'proc': 's_board', 'w': 0.46, 'h': 0.215, 'dx': -0.21, 'dy': 0.855, 'dz': -0.27, 'legH': 0.52, 'anchor': 'board'},
            # RGB 게이밍 PC 타워 (책상 아래 오른쪽)
            {'proc': 's_pctower', 'dx': 0.43, 'dz': -0.02},
            # 개발 데스크
            {'proc': 's_desk', 'w': 0.88, 'd': 0.25, 'h': desk_h, 'dx': 0.02, 'dz': 0.10},
            # 메인 울트라와이드 모니터 · 서브 세로 모니터
            {'proc': 's_monitor', 'w': main_w, 'h': main_h, 'standH': main_sy, 'dx': -0.175, 'dz': -0.045, 'dy': main_dy,
             'anchor': 'main', 'seed': 3, 'rows': 6},
            {'proc': 's_monitor', 'w': sub_w, 'h': sub_h, 'standH': sub_sy, 'dx': 0.068, 'dz': -0.040, 'dy': sub_dy,
             'anchor': 'sub', 'seed': 8, 'rows': 7, 'lineMat': SM_CYAN, 'lineMat2': SM_MAGENTA},
            # 모니터 베젤 포스트잇
            {'proc': 's_sticky', 'dx': -0.315, 'dy': main_dy + main_h / 2 + 0.014, 'dz': -0.028},
            # 키보드 · 마우스 · 머그컵 · 화분 (M6.8.7: 작아진 개발자 손이 닿도록 키보드·마우스를 몸 쪽으로 당김)
            {'proc': 's_keyboard', 'w': 0.185, 'd': 0.07, 'dx': 0.25, 'dy': desk_h + 0.004, 'dz': 0.090, 'seed': 4},
            {'proc': 's_mouse', 'dx': 0.40, 'dy': desk_h + 0.004, 'dz': 0.085},
            {'proc': 's_mug', 'dx': -0.365, 'dy': desk_h + 0.004, 'dz': 0.175},
            {'proc': 's_plant', 'dx': -0.385, 'dy': desk_h + 0.004, 'dz': 0.015},
            # 인체공학 의자 + 개발자(양손 타이핑) — M6.8.7 비율 축소: 의자·사람을 책상 쪽으로 당기고 등받이는 낮춤
            {'proc': 's_chair', 'dx': 0.25, 'dz': -0.035, 'backScale': 0.62, 'noHeadrest': True, 'backAccent': False},
            {'proc': 's_person', 'dx': 0.25, 'dy': 0.348, 'dz': -0.045, 'glasses': True, 'headset': True, 'scale': SCALE_PC,
             'shirtMat': SM_HOODIE, 'shirtDMat': SM_HOODIED, 'pose': typing_pose(fi, **POSE_PC), 'headAnchor': 'head'},
        ]},
    ]


def server_room(fi):
    """서버실 — 서버 랙 2대(LED 프레임별 점멸 · 상태 패널) + CC0 GLB 랙 + 콘솔에서 입력하는 엔지니어 + 냉각 유닛 + 케이블 트레이.
    M6.8.7: 서 있는 엔지니어(0.68배) 키에 맞춰 운영 콘솔 데스크를 낮추고 키보드·모니터를 몸 쪽으로 당김."""
    desk_h = 0.32
    mon_w, mon_h, mon_sy = 0.20, 0.115, 0.052
    mon_dy = desk_h + mon_h / 2 + mon_sy + 0.012
    gx, gz = W_GLB(-0.445, -0.105)
    return [
        {'proc': 'stage', 'rotY': 45, 'children': [
            {'proc': 's_floor', 'w': 1.14, 'd': 0.86},
            # 천장 케이블 트레이 (랙 위)
            {'proc': 's_tray', 'w': 0.86, 'y': 0.93, 'dx': -0.04, 'dz': -0.20, 'hang': 0.16},
            # 랙 1 (상태 패널 스크린 = main 앵커)
            {'proc': 's_rack', 'w': 0.30, 'h': 0.74, 'd': 0.24, 'dx': -0.14, 'dz': -0.12, 'fi': fi, 'seed': 2,
             'panel': {'x': 0.0, 'y': 0.045 + 0.74 * 0.83, 'w': 0.205, 'h': 0.125, 'anchor': 'main'}},
            # 랙 2 (LED 점멸 · 블루 액센트)
            {'proc': 's_rack', 'w': 0.30, 'h': 0.68, 'd': 0.24, 'dx': 0.21, 'dz': -0.135, 'fi': fi, 'seed': 5,
             'accentMat': SM_BLUE},
            # 냉각 유닛 (앞 왼쪽)
            {'proc': 's_cooler', 'w': 0.18, 'h': 0.32, 'd': 0.16, 'dx': -0.385, 'dz': 0.30, 'fi': fi},
            # 운영 콘솔 데스크 + 모니터(sub) + 키보드 (M6.8.7: 낮아진 콘솔에 맞춰 모니터·키보드 위치 조정)
            {'proc': 's_desk', 'w': 0.44, 'd': 0.20, 'h': desk_h, 'dx': 0.285, 'dz': 0.22, 'rgbMat': SM_CYAN},
            {'proc': 's_monitor', 'w': mon_w, 'h': mon_h, 'standH': mon_sy, 'dx': 0.165, 'dz': 0.15, 'dy': mon_dy,
             'anchor': 'sub', 'seed': 11, 'rows': 4, 'lineMat': SM_GREEN, 'lineMat2': SM_CYAN, 'lineMat3': SM_CYAN},
            {'proc': 's_mouse', 'dx': 0.215, 'dy': desk_h + 0.004, 'dz': 0.225},
            {'proc': 's_keyboard', 'w': 0.165, 'd': 0.06, 'dx': 0.355, 'dy': desk_h + 0.004, 'dz': 0.235, 'seed': 6},
            # 콘솔 앞에 서서 양손 타이핑하는 엔지니어 — M6.8.7 비율 축소(책상 쪽으로 바짝)
            {'proc': 's_person', 'dx': 0.355, 'dy': 0.0, 'dz': 0.090, 'stand': True, 'glasses': True, 'headset': True, 'scale': SCALE_RACK,
             'shirtMat': SM_OPS, 'shirtDMat': SM_OPSD, 'pose': typing_pose(fi, swap=True, **POSE_RACK), 'headAnchor': 'head'},
        ]},
        # CC0 GLB 랙 (서버실 좌측 뒤) — stage rotY=45 로컬 (-0.445, -0.105) 위치
        {'model': GLB_ID, 's': 0.30, 'dx': gx, 'dz': gz, 'dy': 0.0, 'rotY': 45},
    ]


def ai_room(fi):
    """AI 연구실 — GPU 컴퓨트 타워 3기 · 홀로그램 대형 디스플레이(main) · 연구원 타이핑 워크스테이션(sub) · 홀로그램 프로젝터."""
    desk_h = 0.40
    mon_w, mon_h, mon_sy = 0.21, 0.14, 0.055
    mon_dy = desk_h + mon_h / 2 + mon_sy + 0.012
    return [
        {'proc': 'stage', 'rotY': 45, 'children': [
            {'proc': 's_floor', 'w': 1.10, 'd': 0.86, 'accentMat': SM_MAGENTA, 'accent2Mat': SM_CYAN},
            # GPU 컴퓨트 타워 3기 (뒤)
            {'proc': 's_gpupod', 'w': 0.15, 'h': 0.56, 'd': 0.17, 'dx': -0.315, 'dz': -0.17, 'fi': fi, 'seed': 1},
            {'proc': 's_gpupod', 'w': 0.15, 'h': 0.62, 'd': 0.17, 'dx': -0.135, 'dz': -0.19, 'fi': fi, 'seed': 2},
            {'proc': 's_gpupod', 'w': 0.15, 'h': 0.52, 'd': 0.17, 'dx': 0.045, 'dz': -0.17, 'fi': fi, 'seed': 3},
            # 홀로그램 대형 디스플레이 (main 앵커)
            {'proc': 's_holo', 'w': 0.42, 'h': 0.225, 'dx': -0.075, 'dy': 0.845, 'dz': -0.25, 'legH': 0.30, 'anchor': 'main'},
            # 홀로그램 프로젝터 (앞 왼쪽)
            {'proc': 's_holobase', 'dx': -0.335, 'dz': 0.235, 'fi': fi, 'cone': 0xff5fd0, 'chipMat': SM_MAGENTA},
            # 연구원 워크스테이션 데스크 + 모니터(sub) + 키보드 · 마우스
            {'proc': 's_desk', 'w': 0.48, 'd': 0.20, 'h': desk_h, 'dx': 0.265, 'dz': 0.22, 'rgbMat': SM_MAGENTA},
            {'proc': 's_monitor', 'w': mon_w, 'h': mon_h, 'standH': mon_sy, 'dx': 0.135, 'dz': 0.15, 'dy': mon_dy,
             'anchor': 'sub', 'seed': 17, 'rows': 5, 'lineMat': SM_MAGENTA, 'lineMat2': SM_CYAN, 'lineMat3': SM_CYAN},
            {'proc': 's_mouse', 'dx': 0.19, 'dy': desk_h + 0.004, 'dz': 0.220},
            {'proc': 's_keyboard', 'w': 0.17, 'd': 0.065, 'dx': 0.345, 'dy': desk_h + 0.004, 'dz': 0.228, 'seed': 9, 'rgbMat': SM_MAGENTA},
            {'proc': 's_plant', 'dx': 0.475, 'dy': 0.0, 'dz': -0.02},
            # 의자 + 연구원(흰 가운 · 안경) 타이핑 — M6.8.7 비율 축소: 의자·연구원을 책상 쪽으로 당기고 등받이 낮춤
            {'proc': 's_chair', 'dx': 0.345, 'dz': 0.105, 'accentMat': SM_MAGENTA, 'backScale': 0.62, 'noHeadrest': True, 'backAccent': False},
            {'proc': 's_person', 'dx': 0.345, 'dy': 0.348, 'dz': 0.095, 'glasses': True, 'labCoat': True, 'scale': SCALE_TOWER,
             'shirtMat': SM_LAB, 'shirtDMat': SM_LABD, 'trimMat': SM_MAGENTA, 'pose': typing_pose(fi, swap=True, **POSE_TOWER), 'headAnchor': 'head'},
        ]},
    ]


# 색상 토큰 문자열은 harness 의 SM 키를 bake 스크립트가 문자열로 넘긴다(? JSON 직렬화 불가) → 하네스가 이름으로 해석
SM_CYAN = '@SM.cyan'
SM_MAGENTA = '@SM.magenta'
SM_CYANSOFT = '@SM.cyanSoft'
SM_GREEN = '@SM.green'
SM_BLUE = '@SM.blue'
SM_HOODIE = '@SM.hoodie'
SM_HOODIED = '@SM.hoodieD'
SM_OPS = '@SM.ops'
SM_OPSD = '@SM.opsD'
SM_LAB = '@SM.lab'
SM_LABD = '@SM.labD'

SPRITES = [
    {'base': 'soft_pc', 'frames': 4, 'build': app_room, 'targetW': 160,
     'label': '앱 개발룸 — 듀얼 모니터 개발 데스크 + 개발자 양손 타이핑 + 유리 아키텍처 보드 + RGB PC'},
    {'base': 'soft_rack', 'frames': 4, 'build': server_room, 'targetW': 160,
     'label': '서버실 — 서버 랙 LED 점멸 + 상태 패널 + 콘솔 타이핑 엔지니어 + 냉각 유닛 + 케이블 트레이'},
    {'base': 'soft_tower', 'frames': 4, 'build': ai_room, 'targetW': 160,
     'label': 'AI 연구실 — GPU 컴퓨트 타워 + 홀로그램 대형 디스플레이 + 연구원 타이핑 + 홀로그램 프로젝터'},
]


def used_models():
    used = set()
    for sp in SPRITES:
        for fi in range(sp['frames']):
            for part in sp['build'](fi):
                if part.get('model'):
                    used.add(part['model'])
    return sorted(used)


def human_metrics():
    """M6.8.7 — 축소 후 인물 높이를 같은 방의 가구 높이와 비교한 수치(월드 단위 · 베이크 설계값 그대로).
    sPerson: 앉음 = 원점(엉덩이) + 머리카락 꼭대기 0.465 · 선 자세 = +0.33(다리) → 0.795."""
    HAIR = 0.465
    out = {}
    for name, fn in (('soft_pc', app_room), ('soft_rack', server_room), ('soft_tower', ai_room)):
        parts = fn(0)[0]['children']
        person = [p for p in parts if p['proc'] == 's_person'][0]
        s = person.get('scale', 1.0)
        stand = bool(person.get('stand'))
        head_top = (person.get('dy', 0.0)) + s * (HAIR + (0.33 if stand else 0.0))
        rec = {'scale': s, 'stand': stand, 'headTop': round(head_top, 4)}
        mons = [p for p in parts if p['proc'] == 's_monitor']
        if mons:
            m = mons[0]
            rec['monitorTop'] = round(m['dy'] + m['h'] / 2 + 0.016, 4)
            rec['vsMonitorTop'] = round(head_top - rec['monitorTop'], 4)
        racks = [p for p in parts if p['proc'] == 's_rack']
        if racks:
            rmax = max(r['h'] for r in racks)
            rec['rackTop'] = round(0.045 + rmax, 4)                              # 캐비넷 상단
            rec['rackTopCap'] = round(0.045 + rmax + 0.03, 4)                    # 상단 캡 포함
            rec['headVsRack'] = round(head_top / rec['rackTop'], 3)
            rec['headVsRackCap'] = round(head_top / rec['rackTopCap'], 3)
        pods = [p for p in parts if p['proc'] == 's_gpupod']
        if pods:
            rec['gpuTowerTop'] = round(0.035 + max(p['h'] for p in pods) + 0.03, 4)
            rec['headVsGpuTower'] = round(head_top / rec['gpuTowerTop'], 3)
        out[name] = rec
    return out


def resolve_mats(obj):
    """'@SM.key' 문자열 → 하네스가 window.__M686_MATS__ 로 해석하도록 key 문자열만 남긴다."""
    if isinstance(obj, dict):
        return {k: resolve_mats(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [resolve_mats(v) for v in obj]
    return obj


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
    fps = []
    anchors_by_base = {}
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
        for sp in SPRITES:
            base = sp['base']
            parts0 = resolve_mats(sp['build'](0))
            r0 = pg.evaluate('(s) => window.__M686_BAKE__(s)', [{'key': base, 'targetW': sp['targetW'], 'parts': parts0}])[0]
            if r0.get('error'):
                raise SystemExit('[bake] frame0 error ' + base + ' ' + r0['error'])
            nb = r0['bbox']
            fr = [r0]
            for fi in range(1, sp['frames']):
                parts = resolve_mats(sp['build'](fi))
                rr = pg.evaluate('(s) => window.__M686_BAKE__(s)', [{'key': '%s_%d' % (base, fi), 'targetW': sp['targetW'], 'parts': parts, 'normBox': nb}])[0]
                if rr.get('error'):
                    raise SystemExit('[bake] frame error ' + rr['key'] + ' ' + rr['error'])
                fr.append(rr)
            anchors_by_base[base] = fr[0].get('anchors') or {}
            for i, r in enumerate(fr):
                raw = base64.b64decode(r['url'].split(',', 1)[1])
                im = Image.open(io.BytesIO(raw)).convert('RGBA')
                cells.append((r['key'], im))
                print('[bake] %-16s px=%5.1f projW=%5.1f top=%5.1f bot=%4.1f  bbox w=%.2f h=%.2f d=%.2f' % (
                    r['key'], r['px'], r['projW'], r['projTop'], r['projBot'], r['w'], r['h'], r['d']))
                if i > 0:
                    a1 = fr[0].get('anchors') or {}
                    a2 = r.get('anchors') or {}
                    for k in a1:
                        if k in a2 and a1[k] != a2[k]:
                            print('[bake]   (anchor %s differs f%d: %s -> %s)' % (k, i, a1[k], a2[k]))
            print('[bake] %-16s anchors: %s' % (base, ', '.join('%s(%d)' % (k, len(v)) for k, v in anchors_by_base[base].items())))
            fps.append({'base': base, 'frames': [r['key'] for r in fr], 'px': r0['px'], 'targetW': sp['targetW'],
                        'label': sp['label'], 'bbox': nb, 'projW': r0['projW'], 'projTop': r0['projTop'], 'projBot': r0['projBot'],
                        'anchors': anchors_by_base[base]})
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
        'v': 'M6.8.7', 'file': 'city_m686_atlas.webp', 'w': W, 'h': Hh, 'cw': CELL_W, 'ch': CELL_H,
        'ax': 96, 'ay': 256, 'designW': DESIGN_W, 'cols': COLS, 'rows': rows, 'sprites': sprites,
        'count': len(cells), 'overrides': [sp['base'] for sp in SPRITES], 'frames': fps,
        'anchors': anchors_by_base,
        'license': 'CC0 1.0 Universal (OpenVFX OpenAssets GLB 1종) + 자체 제작 절차적 3D 오피스 파츠',
        'models': [r['id'] for r in recs],
        'bake': 'city_v2/bake_m686_city.py + bake/harness_m686.html (Three.js r160 ortho 2:1 iso · cell 192×320 · anchor 96,256)',
        'note': '소프트회사(2구역) 3종 전용 오버레이 아틀라스 — 3D 오피스 설비 + 개발자 타이핑 4프레임 + 화면/키보드/머리 앵커. M6.8.7: 개발자·엔지니어·연구원 비율 축소(0.58~0.62배) + 의자·콘솔·키보드 정렬 재베이크.',
        'humanScale': {'pc': SCALE_PC, 'rack': SCALE_RACK, 'tower': SCALE_TOWER, 'prev': {'pc': 1.14, 'rack': 1.10, 'tower': 1.12},
                       'ratio': {'pc': round(SCALE_PC / 1.14, 3), 'rack': round(SCALE_RACK / 1.10, 3), 'tower': round(SCALE_TOWER / 1.12, 3)}},
        'humanMetrics': human_metrics(),
    }
    tmp_atlas = WORK / 'city_m686_atlas.webp'
    atlas.save(tmp_atlas, 'WEBP', quality=86, method=6)
    atlas_bytes = tmp_atlas.read_bytes()
    if not draft:
        OUT_ATLAS.write_bytes(atlas_bytes)
        OUT_META.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
        OUT_SOURCES.write_text(json.dumps({
            'generated_by': 'city_v2/bake_m686_city.py',
            'catalog': 'openvfx.ai OpenAssets', 'license': 'CC0 1.0 Universal + 자체 제작 절차적 3D',
            'note': 'CC0 1.0 — 상업 이용·수정·재배포 가능, 출처 표기 의무 없음. 원본 GLB 는 저장소에 넣지 않고 베이크 산출물(WebP 아틀라스)만 포함.',
            'atlas': {'file': 'city_v2/src/city_m686_atlas.webp', 'bytes': len(atlas_bytes),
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
