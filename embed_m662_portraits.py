#!/usr/bin/env python3
"""M6.6.2 — embed baked 112px WebP data-URI portraits (m662_portraits.json) into m661_visuals.js.

Replaces the whole portrait block (old OpenAssets M6.6.1 portraits) between
'/* ===================== 1) 인재 시장 초상화' and 'var M661 = {'.
"""
import json
import re
from pathlib import Path

PROJ = Path(__file__).resolve().parent
SRC = PROJ / 'm2_parts' / 'm661_visuals.js'
DATA = PROJ / 'm662_portraits.json'


def main():
    d = json.loads(DATA.read_text(encoding='utf-8'))
    order = d['order']
    meta = d['meta']
    ps = d['portraits']
    assert len(order) == 10 and all(r in ps and ps[r].startswith('data:image/webp;base64,') for r in order), 'portrait data missing'
    lines = []
    lines.append("  /* ===================== 1) 인재 시장 초상화 (M6.6.2 수인 3D 포트레이트 · 112px WebP data-URI) ===================== */")
    lines.append("  /* 베이크: bake_m662_anthro.py → m662_portraits.json → embed_m662_portraits.py (직접 렌더 3D 상반신 3/4샷) */")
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
    lines.append("  var M661_ROLE_KEY = { reception: 'front', cleaner: 'clean', chef: 'chef', server: 'serve', repair: 'repair', builder: 'build', bartender: 'bartender', gymkeeper: 'gymkeeper', dj: 'dj', loungemgr: 'loungemgr' };")
    lines.append("")
    lines.append("")
    block = "\n".join(lines)
    src = SRC.read_text(encoding='utf-8')
    pat = re.compile(r"  /\* ===================== 1\) 인재 시장 초상화.*?(?=  var M661 = \{)", re.S)
    m = pat.search(src)
    assert m, 'portrait block marker not found'
    src = src[:m.start()] + block + "\n" + src[m.end():]
    SRC.write_text(src, encoding='utf-8')
    print('[embed] portraits embedded:', order, 'bytes', len(block))


if __name__ == '__main__':
    main()
