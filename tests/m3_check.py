import os, sys, threading, http.server, socketserver, functools, json
import re
os.environ["LD_LIBRARY_PATH"] = "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/lib/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", "")
from playwright.sync_api import sync_playwright

ROOT = '/workspace/mini-apps/hotel-tycoon'
SHOTS = '/workspace/hotel-architect-project/screenshots'
TMP = '/workspace/tmp3d'

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class Q(socketserver.TCPServer): allow_reuse_address = True

def server():
    srv = Q(('127.0.0.1', 0), functools.partial(H, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]

def main():
    only = sys.argv[1] if len(sys.argv) > 1 else 'all'
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--disable-webgl', '--disable-webgl2', '--disable-3d-apis'])
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: (errs.append(m.text), print('[console]', m.type, m.text[:300])) if m.type in ('error',) else None)
        pg.on('pageerror', lambda e: (errs.append(str(e)), print('[pageerror]', str(e)[:400])))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(2200)
        d = pg.evaluate("() => window.__HA_DEBUG__()")
        print('[boot]', json.dumps({k: d.get(k) for k in ['mode', 'build', 'engine', 'imgLoaded', 'imgFailed', 'frames', 'fps', 'ppu', 'tx', 'tz', 'dpr']}, ensure_ascii=False))
        badge = pg.evaluate("() => document.getElementById('haDiagBadge').innerText.trim()")
        print('[badge]', badge)
        assert d.get('mode') == '3d-iso' and bool(re.match(r'M3\.\d+$', str(d.get('build')))) and d.get('imgLoaded') == d.get('atlases') and d.get('imgFailed') == 0, d
        assert bool(re.match(r'M3\.\d+ · 3D ISO', badge)), badge
        st = pg.evaluate("() => ({zones: __HA.G.zones.length, instances: __HA.G.instances.length, staff: __HA.G.staff.length, guests: __HA.G.guests.length, cash: Math.round(__HA.G.cash)})")
        print('[m32 start state]', st)
        assert st['zones'] == 3 and st['instances'] == 6 and st['staff'] == 3 and st['cash'] == 3000, st
        if only in ('all', 'empty'):
            pg.screenshot(path=SHOTS + '/m3_nowebgl_empty_start.png')
            print('[shot] start saved')

        if only == 'empty':
            b.close(); srv.shutdown(); return

        # ---- M3.2: 시작이 고시원 스타터라, 빈 부지 상호작용은 빈 부지로 전환 후 확인 ----
        pg.evaluate("() => { __HA.newEmptyGame(); window.__HA_VIEW3D__.centerCamera(); }")
        pg.wait_for_timeout(500)
        st_e = pg.evaluate("() => ({zones: __HA.G.zones.length, instances: __HA.G.instances.length, staff: __HA.G.staff.length, cash: Math.round(__HA.G.cash)})")
        assert st_e['zones'] == 0 and st_e['instances'] == 0 and st_e['staff'] == 0 and st_e['cash'] > 3000, st_e

        # ---- real pointer interactions on the empty lot ----
        pg.mouse.click(195, 400)  # make sure page focused / dismiss nothing
        rect = pg.evaluate("() => { const r = document.getElementById('viewport').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
        cx, cy = rect[0] + rect[2] / 2, rect[1] + rect[3] / 2
        pg.click('#guideGo'); pg.wait_for_timeout(250)
        gt = pg.evaluate("() => ({mode: document.querySelector('.mode-btn.active').dataset.mode, txt: document.getElementById('guideText').textContent, btn: document.getElementById('guideGo').textContent})")
        print('[guide 1]', json.dumps(gt, ensure_ascii=False))
        assert gt['mode'] == 'zone', gt
        # drag a 5x2 lobby zone
        pg.mouse.move(cx - 70, cy - 50)
        pg.mouse.down()
        pg.mouse.move(cx + 50, cy + 60, steps=8)
        pg.mouse.up()
        pg.wait_for_timeout(350)
        z1 = pg.evaluate("() => __HA.G.zones.map(z => ({type: z.type, name: z.name, x1: z.x1, y1: z.y1, x2: z.x2, y2: z.y2, status: z.status, reason: z.reasonCodes}))")
        print('[zone paint]', json.dumps(z1, ensure_ascii=False))
        assert len(z1) == 1 and z1[0]['type'] == 'lobby', z1
        # guide now step 2 (wall)
        gtxt = pg.evaluate("() => document.getElementById('guideText').textContent")
        print('[guide next]', gtxt)
        pg.click('#guideGo'); pg.wait_for_timeout(250)
        gt2 = pg.evaluate("() => ({mode: document.querySelector('.mode-btn.active').dataset.mode, tool: (document.querySelector('#toolStrip .tool-card.active')||{innerText:''}).innerText.split('\\n')[0]})")
        print('[guide 2 action]', json.dumps(gt2, ensure_ascii=False))
        walls_before = pg.evaluate("() => __HA.G.tiles.flat().filter(t => t.wall).length")
        for i in range(6):
            pg.mouse.click(cx - 120 + i * 44, cy - 110 + i * 12)
            pg.wait_for_timeout(60)
        walls_after = pg.evaluate("() => __HA.G.tiles.flat().filter(t => t.wall).length")
        cash2 = pg.evaluate("() => Math.round(__HA.G.cash)")
        print('[wall taps]', walls_before, '->', walls_after, 'cash', cash2)
        assert walls_after > walls_before, 'wall taps did not paint'
        # guide step 3 → door
        pg.click('#guideGo'); pg.wait_for_timeout(200)
        pg.click('#guideGo'); pg.wait_for_timeout(200)  # step3 wall if wallN<6 else door
        door_before = pg.evaluate("() => __HA.G.tiles.flat().filter(t => t.door).length")
        for i in range(3):
            pg.mouse.click(cx - 100 + i * 44, cy - 60 + i * 12)
            pg.wait_for_timeout(60)
        door_after = pg.evaluate("() => __HA.G.tiles.flat().filter(t => t.door).length")
        print('[door taps]', door_before, '->', door_after)
        # pan tool: click build tab → pan; drag to pan camera
        pg.click('.mode-btn[data-mode="build"]'); pg.wait_for_timeout(150)
        dbg0 = pg.evaluate("() => { const d = window.__HA_DEBUG__(); return [d.tx, d.tz, d.ppu]; }")
        pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx + 60, cy + 40, steps=6); pg.mouse.up()
        pg.wait_for_timeout(500)
        dbg1 = pg.evaluate("() => { const d = window.__HA_DEBUG__(); return [d.tx, d.tz, d.ppu]; }")
        print('[pan]', dbg0, '->', dbg1)
        assert abs(dbg1[0] - dbg0[0]) + abs(dbg1[1] - dbg0[1]) > 0.3, 'pan did not move camera'
        # pinch zoom (two synthetic pointers)
        pg.evaluate("""() => { const vp=document.getElementById('viewport'); const r=vp.getBoundingClientRect(); const cx=r.left+r.width/2, cy=r.top+r.height/2;
          const mk=(t,id,x,y)=>new PointerEvent(t,{bubbles:true,cancelable:true,pointerId:id,pointerType:'touch',isPrimary:id===11,clientX:x,clientY:y});
          vp.dispatchEvent(mk('pointerdown',11,cx-30,cy)); vp.dispatchEvent(mk('pointerdown',12,cx+30,cy));
          vp.dispatchEvent(mk('pointermove',11,cx-60,cy)); vp.dispatchEvent(mk('pointermove',12,cx+60,cy));
          vp.dispatchEvent(mk('pointerup',11,cx-60,cy)); vp.dispatchEvent(mk('pointerup',12,cx+60,cy)); }""")
        pg.wait_for_timeout(500)
        dbg2 = pg.evaluate("() => window.__HA_DEBUG__()")
        print('[pinch] ppu', dbg1[2], '->', dbg2['ppu'])
        assert dbg2['ppu'] > dbg1[2] + 2, 'pinch did not zoom in'
        # zoom buttons
        pg.click('#zoomOutBtn'); pg.wait_for_timeout(200)
        pg.click('#centerBtn'); pg.wait_for_timeout(300)

        # ---- tap select on preset sample ----
        pg.evaluate("() => { __HA.newGame(); }")
        pg.wait_for_timeout(700)
        pg.evaluate("() => { __HA.simulateSeconds(38); }")
        pg.wait_for_timeout(1600)
        # close any goal modal so the map is visible
        for _ in range(3):
            vis = pg.evaluate("() => document.getElementById('modalBg').classList.contains('show')")
            if not vis: break
            try:
                pg.click('#modalClose'); pg.wait_for_timeout(200)
            except Exception:
                pg.evaluate("() => closeModal && closeModal()")
        pg.wait_for_timeout(500)
        ds = pg.evaluate("() => window.__HA_DEBUG__()")
        print('[sample]', json.dumps({k: ds.get(k) for k in ['mode', 'fps', 'ppu', 'tx', 'tz', 'instances', 'zones', 'guests', 'staff', 'frameCount']}, ensure_ascii=False))
        pg.screenshot(path=SHOTS + '/m3_nowebgl_built_sample.png')
        print('[shot] built sample saved')

        # tap the base tile of an on-screen item to test selection
        sel = pg.evaluate("""() => { const v = window.__HA_VIEW3D__; let best = null;
          for (const inst of __HA.G.instances) { const sz = (inst.itemId === 'bed_001') ? {w:2,h:1}:{w:1,h:1};
            const p = v.project(inst.x + 0.5, 0.0, inst.y + 0.5);
            if (p.x > 40 && p.x < 340 && p.y > 160 && p.y < 560) { if (!best || p.y > best.y) best = { x: p.x, y: p.y, uid: inst.uid, item: inst.itemId }; } }
          return best; }""")
        print('[select target]', sel)
        if sel:
            pg.mouse.click(rect[0] + sel['x'], rect[1] + sel['y'])
            pg.wait_for_timeout(400)
            insp = pg.evaluate("() => ({show: document.getElementById('inspectPanel').classList.contains('show'), head: document.getElementById('inspectBody').innerText.slice(0, 60)})")
            print('[select inst]', json.dumps(insp, ensure_ascii=False))

        # closeup for visual inspection
        pg.evaluate("() => { const v = window.__HA_VIEW3D__; v.centerOnTile(7.2, 11.6); v.zoomStep(0.68); v.zoomStep(0.68); }")
        pg.wait_for_timeout(900)
        pg.screenshot(path=TMP + '/m3_built_closeup.png')
        # sunset / night for tint check
        pg.evaluate("() => { const v = window.__HA_VIEW3D__; v.setHourOverride(17.8); }")
        pg.wait_for_timeout(600)
        pg.screenshot(path=TMP + '/m3_built_sunset.png')
        # overview night for tint check
        pg.evaluate("() => { const v = window.__HA_VIEW3D__; v.centerCamera(); v.setHourOverride(21.5); }")
        pg.wait_for_timeout(600)
        pg.screenshot(path=TMP + '/m3_built_night_overview.png')
        pg.evaluate("() => { const v = window.__HA_VIEW3D__; v.setHourOverride(-1); }")
        pg.wait_for_timeout(400)

        print('[errs]', len(errs), errs[:3])
        assert len(errs) == 0, errs[:3]
        b.close()
    srv.shutdown()
    print('[m3_check] OK')

if __name__ == '__main__':
    main()
