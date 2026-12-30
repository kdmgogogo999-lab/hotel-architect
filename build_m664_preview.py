#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.6.4 — 타이틀 [👀 게임 미리보기] 갤러리용 스크린샷 2장 정제·경량화.

원본(사용자가 직접 고른 실제 스크린샷 2장, QA 시트 PNG):
  · screenshots/m663_1x_and_afford_banner.png  → p1_play.jpg (오른쪽 폰 화면 · "🎉 방 5 지을 수 있어요!" 배너)
  · screenshots/m661_5f_skylounge_night.png    → p2_sky.jpg  (오른쪽 폰 화면 · 5F 구름 위 스카이라운지 야경)

두 시트는 QA 제목/하단 캡션/외곽 테두리(202,164,120 · 2px)가 들어 있는 합성 이미지이므로
각 시트에서 "실제 게임 폰 화면 1장"의 내부 픽셀만 정확히 크롭한다(테두리·캡션 0px).

출력: hotel-architect-project/assets/preview/p1_play.jpg · p2_sky.jpg
      (build_m3.py 가 mini-apps/hotel-tycoon/preview/ 로 복사)
"""
import hashlib
import json
from pathlib import Path

from PIL import Image
import numpy as np

PROJ = Path(__file__).resolve().parent
SHOTS = PROJ / 'screenshots'
OUT = PROJ / 'assets' / 'preview'

BORDER = (202, 164, 120)
BG = (255, 248, 238)

# 시트 안 폰 화면 내부(테두리 2px 안쪽) 크롭 박스 (left, top, right, bottom) — exclusive right/bottom
SPECS = [
    {
        'out': 'p1_play.jpg',
        'src': 'm663_1x_and_afford_banner.png',
        'box': (332, 80, 628, 719),   # 오른쪽 패널(x 330..629 테두리) 내부 · "방 5 지을 수 있어요!"
        'label': '1배속 힐링 · 실시간 알림 — 돈 모이면 뜨는 확장 배너',
        'quality': 90,
    },
    {
        'out': 'p2_sky.jpg',
        'src': 'm661_5f_skylounge_night.png',
        'box': (362, 80, 688, 714),   # 오른쪽 패널(x 360..689 테두리, 하단 캡션 밴드 y>=716 제외) 내부 · 5F 별밤 스카이라운지
        'label': '최종 목표 · 5F 루프탑 — 구름 위 스카이라운지 야경',
        'quality': 90,
    },
]


def edge_check(im):
    """크롭 가장자리에 시트 테두리/배경색이 남지 않았는지 확인."""
    a = np.asarray(im.convert('RGB')).astype(int)
    lines = {'top': a[0], 'bottom': a[-1], 'left': a[:, 0], 'right': a[:, -1]}
    out = {}
    for k, ln in lines.items():
        border_like = int((np.abs(ln - np.array(BORDER)).sum(axis=1) < 14).sum())
        bg_like = int((np.abs(ln - np.array(BG)).sum(axis=1) < 10).sum())
        out[k] = {'border_like': border_like, 'bg_like': bg_like}
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report = []
    for sp in SPECS:
        src = SHOTS / sp['src']
        im = Image.open(src).convert('RGB')
        crop = im.crop(sp['box'])
        edges = edge_check(crop)
        # 테두리(202,164,120)와 거의 같은 픽셀이 가장자리에 남아 있으면 실패(게임 UI 내 동색은 허용하되 시트 테두리 연속선은 잡는다)
        for k, e in edges.items():
            if e['border_like'] > max(crop.width, crop.height) * 0.25:
                raise SystemExit(f"[preview] {sp['out']}: 시트 테두리 잔존 {k} {e}")
        dst = OUT / sp['out']
        crop.save(dst, 'JPEG', quality=sp['quality'], optimize=True, progressive=True, subsampling=0)
        b = dst.read_bytes()
        rec = {
            'file': sp['out'], 'source': sp['src'], 'crop_box': list(sp['box']),
            'w': crop.width, 'h': crop.height, 'bytes': len(b),
            'sha256': hashlib.sha256(b).hexdigest(), 'quality': sp['quality'],
            'edges': edges,
        }
        report.append(rec)
        print('[preview]', json.dumps(rec, ensure_ascii=False))
    (OUT / 'preview_manifest.json').write_text(json.dumps({
        'build': 'M6.6.4', 'images': report,
    }, ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
