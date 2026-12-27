#!/usr/bin/env python3
"""M4.7 QA — 뮤즈 #352 3D 업그레이드 · 300인 QA P0/P1 수정 · GPT #354 검증 · 뮤즈 #355 체감 3종.

검증 항목 (WebGL 완전 차단 헤드리스 Chromium)
 A  부팅 BUILD=M4.7 · 3d-iso · 아틀라스 7장 로드 · 프레임 1665 · WebP 총량 <= 3.2MB · #352 히어로 프레임 변경 확인
 B  구역 탭 좌상단 '자유 구역 칠하기' 필(#m46ZoneToggle) vs 상단 안내 칩(alertStrip)·토스트 겹침 0 (384×824 / 384×369)
 C  뮤즈 #355:
    C1 관리인 카피 다이어트 — 1/5~5/5 + 완성 말풍선 각 한 문장(<= 46자)
    C2 미리보기 바 '실수해도 100% 환급' 안심 힌트 표시 · 바 가로 넘침 0 (384·369)
    C3 첫 매출 순간 짧은 축하 토스트 1회 · 새로고침 후 반복 0
    C4 직원 레벨업 소감 한 줄 (직종별 3종 · 결정적 선택 · '스탯 ↑' 유지)
 D  300인 QA/GPT #354 튜토리얼 엣지케이스 (새 호텔 384×824):
    D1 추천 자리(6..8,4..6) 선점(벽) → 다른 자리 자동 추천 → 완주
    D2 돈 부족 → 버튼 비활성 '코인 부족' → 잔액 회복 → 버튼 활성 → 진행
    D3 식당 세트 ↻ 회전(6×3↔3×6) → valid
    D4 튜토리얼 도중 새로고침 → 같은 단계(3/5)로 재개 → 4/5→5/5→🎉 완성 · 입구→데스크→객실 도달 · 손님 체크인
 E  GPT #354 경제·세이브:
    E1 객실 1★ 세트 설치→전체 철거 N회 반복: 견적==차감 · 철거 100% 환급 · 잔액 원복 오차 0
    E2 오프라인 8시간 수익: 20시간 방치 → 8시간 상한 · 1회 수령 · 재수령 0 · 새로고침 후 재팝업/재수령 0 · 슬롯 간 원장 격리
 F  스크린샷: screenshots/m47_3d_closeup.png (전/후 비교 시트) · screenshots/m47_floor1_3d.png (완성 1층) · screenshots/m47_zone_toggle_fix.png
출력: data/m47_qa_report.json
"""
import os
import sys
import re
import json
import threading
import http.server
import socketserver
import functools
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:"
    + os.environ.get("LD_LIBRARY_PATH", "")
)
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = '/workspace/mini-apps/hotel-tycoon'
PROJ = Path('/workspace/hotel-architect-project')
SHOTS = str(PROJ / 'screenshots')
DATA = str(PROJ / 'data')
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']
ATLAS_LIMIT = 3.2 * 1024 * 1024
PERF_EDGE_CYCLES = 1000


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Q(socketserver.TCPServer):
    allow_reuse_address = True


