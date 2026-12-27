#!/usr/bin/env python3
"""M3 bake — server-side Three.js r160 pre-render of isometric sprites.

Builds a throwaway harness from the verified M2.2 build (backup/m2_2_index.html), exposing the
real H3 builders to `window.__HA_BAKE__`, runs `bake_m3_runner.js` in Chromium (WebGL/SwiftShader),
and writes:

  mini-apps/hotel-tycoon/m3/atlas_*.webp      (lossy WebP with alpha, packaged atlases)
  hotel-architect-project/m3_meta.json        (frames/meta used by build_m3.py to inline)
  hotel-architect-project/bake_out/atlas_*.png (raw PNG for inspection)

Run:  /workspace/tmp/pw/bin/python hotel-architect-project/bake_m3.py
"""
import base64
import functools
import http.server
import io
import json
import os
import socketserver
import sys
import threading
from pathlib import Path

os.environ["LD_LIBRARY_PATH"] = "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/lib/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", "")

from playwright.sync_api import sync_playwright  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PROJ = Path(__file__).resolve().parent
SRC_HTML = PROJ / "backup" / "m2_2_index.html"
RUNNER_JS = PROJ / "bake_m3_runner.js"
UPGRADE_JS = PROJ / "m47_3d_upgrade.js"   # M4.7 — Muse #352 3D detail override (optional)
OUT_DIR = ROOT / "mini-apps" / "hotel-tycoon"
M3_DIR = OUT_DIR / "m3"
BAKE_OUT = PROJ / "bake_out"
HARNESS = PROJ / "bake_m3_harness.html"
META_JSON = PROJ / "m3_meta.json"

EXPOSE = r'''
  try {
    window.__HA_BAKE__ = {
      THREE: THREE, H3_MAT: H3_MAT, H3_LIGHT_KEYS: H3_LIGHT_KEYS, H3_SPECIES3D: H3_SPECIES3D,
      H3MB: H3MB, H3CB: H3CB, h3Mat: h3Mat, h3Plane: h3Plane, h3Sph: h3Sph, h3Cyl: h3Cyl,
      h3Cone: h3Cone, h3RBox: h3RBox, h3Cap: h3Cap, h3Tor: h3Tor, h3Lathe: h3Lathe,
      H3TEX: H3TEX, h3BuildTextures: h3BuildTextures, h3GetModel: h3GetModel, h3GetScaffold: h3GetScaffold,
      h3FootprintSize: h3FootprintSize, h3GuestModel: h3GuestModel, h3StaffModel: h3StaffModel,
      h3MakeCharGroup: h3MakeCharGroup, ITEM_BY_ID: ITEM_BY_ID, CATALOG: CATALOG,
      GUEST_ROSTER: GUEST_ROSTER, SPECIES: SPECIES, ARCHETYPES: ARCHETYPES, FLOORS: FLOORS,
      ZONE_TYPES: ZONE_TYPES, instSize: instSize, footprintWorld: footprintWorld, ross: null
    };
  } catch (eExpose) { console.error('[bake] expose failed', eExpose); }
'''


def make_harness():
    src = SRC_HTML.read_text(encoding="utf-8")
    marker = "  // ---------- 입력 ----------\n"
    assert src.count(marker) == 1, "input marker count " + str(src.count(marker))
    src = src.replace(marker, EXPOSE + "\n" + marker)
    runner = RUNNER_JS.read_text(encoding="utf-8")
    for bad in ("</script", "<script"):
        assert bad not in runner, "runner contains " + bad
    upg_block = ""
    if UPGRADE_JS.exists():
        upg = UPGRADE_JS.read_text(encoding="utf-8")
        for bad in ("</script", "<script"):
            assert bad not in upg, "upgrade contains " + bad
        upg_block = "<script id=\"m47-3d-upgrade\">\n" + upg + "\n</script>\n"
        print("[bake] m47 upgrade override:", UPGRADE_JS.name, len(upg), "bytes")
    src = src.replace("</body>\n</html>", upg_block + "<script id=\"m3-bake-runner\">\n" + runner + "\n</script>\n</body>\n</html>")
    HARNESS.write_text(src, encoding="utf-8")
    print("[bake] harness", HARNESS, len(src), "bytes")


