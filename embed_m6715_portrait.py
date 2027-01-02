#!/usr/bin/env python3
"""M6.7.15 — add the baked capybara spa-therapist portrait (m6715_portrait.json)
to the existing 10 anthro portraits (m662_portraits.json) and re-embed all 11
into m2_parts/m661_visuals.js (112px WebP data-URI, same format as M6.6.2).
"""
import json
import re
from pathlib import Path

PROJ = Path(__file__).resolve().parent
SRC = PROJ / 'm2_parts' / 'm661_visuals.js'
D662 = PROJ / 'm662_portraits.json'
D6715 = PROJ / 'm6715_portrait.json'


def main():
    base = json.loads(D662.read_text(encoding='utf-8'))
    add = json.loads(D6715.read_text(encoding='utf-8'))
    order = list(base['order'])
    meta = dict(base['meta'])
    ps = dict(base['portraits'])
    if 'spatherapist' not in order:
        order.append('spatherapist')
    ps['spatherapist'] = add['portrait']
    meta['spatherapist'] = add['meta']
    assert len(order) == 11 and all(r in ps and ps[r].startswith('data:image/webp;base64,') for r in order), 'portrait data missing'
    lines = []
    lines.append("  /* ===================== 1) 인재 시장 초상화 (M6.6.2 수인 3D 포트레이트 10종 + M6.7.15 스파 테라피스트 · 112px WebP data-URI) ===================== */")
    lines.append("  /* 베이크: bake_m662_anthro.py → m662_portraits.json / bake_m6715_spa_therapist.py → m6715_portrait.json → embed_m6715_portrait.py (직접 렌더 3D 상반신 3/4샷) */")
    lines.append("  var M661_PORTRAITS = {")
    for i, r in enumerate(order):
        comma = ',' if i < len(order) - 1 else ''
        lines.append("    " + r + ": '" + ps[r] + "'" + comma)
    lines.append("  };")
    lines.append("  var M661_PORTRAIT_META = {")
    for i, r in enumerate(order):
        m = meta[r]
        comma = ',' if i < len(order) - 1 else ''
        lines.append("    " + r + ": { label: '" + m['label'] + "', role: '" + m['role'] + "', bg: '" + m['bg'] + "', bg2: '" + m.get('bg2', m['bg']) + "' }" + comma)
    lines.append("  };")
    lines.append("  var M661_PORTRAIT_ORDER = " + json.dumps(order, ensure_ascii=False) + ";")
    lines.append("  /* 직종(게임 role) ↔ 수인 초상화 키 — 3D 본체·스카우트 카드·매각 행·블라인드 공개 모달 100% 일치 (변경 금지) */")
    lines.append("  var M661_ROLE_KEY = { reception: 'front', cleaner: 'clean', chef: 'chef', server: 'serve', repair: 'repair', builder: 'build', bartender: 'bartender', gymkeeper: 'gymkeeper', dj: 'dj', loungemgr: 'loungemgr', spatherapist: 'spatherapist' };")
    lines.append("")
    lines.append("")
    block = "\n".join(lines)
    src = SRC.read_text(encoding='utf-8')
    pat = re.compile(r"  /\* ===================== 1\) 인재 시장 초상화.*?(?=  var M661 = \{)", re.S)
    m = pat.search(src)
    assert m, 'portrait block marker not found'
    src = src[:m.start()] + block + "\n" + src[m.end():]
    SRC.write_text(src, encoding='utf-8')
    print('[embed m6715] portraits embedded:', len(order), order, 'bytes', len(block))


if __name__ == '__main__':
    main()
