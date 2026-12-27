import os, sys, threading, http.server, socketserver, functools, json
os.environ["LD_LIBRARY_PATH"] = "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/lib/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", "")
from playwright.sync_api import sync_playwright

ROOT = '/workspace/mini-apps/hotel-tycoon'
SHOTS = '/workspace/hotel-architect-project/screenshots'

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class Q(socketserver.TCPServer): allow_reuse_address = True

def server():
    srv = Q(('127.0.0.1', 0), functools.partial(H, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]

def main():
    which = sys.argv[1] if len(sys.argv) > 1 else 'probe'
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
        pg.wait_for_timeout(2500)
        d = pg.evaluate("() => window.__HA_DEBUG__()")
        print('[debug]', json.dumps(d, ensure_ascii=False)[:700])
        diag = pg.evaluate("() => window.__HA_DIAG__")
        print('[diag]', json.dumps(diag, ensure_ascii=False)[:500])
        badge = pg.evaluate("""() => { const b=document.getElementById('haDiagBadge'); const r=b.getBoundingClientRect(); return {state:b.getAttribute('data-state'), text:b.innerText.trim(), box:[Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)]}; }""")
        print('[badge]', json.dumps(badge, ensure_ascii=False))
        st = pg.evaluate("() => ({zones: __HA.G.zones.length, instances: __HA.G.instances.length, staff: __HA.G.staff.length, guests: __HA.G.guests.length, cash: Math.round(__HA.G.cash), startCash: __HA.START_CASH, entry: __HA.G.entry})")
        print('[state]', json.dumps(st, ensure_ascii=False))
        if which == 'probe':
            pg.screenshot(path='/workspace/tmp3d/m3_probe_empty.png')
        elif which == 'empty':
            pg.screenshot(path=SHOTS + '/m3_nowebgl_empty_start.png')
        print('[errs]', len(errs))
        b.close()
    srv.shutdown()

if __name__ == '__main__':
    main()
