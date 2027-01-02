#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.9.16 실내(사무실·회의실·탕비실·휴게실·은행) 셀 8종 아틀라스 빌드.

입력(읽기 전용):
  - tmp_m6916/bake/calcell_00..03.png  (office_soft · pantry · lounge · meeting — 검증 완료 렌더)
  - tmp_m6916/bake/bcell_00..03.png    (bank_counter · bank_vip · bank_deposit · bank_loan)
출력:
  - src/city_m6916_rooms_atlas.webp  (1536×320 · 8셀 192×320 · 앵커 96,256)
  - src/city_m6916_rooms_meta.json
라이선스: 셀 조형은 기존 검증 CC0 파이프라인(OpenVFX OpenAssets) 계승 + Quaternius Ultimate Furniture Pack(CC0 1.0,
  https://quaternius.com/packs/ultimatefurniture.html · poly.pizza GLB 변환) 참조 · 자체 제작 절차적 인테리어 파츠.
"""
from PIL import Image
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent          # city_v2
SRC = HERE / 'src'
BAKE = HERE.parent.parent / 'tmp_m6916' / 'bake'

ORDER = ['rm_office_soft', 'rm_pantry', 'rm_lounge', 'rm_meeting',
         'rm_bank_counter', 'rm_bank_vip', 'rm_bank_deposit', 'rm_bank_loan']
FILES = ['calcell_00.png', 'calcell_01.png', 'calcell_02.png', 'calcell_03.png',
         'bcell_00.png', 'bcell_01.png', 'bcell_02.png', 'bcell_03.png']

def main():
    atlas = Image.new('RGBA', (192 * 8, 320), (0, 0, 0, 0))
    sprites = {}
    for i, (name, f) in enumerate(zip(ORDER, FILES)):
        im = Image.open(BAKE / f).convert('RGBA')
        if im.size != (192, 320):
            im = im.resize((192, 320))
        atlas.alpha_composite(im, (i * 192, 0))
        sprites[name] = [i, 0]
    meta = {
        'v': 'M6.9.16', 'file': 'city_m6916_rooms_atlas.webp', 'w': 1536, 'h': 320,
        'cw': 192, 'ch': 320, 'ax': 96, 'ay': 256, 'designW': 144, 'cols': 8, 'rows': 1,
        'count': 8, 'sprites': sprites,
        'license': 'CC0 1.0 Universal (OpenVFX OpenAssets 파이프라인 계승) + Quaternius Ultimate Furniture Pack (CC0 1.0, https://quaternius.com/packs/ultimatefurniture.html · poly.pizza GLB 변환) + 자체 제작 절차적 인테리어 파츠',
        'models': ['quaternius Desk·OfficeChair·Chair·Sofa·Table·Bookcase_Books (CC0 1.0)'],
        'anchors': {
            'rm_office_soft': {'floor': [[96, 256]], 'seatA': [[70, 225]], 'seatB': [[120, 238]]},
            'rm_meeting': {'floor': [[96, 256]],
                           'seatTop': [[62, 226], [96, 214], [130, 226]],
                           'seatBot': [[62, 250], [96, 238], [130, 250]],
                           'screen': [[150, 200], [178, 200], [178, 238], [150, 238]]},
            'rm_bank_counter': {'floor': [[96, 256]], 'queue': [[78, 236], [84, 248], [90, 260], [96, 272]]},
        },
        'note': 'M6.9.16 실제 사무실(3x3+회의실)/은행(창구+상담실) 실내 셀 8종. 소프트=딥네이비+스카이, 게임=인디고+민트, 은행=네이비+금색 (뮤즈 #687 현실 팔레트).',
        'bake': 'tmp_m6916/bake/harness2.html(harness_bank.html) — THREE.OrthographicCamera AZ-45° EL42° PPU 59.9, 셀 192×320, 앵커 96,256',
    }
    SRC.mkdir(exist_ok=True)
    atlas.save(SRC / 'city_m6916_rooms_atlas.webp', quality=92)
    (SRC / 'city_m6916_rooms_meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
    print('[bake_m6916_rooms] wrote', SRC / 'city_m6916_rooms_atlas.webp', atlas.size, '·', len(sprites), 'cells')

if __name__ == '__main__':
    main()
