#!/usr/bin/env python3
"""M3.5 QA — 8방향 캐릭터 시선·부드러운 보행 · 진단 배지 숨김(운영 탭 이동) ·
휴지통 7일 복구 · 침대 5★ 계보(bed_001→…→bed_030) · 입구 아치 대시보드 ·
다음 1개 목표 카드 · 모달 z-index · 384×369 실기기 뷰포트.

WebGL 완전 차단(--disable-webgl --disable-webgl2 --disable-3d-apis).
스크린샷: screenshots/m35_walk_4dir.png · m35_play_384x369.png · m35_intro_trash.png
"""
import os
import re
import sys
import io
import json
import math
import threading
import http.server
import socketserver
import functools

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/lib/x86_64-linux-gnu:"
    + os.environ.get("LD_LIBRARY_PATH", "")
)
sys.path.append('/usr/local/lib/python3.12/site-packages')
from PIL import Image, ImageDraw  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = '/workspace/mini-apps/hotel-tycoon'
SHOTS = '/workspace/hotel-architect-project/screenshots'
DATA = '/workspace/hotel-architect-project/data'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']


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


CHAR_DIR_VEC = None


def best_dir(ux, uy):
    global CHAR_DIR_VEC
    best, bs = 0, -9
    for i, v in enumerate(CHAR_DIR_VEC):
        sc = v[0] * ux + v[1] * uy
        if sc > bs:
            bs, best = sc, i
    return best, bs


def make_walk_sheet(live, out_path):
    """live: {quadrant: {'png': bytes, 'dir': int, 'mv': (dx,dy)}}  (게임 실사 crop) +
    8방향 아틀라스 프레임을 함께 시트로 만들지 않고, 실사 crop 4장 + 화살표를 그린다."""
    quads = [('NE', 'move up-right'), ('NW', 'move up-left'), ('SE', 'move down-right'), ('SW', 'move down-left')]
    cell_w, cell_h = 220, 250
    sheet = Image.new('RGB', (cell_w * 4 + 50, cell_h + 46), (255, 253, 247))
    d = ImageDraw.Draw(sheet)
    for i, (q, label) in enumerate(quads):
        x0 = 10 + i * (cell_w + 10)
        d.rectangle([x0, 8, x0 + cell_w, 34], fill=(255, 240, 210), outline=(226, 176, 74))
        d.text((x0 + 6, 14), f'{q} · {label}', fill=(92, 62, 28))
        info = live.get(q)
        if not info:
            d.text((x0 + 20, 120), '(no live sample)', fill=(150, 120, 90))
            continue
        im = Image.open(io.BytesIO(info['png'])).convert('RGB')
        im.thumbnail((cell_w, cell_h - 10), Image.LANCZOS)
        ox = x0 + (cell_w - im.width) // 2
        oy = 40 + (cell_h - 10 - im.height) // 2
        sheet.paste(im, (ox, oy))
        d.rectangle([ox - 1, oy - 1, ox + im.width, oy + im.height], outline=(205, 178, 141))
        # 이동 벡터 화살표 (스프라이트 테두리 밖 위쪽에 큰 화살표)
        cx, cy = x0 + cell_w // 2, 40 + 26
        vx, vy = info['mv']
        ln = math.hypot(vx, vy) or 1
        vx, vy = vx / ln, vy / ln
        ax, ay = cx + vx * 46, cy + vy * 46
        d.line([cx, cy, ax, ay], fill=(201, 88, 63), width=4)
        d.ellipse([ax - 5, ay - 5, ax + 5, ay + 5], fill=(201, 88, 63))
        d.text((x0 + 6, cell_h + 22), f"dir={info['dir']}  vec=({vx:.2f},{vy:.2f})", fill=(90, 70, 50))
    sheet.save(out_path)


def jsclick(pg, sel):
    ok = pg.evaluate("(s) => { const e = document.querySelector(s); if (!e) return false; e.click(); return true; }", sel)
    if not ok:
        raise AssertionError('missing element for click: ' + sel)


