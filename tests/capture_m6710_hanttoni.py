#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6.7.10 follow-up capture — 「🆕 업데이트 소식」 v6.7.10 최상단 '한또니 님 제보 반영 감사' 문구 확인 캡처.
   저장: screenshots/m6710_patch_notes_hanttoni.png (384×824)
"""
import os, sys, json, threading, http.server, socketserver, functools, time
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", ""))
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright

PROJ = Path('/workspace/hotel-architect-project')
ROOT = Path('/workspace/mini-apps/hotel-tycoon')
SHOTS = PROJ / 'screenshots'
WEBGL_OFF = ['--disable-webgl', '--disable-webgl2', '--disable-3d-apis']


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Q(socketserver.TCPServer):
    allow_reuse_address = True


def server():
    srv = Q(('127.0.0.1', 0), functools.partial(H, directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def main():
    srv, port = server()
    url = f'http://127.0.0.1:{port}/index.html'
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        ctx = b.new_context(viewport={'width': 384, 'height': 824}, device_scale_factor=2, locale='ko-KR')
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append('console:' + m.text[:200]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append('pageerror:' + str(e)[:300]))
        pg.goto(url + '?cap_hanttoni=' + str(int(time.time() * 1000) % 100000), wait_until='load')
        pg.wait_for_timeout(1400)
        ok = pg.evaluate("() => !!(window.__HA_M34__ && __HA_M34__.isIntroOpen && __HA_M34__.isIntroOpen())")
        if not ok:
            pg.evaluate("() => { try { __HA_M49__.suppressPending(); } catch(e){} try { __HA_M46__.guide.ok(); } catch(e){} try { __HA_M34__.showIntro(); } catch(e){} }")
            pg.wait_for_timeout(250)
        pg.click('#m673NotesBtn')
        pg.wait_for_timeout(250)
        st = pg.evaluate("""() => {
          const list = document.getElementById('m673NotesList');
          const first = list.querySelector('[data-m673ver="v6.7.10"]');
          const fr = first.getBoundingClientRect();
          const lr = list.getBoundingClientRect();
          const cr = document.querySelector('#m673NotesModal > *').getBoundingClientRect();
          return { open: __HA_M673__.isOpen(), txt: first.innerText, firstRect: [fr.x, fr.y, fr.width, fr.height],
                   listRect: [lr.x, lr.y, lr.width, lr.height], cardRect: [cr.x, cr.y, cr.width, cr.height],
                   vw: innerWidth, vh: innerHeight, scrollX: list.scrollWidth, clientX: list.clientWidth, scrollTop: list.scrollTop };
        }""")
        print(json.dumps(st, ensure_ascii=False))
        shot = str(SHOTS / 'm6710_patch_notes_hanttoni.png')
        pg.screenshot(path=shot)
        print('shot:', shot, 'errors:', errs)
        ctx.close()
        b.close()
    srv.shutdown()


if __name__ == '__main__':
    main()
