#!/usr/bin/env python3
"""M4.8 — 3★ 침대(bed_014) 캐노피 천 전/후 비교 시트.
before: backup/m4_8_atlas_before/*.webp + backup/m4_8_m3_meta_before.json (M4.7 납작 원판)
after : bake_out/atlas_*.png + m3_meta.json (M4.8 아치 드레이프 + 프릴)
출력  : screenshots/m48_canopy_compare.png
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PROJ = Path(__file__).resolve().parents[1]
SHOTS = PROJ / 'screenshots'
FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'


def font(sz):
    try:
        return ImageFont.truetype(FONT, sz)
    except Exception:
        return ImageFont.load_default()


def load_crop(meta_path, atlas_dir, key, is_png):
    meta = json.load(open(meta_path))
    f = meta['frames'].get(key)
    if not f:
        return None
    a, x, y, w, h, ax, ay = f
    if is_png:
        im = Image.open(str(Path(atlas_dir) / ('atlas_%d.png' % a))).convert('RGBA')
    else:
        files = sorted(Path(atlas_dir).glob('m3_atlas_*.webp'))
        im = Image.open(str(files[a])).convert('RGBA')
    return im.crop((x, y, x + w, y + h))


def make_sheet():
    cols = [('item:bed_014:0', '정면(0°)'), ('item:bed_014:1', '90°'), ('item:bed_014:2', '180°'), ('item:bed_014:3', '270°')]
    before_meta = str(PROJ / 'backup' / 'm4_8_m3_meta_before.json')
    before_dir = str(PROJ / 'backup' / 'm4_8_atlas_before')
    after_meta = str(PROJ / 'm3_meta.json')
    after_dir = str(PROJ / 'bake_out')
    cell_w, cell_h = 300, 330
    pad = 10
    head_h = 100
    row_label_w = 96
    W = row_label_w + pad + len(cols) * (cell_w + pad) + pad
    Hh = head_h + 2 * (cell_h + pad + 26) + pad
    cv = Image.new('RGB', (W, Hh), (252, 247, 236))
    dr = ImageDraw.Draw(cv)
    dr.rectangle([0, 0, W, 42], fill=(78, 58, 40))
    dr.text((12, 8), 'M4.8 뮤즈 #357 ① 3★ 캐노피 천 곡면 — 전(BEFORE) / 후(AFTER)', fill=(255, 250, 240), font=font(21))
    for ci, (key, label) in enumerate(cols):
        cx = row_label_w + pad + ci * (cell_w + pad)
        dr.text((cx + 4, 58), '침대 3★ · ' + label, fill=(86, 62, 40), font=font(17))
        for ri, (which, mpath, adir, png) in enumerate([('BEFORE', before_meta, before_dir, False), ('AFTER', after_meta, after_dir, True)]):
            y = head_h + ri * (cell_h + pad + 26) + pad
            dr.rectangle([cx, y, cx + cell_w, y + cell_h], fill=(255, 252, 246), outline=(226, 210, 186))
            im = load_crop(mpath, adir, key, png)
            if im is None:
                continue
            sc = min((cell_w - 8) / im.width, (cell_h - 8) / im.height)
            im2 = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
            cv.paste(im2, (cx + (cell_w - im2.width) // 2, y + (cell_h - im2.height) // 2), im2)
    for ri, tag in enumerate(['BEFORE (M4.7)', 'AFTER (M4.8)']):
        y = head_h + ri * (cell_h + pad + 26) + pad + cell_h // 2 - 12
        dr.text((8, y), tag, fill=(150, 60, 40) if ri == 0 else (40, 110, 70), font=font(17))
    out = SHOTS / 'm48_canopy_compare.png'
    cv.save(out)
    print('[canopy sheet] wrote', out, cv.size)
    return str(out)


if __name__ == '__main__':
    make_sheet()