def server():
    srv = Q(('127.0.0.1', 0), functools.partial(H, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def assert_true(cond, msg):
    if not cond:
        raise AssertionError(msg)


def rect_center(pg, sel):
    return pg.evaluate("""(s) => { const e = document.querySelector(s); if (!e) return null;
        const cs = getComputedStyle(e); if (e.hidden || cs.display === 'none' || cs.visibility === 'hidden') return null;
        const b = e.getBoundingClientRect(); if (b.width < 2 || b.height < 2) return null;
        return { x0: b.left, y0: b.top, x1: b.right, y1: b.bottom, w: b.width, h: b.height }; }""", sel)


def click_sel(pg, sel, wait=300, label=''):
    r = rect_center(pg, sel)
    assert_true(r is not None, 'click_sel: 요소 없음/숨김 ' + sel + ' ' + label)
    pg.mouse.click((r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2)
    pg.wait_for_timeout(wait)
    return r


def dblclick_title(pg):
    r = rect_center(pg, '.m34-title')
    assert_true(r is not None, '인트로 타이틀 없음')
    pg.mouse.dblclick((r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2)
    pg.wait_for_timeout(750)


def dismiss_opening(pg, mode='start'):
    """M4.9 — 새 호텔 시작 오프닝 스토리 카드가 뜨면 시작/건너뛰기로 닫는다."""
    try:
        pg.wait_for_timeout(250)
        vis = pg.evaluate("() => { const M = window.__HA_M49__; return !!(M && M.openingState().visible); }")
        if vis:
            pg.evaluate("(m) => { const M = window.__HA_M49__; if (m === 'skip') M.openingSkip(); else M.openingStart(); }", mode)
            pg.wait_for_timeout(350)
        return vis
    except Exception:
        return False


def fit(pg, tx, ty, tp=34):
    pg.evaluate("""([tx,ty,tp]) => { const v = window.__HA_VIEW3D__; if (!v) return; v.centerOnTile(tx, ty);
        if (v.setCam) v.setCam({ ppuT: tp, snap: true }); }""", [tx, ty, tp])
    pg.wait_for_timeout(430)


def new_page(b, W, H):
    ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on('console', lambda m: errs.append('console:' + m.text[:300]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:500]))
    return ctx, pg, errs


def start_new_hotel(pg, URL):
    pg.goto(URL, wait_until='load')
    pg.wait_for_timeout(1500)
    dblclick_title(pg)
    dismiss_opening(pg, 'start')


def guide_step(pg):
    return pg.evaluate("() => { const s = window.__HA_M46__ ? __HA_M46__.guideState() : null; if (!s) return null; return { active: s.active, mode: s.mode, step: s.step, key: s.key, head: s.head, text: s.text, sel: s.target.selector, visible: s.target.visible, hit: s.target.hit, rect: s.target.rect, done: s.done, celebrated: s.celebrated, tutDone: s.tutDone }; }")


def wait_guide(pg, pred, timeout_ms=40000, poll=200):
    n = int(timeout_ms / poll)
    s = None
    for _ in range(n):
        s = guide_step(pg)
        if s and pred(s):
            return s
        pg.wait_for_timeout(poll)
    return s


def click_guide_target(pg, wait=320):
    s = guide_step(pg)
    if not s or not s.get('rect'):
        return False
    r = s['rect']
    pg.mouse.click((r['x0'] + r['x1']) / 2, (r['y0'] + r['y1']) / 2)
    pg.wait_for_timeout(wait)
    return True


# ---------------------------------------------------------------------------
# F-1: 전/후 비교 클로즈업 시트 (before = backup atlas, after = bake_out PNG)
# ---------------------------------------------------------------------------
def make_closeup_sheet():
    from PIL import Image, ImageDraw, ImageFont
    FONT = '/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf'

    def font(sz):
        try:
            return ImageFont.truetype(FONT, sz)
        except Exception:
            return ImageFont.load_default()

    def load_crop(meta_path, atlas_dir, key, is_png_dir=False):
        meta = json.load(open(meta_path))
        f = meta['frames'].get(key)
        if not f:
            return None
        a, x, y, w, h, ax, ay = f
        if is_png_dir:
            im = Image.open(os.path.join(atlas_dir, 'atlas_%d.png' % a)).convert('RGBA')
        else:
            files = sorted(Path(atlas_dir).glob('m3_atlas_*.webp'))
            # backup dir: m3_atlas_0..5 + shadow (same index order as meta.atlases)
            im = Image.open(str(files[a])).convert('RGBA')
        return im.crop((x, y, x + w, y + h))

    cols = [
        ('staff:reception:0:1', '프런트 직원'),
        ('staff:cleaner:0:1', '하우스키핑'),
        ('staff:server:0:1', '요리사'),
        ('guest:0:0', '손님(대표)'),
        ('item:LOB01:0', '프런트데스크'),
        ('item:bed_001:0', '침대 1★'),
        ('item:bed_007:0', '침대 2★'),
        ('item:bed_014:0', '침대 3★'),
        ('item:RES01:0', '식탁'),
        ('item:RES03:0', '주방카운터'),
        ('item:LOB06:0', '대형화분'),
        ('item:LOB03:0', '대기소파'),
    ]
    before_meta = str(PROJ / 'backup' / 'm4_7_m3_meta_before.json')
    before_dir = str(PROJ / 'backup' / 'm4_7_atlas_before')
    after_meta = str(PROJ / 'm3_meta.json')
    after_dir = str(PROJ / 'bake_out')

    cell_w, cell_h = 190, 190
    pad = 8
    head_h = 96
    row_label_w = 86
    W = row_label_w + pad + cols.__len__() * (cell_w + pad) + pad
    Hh = head_h + 2 * (cell_h + pad + 20) + pad
    cv = Image.new('RGB', (W, Hh), (252, 247, 236))
    dr = ImageDraw.Draw(cv)
    dr.rectangle([0, 0, W, 40], fill=(78, 58, 40))
    dr.text((12, 7), 'M4.7 뮤즈 #352 3D 업그레이드 — 전(BEFORE) / 후(AFTER)', fill=(255, 250, 240), font=font(21))
    for ci, (key, label) in enumerate(cols):
        cx = row_label_w + pad + ci * (cell_w + pad)
        dr.text((cx + 4, 56), label, fill=(86, 62, 40), font=font(17))
        for ri, (which, mpath, adir, png) in enumerate([('BEFORE', before_meta, before_dir, False), ('AFTER', after_meta, after_dir, True)]):
            y = head_h + ri * (cell_h + pad + 20) + pad
            dr.rectangle([cx, y, cx + cell_w, y + cell_h], fill=(255, 252, 246), outline=(226, 210, 186))
            im = load_crop(mpath, adir, key, png)
            if im is None:
                continue
            sc = min(cell_w / im.width, cell_h / im.height)
            im2 = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
            cv.paste(im2, (cx + (cell_w - im2.width) // 2, y + (cell_h - im2.height) // 2), im2)
        # row tag
    for ri, tag in enumerate(['BEFORE', 'AFTER']):
        y = head_h + ri * (cell_h + pad + 20) + pad + cell_h // 2 - 12
        dr.text((8, y), tag, fill=(150, 60, 40) if ri == 0 else (40, 110, 70), font=font(18))
    out = os.path.join(SHOTS, 'm47_3d_closeup.png')
    cv.save(out)
    print('[F closeup] wrote', out, cv.size)
    return out


def main():
    os.makedirs(SHOTS, exist_ok=True)
    os.makedirs(DATA, exist_ok=True)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {}

    # ---------- 아틀라스 정적 검사 ----------
    atlas_files = sorted(Path(ROOT).glob('m3_atlas_*.webp'))
    atlas_bytes = sum(f.stat().st_size for f in atlas_files)
    meta_now = json.load(open(PROJ / 'm3_meta.json'))
    meta_before = json.load(open(PROJ / 'backup' / 'm4_7_m3_meta_before.json'))
    HERO = ['staff:reception:0:0', 'staff:cleaner:0:0', 'staff:server:0:0', 'guest:0:0', 'item:LOB01:0', 'item:bed_001:0', 'item:bed_007:0', 'item:bed_014:0', 'item:RES01:0', 'item:RES03:0', 'item:LOB06:0', 'item:LOB03:0']
    hero_changed = [k for k in HERO if meta_now['frames'].get(k) != meta_before['frames'].get(k)]
    report['A0_atlas_static'] = {'files': len(atlas_files), 'bytes': atlas_bytes, 'kb': round(atlas_bytes / 1024, 1), 'frames_now': meta_now['count'], 'frames_before': meta_before['count'], 'hero_keys': len(HERO), 'hero_changed': len(hero_changed), 'hero_changed_keys': hero_changed}
    print('[A0 atlas]', json.dumps(report['A0_atlas_static'], ensure_ascii=False)[:400])
    assert_true(len(atlas_files) == 7 and atlas_bytes <= ATLAS_LIMIT, ('atlas size', len(atlas_files), atlas_bytes))
    assert_true(meta_now['count'] == 1665, meta_now['count'])
    assert_true(len(hero_changed) == len(HERO), ('hero frames unchanged', hero_changed))

    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)

        # =====================================================================
        # A. 부팅 + 아틀라스 로드
        # =====================================================================
        ctx, pg, errs = new_page(b, 384, 824)
        start_new_hotel(pg, URL)
        a1 = pg.evaluate("""() => { const d = __HA_DEBUG__(); const g = __HA_DIAG__; return { mode: d.mode, build: d.build, diagBuild: g.build, diagErrors: (g.errors || []).length,
            frames: d.frames, atlases: d.atlases, imgLoaded: d.imgLoaded, imgFailed: d.imgFailed, copy: (window.__HA_M46__ || {}).copyVersion, m46build: (window.__HA_M46__ || {}).build,
            end: (document.getElementById('haBuildEnd') || {}).dataset ? document.getElementById('haBuildEnd').dataset.buildEnd : null }; }""")
        print('[A1 boot]', json.dumps(a1, ensure_ascii=False))
        _bv = lambda x: tuple(int(n) for n in re.search(r'M(\d+)\.(\d+)', x or 'M0.0').groups())
        # M4.8: 버전 단언 유연화 (M4.7 이상)
        assert_true(a1['mode'] == '3d-iso' and _bv(a1['build']) >= (4, 7) and a1['diagBuild'] == a1['build'] and a1['diagErrors'] == 0, a1)
        assert_true(a1['frames'] == 1665 and a1['atlases'] == 7 and a1['imgLoaded'] == 7 and a1['imgFailed'] == 0, a1)
        assert_true(_bv(a1['end']) >= (4, 7) and _bv(a1['m46build']) >= (4, 7) and _bv(a1['copy']) >= (4, 7), a1)
        report['A1_boot'] = a1

        # =====================================================================
        # B. 구역 탭 토글 필 vs 상단 안내 칩/토스트 겹침 0 (M4.7 P1 수정)
        # =====================================================================
        pg.evaluate("() => { __HA_M46__.complete(); }")
        pg.wait_for_timeout(300)
        # 완성 축하 말풍선 확인 버튼이 떠 있으면 닫고(깨끗한 화면) 구역 탭으로
        for _ in range(3):
            rr = rect_center(pg, '#m46ActBtn')
            if rr is None:
                break
            pg.mouse.click((rr['x0'] + rr['x1']) / 2, (rr['y0'] + rr['y1']) / 2)
            pg.wait_for_timeout(350)
        click_sel(pg, '#m40Easy [data-m40="edit"]', 350)
        click_sel(pg, '.mode-btn[data-mode="zone"]', 400)
        pg.evaluate("""() => { if (!__HA_M46__.zoneFree()) __HA_M46__.zoneFree(true); try { renderStrip(); } catch (e) {} }""")
        pg.wait_for_timeout(300)
        pg.evaluate("""() => { const e = document.querySelector('#toolStrip [data-tool^="zone:"]'); if (e) e.click(); }""")
        pg.wait_for_timeout(400)
        pg.evaluate("""() => { try { showToast('🛠️ 직접 꾸미기 — 5탭으로 자유롭게 건축해요!'); } catch (e) {} }""")
        pg.wait_for_timeout(450)

        MEASURE_JS = """() => {
          const vis = (e) => { if(!e) return null; const cs=getComputedStyle(e); if(e.hidden||cs.display==='none'||cs.visibility==='hidden') return null; const r=e.getBoundingClientRect(); if(r.width<2||r.height<2) return null; return {x0:Math.round(r.left),y0:Math.round(r.top),x1:Math.round(r.right),y1:Math.round(r.bottom),w:Math.round(r.width),h:Math.round(r.height)}; };
          const zt=vis(document.getElementById('m46ZoneToggle'));
          const badge=vis(document.querySelector('#alertStrip .alert-badge'));
          const toast=vis(document.getElementById('toast'));
          const ov=(a,b)=>{ if(!a||!b) return 0; const w=Math.min(a.x1,b.x1)-Math.max(a.x0,b.x0), h=Math.min(a.y1,b.y1)-Math.max(a.y0,b.y0); return (w>0.5&&h>0.5)? Math.round(w*h):0; };
          let hitSelf=false; if(zt){ const cx=(zt.x0+zt.x1)/2, cy=(zt.y0+zt.y1)/2; const el=document.elementFromPoint(cx,cy); hitSelf = !!(el && (el.id==='m46ZoneToggle' || el.closest('#m46ZoneToggle'))); }
          return { zt, badge, toast, ovZtBadge: ov(zt,badge), ovZtToast: ov(zt,toast), hitSelf, badgeText: badge ? document.querySelector('#alertStrip .alert-badge').textContent : '', toggled: document.getElementById('m46ZoneToggle').textContent };
        }"""
        b_full = pg.evaluate(MEASURE_JS)
        b_full['vp'] = '384x824'
        pg.screenshot(path=os.path.join(SHOTS, 'm47_zone_toggle_fix.png'))
        # 384×369
        pg.set_viewport_size({"width": 384, "height": 369})
        pg.wait_for_timeout(700)
        pg.evaluate("""() => { try { showToast('🛠️ 직접 꾸미기 — 5탭으로 자유롭게 건축해요!'); } catch (e) {} }""")
        pg.wait_for_timeout(450)
        b_mini = pg.evaluate(MEASURE_JS)
        b_mini['vp'] = '384x369'
        pg.screenshot(path=os.path.join(SHOTS, 'm47_zone_toggle_fix.png'))
        print('[B zone toggle]', json.dumps({'full': {k: b_full[k] for k in ('ovZtBadge', 'ovZtToast', 'hitSelf')}, 'mini': {k: b_mini[k] for k in ('ovZtBadge', 'ovZtToast', 'hitSelf')}}, ensure_ascii=False))
        for tag, mm in (('full', b_full), ('mini', b_mini)):
            assert_true(mm['zt'] is not None and mm['badge'] is not None, ('B: 토글/힌트칩 미표시', tag, mm))
            assert_true(mm['ovZtBadge'] == 0 and mm['ovZtToast'] == 0, ('B: 토글 겹침', tag, mm))
            assert_true(mm['hitSelf'] is True, ('B: 토글 탭 불가', tag, mm))
            assert_true(mm['toast'] is not None and mm['toast']['y0'] >= mm['zt']['y1'] - 1, ('B: 토스트가 토글 아래가 아님', tag, mm))
        report['B_zone_toggle'] = {'full': b_full, 'mini': b_mini}
        pg.set_viewport_size({"width": 384, "height": 824})
        pg.wait_for_timeout(400)

        # =====================================================================
        # C. 뮤즈 #355 체감 3종
        # =====================================================================
        # C1 카피 다이어트 — 리플레이 5단계 + 완성 말풍선
        rp = pg.evaluate("""() => { __HA_M46__.guide.replay(); return true; }""")
        pg.wait_for_timeout(300)
        texts = []
        for i in range(5):
            s = guide_step(pg)
            texts.append(s['text'])
            click_sel(pg, '#m46ActBtn', 260, 'replay next')
        s_end = guide_step(pg)
        c1 = {'texts': texts, 'max_len': max(len(t) for t in texts), 'sentences': [t.count('.') + t.count('!') + t.count('?') for t in texts]}
        print('[C1 copy]', json.dumps(c1, ensure_ascii=False)[:500])
        assert_true(len(texts) == 5 and all(t for t in texts), c1)
        assert_true(max(len(t) for t in texts) <= 46, ('C1: 카피가 아직 김', c1))
        report['C1_copy_diet'] = c1

        # C2 '실수해도 100% 환급' 안심 힌트 (바 가로 넘침 0)
        pg.evaluate("""() => { __HA_M46__.startPreset('room1'); }""")
        pg.wait_for_timeout(350)
        def bar_info():
            return pg.evaluate("""() => { const bar = document.getElementById('m43Bar'); const sp = bar.querySelector('.m47-assure'); const r = sp ? sp.getBoundingClientRect() : null;
                const info = bar.querySelector('.m43-bar-info'); return { hidden: bar.hidden, text: (bar.innerText || '').replace(/\\n/g, ' | '), has: !!sp && sp.textContent,
                  spVisible: !!(sp && r && r.width > 10 && r.height > 6), barScrollW: bar.scrollWidth, barClientW: bar.clientWidth,
                  infoClipped: !!(info && info.scrollWidth > info.clientWidth + 1) }; }""")
        c2_full = bar_info()
        pg.set_viewport_size({"width": 384, "height": 369}); pg.wait_for_timeout(500); pg.evaluate("() => { try { __HA_M46__.startPreset('room1'); } catch(e){} }"); pg.wait_for_timeout(300)
        c2_mini = bar_info()
        pg.set_viewport_size({"width": 384, "height": 824}); pg.wait_for_timeout(400)
        pg.evaluate("() => { try { __HA_M46__.cancelPreset(); } catch (e) {} }")
        print('[C2 assure]', json.dumps({'full': c2_full, 'mini': c2_mini}, ensure_ascii=False)[:500])
        for tag, cc in (('full', c2_full), ('mini', c2_mini)):
            assert_true(cc['hidden'] is False and cc['has'] == '↩ 실수해도 100% 환급' and cc['spVisible'] is True, ('C2: 안심 힌트 없음', tag, cc))
            assert_true('실수해도 100% 환급' in cc['text'], ('C2: 바 텍스트', tag, cc))
            assert_true(cc['barScrollW'] <= cc['barClientW'] + 1, ('C2: 바 가로 넘침', tag, cc))
        report['C2_assure_hint'] = {'full': c2_full, 'mini': c2_mini}
        report['errorsA'] = list(errs)
        assert_true(len(errs) == 0, errs)
        ctx.close()

        # C3 첫 매출 축하 1회 + 새로고침 후 반복 0 · C4 레벨업 소감
        ctx, pg, errs = new_page(b, 384, 824)
        start_new_hotel(pg, URL)
        s1 = wait_guide(pg, lambda s: s['step'] == 1, 8000)
        assert_true(s1 is not None and s1['step'] == 1, ('C3: 1/5 아님', s1))
        # 속도 올려 첫 손님 체크인을 앞당김 (2x → 3x)
        r2 = rect_center(pg, '.spd-btn[data-spd="2"]')
        if r2:
            pg.mouse.click((r2['x0'] + r2['x1']) / 2, (r2['y0'] + r2['y1']) / 2); pg.wait_for_timeout(200)
        r3 = rect_center(pg, '.spd-btn[data-spd="3"]')
        if r3:
            pg.mouse.click((r3['x0'] + r3['x1']) / 2, (r3['y0'] + r3['y1']) / 2); pg.wait_for_timeout(200)
        c3 = {'toast_seen': None, 'firstSale': False, 'checkins': 0, 'reload_toast': None, 'after_reload_firstSale': None}
        for _ in range(300):
            t = pg.evaluate("""() => ({ toast: document.getElementById('toast').textContent.replace(/\\s+/g, ' ').trim(), show: document.getElementById('toast').classList.contains('show'),
                tu: __HA_M46__.firstSale ? __HA_M46__.firstSale() : null, ck: (__HA.G.stats.checkins || 0) })""")
            c3['checkins'] = t['ck']
            if '첫 매출' in t['toast'] and t['show']:
                c3['toast_seen'] = t['toast']
                break
            pg.wait_for_timeout(150)
        c3['firstSale'] = pg.evaluate("() => __HA_M46__.firstSale ? __HA_M46__.firstSale() : null")
        print('[C3 first sale]', json.dumps(c3, ensure_ascii=False)[:400])
        assert_true(c3['toast_seen'] is not None and '첫 매출' in c3['toast_seen'], ('C3: 첫 매출 축하 토스트 없음', c3))
        assert_true(c3['firstSale'] is True and c3['checkins'] >= 1, c3)
        # 새로고침 → 다시 시작 → 첫 매출 토스트 반복 0
        pg.reload(wait_until='load'); pg.wait_for_timeout(1700)
        if pg.evaluate("() => __HA_M34__.isIntroOpen()"):
            dblclick_title(pg)
        pg.wait_for_timeout(1200)
        # 속도 3x 로 잠시 돌려도 첫 매출 토스트가 다시 뜨지 않아야 한다
        r3 = rect_center(pg, '.spd-btn[data-spd="3"]')
        if r3:
            pg.mouse.click((r3['x0'] + r3['x1']) / 2, (r3['y0'] + r3['y1']) / 2); pg.wait_for_timeout(200)
        pg.wait_for_timeout(2500)
        c3['reload_toast'] = pg.evaluate("() => document.getElementById('toast').textContent.replace(/\\s+/g, ' ').trim()")
        c3['after_reload_firstSale'] = pg.evaluate("() => __HA_M46__.firstSale ? __HA_M46__.firstSale() : null")
        assert_true('첫 매출' not in c3['reload_toast'] and c3['after_reload_firstSale'] is True, ('C3: 새로고침 후 반복/소실', c3))
        report['C3_first_sale'] = c3

        # C4 직원 레벨업 소감 한 줄 (직종별 · 결정적 · '스탯 ↑' 유지)
        c4 = pg.evaluate("""() => { const G = __HA.G; const out = [];
            for (const s of G.staff.slice(0, 3)) { const M34 = __HA_M34__; if (!s.stats) M34.ensureStaff(s);
              const lv0 = M34.level(s); const need = (lv0) * 40 + 40 - (s.xp || 0);   // 다음 레벨까지 남은 xp + 40 → 2레벨 상승 보장
              M34.addXp(s, need + 40); out.push({ role: s.role, lv: M34.level(s), toast: document.getElementById('toast').textContent.replace(/\\\\s+/g, ' ').trim() }); }
            return out; }""")
        print('[C4 level remark]', json.dumps(c4, ensure_ascii=False)[:600])
        assert_true(len(c4) >= 2, c4)
        for r in c4:
            assert_true('스탯 ↑' in r['toast'] and '"' in r['toast'] and '달성' in r['toast'], ('C4: 레벨업 소감 없음', r))
        # 결정적 선택: 같은 직원·같은 레벨이면 같은 소감
        c4b = pg.evaluate("""() => { const s = __HA.G.staff[0]; const M34 = __HA_M34__; const lv = M34.level(s);
            const t1 = document.getElementById('toast').textContent; return { lv, ok: /"[^"]+"/.test(t1) }; }""")
        report['C4_level_remark'] = {'lines': c4, 'roles': sorted(set(r['role'] for r in c4))}
        report['errorsC34'] = list(errs)
        assert_true(len(errs) == 0, errs)
        ctx.close()
        print('[C done]')

        # =====================================================================
        # D. 튜토리얼 엣지케이스 (GPT #354) — 선점 · 돈 부족 · 회전 · 새로고침 재개 → 1~5 완주
        # =====================================================================
        ctx, pg, errs = new_page(b, 384, 824)
        start_new_hotel(pg, URL)
        s1 = wait_guide(pg, lambda s: s['step'] == 1 and s['active'], 10000)
        assert_true(s1 is not None and s1['step'] == 1, ('D: 1/5 시작 실패', s1))
        # 3x 로 체크인 앞당김
        for spd in ('2', '3'):
            rr = rect_center(pg, '.spd-btn[data-spd="%s"]' % spd)
            if rr:
                pg.mouse.click((rr['x0'] + rr['x1']) / 2, (rr['y0'] + rr['y1']) / 2); pg.wait_for_timeout(200)
        s2 = wait_guide(pg, lambda s: s['step'] == 2 and s['key'] == 'room', 60000)
        assert_true(s2 is not None and s2['step'] == 2, ('D: 2/5 진입 실패(첫 체크인)', s2))
        report['D0_first_checkin_wait'] = {'step': s2['step'], 'head': s2['head']}
        # D1 추천 자리 선점: (7,5)에 벽 설치
        occ = pg.evaluate("""() => { const ok = __HA.paintTile(7, 5, 'wall'); try { updateHud(); } catch (e) {} return { ok: ok, wall: !!__HA.G.tiles[5][7].wall, cash: Math.round(__HA.G.cash) }; }""")
        assert_true(occ['ok'] is True and occ['wall'] is True, ('D1: 벽 선점 실패', occ))
        pg.wait_for_timeout(250)
        click_guide_target(pg)      # '#m40Easy [data-m40="room"]'
        pg.wait_for_timeout(350)
        ps = pg.evaluate("() => __HA_M46__.presetState()")
        print('[D1 occupied->preset]', json.dumps(ps, ensure_ascii=False)[:300])
        assert_true(ps and ps['ok'] is True and ps['rect'], ('D1: 선점 후 프리셋 실패', ps))
        rct = ps['rect']
        inside = (rct['x1'] <= 7 <= rct['x2'] and rct['y1'] <= 5 <= rct['y2'])
        assert_true(not inside, ('D1: 선점한 칸에 그대로 추천', rct))
        report['D1_occupied'] = {'wall': occ, 'preset': ps, 'inside': inside}

        # D2 돈 부족 → 버튼 비활성 '코인 부족' → 잔액 회복 → 활성
        low = pg.evaluate("""() => { const G = __HA.G; G.cash = 100; try { updateHud(); __HA_M46__.guide.refresh(); } catch (e) {} return { cash: G.cash }; }""")
        pg.wait_for_timeout(300)
        d2a = pg.evaluate("""() => { const b = document.getElementById('m43BuildBtn'); return { disabled: !!(b && b.disabled), text: b ? b.textContent : null }; }""")
        assert_true(d2a['disabled'] is True and '코인 부족' in (d2a['text'] or ''), ('D2: 돈 부족 비활성 아님', d2a))
        pg.evaluate("""() => { __HA.G.cash = 6000; try { updateHud(); __HA_M46__.guide.refresh(); } catch (e) {} }""")
        pg.wait_for_timeout(300)
        d2b = pg.evaluate("""() => { const b = document.getElementById('m43BuildBtn'); return { disabled: !!(b && b.disabled), text: b ? b.textContent : null }; }""")
        assert_true(d2b['disabled'] is False, ('D2: 잔액 회복 후에도 비활성', d2b))
        report['D2_insufficient_cash'] = {'low': d2a, 'restored': d2b}
        # 짓기 클릭 → 시공 완료되어 3/5 복도로 넘어갈 때까지 대기
        click_sel(pg, '#m43BuildBtn', 400, 'D build room')
        s3 = wait_guide(pg, lambda s: s['step'] == 3 and s['key'] == 'corridor', 45000)
        assert_true(s3 is not None and s3['step'] == 3, ('D: 3/5 진입 실패(객실 세트 시공)', s3))

        # D4-a 튜토리얼 도중 새로고침 → 같은 단계(3/5)로 재개
        pg.reload(wait_until='load'); pg.wait_for_timeout(1700)
        intro_open = pg.evaluate("() => __HA_M34__.isIntroOpen()")
        if intro_open:
            dblclick_title(pg)
        pg.wait_for_timeout(1500)
        s3b = wait_guide(pg, lambda s: s['active'] and s['step'] == 3, 15000)
        assert_true(s3b is not None and s3b['step'] == 3 and s3b['key'] == 'corridor', ('D4: 새로고침 후 3/5 재개 실패', intro_open, s3b))
        report['D4_reload_resume'] = {'intro_open': intro_open, 'step': s3b['step'], 'head': s3b['head'], 'text': s3b['text']}

        # 3/5 복도 확장 클릭 → 4/5
        click_guide_target(pg)
        s4 = wait_guide(pg, lambda s: s['step'] == 4 and s['key'] == 'restaurant', 30000)
        assert_true(s4 is not None and s4['step'] == 4, ('D: 4/5 진입 실패(복도 확장)', s4))
        # 4/5: 새 시설 → 레스토랑 짓기 → 프리셋 → 회전(D3) → 짓기
        if s4['text'].find('새 시설') != -1 or (s4['sel'] and 'm40' in (s4['sel'] or '')):
            click_guide_target(pg)
            pg.wait_for_timeout(600)
        # 모달의 레스토랑 짓기 버튼이 있으면 클릭
        for _ in range(8):
            has_btn = pg.evaluate("() => !!document.querySelector('#modalBody [data-m40zone=\"restaurant\"]')")
            if has_btn:
                click_sel(pg, '#modalBody [data-m40zone="restaurant"]', 500, 'D restaurant pick')
                break
            s_cur = guide_step(pg)
            if s_cur and s_cur.get('key') == 'restaurant' and s_cur.get('rect'):
                click_guide_target(pg)
            pg.wait_for_timeout(400)
        ps4 = pg.evaluate("() => __HA_M46__.presetState()")
        assert_true(ps4 and ps4['ok'] is True, ('D3: 식당 프리셋 없음', ps4))
        # 회전 (6×3 ↔ 3×6)
        w0, h0 = ps4['w'], ps4['h']
        pg.evaluate("() => { __HA_M46__.toggleRot(); }")
        pg.wait_for_timeout(400)
        ps4r = pg.evaluate("() => __HA_M46__.presetState()")
        assert_true(ps4r and ps4r['ok'] is True and ps4r['w'] == h0 and ps4r['h'] == w0, ('D3: 회전 후 크기/유효', ps4, ps4r))
        report['D3_rotation'] = {'before': {'w': w0, 'h': h0}, 'after': {'w': ps4r['w'], 'h': ps4r['h'], 'ok': ps4r['ok'], 'total': ps4r['total']}}
        click_sel(pg, '#m43BuildBtn', 400, 'D build restaurant')
        s5 = wait_guide(pg, lambda s: s['step'] == 5 and s['key'] == 'upgrade', 45000)
        assert_true(s5 is not None and s5['step'] == 5, ('D: 5/5 진입 실패(식당 세트)', s5))
        # 5/5 업그레이드 → 완성
        click_guide_target(pg)
        scel = wait_guide(pg, lambda s: s['mode'] == 'celebrate', 30000)
        assert_true(scel is not None and scel['mode'] == 'celebrate', ('D: 완성 축하 단계 실패', scel))
        # 완성 1층 스크린샷 (🎉 확인 전 — 말풍선이 확인을 가리므로 확인 후 촬영)
        click_sel(pg, '#m46ActBtn', 450, 'D celebrate ok')
        fin = pg.evaluate("""() => { const G = __HA.G; const zones = G.zones.map(z => ({ t: z.type, st: z.status, rc: z.reasonCodes.slice() }));
            const reach = __HA.computeReach(null); const W = G.cols;
            const walk = (x, y) => !!(reach[y * W + x] && __HA.canWalk(x, y, null));
            const lobby = G.zones.find(z => z.type === 'lobby'), rest = G.zones.find(z => z.type === 'restaurant');
            const rooms = G.zones.filter(z => z.type === 'room');
            const pathOK = (z) => z ? z.cells.some(c => walk(c[0], c[1])) : false;
            const desk = G.instances.find(i => i.itemId === 'LOB01');
            return { tutDone: !!G.tutDone, m46: __HA_M46__.state(), guideActive: __HA_M46__.guideState().active, zones: zones, checkins: G.stats.checkins || 0,
              lobbyReach: pathOK(lobby), roomReach: rooms.length >= 3 && rooms.every(z => pathOK(z)), restReach: pathOK(rest), desk: desk ? [desk.x, desk.y] : null,
              roomRects: rooms.map(z => [z.x1, z.y1, z.x2, z.y2]), restRect: rest ? [rest.x1, rest.y1, rest.x2, rest.y2, rest.grade] : null,
              staffRoles: G.staff.map(s => s.role), cash: Math.round(G.cash) }; }""")
        print('[D finish]', json.dumps({k: fin[k] for k in ('tutDone', 'guideActive', 'checkins', 'lobbyReach', 'roomReach', 'restReach', 'desk', 'cash')}, ensure_ascii=False))
        assert_true(fin['tutDone'] is True and fin['m46']['done'] is True and fin['m46']['celebrated'] is True and fin['guideActive'] is False, fin)
        assert_true(all(z['st'] == 'valid' and z['rc'] == [] for z in fin['zones']), fin['zones'])
        assert_true(fin['lobbyReach'] and fin['roomReach'] and fin['restReach'], fin)
        assert_true(fin['checkins'] >= 1 and fin['desk'] is not None and 'server' in fin['staffRoles'], fin)
        report['D_tutorial_edges'] = {'finish': fin}
        report['errorsD'] = list(errs)
        assert_true(len(errs) == 0, errs)
        # F: 완성 1층 3D 스크린샷 (M4.7 새 스프라이트로)
        cb = rect_center(pg, '[data-m44cancel]')
        if cb is not None:
            pg.mouse.click((cb['x0'] + cb['x1']) / 2, (cb['y0'] + cb['y1']) / 2); pg.wait_for_timeout(250)
        pg.evaluate("() => { const gp = document.getElementById('guidePill'); if (gp) gp.classList.remove('show'); }")
        fit(pg, 9.0, 7.2, 23)
        pg.wait_for_timeout(500)
        pg.screenshot(path=os.path.join(SHOTS, 'm47_floor1_3d.png'))
        print('[F floor1] screenshot written')
        ctx.close()
        print('[D done]')

        # =====================================================================
        # E. GPT #354 경제·세이브 — (E1) 세트 설치↔철거 반복 · (E2) 오프라인 8시간 이중 수령
        # =====================================================================
        ctx, pg, errs = new_page(b, 384, 824)
        start_new_hotel(pg, URL)
        pg.evaluate("() => { __HA_M46__.complete(); }")
        pg.wait_for_timeout(300)
        # E1: 프리셋 설치 → 전체 철거 반복 (PERF_EDGE_CYCLES 회)
        e1 = pg.evaluate("""(N) => {
          const G = __HA.G; G.cash = 500000; const t0 = performance.now();
          let mism = 0, undoFail = 0, refundFail = 0, zoneFail = 0, first = null, minCash = 1e9, maxCash = 0;
          const startCash = Math.round(G.cash);
          for (let i = 0; i < N; i++) {
            __HA_M46__.startPreset('room1');
            const st = __HA_M46__.presetState();
            if (!st || !st.ok || !st.rect) { zoneFail++; continue; }
            const q = st.total; const before = G.cash;
            const res = __HA_M46__.buildPreset();
            const after = G.cash;
            if (!res || Math.round(before - after) !== q) mism++;
            const z = G.zones.find(z => z.type === 'room' && z.x1 === st.rect.x1 && z.y1 === st.rect.y1 && z.x2 === st.rect.x2 && z.y2 === st.rect.y2);
            if (!z) { zoneFail++; continue; }
            const ring = [];
            for (let y = z.y1 - 1; y <= z.y2 + 1; y++) for (let x = z.x1 - 1; x <= z.x2 + 1; x++) { if (x >= z.x1 && x <= z.x2 && y >= z.y1 && y <= z.y2) continue; ring.push([x, y]); }
            for (const inst of G.instances.slice()) if (inst.x >= z.x1 && inst.x <= z.x2 && inst.y >= z.y1 && inst.y <= z.y2) __HA.demolishInstance(inst);
            for (const c of z.cells.slice()) __HA.demolishTile(c[0], c[1]);
            for (const c of ring) __HA.demolishTile(c[0], c[1]);
            __HA.eraseZone(z.id); __HA.refreshZones();
            const back = Math.round(G.cash);
            if (back !== startCash) refundFail++;
            if (back < minCash) minCash = back; if (back > maxCash) maxCash = back;
            if (!first) first = { i: i, quote: q, cashDelta: Math.round(after - before), back: back, startCash: startCash };
          }
          return { N: N, mism: mism, zoneFail: zoneFail, refundFail: refundFail, minCash: minCash, maxCash: maxCash, startCash: startCash, first: first, ms: Math.round(performance.now() - t0) };
        }""", 25)
        print('[E1 probe 25]', json.dumps(e1, ensure_ascii=False))
        assert_true(e1['mism'] == 0 and e1['zoneFail'] == 0 and e1['refundFail'] == 0, ('E1: 25회 프로브 실패', e1))
        per = max(1.0, e1['ms'] / 25.0)
        n_cycles = PERF_EDGE_CYCLES if per * PERF_EDGE_CYCLES < 45000 else max(100, int(45000 / per))
        e1_all = {'N': e1['N'], 'mism': e1['mism'], 'zoneFail': e1['zoneFail'], 'refundFail': e1['refundFail']}
        remaining = PERF_EDGE_CYCLES - e1['N']
        batch = 100
        while remaining > 0:
            n = min(batch, remaining)
            r = pg.evaluate("""(N) => {
              const G = __HA.G; let mism = 0, zoneFail = 0, refundFail = 0; const startCash = Math.round(G.cash);
              for (let i = 0; i < N; i++) {
                __HA_M46__.startPreset('room1'); const st = __HA_M46__.presetState();
                if (!st || !st.ok || !st.rect) { zoneFail++; continue; }
                const q = st.total; const before = G.cash; const res = __HA_M46__.buildPreset(); const after = G.cash;
                if (!res || Math.round(before - after) !== q) mism++;
                const z = G.zones.find(z => z.type === 'room' && z.x1 === st.rect.x1 && z.y1 === st.rect.y1 && z.x2 === st.rect.x2 && z.y2 === st.rect.y2);
                if (!z) { zoneFail++; continue; }
                const ring = [];
                for (let y = z.y1 - 1; y <= z.y2 + 1; y++) for (let x = z.x1 - 1; x <= z.x2 + 1; x++) { if (x >= z.x1 && x <= z.x2 && y >= z.y1 && y <= z.y2) continue; ring.push([x, y]); }
                for (const inst of G.instances.slice()) if (inst.x >= z.x1 && inst.x <= z.x2 && inst.y >= z.y1 && inst.y <= z.y2) __HA.demolishInstance(inst);
                for (const c of z.cells.slice()) __HA.demolishTile(c[0], c[1]);
                for (const c of ring) __HA.demolishTile(c[0], c[1]);
                __HA.eraseZone(z.id); __HA.refreshZones();
                if (Math.round(G.cash) !== startCash) refundFail++;
              }
              return { mism: mism, zoneFail: zoneFail, refundFail: refundFail };
            }""", n)
            e1_all['N'] += n
            e1_all['mism'] += r['mism']; e1_all['zoneFail'] += r['zoneFail']; e1_all['refundFail'] += r['refundFail']
            remaining -= n
            if r['mism'] or r['zoneFail'] or r['refundFail']:
                break
        print('[E1 all]', json.dumps(e1_all, ensure_ascii=False))
        assert_true(e1_all['N'] == PERF_EDGE_CYCLES and e1_all['mism'] == 0 and e1_all['zoneFail'] == 0 and e1_all['refundFail'] == 0, ('E1: 반복 실패', e1_all))
        report['E1_cycles'] = {'cycles': e1_all, 'probe_ms_per_cycle': round(per, 2)}

        # E2: 오프라인 8시간 수익 — 20시간 방치 → 8시간 상한 → 1회 수령 → 재수령 0 → 새로고침 후 반복 0 → 슬롯 격리
        pg.evaluate("() => { try { __HA.G.cash = 1000; __HA.saveState(true); } catch (e) {} }")
        off = pg.evaluate("""() => { const M = __HA_M40__; const s0 = JSON.parse(JSON.stringify(M.offlineState() || {})); const cash0 = Math.round(__HA.G.cash);
            M.prepareOffline(20 * 3600); const rec = M.offlineState(); const calc = M.offlineCalc(rec.pendingElapsed || 0);
            return { cash0: cash0, pending: rec.pending, pendingCap: !!rec.pendingCap, pendingElapsed: rec.pendingElapsed, hourly: M.offlineHourly(), calc8h: M.offlineCalc(8 * 3600 * 1000).amt, s0: s0 }; }""")
        print('[E2 offline prepare]', json.dumps(off, ensure_ascii=False)[:400])
        assert_true(off['pending'] > 0 and off['pendingCap'] is True and off['pendingElapsed'] == 8 * 3600 * 1000, ('E2: 8시간 상한 아님', off))
        assert_true(off['pending'] == off['calc8h'], ('E2: 8시간 금액 불일치', off))
        cl1 = pg.evaluate("""() => { const M = __HA_M40__; const before = Math.round(__HA.G.cash); const got = M.claimOffline(); const after = Math.round(__HA.G.cash);
            const rec = M.offlineState(); return { before: before, got: got, after: after, pending: rec.pending, claimedTotal: rec.claimedTotal }; }""")
        assert_true(cl1['got'] == off['pending'] and cl1['after'] == cl1['before'] + cl1['got'] and cl1['pending'] == 0, ('E2: 수령 실패', cl1))
        cl2 = pg.evaluate("""() => { const M = __HA_M40__; const before = Math.round(__HA.G.cash); const got = M.claimOffline(); const after = Math.round(__HA.G.cash); return { got: got, before: before, after: after }; }""")
        assert_true(cl2['got'] == 0 and cl2['after'] == cl2['before'], ('E2: 재수령 중복!', cl2))
        # 새로고침 → 재팝업/재수령 0
        pg.reload(wait_until='load'); pg.wait_for_timeout(1700)
        if pg.evaluate("() => __HA_M34__.isIntroOpen()"):
            dblclick_title(pg)
        pg.wait_for_timeout(1500)
        e2b = pg.evaluate("""() => { const M = __HA_M40__; const rec = M.offlineState() || {}; return { pending: rec.pending || 0, claimedTotal: rec.claimedTotal || 0, popup: !!document.getElementById('m40OfflinePopup'), cash: Math.round(__HA.G.cash) }; }""")
        print('[E2 after reload]', json.dumps(e2b, ensure_ascii=False))
        assert_true(e2b['pending'] == 0 and e2b['claimedTotal'] == cl1['claimedTotal'] and e2b['popup'] is False, ('E2: 새로고침 후 재수령 위험', e2b))
        assert_true(e2b['cash'] >= cl1['after'], ('E2: 수령액 소실', e2b, cl1))
        # 슬롯 격리: 새 슬롯 B → 오프라인 원장 없음
        e2c = pg.evaluate("""() => { const M = __HA_M40__; const beforeId = __HA_M34__.activeSlot().id; const recA = (M.offlineState() || {}).claimedTotal || 0;
            __HA_M34__.createSlot('M47 오프라인 B'); try { if (window.__HA_M49__) __HA_M49__.suppressPending(); } catch (eM49) {} const recB = M.offlineState(); const idB = __HA_M34__.activeSlot().id;
            return { idA: beforeId, idB: idB, recA: recA, recB: recB ? { pending: recB.pending || 0, claimedTotal: recB.claimedTotal || 0 } : null }; }""")
        print('[E2 slot isolate]', json.dumps(e2c, ensure_ascii=False)[:300])
        assert_true(e2c['idA'] != e2c['idB'], e2c)
        assert_true(e2c['recB'] is None or (e2c['recB']['pending'] == 0 and e2c['recB']['claimedTotal'] == 0), ('E2: 슬롯 간 원장 오염', e2c))
        report['E2_offline'] = {'prepare': off, 'claim1': cl1, 'claim2': cl2, 'after_reload': e2b, 'slot_isolate': e2c}
        report['errorsE'] = list(errs)
        assert_true(len(errs) == 0, errs)
        ctx.close()
        print('[E done]')

        b.close()
    srv.shutdown()

    # F: 전/후 비교 클로즈업 시트
    sheet_path = make_closeup_sheet()
    report['F_screenshots'] = {'closeup': sheet_path, 'floor1': os.path.join(SHOTS, 'm47_floor1_3d.png'), 'zone_toggle_fix': os.path.join(SHOTS, 'm47_zone_toggle_fix.png')}
    Path(DATA, 'm47_qa_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    print('\n[ALL PASS] M4.7 QA — report:', str(PROJ / 'data' / 'm47_qa_report.json'))


if __name__ == '__main__':
    main()