def main():
    global CHAR_DIR_VEC
    os.makedirs(SHOTS, exist_ok=True)
    os.makedirs(DATA, exist_ok=True)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    report = {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)

        # ==============================================================
        # 1) 390×844 — 인트로 · 휴지통 · 진단 배지 숨김 · 아치/목표/침대
        # ==============================================================
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
        pg = ctx.new_page()
        errs = []

        def on_console(m):
            if m.type == 'error':
                errs.append('console:' + m.text[:300])
                print('[console]', m.text[:300])

        pg.on('console', on_console)
        pg.on('pageerror', lambda e: (errs.append('pageerror:' + str(e)), print('[pageerror]', str(e)[:600])))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1700)

        d0 = pg.evaluate("() => { const d = window.__HA_DEBUG__(); return { mode: d.mode, build: d.build, imgLoaded: d.imgLoaded, imgFailed: d.imgFailed, atlases: d.atlases, frames: d.frames }; }")
        print('[boot]', json.dumps(d0, ensure_ascii=False))
        assert_true(d0['mode'] == '3d-iso' and bool(re.match(r'M3\.\d+$', str(d0['build']))), d0)
        assert_true(d0['imgLoaded'] == d0['atlases'] and d0['imgFailed'] == 0 and d0['atlases'] == 7, d0)
        assert_true(d0['frames'] == 1665, d0)
        report['boot'] = d0

        # 진단 배지 완전 숨김 (인트로·일반 화면 모두)
        badge = pg.evaluate("() => { const e = document.getElementById('haDiagBadge'); const r = e.getBoundingClientRect(); return { display: getComputedStyle(e).display, vis: getComputedStyle(e).visibility, w: r.width, h: r.height, txt: e.innerText }; }")
        print('[badge]', json.dumps(badge, ensure_ascii=False))
        assert_true(badge['display'] == 'none' and badge['w'] == 0 and badge['h'] == 0, badge)
        assert_true(bool(re.search(r'M3\.\d+', badge['txt'])), badge)
        report['badgeHidden'] = badge

        # ---------- 휴지통 7일 복구 UI ----------
        intro_trash0 = pg.evaluate("() => { const t = document.getElementById('m35TrashToggle'); return { hasToggle: !!t, txt: t ? t.textContent.trim() : '', disabled: t ? t.disabled : null, listHidden: document.getElementById('m35TrashList').hidden }; }")
        print('[trash 0]', json.dumps(intro_trash0, ensure_ascii=False))
        assert_true(intro_trash0['hasToggle'] and '삭제된 호텔' in intro_trash0['txt'] and intro_trash0['disabled'] is True and intro_trash0['listHidden'], intro_trash0)
        # 슬롯 2개 더 만들고 1개 삭제 → 휴지통에 표시 → 복구
        pg.fill('#m34HotelName', '버릴 호텔')
        jsclick(pg, '#m34NewSlot')
        pg.wait_for_timeout(350)
        del_id = pg.evaluate("() => { const s = window.__HA_M34__.activeSlot(); return s ? s.id : null; }")
        jsclick(pg, f'.m34-slot[data-slot="{del_id}"] .m34-slot-del')
        pg.wait_for_timeout(150)
        jsclick(pg, '.m34-slot.confirm .m34-slot-del')
        pg.wait_for_timeout(400)
        tr1 = pg.evaluate(r"""() => ({
          alive: window.__HA_M34__.slots().map(s => s.name),
          deleted: window.__HA_M35__.deletedSlots(),
          toggleTxt: document.getElementById('m35TrashToggle').textContent.trim(),
          disabled: document.getElementById('m35TrashToggle').disabled,
          listHidden: document.getElementById('m35TrashList').hidden
        })""")
        print('[trash 1]', json.dumps(tr1, ensure_ascii=False))
        assert_true('버릴 호텔' not in tr1['alive'] and len(tr1['deleted']) == 1 and tr1['deleted'][0]['name'] == '버릴 호텔', tr1)
        assert_true(tr1['deleted'][0]['daysLeft'] == 7 and tr1['disabled'] is False and tr1['listHidden'] is True, tr1)
        jsclick(pg, '#m35TrashToggle')
        pg.wait_for_timeout(250)
        tr2 = pg.evaluate("() => ({ hidden: document.getElementById('m35TrashList').hidden, rows: [...document.querySelectorAll('.m35-trash-row')].map(r => r.innerText.replace(/\\n/g,' | ')) })")
        print('[trash 2]', json.dumps(tr2, ensure_ascii=False))
        assert_true(tr2['hidden'] is False and len(tr2['rows']) == 1 and '버릴 호텔' in tr2['rows'][0] and '7일 남음' in tr2['rows'][0], tr2)
        pg.screenshot(path=f'{SHOTS}/m35_intro_trash.png')
        # 복구 → 다시 살아남
        jsclick(pg, '.m35-trash-restore')
        pg.wait_for_timeout(400)
        tr3 = pg.evaluate("() => ({ alive: window.__HA_M34__.slots().map(s => s.name), deleted: window.__HA_M35__.deletedSlots().length, toast: document.getElementById('toast').textContent })")
        print('[trash 3]', json.dumps(tr3, ensure_ascii=False))
        assert_true('버릴 호텔' in tr3['alive'] and tr3['deleted'] == 0 and '복구' in tr3['toast'], tr3)
        # 7일 경과 항목 자동 정리
        tr4 = pg.evaluate(r"""() => {
          const idx = window.__HA_M34__.index();
          const s = idx.slots.find(x => x.name === '버릴 호텔');
          s.deletedAt = Date.now() - 8 * 24 * 3600 * 1000;
          localStorage.setItem('ha_v4_index', JSON.stringify(idx));
          const removed = window.__HA_M35__.purgeTrash();
          const after = JSON.parse(localStorage.getItem('ha_v4_index'));
          return { removed, names: after.slots.map(x => x.name), slotA: !!localStorage.getItem('ha_v4_slot_' + s.id + '_A') && !!localStorage.getItem('ha_v4_slot_' + s.id + '_B') };
        }""")
        print('[trash 4 purge]', json.dumps(tr4, ensure_ascii=False))
        assert_true(tr4['removed'] == 1 and '버릴 호텔' not in tr4['names'] and tr4['slotA'] is False, tr4)
        report['trash'] = {'deletedShown': tr2['rows'], 'restored': tr3['alive'], 'purgedAfter8d': tr4['removed']}

        # 나의 첫 호텔로 돌아가 시작
        first_id = pg.evaluate("() => { const s = window.__HA_M34__.slots().find(s => s.name === '나의 첫 호텔'); return s ? s.id : null; }")
        jsclick(pg, f'.m34-slot[data-slot="{first_id}"]')
        pg.wait_for_timeout(300)
        jsclick(pg, '#m34StartBtn')
        pg.wait_for_timeout(600)

        # ---------- 운영 탭 맨 아래 'ℹ️ 버전 · 진단 정보' → 진단 모달 ----------
        jsclick(pg, '.mode-btn[data-mode="ops"]')
        pg.wait_for_timeout(350)
        ops = pg.evaluate(r"""() => ({
          cards: [...document.querySelectorAll('#toolStrip .tool-card')].map(c => ({ tool: c.dataset.tool, txt: c.innerText.replace(/\n/g,' ') })),
          stripW: document.getElementById('toolStrip').scrollWidth, stripCW: document.getElementById('toolStrip').clientWidth
        })""")
        print('[ops]', json.dumps(ops, ensure_ascii=False))
        diag_card = [c for c in ops['cards'] if c['tool'] == 'ops:diag']
        assert_true(len(diag_card) == 1 and '버전 · 진단 정보' in diag_card[0]['txt'], ops)
        assert_true(ops['cards'][-1]['tool'] == 'ops:diag', 'diag card must be the last ops card')
        assert_true(ops['stripW'] <= ops['stripCW'] + 1, ops)
        jsclick(pg, '#toolStrip .tool-card[data-tool="ops:diag"]')
        pg.wait_for_timeout(350)
        dm = pg.evaluate("() => ({ hidden: document.getElementById('haDiagModal').hidden, txt: document.getElementById('haDiagText').textContent.slice(0, 400), title: document.querySelector('#haDiagModal h3').textContent })")
        print('[diag modal]', json.dumps({'hidden': dm['hidden'], 'title': dm['title']}, ensure_ascii=False))
        assert_true(dm['hidden'] is False and bool(re.search(r'BUILD=M3\.\d+', dm['txt'])) and bool(re.search(r'M3\.\d+', dm['title'])), dm)
        jsclick(pg, '#haDiagClose')
        pg.wait_for_timeout(200)
        assert_true(pg.evaluate("() => document.getElementById('haDiagModal').hidden"), 'diag modal must close')
        report['diagViaOps'] = {'card': diag_card[0]['txt'], 'title': dm['title']}

        # ---------- 모달 열림 시 배경 UI·배지 간섭 0 ----------
        jsclick(pg, '#toolStrip .tool-card[data-tool="ops:daily"]')
        pg.wait_for_timeout(350)
        ov = pg.evaluate(r"""() => {
          const mb = document.getElementById('modalBg');
          const r = mb.getBoundingClientRect();
          const pts = [[r.width/2, r.height/2], [8, 8], [r.width-8, r.height-8], [r.width/2, 6]];
          const top = pts.map(([x,y]) => { const e = document.elementFromPoint(x,y); return e ? (e.closest('.modal') ? 'modal' : (e.closest('#modalBg') ? 'modalBg' : (e.id || e.className || e.tagName))) : 'null'; });
          const badge = document.getElementById('haDiagBadge');
          return { open: mb.classList.contains('show'), top, badgeDisplay: getComputedStyle(badge).display,
                   modalZ: getComputedStyle(mb).zIndex, topbarZ: getComputedStyle(document.querySelector('.topbar')).zIndex, dockZ: getComputedStyle(document.querySelector('.dock')).zIndex,
                   modalRect: (() => { const mr = document.querySelector('.modal').getBoundingClientRect(); return { top: Math.round(mr.top), bottom: Math.round(mr.bottom), h: Math.round(mr.height) }; })() };
        }""")
        print('[modal overlay]', json.dumps(ov, ensure_ascii=False))
        assert_true(ov['open'] and ov['badgeDisplay'] == 'none', ov)
        assert_true(all(t in ('modal', 'modalBg') for t in ov['top']), ov)
        assert_true(int(ov['modalZ']) > int(ov['topbarZ']) and int(ov['modalZ']) > int(ov['dockZ']), ov)
        jsclick(pg, '#modalClose')
        pg.wait_for_timeout(200)

        # ---------- 입구 아치 탭 → 호텔 대시보드 ----------
        jsclick(pg, '.mode-btn[data-mode="build"]')
        pg.wait_for_timeout(250)
        jsclick(pg, '#toolStrip .tool-card[data-tool="pan"]')
        pg.wait_for_timeout(200)
        arch = pg.evaluate(r"""() => {
          const v = window.__HA_VIEW3D__, d = window.__HA_DEBUG__();
          const p = v.project(__HA.G.entry.x + 0.5, 0, __HA.G.entry.y + 0.5);
          const sc = d.ppu / 96;
          const cx = p.x - 66 * sc + 63 * sc, cy = p.y - 134 * sc + 89.5 * sc;
          const r = document.getElementById('viewport').getBoundingClientRect();
          return { x: r.left + cx, y: r.top + cy, cx, cy, vw: r.width, vh: r.height, ppu: d.ppu };
        }""")
        print('[arch pt]', json.dumps(arch, ensure_ascii=False))
        before_arr = pg.evaluate("() => ({ arrivals: (__HA.G.daily.arrivals||0), day: __HA.G.day })")
        pg.mouse.click(arch['x'], arch['y'])
        pg.wait_for_timeout(400)
        am = pg.evaluate(r"""() => {
          const m = document.getElementById('modalBg').classList.contains('show');
          const b = document.getElementById('modalBody');
          return { modal: m, title: document.getElementById('modalTitle').textContent, txt: b ? b.innerText.replace(/\n/g, ' | ') : '',
                   hasInput: !!document.getElementById('m35ArchName'), val: (document.getElementById('m35ArchName')||{}).value || '' };
        }""")
        print('[arch modal]', json.dumps(am, ensure_ascii=False))
        assert_true(am['modal'] and '입구 아치' in am['title'], am)
        assert_true('오늘 입장 손님' in am['txt'] and '오늘 매출' in am['txt'] and '호텔 이름 변경' in am['txt'], am)
        assert_true(am['hasInput'] and am['val'] == '나의 첫 호텔', am)
        pg.fill('#m35ArchName', '아치 호텔')
        jsclick(pg, '#m35ArchRename')
        pg.wait_for_timeout(350)
        rn = pg.evaluate("() => ({ name: window.__HA_M34__.activeSlot().name, toast: document.getElementById('toast').textContent })")
        print('[arch rename]', json.dumps(rn, ensure_ascii=False))
        assert_true(rn['name'] == '아치 호텔' and '이름' in rn['toast'], rn)
        jsclick(pg, '#modalClose')
        pg.wait_for_timeout(250)
        report['arch'] = {'title': am['title'], 'text': am['txt'][:200], 'renamedTo': rn['name']}

        # ---------- 다음 1개 목표 카드 ----------
        goal0 = pg.evaluate(r"""() => {
          const pill = document.getElementById('guidePill');
          const cs = getComputedStyle(pill);
          return { show: pill.classList.contains('show'), display: cs.display, label: (document.querySelector('#guidePill .gp-label')||{}).textContent || '',
                   txt: document.getElementById('guideText').textContent, btn: document.getElementById('guideGo').textContent,
                   visiblePills: [...document.querySelectorAll('.guide-pill')].filter(e => getComputedStyle(e).display !== 'none').length };
        }""")
        print('[goal tut]', json.dumps(goal0, ensure_ascii=False))
        assert_true(goal0['show'] and goal0['display'] != 'none' and '다음 목표' in goal0['label'], goal0)
        assert_true(goal0['txt'][:2] in ('1/', '2/', '3/', '4/', '5/') and goal0['visiblePills'] == 1, goal0)
        # 카드 본문을 탭해도 바로 이동(guideGo와 동일 동작)
        jsclick(pg, '#guideText')
        pg.wait_for_timeout(400)
        t1 = pg.evaluate("() => ({ toast: document.getElementById('toast').textContent, mode: (document.querySelector('.mode-btn.active')||{}).dataset ? document.querySelector('.mode-btn.active').dataset.mode : '', tool: window.__HA_M34__.getTool() })")
        print('[goal tap text]', json.dumps(t1, ensure_ascii=False))
        assert_true(bool(t1['toast']) and (t1['mode'] in ('zone', 'build', 'item', 'staff') or t1['tool'] != 'pan'), t1)
        # 튜토리얼 종료 후 일반 화면 = 다음 1개 목표만
        goal1 = pg.evaluate(r"""() => {
          __HA.G.tutDone = true;
          window.__HA_M31__.updateGuidePill();
          const pill = document.getElementById('guidePill');
          return { show: pill.classList.contains('show'), txt: document.getElementById('guideText').textContent, btn: document.getElementById('guideGo').textContent,
                   n: window.__HA_M35__.nextGoal() ? window.__HA_M35__.nextGoal().key : null,
                   visiblePills: [...document.querySelectorAll('.guide-pill')].filter(e => getComputedStyle(e).display !== 'none').length };
        }""")
        print('[goal normal]', json.dumps(goal1, ensure_ascii=False))
        assert_true(goal1['show'] and goal1['txt'].strip() and goal1['visiblePills'] == 1, goal1)
        jsclick(pg, '#guideGo')
        pg.wait_for_timeout(350)
        gta = pg.evaluate("() => ({ toast: document.getElementById('toast').textContent, mode: (document.querySelector('.mode-btn.active')||{}).dataset ? document.querySelector('.mode-btn.active').dataset.mode : '', tool: window.__HA_M34__.getTool(), modal: document.getElementById('modalBg').classList.contains('show') })")
        print('[goal normal tap]', json.dumps(gta, ensure_ascii=False))
        assert_true(bool(gta['toast']) or gta['modal'] or gta['tool'] != 'pan', gta)
        if gta['modal']:
            jsclick(pg, '#modalClose')
            pg.wait_for_timeout(200)
        report['goalCard'] = {'tutorial': goal0, 'normal': goal1, 'normalTap': gta}

        # ---------- 침대 5★ 계보 bed_001 → … → bed_027 → bed_030 ----------
        bed = pg.evaluate(r"""() => {
          const eq = x => x.reduce((s,v) => s + (typeof v === 'number' ? v : 0), 0);
          const sleep = xor => new Promise(r => setTimeout(r, xor));
          return (async () => {
            const fam = window.__HA_M34__.families.bed.ids.slice();
            __HA.G.cash = 200000;
            const z = window.__HA_M34__.placeRoomTemplate(7, 8);
            await sleep(50);
            return { fam, zoneId: z ? z.id : null };
          })();
        }""")
        print('[bed family]', json.dumps(bed, ensure_ascii=False))
        assert_true(bed['fam'] == ['bed_001', 'bed_007', 'bed_014', 'bed_021', 'bed_027', 'bed_030'], bed)
        bed2 = pg.evaluate(r"""() => {
          __HA.simulateSeconds(26);
          const z = __HA.G.zones.find(x => x.x1 === 6 && x.y1 === 7);
          let inst = window.__HA_M34__.installSlot(z, 'bed');
          if (!inst) return { err: 'install fail' };
          __HA.simulateSeconds(26);
          const chain = [{ id: inst.itemId, tier: __HA.ITEM_BY_ID[inst.itemId].tier }];
          const diffs = [];
          for (let k = 0; k < 8; k++) {
            const info = window.__HA_M34__.upgradeInfo(inst);
            if (!info) break;
            diffs.push(info.priceDiff);
            const up = window.__HA_M34__.upgradeInst(inst);
            if (!up) return { err: 'upgrade fail at ' + k, chain, diffs };
            chain.push({ id: up.itemId, tier: __HA.ITEM_BY_ID[up.itemId].tier });
          }
          const more = window.__HA_M34__.upgradeInfo(inst);
          return { chain, diffs, maxed: more === null, finalTier: __HA.ITEM_BY_ID[inst.itemId].tier, paidCost: inst.paidCost };
        }""")
        print('[bed chain]', json.dumps(bed2, ensure_ascii=False))
        assert_true('err' not in bed2, bed2)
        assert_true([c['id'] for c in bed2['chain']] == ['bed_001', 'bed_007', 'bed_014', 'bed_021', 'bed_027', 'bed_030'], bed2)
        assert_true(bed2['chain'][-1]['tier'] == 5 and bed2['maxed'] is True, bed2)
        report['bedChain'] = bed2

        fps = pg.evaluate("() => Math.round(window.__HA_DEBUG__().fps)")
        console_errors = pg.evaluate("() => ((window.__HA_DIAG__ && window.__HA_DIAG__.errors) || []).slice()")
        assert_true(len(errs) == 0, errs)
        assert_true(len(console_errors) == 0, console_errors)
        report['errors390'] = {'console': len(errs), 'diag': len(console_errors), 'fps': fps}
        ctx.close()

        # ==============================================================
        # 3) 384×369 실기기 뷰포트
        # ==============================================================
        ctx2 = b.new_context(viewport={"width": 384, "height": 369}, device_scale_factor=2.8125, locale="ko-KR")
        pg2 = ctx2.new_page()
        errs2 = []
        pg2.on('console', lambda m: errs2.append(m.text[:200]) if m.type == 'error' else None)
        pg2.on('pageerror', lambda e: errs2.append(str(e)[:300]))
        pg2.goto(URL, wait_until='load')
        pg2.wait_for_timeout(1600)
        intro2 = pg2.evaluate(r"""() => {
          const card = document.querySelector('.m34-intro-card'); const r = card.getBoundingClientRect();
          const btn = document.getElementById('m34StartBtn').getBoundingClientRect();
          return { cardTop: Math.round(r.top), cardBottom: Math.round(r.bottom), btnBottom: Math.round(btn.bottom), vh: innerHeight, scrollH: card.scrollHeight, clientH: card.clientHeight };
        }""")
        print('[384 intro]', json.dumps(intro2, ensure_ascii=False))
        assert_true(intro2['btnBottom'] <= intro2['vh'] + 1 or intro2['scrollH'] > intro2['clientH'], intro2)
        pg2.click('#m34StartBtn')
        pg2.wait_for_timeout(900)
        v1 = pg2.evaluate(r"""() => {
          const d = window.__HA_DEBUG__();
          const vp = document.getElementById('viewport').getBoundingClientRect();
          const dock = document.querySelector('.dock').getBoundingClientRect();
          const top = document.querySelector('.topbar').getBoundingClientRect();
          const st = document.querySelector('.side-tools').getBoundingClientRect();
          const gp = document.getElementById('guidePill').getBoundingClientRect();
          const badge = document.getElementById('haDiagBadge');
          const cards = [...document.querySelectorAll('#toolStrip .tool-card')].map(c => c.getBoundingClientRect());
          const modes = [...document.querySelectorAll('.mode-btn')].map(c => c.getBoundingClientRect());
          return { mode: d.mode, build: d.build, view: [Math.round(vp.width), Math.round(vp.height)],
                   topbarH: Math.round(top.height), dockH: Math.round(dock.height),
                   sideBottom: Math.round(st.bottom), sideRight: Math.round(st.right), vpBottom: Math.round(vp.bottom), vpRight: Math.round(vp.right),
                   guideInView: gp.top >= vp.top - 1 && gp.bottom <= vp.bottom + 1 && gp.left >= 0 && gp.right <= 384,
                   badgeDisplay: getComputedStyle(badge).display,
                   cardMinH: Math.round(Math.min(...cards.map(c => c.height))), modeMinH: Math.round(Math.min(...modes.map(c => c.height))),
                   dockBottom: Math.round(dock.bottom), vh: innerHeight, docScrollW: document.documentElement.scrollWidth };
        }""")
        print('[384 play]', json.dumps(v1, ensure_ascii=False))
        assert_true(v1['mode'] == '3d-iso' and bool(re.match(r'M3\.\d+$', str(v1['build']))), v1)
        assert_true(v1['view'][1] >= 170, v1)             # 캔버스 높이 (M3.4 128px → M3.5 191px)
        assert_true(v1['sideBottom'] <= v1['vpBottom'] and v1['sideRight'] <= 384, v1)
        assert_true(v1['guideInView'] and v1['badgeDisplay'] == 'none', v1)
        assert_true(v1['dockBottom'] <= v1['vh'] + 1 and v1['docScrollW'] <= 384, v1)
        assert_true(v1['cardMinH'] >= 30 and v1['modeMinH'] >= 24, v1)   # 탭 가능한 최소 크기 유지
        pg2.wait_for_timeout(600)
        pg2.screenshot(path=f'{SHOTS}/m35_play_384x369.png')
        # 384×369에서 운영 모달이 화면 안에 들어오고 스크롤 가능
        pg2.click('.mode-btn[data-mode="ops"]')
        pg2.wait_for_timeout(300)
        ops2 = pg2.evaluate(r"""() => { const cards = [...document.querySelectorAll('#toolStrip .tool-card')]; const r = cards[cards.length-1].getBoundingClientRect(); return { n: cards.length, last: cards[cards.length-1].dataset.tool, lastBottom: Math.round(r.bottom), vh: innerHeight, cols: getComputedStyle(document.getElementById('toolStrip')).gridTemplateColumns.split(' ').length }; }""")
        print('[384 ops]', json.dumps(ops2, ensure_ascii=False))
        assert_true(ops2['last'] == 'ops:diag' and ops2['lastBottom'] <= ops2['vh'] + 1, ops2)
        pg2.click('#toolStrip .tool-card[data-tool="ops:daily"]')
        pg2.wait_for_timeout(350)
        md2 = pg2.evaluate(r"""() => { const m = document.querySelector('.modal').getBoundingClientRect(); return { top: Math.round(m.top), bottom: Math.round(m.bottom), h: Math.round(m.height), vh: innerHeight, open: document.getElementById('modalBg').classList.contains('show') }; }""")
        print('[384 modal]', json.dumps(md2, ensure_ascii=False))
        assert_true(md2['open'] and md2['top'] >= 0 and md2['bottom'] <= md2['vh'] + 1, md2)
        pg2.click('#modalClose')
        pg2.wait_for_timeout(200)
        # ==============================================================
        # 2) 4방향 보행 실측 (실제 플레이에서 이동 벡터 ↔ 시선 방향 일치 + crop 증거)
        # ==============================================================
        # 새 고시원으로 깨끗하게 시작해 손님이 계속 걷게 한다
        if pg2.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            pg2.click('#modalClose')
            pg2.wait_for_timeout(250)
        pg2.evaluate("() => { __HA.newGoshiwonGame(); __HA.G.tutDone = true; __HA.G.cash = 50000; }")
        pg2.wait_for_timeout(300)
        print('[walk] step modal?', pg2.evaluate("() => ({modal: document.getElementById('modalBg').classList.contains('show'), mode: (document.querySelector('.mode-btn.active')||{}).dataset ? document.querySelector('.mode-btn.active').dataset.mode : ''})"))
        if pg2.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            pg2.click('#modalClose'); pg2.wait_for_timeout(200)
        pg2.click('.mode-btn[data-mode="build"]')
        pg2.wait_for_timeout(200)
        pg2.click('#toolStrip .tool-card[data-tool="pan"]')
        pg2.wait_for_timeout(200)
        pg2.click('.spd-btn[data-spd="3"]')
        print('[walk] spd set')
        pg2.wait_for_timeout(200)
        pg2.evaluate("() => { try { window.__HA_VIEW3D__.focusTile(__HA.G.entry.x + 0.5, __HA.G.entry.y - 3.5, 3.2); } catch (e) {} }")
        # 카메라가 따라가지 않도록 고정된 넓은 시야로 (ppu 확대)
        # focusTile 이 ppuT 를 62 로 맞춰 준다 (추가 zoomStep 불필요)
        pg2.wait_for_timeout(1100)
        print('[walk] ppu', pg2.evaluate("() => window.__HA_DEBUG__().ppu"))
        CHAR_DIR_VEC = pg2.evaluate("() => window.__HA_DEBUG__().charDirVec")
        print('[char dir vec]', CHAR_DIR_VEC)

        prev = {}
        samples = 0
        exact = 0
        mismatches = []
        seen_dirs = set()
        quad_seen = set()
        live = {}
        quad_name = lambda dx, dy: ('NE' if dx > 0 else 'NW') if dy < 0 else ('SE' if dx > 0 else 'SW')
        import time as _t
        t_start = _t.time()
        last_capture = 0
        phase = 0
        while _t.time() - t_start < 44 and (samples < 320):
            if phase == 0 and _t.time() - t_start > 16:
                phase = 1
                pg2.evaluate("() => { try { window.__HA_VIEW3D__.focusTile(11.5, 11.5, 3.0); } catch (e) {} }")
                pg2.wait_for_timeout(700)
            if phase == 1 and _t.time() - t_start > 32:
                phase = 2
                pg2.evaluate("() => { try { window.__HA_VIEW3D__.focusTile(7.5, 11.5, 3.2); } catch (e) {} }")
                pg2.wait_for_timeout(700)
            st = pg2.evaluate(r"""() => {
              const d = window.__HA_DEBUG__(), v = window.__HA_VIEW3D__;
              const r = document.getElementById('viewport').getBoundingClientRect();
              return { fps: Math.round(d.fps), chars: d.charDirs.map(c => { const p = v.project(c.vis[0] + 0.5, 0, c.vis[1] + 0.5); return { id: c.id, k: c.kind, dir: c.dir, vis: c.vis, moving: c.moving, speed: c.speed, sx: p.x + r.left, sy: p.y + r.top }; }), vr: { x: r.left, y: r.top, w: r.width, h: r.height } };
            }""")
            now = _t.time()
            for c in st['chars']:
                pid = c['id']
                pv = prev.get(pid)
                prev[pid] = (c['sx'], c['sy'], now, c['vis'])
                if not pv:
                    continue
                dx = c['sx'] - pv[0]
                dy = c['sy'] - pv[1]
                dt = now - pv[2]
                if dt <= 0:
                    continue
                # 실제 월드 이동(vis) 기준으로 판정 (스무딩 지연 제외)
                mvx = c['vis'][0] - pv[3][0]
                mvz = c['vis'][1] - pv[3][1]
                if (mvx * mvx + mvz * mvz) ** 0.5 < 0.02:
                    continue
                ux, uy = mvx - mvz, (mvx + mvz) * 0.6691306
                ln = math.hypot(ux, uy) or 1
                ux, uy = ux / ln, uy / ln
                bd, bs = best_dir(ux, uy)
                cur_s = CHAR_DIR_VEC[c['dir']][0] * ux + CHAR_DIR_VEC[c['dir']][1] * uy
                samples += 1
                seen_dirs.add(c['dir'])
                # 표본 구간 평균 이동 벡터 vs 현재 시선: 대부분 정확히 일치해야 한다(코너 전환 중 1표본은 여유)
                if cur_s < bs - 0.11:
                    mismatches.append({'id': pid, 'dir': c['dir'], 'best': bd, 'curS': round(cur_s, 3), 'bestS': round(bs, 3), 'mv': [round(ux, 2), round(uy, 2)]})
                if bd == c['dir']:
                    exact += 1
                if c['moving'] and abs(dx) + abs(dy) > 3:
                    q = quad_name(dx, dy)
                    quad_seen.add(q)
                    if q not in live and now - last_capture > 0.2 and c['sx'] > st['vr']['x'] + 16 and c['sx'] < st['vr']['x'] + st['vr']['w'] - 16 and c['sy'] > st['vr']['y'] + 6 and c['sy'] < st['vr']['y'] + st['vr']['h'] - 4:
                        try:
                            # 캡처 순간에만 잠깐 멈춰(스프라이트=화면) 멈춘 뒤의 최신 좌표로 정확히 그 자리를 찍는다
                            pg2.evaluate("() => { const b = document.querySelector('.spd-btn[data-spd=\"0\"]'); if (b) b.click(); }")
                            pg2.wait_for_timeout(40)
                            pos = pg2.evaluate("(pid) => { const d = window.__HA_DEBUG__(), v = window.__HA_VIEW3D__; const r = document.getElementById('viewport').getBoundingClientRect(); const ch = d.charDirs.find(x => x.id === pid); if (!ch) return null; const p = v.project(ch.vis[0] + 0.5, 0, ch.vis[1] + 0.5); return { sx: p.x + r.left, sy: p.y + r.top, dir: ch.dir }; }", pid)
                            if pos:
                                cx0 = min(max(0, pos['sx'] - 40), 384 - 80); cy0 = min(max(0, pos['sy'] - 52), 369 - 84)
                                png = pg2.screenshot(clip={'x': cx0, 'y': cy0, 'width': 80, 'height': 84})
                                live[q] = {'png': png, 'dir': pos['dir'], 'mv': (dx, dy)}
                            pg2.evaluate("() => { const b = document.querySelector('.spd-btn[data-spd=\"3\"]'); if (b) b.click(); }")
                            prev = {}
                            last_capture = now
                        except Exception as ex:
                            print('[cap fail]', ex)
            if samples % 40 == 0: print('[walk] progress', samples, sorted(seen_dirs), sorted(quad_seen), flush=True)
            pg2.wait_for_timeout(45)
            if len(live) >= 4 and samples >= 70:
                break
        dst = pg2.evaluate("() => window.__HA_DEBUG__().dirStat")
        exact_ratio = round(exact / max(1, samples), 3)
        print('[walk] samples', samples, 'exact', exact_ratio, 'dirs seen', sorted(seen_dirs), 'quads', sorted(quad_seen), 'interval-lag', len(mismatches), mismatches[:3])
        print('[walk] telemetry', json.dumps(dst, ensure_ascii=False))
        assert_true(samples >= 60, f'too few walk samples: {samples}')
        assert_true(exact_ratio >= 0.8, f'direction must match movement: exact={exact_ratio}')
        assert_true(len(mismatches) <= max(2, samples // 20), mismatches[:6])
        assert_true(dst['samples'] >= 150 and dst['maxGap'] <= 0.10, dst)   # 히스테리시스 불변식: 언제나 최적 방향과 코사인 0.09 이내
        assert_true(sum(1 for h in dst['hist'] if h > 0) >= 5, dst)
        assert_true(len(seen_dirs) >= 4, seen_dirs)
        assert_true(len(quad_seen) >= 4, quad_seen)
        assert_true(len(live) >= 4, list(live.keys()))
        make_walk_sheet(live, f'{SHOTS}/m35_walk_4dir.png')
        fps = pg2.evaluate("() => Math.round(window.__HA_DEBUG__().fps)")
        report['walk'] = {'samples': samples, 'exactRatio': exact_ratio, 'dirsSeen': sorted(seen_dirs), 'quadrants': sorted(quad_seen), 'intervalLag': len(mismatches), 'telemetry': dst, 'fps': fps}
        report['walkSamples'] = True
        report['walkAt'] = '384x369'

        console_errors2 = pg2.evaluate("() => ((window.__HA_DIAG__ && window.__HA_DIAG__.errors) || []).slice()")
        assert_true(len(errs2) == 0 and len(console_errors2) == 0, (errs2[:3], console_errors2[:3]))
        report['viewport384'] = v1
        report['viewport384ops'] = ops2
        report['viewport384modal'] = md2
        ctx2.close()
        b.close()
    srv.shutdown()
    report['result'] = 'ALL PASS'
    with open(f'{DATA}/m35_qa_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print('\n[ALL PASS] M3.5 QA — report:', f'{DATA}/m35_qa_report.json')


if __name__ == '__main__':
    main()
