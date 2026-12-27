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

def tile_pt(pg, tx, ty):
    r = pg.evaluate("([tx,ty]) => { const vp=document.getElementById('viewport').getBoundingClientRect(); const p=window.__HA_VIEW3D__.project(tx+0.5, 0, ty+0.5); return [vp.left+p.x, vp.top+p.y]; }", [tx, ty])
    return r[0], r[1]

def click_tool(pg, tid):
    pg.evaluate("(id) => { const el=document.querySelector('[data-tool=\"'+id+'\"]'); if (el) el.click(); }", tid)
    pg.wait_for_timeout(60)

def main():
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--disable-webgl', '--disable-webgl2', '--disable-3d-apis'])
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: (errs.append(m.text), print('[console]', m.type, m.text[:300])) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: (errs.append(str(e)), print('[pageerror]', str(e)[:400])))
        pg.goto(URL, wait_until='load'); pg.wait_for_timeout(2000)
        # M3.2 — 기본 시작은 작은 고시원 스타터. 빈 부지 플로우는 빈 부지로 전환해 검증
        pg.evaluate("() => { __HA.newEmptyGame(); window.__HA_VIEW3D__.centerCamera(); }")
        pg.wait_for_timeout(500)

        # ---- 1. build a valid 4x2 lobby from the empty lot using pointer events only ----
        pg.click('.mode-btn[data-mode="zone"]'); click_tool(pg, 'zone:lobby')
        x0, y0 = tile_pt(pg, 4, 9); x1, y1 = tile_pt(pg, 7, 10)
        pg.mouse.move(x0, y0); pg.mouse.down(); pg.mouse.move(x1, y1, steps=8); pg.mouse.up(); pg.wait_for_timeout(300)
        z = pg.evaluate("() => __HA.G.zones.map(z => ({type:z.type, x1:z.x1,y1:z.y1,x2:z.x2,y2:z.y2, status:z.status, reason:z.reasonCodes}))")
        print('[zone]', json.dumps(z, ensure_ascii=False))
        assert len(z) == 1 and (z[0]['x2'] - z[0]['x1'] + 1) * (z[0]['y2'] - z[0]['y1'] + 1) >= 4
        zx1, zy1, zx2, zy2 = z[0]['x1'], z[0]['y1'], z[0]['x2'], z[0]['y2']
        pg.click('.mode-btn[data-mode="build"]'); click_tool(pg, 'wall')
        ring = []
        for x in range(zx1 - 1, zx2 + 2): ring.append((x, zy1 - 1)); ring.append((x, zy2 + 1))
        for y in range(zy1, zy2 + 1): ring.append((zx1 - 1, y)); ring.append((zx2 + 1, y))
        for (tx, ty) in ring:
            px, py = tile_pt(pg, tx, ty)
            pg.mouse.click(px, py); pg.wait_for_timeout(15)
        nwall = pg.evaluate("() => __HA.G.tiles.flat().filter(t => t.wall).length")
        print('[walls]', nwall, 'expected', len(ring))
        assert nwall == len(ring), (nwall, len(ring))
        click_tool(pg, 'door')
        dpx, dpy = tile_pt(pg, (zx1 + zx2) // 2, zy2 + 1)
        pg.mouse.click(dpx, dpy); pg.wait_for_timeout(120)
        ndoor = pg.evaluate("() => __HA.G.tiles.flat().filter(t => t.door).length")
        print('[doors]', ndoor)
        assert ndoor == 1
        # place LOB01 inside lobby
        pg.click('.mode-btn[data-mode="item"]'); pg.wait_for_timeout(100)
        click_tool(pg, 'item:LOB01')
        fpx, fpy = tile_pt(pg, zx1 + 2, zy1)
        pg.mouse.click(fpx, fpy); pg.wait_for_timeout(200)
        insts = pg.evaluate("() => __HA.G.instances.map(i => ({id:i.itemId, x:i.x, y:i.y, state:i.state}))")
        print('[placed]', json.dumps(insts))
        assert len(insts) == 1 and insts[0]['state'] == 'pending_build'
        pg.evaluate("() => __HA.simulateSeconds(18)")
        pg.wait_for_timeout(800)
        after = pg.evaluate("() => ({inst: __HA.G.instances.map(i => i.state), zones: __HA.G.zones.map(z => ({status:z.status, reason:z.reasonCodes, grade:z.grade})), cash: Math.round(__HA.G.cash)})")
        print('[after build]', json.dumps(after, ensure_ascii=False))
        pg.screenshot(path=TMP + '/m3_flow_lobby.png')

        # ---- 2. badge modal ----
        pg.click('#haDiagBadge'); pg.wait_for_timeout(200)
        md = pg.evaluate("() => ({hidden: document.getElementById('haDiagModal').hidden, txt: document.getElementById('haDiagText').textContent.slice(0, 160)})")
        print('[diag modal]', json.dumps(md, ensure_ascii=False))
        assert md['hidden'] is False and bool(re.search(r'BUILD=M3\.\d+', md['txt']))
        pg.click('#haDiagClose'); pg.wait_for_timeout(100)

        # ---- 3. ops > 새 빈 부지로 시작 ----
        pg.click('.mode-btn[data-mode="ops"]'); pg.wait_for_timeout(150)
        has_card = pg.evaluate("() => !!document.querySelector('[data-tool=\"ops:empty\"]')")
        print('[ops empty card]', has_card)
        assert has_card
        click_tool(pg, 'ops:empty'); pg.wait_for_timeout(200)
        pg.click('#emptyYes'); pg.wait_for_timeout(500)
        st = pg.evaluate("() => ({zones: __HA.G.zones.length, inst: __HA.G.instances.length, staff: __HA.G.staff.length, cash: Math.round(__HA.G.cash)})")
        print('[after empty reset]', st)
        assert st['zones'] == 0 and st['inst'] == 0 and st['staff'] == 0
        # reload → empty state persists from save
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        st2 = pg.evaluate("() => ({zones: __HA.G.zones.length, inst: __HA.G.instances.length, mode: window.__HA_DEBUG__().mode})")
        print('[reload empty]', st2)
        assert st2['zones'] == 0 and st2['inst'] == 0 and st2['mode'] == '3d-iso'

        # ---- 4. legacy preset save still loads; reset modal also goes empty ----
        pg.evaluate("() => { __HA.newGame(); __HA.saveState(true); }")
        pg.wait_for_timeout(300)
        pg.reload(wait_until='load'); pg.wait_for_timeout(1800)
        st3 = pg.evaluate("() => ({zones: __HA.G.zones.length, inst: __HA.G.instances.length})")
        print('[reload preset save]', st3)
        assert st3['zones'] == 4 and st3['inst'] == 10
        pg.click('.mode-btn[data-mode="ops"]'); pg.wait_for_timeout(100)
        click_tool(pg, 'ops:reset'); pg.wait_for_timeout(200)
        pg.click('#goshiYes'); pg.wait_for_timeout(400)
        st4 = pg.evaluate("() => ({zones: __HA.G.zones.length, inst: __HA.G.instances.length, staff: __HA.G.staff.length})")
        print('[after goshiwon reset modal]', st4)
        assert st4['zones'] == 3 and st4['inst'] == 6 and st4['staff'] == 3
        pg.click('.mode-btn[data-mode="ops"]'); pg.wait_for_timeout(150)
        click_tool(pg, 'ops:empty'); pg.wait_for_timeout(200)
        pg.click('#emptyYes'); pg.wait_for_timeout(400)
        st5 = pg.evaluate("() => ({zones: __HA.G.zones.length, inst: __HA.G.instances.length})")
        print('[after empty reset modal]', st5)
        assert st5['zones'] == 0 and st5['inst'] == 0

        print('[errs]', len(errs), errs[:3])
        assert len(errs) == 0, errs[:3]
        b.close()
    srv.shutdown()
    print('[m3_flow] OK')

if __name__ == '__main__':
    main()
