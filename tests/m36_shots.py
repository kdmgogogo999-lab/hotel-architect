#!/usr/bin/env python3
"""M3.6 검증 스크린샷 — 밤 22:00 가로등·입구·로비 선명도 + 384×369 토스트 겹침 확인.
WebGL 완전 차단(--disable-webgl --disable-webgl2 --disable-3d-apis).
출력: screenshots/m36_night_lamp.png · screenshots/m36_play_384x369_toast.png
"""
import os
import sys
import json
import threading
import http.server
import socketserver
import functools

os.environ["LD_LIBRARY_PATH"] = (
    "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/lib/x86_64-linux-gnu:"
    + os.environ.get("LD_LIBRARY_PATH", "")
)
sys.path.append('/usr/local/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = '/workspace/mini-apps/hotel-tycoon'
SHOTS = '/workspace/hotel-architect-project/screenshots'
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


def main():
    os.makedirs(SHOTS, exist_ok=True)
    srv, port = server()
    URL = f'http://127.0.0.1:{port}/index.html'
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=WEBGL_OFF)
        ctx = b.new_context(viewport={"width": 384, "height": 369}, device_scale_factor=2.8125, locale="ko-KR")
        pg = ctx.new_page()
        errs = []
        pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.goto(URL, wait_until='load')
        pg.wait_for_timeout(1500)
        if pg.evaluate("() => window.__HA_M34__ && window.__HA_M34__.isIntroOpen && window.__HA_M34__.isIntroOpen()"):
            pg.evaluate("() => document.getElementById('m34StartBtn').click()")
            pg.wait_for_timeout(900)
        if pg.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            pg.click('#modalClose')
            pg.wait_for_timeout(200)
        # 튜토리얼 종료 + 고시원(기본 방·침대·로비 가구)으로 밤 풍경 구성
        pg.evaluate("() => { __HA.newGoshiwonGame(); __HA.G.tutDone = true; __HA.G.cash = 50000; }")
        pg.wait_for_timeout(300)
        if pg.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            pg.click('#modalClose')
            pg.wait_for_timeout(200)
        pg.evaluate("() => { const H = window.__HA_VIEW3D__; H.setHourOverride(22); H.centerCamera(); }")
        pg.wait_for_timeout(900)
        d = pg.evaluate("() => window.__HA_DEBUG__()")
        insts = pg.evaluate("() => __HA.G.instances.map(i => i.itemId)")
        out['night'] = {"build": d['build'], "hour": d['hour'], "instances": d['instances'], "guests": d['guests'], "staff": d['staff'], "items": insts}
        pg.screenshot(path=f'{SHOTS}/m36_night_lamp.png')

        # 가장 밝은 조명(LOB07 샹들리에)을 로비에 놓고 밤 22:00 재확인
        placed = pg.evaluate("""() => {
          try {
            const G = __HA.G;
            const lz = G.zones.find(z => z.type === 'lobby');
            if (!lz) return 'no-lobby';
            for (let y = lz.y1; y <= lz.y2; y++) for (let x = lz.x1; x <= lz.x2; x++) {
              const t = G.tiles[y] && G.tiles[y][x];
              if (!t || t.wall || t.door) continue;
              if (__HA.instByUid && __HA.G.instances.some(i => { const c = __HA.instCells(i); return c.some(k => k[0] === x && k[1] === y); })) continue;
              const r = __HA.tryPlaceItem('LOB07', x, y, 0);
              if (r) return 'placed@' + x + ',' + y;
            }
            return 'no-spot';
          } catch (e) { return 'err:' + e.message; }
        }""")
        pg.wait_for_timeout(700)
        d = pg.evaluate("() => window.__HA_DEBUG__()")
        out['nightChandelier'] = {"placed": placed, "instances": d['instances'], "items": pg.evaluate("() => __HA.G.instances.map(i => i.itemId)")}
        pg.screenshot(path=f'{SHOTS}/m36_night_lobby_lamp.png')

        # 로비(프런트·샹들리에)가 있는 고시원 샘플 상태에서도 밤 화면 확인
        pg.evaluate("""() => {
          const r = window.__HA_M35__;
          try { __HA.G.tutDone = true; __HA.G.cash = 50000; } catch (e) {}
          const H = window.__HA_VIEW3D__; H.setHourOverride(22);
        }""")
        pg.wait_for_timeout(300)

        # 토스트: 새 페이지에서 시작 버튼 → 환영 토스트가 뜨는 동안(2초) 측정·캡처
        ctxT = b.new_context(viewport={"width": 384, "height": 369}, device_scale_factor=2.8125, locale="ko-KR")
        pgT = ctxT.new_page()
        pgT.goto(URL, wait_until='load')
        pgT.wait_for_timeout(1400)
        if pgT.evaluate("() => window.__HA_M34__ && window.__HA_M34__.isIntroOpen && window.__HA_M34__.isIntroOpen()"):
            pgT.evaluate("() => document.getElementById('m34StartBtn').click()")
            pgT.wait_for_timeout(650)
        if pgT.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            pgT.click('#modalClose')
            pgT.wait_for_timeout(200)
        t = pgT.evaluate(r"""() => {
          const t = document.getElementById('toast'); const r = t.getBoundingClientRect();
          const gp = document.getElementById('guidePill').getBoundingClientRect();
          const tb = document.querySelector('.topbar').getBoundingClientRect();
          const vp = document.getElementById('viewport').getBoundingClientRect();
          return { show: t.classList.contains('show'), text: t.textContent, top: Math.round(r.top), bottom: Math.round(r.bottom),
                   left: Math.round(r.left), right: Math.round(r.right), h: Math.round(r.height),
                   guideTop: Math.round(gp.top), guideBottom: Math.round(gp.bottom),
                   topbarBottom: Math.round(tb.bottom), vpTop: Math.round(vp.top), vpBottom: Math.round(vp.bottom), vh: innerHeight,
                   overlapGuide: !(r.bottom <= gp.top || r.top >= gp.bottom) };
        }""")
        out['toast384'] = t
        pgT.screenshot(path=f'{SHOTS}/m36_play_384x369_toast.png', full_page=False)
        # 시간대별 평균 밝기(노을·밤 틴트가 여전히 밤다운지 / 밤이 너무 밝아지지 않았는지)
        def mean_rgb(page):
            return page.evaluate("""() => {
              const d = window.__HA_DEBUG__(); const cv = document.getElementById('m3Canvas'); const c = cv.getContext('2d');
              const im = c.getImageData(0, 0, cv.width, cv.height).data;
              let r = 0, g = 0, b = 0, n = 0;
              for (let i = 0; i < im.length; i += 4 * 137) { r += im[i]; g += im[i + 1]; b += im[i + 2]; n++; }
              return { hour: d.hour, r: Math.round(r / n * 10) / 10, g: Math.round(g / n * 10) / 10, b: Math.round(b / n * 10) / 10 };
            }""")
        tints = {}
        for key, hr in [('noon', 12.0), ('sunset', 17.9), ('night', 21.5)]:
            pgT.evaluate("(h) => window.__HA_VIEW3D__.setHourOverride(h)", hr)
            pgT.wait_for_timeout(450)
            tints[key] = mean_rgb(pgT)
        out['tint'] = tints
        pgT.evaluate("() => window.__HA_VIEW3D__.setHourOverride(-1)")

        # 390×844에서도 토스트 위치 확인
        ctx2 = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
        pg2 = ctx2.new_page()
        pg2.goto(URL, wait_until='load')
        pg2.wait_for_timeout(1400)
        if pg2.evaluate("() => window.__HA_M34__ && window.__HA_M34__.isIntroOpen && window.__HA_M34__.isIntroOpen()"):
            pg2.evaluate("() => document.getElementById('m34StartBtn').click()")
            pg2.wait_for_timeout(900)
        if pg2.evaluate("() => document.getElementById('modalBg').classList.contains('show')"):
            pg2.click('#modalClose')
            pg2.wait_for_timeout(200)
        pg2.evaluate("() => document.getElementById('centerBtn').click()")
        pg2.wait_for_timeout(150)
        t2 = pg2.evaluate(r"""() => {
          const t = document.getElementById('toast'); const r = t.getBoundingClientRect();
          const gp = document.getElementById('guidePill').getBoundingClientRect();
          const tb = document.querySelector('.topbar').getBoundingClientRect();
          return { show: t.classList.contains('show'), text: t.textContent, top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height),
                   guideTop: Math.round(gp.top), guideBottom: Math.round(gp.bottom), topbarBottom: Math.round(tb.bottom), vh: innerHeight,
                   overlapGuide: !(r.bottom <= gp.top || r.top >= gp.bottom) };
        }""")
        out['toast390'] = t2
        out['errors'] = errs
        b.close()
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