def serve():
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(H, directory=str(PROJ))
    srv = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def main():
    make_harness()
    srv, port = serve()
    url = f"http://127.0.0.1:{port}/bake_m3_harness.html"
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        ctx = b.new_context(viewport={"width": 800, "height": 600})
        pg = ctx.new_page()
        logs = []
        pg.on("console", lambda m: logs.append((m.type, m.text[:300])))
        pg.on("pageerror", lambda e: logs.append(("pageerror", str(e)[:400])))
        pg.goto(url, wait_until="load")
        pg.wait_for_timeout(2500)
        info = pg.evaluate("() => ({bake: !!window.__HA_BAKE__, tex: window.__HA_BAKE__ ? Object.keys(window.__HA_BAKE__.H3TEX).length : -1, view: !!window.__HA_VIEW3D__, diag: window.__HA_DIAG__ ? window.__HA_DIAG__.mode : ''})")
        print("[bake] harness state:", info)
        for t, m in logs[-8:]:
            if t in ("error", "pageerror", "warning"):
                print("[console]", t, m)
        if not info.get("bake"):
            print("[bake] FAILED: __HA_BAKE__ missing")
            sys.exit(1)
        if info.get("view") and info.get("tex", 0) <= 0:
            pg.wait_for_timeout(2000)
        res = pg.evaluate("() => window.__M3_BAKE_RUN__()")
        b.close()
    srv.shutdown()
    meta = res["meta"]
    urls = res["atlasDataUrls"]
    BAKE_OUT.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    total_webp = 0
    # cleanup old atlas files (flat next to index.html so the mini-app folder upload always carries them)
    for old in list(OUT_DIR.glob("m3_atlas_*.webp")) + list((OUT_DIR / "m3").glob("atlas*.webp") if (OUT_DIR / "m3").exists() else []):
        old.unlink()
    if (OUT_DIR / "m3").exists():
        try:
            (OUT_DIR / "m3").rmdir()
        except OSError:
            pass
    sys.path.append('/usr/local/lib/python3.12/site-packages')
    from PIL import Image
    for i, (u, a) in enumerate(zip(urls, meta["atlases"])):
        raw = base64.b64decode(u.split(",", 1)[1])
        png_path = BAKE_OUT / f"atlas_{i}.png"
        png_path.write_bytes(raw)
        im = Image.open(io.BytesIO(raw)).convert("RGBA")
        # trim transparent rows for smaller atlas height
        bbox = im.getchannel("A").getbbox()
        w, h = a["w"], a["h"]
        wh = meta["frames"] and 0
        # find used height: max(y+h) among frames in this atlas
        maxy = 0
        for name, f in meta["frames"].items():
            if f[0] == i:
                maxy = max(maxy, f[2] + f[4])
        hh = max(1, min(h, maxy))
        im2 = im.crop((0, 0, w, hh))
        newname = a["file"].replace("m3/", "m3_")
        a["file"] = newname
        webp_path = OUT_DIR / newname
        im2.save(webp_path, "WEBP", quality=86, method=4)
        a["h"] = hh
        sz = webp_path.stat().st_size
        total_webp += sz
        print(f"[bake] atlas {i}: {w}x{hh} png={len(raw)//1024}KB webp={sz//1024}KB -> {webp_path.name}")
    META_JSON.write_text(json.dumps(meta, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"[bake] frames={meta.get('count')} items={len(meta.get('items', {}))} atlases={len(meta['atlases'])} total_webp={total_webp//1024}KB meta={META_JSON.stat().st_size//1024}KB ms={meta.get('ms')}")
    print("[bake] OK")


if __name__ == "__main__":
    main()
