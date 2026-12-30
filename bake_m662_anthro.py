#!/usr/bin/env python3
"""M6.6.2 — Anthro (사람 모양 동물) 3D staff bake.

Reuses the same Three.js r160 harness as bake_m60_kongyi.py (backup/m2_2_index.html
builders + ortho iso camera az45° / el42°, 8.5h lighting, S=96 px/tile):

  → mini-apps/hotel-tycoon/m662_anthro_atlas.webp   (9 roles × 8 dirs = 72 frames)
  → hotel-architect-project/m662_anthro_meta.json   (frames + anchors + metrics)
  → hotel-architect-project/m662_portraits.json     (10 × 112px WebP data-URI portraits)

Run: /workspace/tmp/pw/bin/python hotel-architect-project/bake_m662_anthro.py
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

os.environ["LD_LIBRARY_PATH"] = "/workspace/tmp/libs/usr/lib/x86_64-linux-gnu:/workspace/tmp/libs/x86_64-linux-gnu:" + os.environ.get("LD_LIBRARY_PATH", "")
sys.path.append('/usr/local/lib/python3.12/site-packages')
sys.path.append('/workspace/tmp/pw/lib/python3.12/site-packages')
from playwright.sync_api import sync_playwright  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PROJ = Path(__file__).resolve().parent
SRC_HTML = PROJ / "backup" / "m2_2_index.html"
KONG_JS = PROJ / "m60_kongyi_3d.js"
MODEL_JS = PROJ / "m662_anthro_3d.js"
RUNNER_JS = PROJ / "m662_anthro_runner.js"
OUT_DIR = ROOT / "mini-apps" / "hotel-tycoon"
BAKE_OUT = PROJ / "bake_out"
HARNESS = PROJ / "bake_m662_anthro_harness.html"
META_JSON = PROJ / "m662_anthro_meta.json"
PORTRAIT_JSON = PROJ / "m662_portraits.json"
ATLAS_NAME = "m662_anthro_atlas.webp"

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
      ZONE_TYPES: ZONE_TYPES, instSize: instSize, footprintWorld: footprintWorld
    };
  } catch (eExpose) { console.error('[bake] expose failed', eExpose); }
'''


def make_harness():
    src = SRC_HTML.read_text(encoding="utf-8")
    marker = "  // ---------- 입력 ----------\n"
    assert src.count(marker) == 1, "input marker count " + str(src.count(marker))
    src = src.replace(marker, EXPOSE + "\n" + marker)
    blocks = []
    for p in (KONG_JS, MODEL_JS, RUNNER_JS):
        txt = p.read_text(encoding="utf-8")
        for bad in ("</script", "<script"):
            assert bad not in txt, p.name + " contains " + bad
        blocks.append("<script id=\"" + p.stem + "\">\n" + txt + "\n</script>\n")
    src = src.replace("</body>\n</html>", "".join(blocks) + "</body>\n</html>")
    HARNESS.write_text(src, encoding="utf-8")
    print("[m662 bake] harness", HARNESS, len(src), "bytes")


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
    url = f"http://127.0.0.1:{port}/bake_m662_anthro_harness.html"
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        ctx = b.new_context(viewport={"width": 800, "height": 600})
        pg = ctx.new_page()
        logs = []
        pg.on("console", lambda m: logs.append((m.type, m.text[:300])))
        pg.on("pageerror", lambda e: logs.append(("pageerror", str(e)[:400])))
        pg.goto(url, wait_until="load")
        pg.wait_for_timeout(2200)
        info = pg.evaluate("() => ({bake: !!window.__HA_BAKE__, a: !!window.__HA_M662_BAKE__, k: !!window.__HA_M60_BAKE__, run: !!window.__M662_ANTHRO_RUN__})")
        print("[m662 bake] harness state:", info)
        for t, m in logs[-8:]:
            if t in ("error", "pageerror"):
                print("[console]", t, m)
        if not (info.get("bake") and info.get("a") and info.get("k") and info.get("run")):
            print("[m662 bake] FAILED harness"); sys.exit(1)
        res = pg.evaluate("() => window.__M662_ANTHRO_RUN__({})")
        b.close()
    srv.shutdown()
    meta = res["meta"]
    urls = res["atlasDataUrls"]
    BAKE_OUT.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for i, (u, a) in enumerate(zip(urls, meta["atlases"])):
        raw = base64.b64decode(u.split(",", 1)[1])
        (BAKE_OUT / f"m662_anthro_atlas_{i}.png").write_bytes(raw)
        im = Image.open(io.BytesIO(raw)).convert("RGBA")
        w, h = a["w"], a["h"]
        maxy = 0
        for name, f in meta["frames"].items():
            if f[0] == i:
                maxy = max(maxy, f[2] + f[4])
        hh = max(1, min(h, maxy))
        im2 = im.crop((0, 0, w, hh))
        webp_path = OUT_DIR / ATLAS_NAME
        im2.save(webp_path, "WEBP", quality=86, method=4)
        a["file"] = ATLAS_NAME
        a["h"] = hh
        print(f"[m662 bake] atlas {i}: {w}x{hh} webp={webp_path.stat().st_size // 1024}KB -> {webp_path.name}")
    out = {
        "S": meta["S"], "frames": meta["frames"], "anchors": meta.get("anchors", {}), "atlases": meta["atlases"],
        "metrics": meta["metrics"], "count": meta["count"], "version": "M6.6.2"
    }
    META_JSON.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    portraits = res["portraits"]
    PORTRAIT_JSON.write_text(json.dumps({
        "order": meta.get("portraitOrder", []), "meta": meta.get("portraitMeta", {}), "portraits": portraits,
        "version": "M6.6.2"
    }, ensure_ascii=False), encoding="utf-8")
    print("[m662 bake] roles:", json.dumps(meta["metrics"]["roles"], ensure_ascii=False)[:500])
    print("[m662 bake] portraits:", {k: len(v) for k, v in portraits.items()})
    print("[m662 bake] frames:", meta["count"], "meta bytes:", META_JSON.stat().st_size, "portrait bytes:", PORTRAIT_JSON.stat().st_size)
    print("[m662 bake] OK")


if __name__ == "__main__":
    main()
