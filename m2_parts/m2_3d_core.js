
  /* ==================================================================
   * M2 · 3D CORE — procedural PBR textures, material cache, rounded geometry,
   * geometry merge + model builder (MB) with animation / light anchors
   * ================================================================== */
  const H3TEX = {};
  const H3_MATS = {};
  const H3_GEO_CACHE = {};
  let h3Aniso = 4;

  function h3Clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function h3Lerp(a, b, t) { return a + (b - a) * t; }
  function h3Hash2(x, y, seed) {
    let h = (Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + Math.imul(seed | 0, 144665)) | 0;
    h = Math.imul(h ^ (h >>> 13), 1274126177) | 0;
    return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
  }
  function h3VNoise(x, y, seed) {
    const xi = Math.floor(x), yi = Math.floor(y);
    const xf = x - xi, yf = y - yi;
    const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
    const a = h3Hash2(xi, yi, seed), b = h3Hash2(xi + 1, yi, seed);
    const c = h3Hash2(xi, yi + 1, seed), d = h3Hash2(xi + 1, yi + 1, seed);
    return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
  }
  function h3Fbm(x, y, oct, seed) {
    let s = 0, amp = 0.5, f = 1, tot = 0;
    for (let i = 0; i < oct; i++) { s += h3VNoise(x * f, y * f, seed + i * 17) * amp; tot += amp; amp *= 0.5; f *= 2; }
    return s / tot;
  }
  function h3NewCanvas(w, h) {
    const c = document.createElement('canvas'); c.width = w; c.height = h; return c;
  }
  function h3CanvasTex(cv, srgb) {
    const t = new THREE.CanvasTexture(cv);
    t.wrapS = THREE.RepeatWrapping; t.wrapT = THREE.RepeatWrapping;
    t.anisotropy = h3Aniso;
    if (srgb) t.colorSpace = THREE.SRGBColorSpace;
    t.needsUpdate = true;
    return t;
  }
  // pixel-loop helper: fn(x,y) -> [r,g,b] (0..255)
  function h3PaintPixels(size, fn) {
    const cv = h3NewCanvas(size, size);
    const c = cv.getContext('2d');
    const img = c.createImageData(size, size);
    const d = img.data;
    let o = 0;
    for (let y = 0; y < size; y++) {
      for (let x = 0; x < size; x++) {
        const rgb = fn(x, y);
        d[o] = h3Clamp(rgb[0], 0, 255); d[o + 1] = h3Clamp(rgb[1], 0, 255); d[o + 2] = h3Clamp(rgb[2], 0, 255); d[o + 3] = 255;
        o += 4;
      }
    }
    c.putImageData(img, 0, 0);
    return cv;
  }

  /* ---------------- Procedural textures ---------------- */
  function h3BuildTextures() {
    /* ---- 1. WOOD PLANKS (neutral luminance · tinted by material color) ---- */
    (function () {
      const S = 512, PLANKS = 4, PH = S / PLANKS;
      const knots = [[132, 74, 1], [380, 332, 0.8], [250, 460, 0.7]];
      const woodVal = function (x, y) {
        const pl = Math.floor(y / PH), py = y - pl * PH;
        const wob = h3Fbm(x * 0.006, y * 0.02, 3, 11 + pl) * 26;
        const grain = h3Fbm(x * 0.010 + pl * 3.1, (y + wob) * 0.085, 4, 19 + pl * 5);
        const streak = 0.5 + 0.5 * Math.sin((y + wob) * 0.36 + pl * 1.7);
        let v = 226 + (h3Hash2(pl, 3, 7) - 0.5) * 20 + (grain - 0.5) * 52 + (streak - 0.5) * 9;
        // edge bevel + seam
        if (py < 3) v *= 0.58; else if (py < 6) v += 14; else if (py > PH - 4) v *= 0.62; else if (py > PH - 8) v += 10;
        // butt joint (one per plank, different x)
        const jx = (pl * 197 + 90) % S;
        let dx = Math.abs(x - jx); if (dx > S / 2) dx = S - dx;
        if (dx < 2) v *= 0.6;
        // knots
        for (let k = 0; k < knots.length; k++) {
          const kn = knots[k]; const kx = kn[0], ky = (kn[1] + pl * PH) % S;
          const ddx = (x - kx) / 16, ddy = (y - ky) / 6;
          const dd = Math.sqrt(ddx * ddx + ddy * ddy);
          if (dd < 1.6) v -= (1 - Math.min(1, dd / 1.6)) * 62 * (0.6 + 0.4 * Math.sin(dd * 22));
        }
        return v;
      };
      const map = h3PaintPixels(S, function (x, y) { const v = woodVal(x, y); return [v * 1.02, v, v * 0.95]; });
      const bump = h3PaintPixels(256, function (x, y) {
        const X = x * 2, Y = y * 2; const pl = Math.floor(Y / PH), py = Y - pl * PH;
        let v = 128 + (h3Fbm(X * 0.02, Y * 0.12, 3, 19) - 0.5) * 70;
        if (py < 4) v = 42; else if (py < 9) v = 205; else if (py > PH - 5) v = 48; else if (py > PH - 10) v = 190;
        return [v, v, v];
      });
      const rough = h3PaintPixels(128, function (x, y) {
        const v = 150 + (h3Fbm(x * 0.05, y * 0.16, 3, 31) - 0.5) * 70;
        return [v, v, v];
      });
      H3TEX.wood = { map: h3CanvasTex(map, true), bumpMap: h3CanvasTex(bump, false), roughnessMap: h3CanvasTex(rough, false) };
    })();

    /* ---- 2. CARPET — plush woven velvet ---- */
    (function () {
      const S = 256;
      const weaveVal = function (x, y) {
        const u = x & 3, v = y & 3;
        const over = ((u < 2) === (v < 2)) ? 13 : -13;
        const fuzzy = (h3Hash2(x, y, 23) - 0.5) * 22;
        const pile = (h3Fbm(x * 0.05, y * 0.05, 3, 5) - 0.5) * 20;
        // damask-ish diamond motif
        const mx = ((x + 32) % 64) - 32, my = ((y + 32) % 64) - 32;
        const dia = Math.abs(mx) + Math.abs(my);
        const motif = (dia < 17 && dia > 12) ? 14 : (dia < 5 ? 10 : 0);
        return 228 + over + fuzzy + pile + motif;
      };
      const map = h3PaintPixels(S, function (x, y) { const v = weaveVal(x, y); return [v, v * 0.985, v * 0.97]; });
      const bump = h3PaintPixels(S, function (x, y) {
        const u = x & 3, v = y & 3; let w = ((u < 2) === (v < 2)) ? 190 : 70;
        w += (h3Hash2(x, y, 9) - 0.5) * 50;
        return [w, w, w];
      });
      const rough = h3PaintPixels(128, function (x, y) { const v = 230 + (h3Hash2(x, y, 41) - 0.5) * 20; return [v, v, v]; });
      H3TEX.carpet = { map: h3CanvasTex(map, true), bumpMap: h3CanvasTex(bump, false), roughnessMap: h3CanvasTex(rough, false) };
    })();

    /* ---- 3. CARRARA MARBLE — soft grey veins, glossy polish ---- */
    (function () {
      const S = 512;
      const veinAt = function (x, y) {
        const n = h3Fbm(x * 0.006, y * 0.006, 4, 31);
        const t1 = Math.abs(h3Fbm(x * 0.012 + n * 2.6, y * 0.012 + n * 2.6, 4, 47) - 0.5);
        const t2 = Math.abs(h3Fbm(x * 0.024, y * 0.024, 3, 83) - 0.5);
        return { n: n, v1: Math.max(0, 1 - t1 * 12), v2: Math.max(0, 1 - t2 * 24) };
      };
      const map = h3PaintPixels(S, function (x, y) {
        const t = veinAt(x, y);
        const base = 242 + (t.n - 0.5) * 10;
        const v = base - t.v1 * 66 - t.v2 * 22;
        return [v + 2, v, v - 5];
      });
      const bump = h3PaintPixels(128, function (x, y) { const t = veinAt(x * 4, y * 4); const v = 150 - t.v1 * 40; return [v, v, v]; });
      const rough = h3PaintPixels(128, function (x, y) {
        const t = veinAt(x * 4, y * 4); const v = 62 + t.v1 * 100 + (h3Fbm(x * 0.08, y * 0.08, 3, 61) - 0.5) * 34;
        return [v, v, v];
      });
      H3TEX.marble = { map: h3CanvasTex(map, true), bumpMap: h3CanvasTex(bump, false), roughnessMap: h3CanvasTex(rough, false) };
    })();

    /* ---- 4. GLAZED CERAMIC TILES — 4×4 grid, grout ---- */
    (function () {
      const S = 256, T = 64;
      const tileVal = function (x, y) {
        const tx = x % T, ty = y % T;
        const id = Math.floor(x / T) + Math.floor(y / T) * 4;
        const base = 232 + (h3Hash2(id, 2, 3) - 0.5) * 14 + (h3Fbm(x * 0.09, y * 0.09, 3, id) - 0.5) * 8;
        if (tx < 3 || ty < 3) return 176 + (h3Hash2(x, y, 5) - 0.5) * 16;
        if (tx < 5 || ty < 5) return base + 16;
        if (tx > T - 4 || ty > T - 4) return base - 16;
        return base;
      };
      const map = h3PaintPixels(S, function (x, y) { const v = tileVal(x, y); return [v * 0.96, v, v * 1.02]; });
      const bump = h3PaintPixels(S, function (x, y) {
        const tx = x % T, ty = y % T;
        if (tx < 3 || ty < 3) return [40, 40, 40];
        let v = 190 + (tx < 6 || ty < 6 ? 22 : 0) - (tx > T - 4 || ty > T - 4 ? 30 : 0);
        return [v, v, v];
      });
      const rough = h3PaintPixels(S, function (x, y) {
        const tx = x % T, ty = y % T;
        const v = (tx < 3 || ty < 3) ? 228 : 42 + h3Hash2(x, y, 15) * 20;
        return [v, v, v];
      });
      H3TEX.tile = { map: h3CanvasTex(map, true), bumpMap: h3CanvasTex(bump, false), roughnessMap: h3CanvasTex(rough, false) };
    })();

    /* ---- 5. LUSH MEADOW GRASS — blades, clovers, tiny flowers ---- */
    (function () {
      const S = 512;
      const mapCv = h3PaintPixels(S, function (x, y) {
        const n = h3Fbm(x * 0.013, y * 0.013, 4, 21);
        const p = h3Fbm(x * 0.03, y * 0.03, 3, 77);
        const h = h3Hash2(x, y, 13) - 0.5;
        return [112 + n * 46 + h * 16, 172 + p * 44 + h * 22, 88 + n * 32 + h * 10];
      });
      const c = mapCv.getContext('2d');
      // grass blades
      let sd = 9871;
      const rnd = function () { sd = (Math.imul(sd, 1664525) + 1013904223) | 0; return ((sd >>> 0) / 4294967296); };
      for (let i = 0; i < 1500; i++) {
        const x = rnd() * S, y = rnd() * S, len = 4 + rnd() * 8, lean = (rnd() - 0.5) * 6;
        c.strokeStyle = rnd() > 0.45 ? 'rgba(170,214,120,0.55)' : 'rgba(74,128,66,0.45)';
        c.lineWidth = 1 + rnd() * 0.8;
        c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + lean * 0.4, y - len * 0.6, x + lean, y - len); c.stroke();
      }
      // clovers
      for (let i = 0; i < 46; i++) {
        const x = rnd() * S, y = rnd() * S, r = 2.4 + rnd() * 1.6;
        c.fillStyle = 'rgba(84,150,84,0.75)';
        for (let k = 0; k < 3; k++) { const a = k * Math.PI * 2 / 3 + 0.3; c.beginPath(); c.arc(x + Math.cos(a) * r, y + Math.sin(a) * r, r * 0.92, 0, Math.PI * 2); c.fill(); }
      }
      // tiny flowers
      const fcol = ['#fffdf2', '#ffe680', '#ffc5d9', '#e3d3ff', '#fff3b0'];
      for (let i = 0; i < 22; i++) {
        const x = rnd() * S, y = rnd() * S, r = 2.0 + rnd() * 1.6;
        c.fillStyle = fcol[Math.floor(rnd() * fcol.length)];
        for (let k = 0; k < 5; k++) { const a = k * Math.PI * 2 / 5; c.beginPath(); c.arc(x + Math.cos(a) * r, y + Math.sin(a) * r, r * 0.72, 0, Math.PI * 2); c.fill(); }
        c.fillStyle = '#f2b23a'; c.beginPath(); c.arc(x, y, r * 0.5, 0, Math.PI * 2); c.fill();
      }
      const bumpCv = h3PaintPixels(S, function (x, y) {
        const v = 110 + (h3Fbm(x * 0.08, y * 0.08, 3, 4) - 0.5) * 120 + (h3Hash2(x, y, 3) - 0.5) * 40;
        return [v, v, v];
      });
      H3TEX.grass = { map: h3CanvasTex(mapCv, true), bumpMap: h3CanvasTex(bumpCv, false) };
      // shared outer-meadow variant (repeat 70×70) — created once, never cloned per object
      (function () {
        const g2 = new THREE.CanvasTexture(mapCv);
        g2.wrapS = THREE.RepeatWrapping; g2.wrapT = THREE.RepeatWrapping;
        g2.colorSpace = THREE.SRGBColorSpace; g2.anisotropy = h3Aniso;
        g2.repeat.set(70, 70); g2.needsUpdate = true;
        H3TEX.grassOut = { map: g2 };
      })();
    })();

    /* ---- 6. COBBLESTONE ROAD ---- */
    (function () {
      const S = 512, N = 6, C = S / N;
      const mapCv = h3NewCanvas(S, S); const c = mapCv.getContext('2d');
      const bumpCv = h3NewCanvas(S, S); const b = bumpCv.getContext('2d');
      c.fillStyle = '#a9a294'; c.fillRect(0, 0, S, S);
      b.fillStyle = '#2a2a2a'; b.fillRect(0, 0, S, S);
      let sd = 4411;
      const rnd = function () { sd = (Math.imul(sd, 1664525) + 1013904223) | 0; return ((sd >>> 0) / 4294967296); };
      for (let gy = -1; gy <= N; gy++) for (let gx = -1; gx <= N; gx++) {
        const cx = (gx + 0.5) * C + (rnd() - 0.5) * 18, cy = (gy + 0.5) * C + (rnd() - 0.5) * 18;
        const w = C * (0.72 + rnd() * 0.16), h = C * (0.68 + rnd() * 0.16);
        const tone = 168 + Math.floor(rnd() * 40);
        const r = 14 + rnd() * 8;
        c.fillStyle = 'rgb(' + tone + ',' + (tone - 6) + ',' + (tone - 18) + ')';
        c.beginPath(); c.roundRect(cx - w / 2, cy - h / 2, w, h, r); c.fill();
        c.strokeStyle = 'rgba(60,52,40,0.42)'; c.lineWidth = 2.5; c.stroke();
        c.fillStyle = 'rgba(255,250,238,0.20)';
        c.beginPath(); c.roundRect(cx - w / 2 + 5, cy - h / 2 + 4, w - 10, h * 0.26, r * 0.7); c.fill();
        // moss specks
        for (let k = 0; k < 5; k++) if (rnd() < 0.5) {
          c.fillStyle = 'rgba(116,146,86,0.42)';
          c.beginPath(); c.arc(cx - w / 2 + rnd() * w, cy - h / 2 + rnd() * h, 2 + rnd() * 3, 0, Math.PI * 2); c.fill();
        }
        const bt = 120 + Math.floor(rnd() * 70);
        b.fillStyle = 'rgb(' + bt + ',' + bt + ',' + bt + ')';
        b.beginPath(); b.roundRect(cx - w / 2, cy - h / 2, w, h, r); b.fill();
      }
      const bumpCv2 = h3PaintPixels(256, function (x, y) { return [128, 128, 128]; });
      H3TEX.road = { map: h3CanvasTex(mapCv, true), bumpMap: h3CanvasTex(bumpCv, false) };
      void bumpCv2;
    })();

    /* ---- 7. WARM STUCCO PLASTER ---- */
    (function () {
      const S = 256;
      const map = h3PaintPixels(S, function (x, y) {
        const n = h3Fbm(x * 0.035, y * 0.035, 4, 9);
        const trowel = Math.sin(y * 0.045 + n * 7) * 3;
        const v = 240 + (n - 0.5) * 16 + trowel + (h3Hash2(x, y, 22) - 0.5) * 5;
        return [v + 2, v, v - 4];
      });
      const bump = h3PaintPixels(S, function (x, y) {
        const v = 128 + (h3Fbm(x * 0.11, y * 0.11, 3, 77) - 0.5) * 90 + (h3Hash2(x, y, 5) - 0.5) * 24;
        return [v, v, v];
      });
      H3TEX.plaster = { map: h3CanvasTex(map, true), bumpMap: h3CanvasTex(bump, false) };
    })();

    /* ---- 8. SLATTED CEDAR (sauna / hinoki) ---- */
    (function () {
      const S = 256, SL = 6, SW = S / SL;
      const map = h3PaintPixels(S, function (x, y) {
        const sl = Math.floor(x / SW), sx = x - sl * SW;
        const grain = h3Fbm((x + sl * 31) * 0.18, y * 0.02, 4, 15 + sl);
        let v = 218 + (h3Hash2(sl, 1, 4) - 0.5) * 20 + (grain - 0.5) * 50;
        if (sx < 3) v *= 0.52; else if (sx < 5) v += 12; else if (sx > SW - 4) v *= 0.6;
        return [v * 1.03, v * 0.99, v * 0.92];
      });
      const bump = h3PaintPixels(S, function (x, y) {
        const sx = x % SW; let v = 170 + (h3Fbm(x * 0.2, y * 0.03, 3, 15) - 0.5) * 50;
        if (sx < 4) v = 34; else if (sx < 7) v = 210;
        return [v, v, v];
      });
      H3TEX.cedar = { map: h3CanvasTex(map, true), bumpMap: h3CanvasTex(bump, false) };
    })();

    /* ---- 9. BRUSHED BRASS ---- */
    (function () {
      const S = 128;
      const map = h3PaintPixels(S, function (x, y) {
        const streak = h3Fbm(x * 0.01, y * 0.42, 3, 3) - 0.5;
        const v = 226 + streak * 34 + (h3Hash2(0, y, 8) - 0.5) * 16;
        return [v, v, v];
      });
      const rough = h3PaintPixels(S, function (x, y) {
        const v = 84 + (h3Fbm(x * 0.02, y * 0.5, 3, 3) - 0.5) * 70;
        return [v, v, v];
      });
      H3TEX.brass = { map: h3CanvasTex(map, true), roughnessMap: h3CanvasTex(rough, false) };
    })();

    /* ---- 10. WOVEN LINEN / VELVET FABRIC (neutral, tinted) ---- */
    (function () {
      const S = 128;
      const map = h3PaintPixels(S, function (x, y) {
        const u = x & 3, v = y & 3;
        const over = ((u < 2) === (v < 2)) ? 10 : -10;
        const v2 = 234 + over + (h3Hash2(x, y, 3) - 0.5) * 16 + (h3Fbm(x * 0.07, y * 0.07, 2, 5) - 0.5) * 14;
        return [v2, v2, v2];
      });
      const bump = h3PaintPixels(S, function (x, y) {
        const u = x & 3, v = y & 3; const w = ((u < 2) === (v < 2)) ? 188 : 74;
        return [w, w, w];
      });
      H3TEX.fabric = { map: h3CanvasTex(map, true), bumpMap: h3CanvasTex(bump, false) };
    })();

    /* ---- 11. SHIMMERING WATER CAUSTICS ---- */
    (function () {
      const S = 256;
      const map = h3PaintPixels(S, function (x, y) {
        const n1 = h3Fbm(x * 0.022, y * 0.022, 4, 5);
        const t = Math.abs(h3Fbm(x * 0.03 + n1 * 3.4, y * 0.03 + n1 * 3.4, 4, 19) - 0.5);
        const caus = 1 - Math.min(1, t * 15);
        const v = 150 + caus * 92;
        return [120 + caus * 110, 215 + caus * 38, 232 + caus * 20];
      });
      const bump = h3PaintPixels(S, function (x, y) {
        const n1 = h3Fbm(x * 0.03, y * 0.03, 4, 5);
        const t = Math.abs(h3Fbm(x * 0.04 + n1 * 3.4, y * 0.04 + n1 * 3.4, 4, 19) - 0.5);
        const v = 60 + (1 - Math.min(1, t * 15)) * 170;
        return [v, v, v];
      });
      H3TEX.water = { map: h3CanvasTex(map, true), bumpMap: h3CanvasTex(bump, false) };
    })();

    /* ---- 12. SOFT CONTACT SHADOW BLOB ---- */
    (function () {
      const cv = h3NewCanvas(128, 128); const c = cv.getContext('2d');
      const g = c.createRadialGradient(64, 64, 8, 64, 64, 62);
      g.addColorStop(0, 'rgba(26,18,12,0.52)');
      g.addColorStop(0.55, 'rgba(26,18,12,0.26)');
      g.addColorStop(1, 'rgba(26,18,12,0)');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      const t = new THREE.CanvasTexture(cv);
      t.colorSpace = THREE.SRGBColorSpace;
      H3TEX.blob = { map: t };
    })();

    /* ---- 13. TV / KIOSK SCREEN ---- */
    (function () {
      const cv = h3NewCanvas(128, 128); const c = cv.getContext('2d');
      const g = c.createLinearGradient(0, 0, 128, 128);
      g.addColorStop(0, '#7fc4ff'); g.addColorStop(0.55, '#4d7fd0'); g.addColorStop(1, '#7a4fc0');
      c.fillStyle = g; c.fillRect(0, 0, 128, 128);
      c.fillStyle = 'rgba(255,255,255,0.85)';
      c.beginPath(); c.arc(92, 34, 14, 0, Math.PI * 2); c.fill();
      c.fillStyle = 'rgba(255,255,255,0.35)';
      c.beginPath(); c.moveTo(0, 128); c.lineTo(46, 66); c.lineTo(82, 104); c.lineTo(108, 78); c.lineTo(128, 128); c.fill();
      c.fillStyle = 'rgba(255,255,255,0.75)';
      c.fillRect(12, 16, 46, 8); c.fillRect(12, 30, 30, 6);
      H3TEX.screen = { map: h3CanvasTex(cv, true) };
    })();

    /* ---- 14. HOTEL ENTRANCE SIGN ---- */
    (function () {
      const cv = h3NewCanvas(512, 160); const c = cv.getContext('2d');
      c.fillStyle = '#c79b63'; c.fillRect(0, 0, 512, 160);
      c.strokeStyle = '#8a6238'; c.lineWidth = 10; c.strokeRect(6, 6, 500, 148);
      c.strokeStyle = 'rgba(255,240,214,0.55)'; c.lineWidth = 3; c.strokeRect(16, 16, 480, 128);
      c.fillStyle = '#fff8e8';
      c.font = 'bold 58px Jua, Pretendard, sans-serif';
      c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText('몽글몽글 호텔', 256, 82);
      c.fillStyle = 'rgba(110,74,36,0.55)'; c.font = 'bold 22px Pretendard, sans-serif';
      c.fillText('★ MONGLE MONGLE HOTEL ★', 256, 132);
      const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = h3Aniso;
      H3TEX.sign = { map: t };
    })();

    /* ---- 15. ZONE RUG INLAY (soft woven circle) ---- */
    (function () {
      const cv = h3NewCanvas(128, 128); const c = cv.getContext('2d');
      c.clearRect(0, 0, 128, 128);
      c.strokeStyle = 'rgba(255,255,255,0.9)'; c.lineWidth = 6;
      c.beginPath(); c.arc(64, 64, 52, 0, Math.PI * 2); c.stroke();
      const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace;
      H3TEX.ring = { map: t };
    })();
  }

  /* ---------------- Materials ---------------- */
  function h3MatSpecToMat(spec, key) {
    const m = new THREE.MeshStandardMaterial({
      color: new THREE.Color(spec.color === undefined ? 0xffffff : spec.color),
      roughness: spec.roughness === undefined ? 0.8 : spec.roughness,
      metalness: spec.metalness === undefined ? 0 : spec.metalness
    });
    if (spec.tex && H3TEX[spec.tex]) {
      const tx = H3TEX[spec.tex];
      if (tx.map) m.map = tx.map;
      if (tx.bumpMap) { m.bumpMap = tx.bumpMap; m.bumpScale = spec.bumpScale === undefined ? 0.02 : spec.bumpScale; }
      if (tx.roughnessMap) m.roughnessMap = tx.roughnessMap;
    }
    if (spec.rough && H3TEX[spec.rough] && H3TEX[spec.rough].roughnessMap) m.roughnessMap = H3TEX[spec.rough].roughnessMap;
    if (spec.emissive !== undefined) { m.emissive = new THREE.Color(spec.emissive); m.emissiveIntensity = spec.emissiveIntensity === undefined ? 0.5 : spec.emissiveIntensity; }
    if (spec.transparent) { m.transparent = true; m.opacity = spec.opacity === undefined ? 0.5 : spec.opacity; m.depthWrite = spec.depthWrite !== false; }
    m.userData.glow = !!spec.glow;
    m.userData.baseEmissive = spec.emissiveIntensity === undefined ? 0 : spec.emissiveIntensity;
    m.name = key || '';
    return m;
  }
  function h3Mat(key) {
    if (H3_MATS[key]) return H3_MATS[key];
    let spec = H3_MAT[key];
    if (!spec) {
      // dynamic key: dyn:<tex>:<hex>:<rough>:<opts>
      const p = String(key).split(':');
      if (p[0] === 'dyn') {
        const col = parseInt(p[2], 16);
        spec = { color: isNaN(col) ? 0xffffff : col, roughness: p[3] ? parseFloat(p[3]) : 0.82, metalness: 0, tex: (p[1] && p[1] !== 'none') ? p[1] : null, bumpScale: 0.03 };
        if (p[4] === 'glow') { spec.emissive = spec.color; spec.emissiveIntensity = 0.8; spec.glow = true; }
      } else {
        spec = { color: 0xffffff, roughness: 0.8, metalness: 0 };
      }
    }
    const m = h3MatSpecToMat(spec, key);
    H3_MATS[key] = m;
    return m;
  }
  // Tinted material from a hex string (e.g. item def.color) — cached
  function h3Tint(hex, tex, rough, mul) {
    let h = String(hex || '#ffffff').replace('#', '');
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    if (mul !== undefined && mul !== 1) {
      let n = parseInt(h, 16); if (isNaN(n)) n = 0xffffff;
      const r = h3Clamp(Math.round(((n >> 16) & 255) * mul), 0, 255), g = h3Clamp(Math.round(((n >> 8) & 255) * mul), 0, 255), b = h3Clamp(Math.round((n & 255) * mul), 0, 255);
      h = ((1 << 24) + (r << 16) + (g << 8) + b).toString(16).slice(1);
    }
    return 'dyn:' + (tex || 'none') + ':' + h + ':' + (rough === undefined ? 0.84 : rough) + ':';
  }

  /* ---------------- Rounded geometry cache ---------------- */
  function h3r3(v) { return Math.round(v * 1000) / 1000; }
  function h3RBox(w, h, d, r) {
    r = r === undefined ? 0.025 : r;
    const key = 'rb|' + h3r3(w) + '|' + h3r3(h) + '|' + h3r3(d) + '|' + h3r3(r);
    if (H3_GEO_CACHE[key]) return H3_GEO_CACHE[key];
    const rr = Math.min(r, w / 2 - 0.0005, h / 2 - 0.0005, d / 2 - 0.0005);
    let geo;
    if (rr <= 0.0025) {
      geo = new THREE.BoxGeometry(w, h, d);
    } else {
      const W = Math.max(0.001, w - 2 * rr), H = Math.max(0.001, h - 2 * rr);
      const cr = Math.max(0.0005, Math.min(rr * 0.98, W / 2 - 0.0005, H / 2 - 0.0005));
      const sh = new THREE.Shape();
      sh.moveTo(-W / 2 + cr, -H / 2);
      sh.lineTo(W / 2 - cr, -H / 2); sh.quadraticCurveTo(W / 2, -H / 2, W / 2, -H / 2 + cr);
      sh.lineTo(W / 2, H / 2 - cr); sh.quadraticCurveTo(W / 2, H / 2, W / 2 - cr, H / 2);
      sh.lineTo(-W / 2 + cr, H / 2); sh.quadraticCurveTo(-W / 2, H / 2, -W / 2, H / 2 - cr);
      sh.lineTo(-W / 2, -H / 2 + cr); sh.quadraticCurveTo(-W / 2, -H / 2, -W / 2 + cr, -H / 2);
      const depth = Math.max(0.0005, d - 2 * rr);
      geo = new THREE.ExtrudeGeometry(sh, { depth: depth, bevelEnabled: true, bevelThickness: rr, bevelSize: rr, bevelSegments: 2, curveSegments: 3, steps: 1 });
      geo.translate(0, 0, -(depth) / 2);
    }
    H3_GEO_CACHE[key] = geo;
    return geo;
  }
  function h3Cyl(rt, rb, h, seg) {
    const key = 'cy|' + h3r3(rt) + '|' + h3r3(rb) + '|' + h3r3(h) + '|' + (seg || 12);
    if (H3_GEO_CACHE[key]) return H3_GEO_CACHE[key];
    const g = new THREE.CylinderGeometry(rt, rb, h, seg || 12, 1);
    H3_GEO_CACHE[key] = g; return g;
  }
  function h3Sph(r, ws, hs) {
    const key = 'sp|' + h3r3(r) + '|' + (ws || 12) + '|' + (hs || 9);
    if (H3_GEO_CACHE[key]) return H3_GEO_CACHE[key];
    const g = new THREE.SphereGeometry(r, ws || 12, hs || 9);
    H3_GEO_CACHE[key] = g; return g;
  }
  function h3Cap(r, len, seg) {
    const key = 'cp|' + h3r3(r) + '|' + h3r3(len) + '|' + (seg || 8);
    if (H3_GEO_CACHE[key]) return H3_GEO_CACHE[key];
    const g = new THREE.CapsuleGeometry(r, len, 4, seg || 8);
    H3_GEO_CACHE[key] = g; return g;
  }
  function h3Tor(R, r, arc, rs, ts) {
    const key = 'to|' + h3r3(R) + '|' + h3r3(r) + '|' + h3r3(arc === undefined ? Math.PI * 2 : arc) + '|' + (rs || 8) + '|' + (ts || 16);
    if (H3_GEO_CACHE[key]) return H3_GEO_CACHE[key];
    const g = new THREE.TorusGeometry(R, r, rs || 8, ts || 16, arc === undefined ? Math.PI * 2 : arc);
    H3_GEO_CACHE[key] = g; return g;
  }
  function h3Cone(r, h, seg) {
    const key = 'cn|' + h3r3(r) + '|' + h3r3(h) + '|' + (seg || 10);
    if (H3_GEO_CACHE[key]) return H3_GEO_CACHE[key];
    const g = new THREE.ConeGeometry(r, h, seg || 10, 1);
    H3_GEO_CACHE[key] = g; return g;
  }
  function h3Lathe(pts, seg) {
    let key = 'la|' + (seg || 12) + '|';
    for (let i = 0; i < pts.length; i++) key += h3r3(pts[i][0]) + ',' + h3r3(pts[i][1]) + ';';
    if (H3_GEO_CACHE[key]) return H3_GEO_CACHE[key];
    const v = [];
    for (let i = 0; i < pts.length; i++) v.push(new THREE.Vector2(Math.max(0.0001, pts[i][0]), pts[i][1]));
    const g = new THREE.LatheGeometry(v, seg || 12);
    H3_GEO_CACHE[key] = g; return g;
  }
  function h3Plane(w, d) {
    const key = 'pl|' + h3r3(w) + '|' + h3r3(d);
    if (H3_GEO_CACHE[key]) return H3_GEO_CACHE[key];
    const g = new THREE.PlaneGeometry(w, d, 1, 1); g.rotateX(-Math.PI / 2);
    H3_GEO_CACHE[key] = g; return g;
  }
  function h3Tube(pts, rad, seg) {
    const key = 'tb|' + h3r3(rad) + '|' + (seg || 8) + '|' + pts.map(function (p) { return h3r3(p[0]) + ',' + h3r3(p[1]) + ',' + h3r3(p[2]); }).join(';');
    if (H3_GEO_CACHE[key]) return H3_GEO_CACHE[key];
    const vs = []; for (let i = 0; i < pts.length; i++) vs.push(new THREE.Vector3(pts[i][0], pts[i][1], pts[i][2]));
    const curve = new THREE.CatmullRomCurve3(vs);
    const g = new THREE.TubeGeometry(curve, Math.max(6, pts.length * 4), rad, seg || 6, false);
    H3_GEO_CACHE[key] = g; return g;
  }

  /* ---------------- merge (non-indexed, position/normal/uv) ---------------- */
  function h3GeoNI(geo) {
    if (geo.__ni) return geo.__ni;
    const g = geo.index ? geo.toNonIndexed() : geo;
    geo.__ni = g;
    return g;
  }
  function h3Merge(list, withColor) {
    let total = 0; const parts = [];
    for (let i = 0; i < list.length; i++) {
      const it = list[i]; const g = h3GeoNI(it.geo); const pos = g.attributes.position;
      total += pos.count;
      parts.push({ g: g, m: it.m, color: it.color, count: pos.count });
    }
    const posArr = new Float32Array(total * 3), norArr = new Float32Array(total * 3), uvArr = new Float32Array(total * 2);
    const colArr = withColor ? new Float32Array(total * 3) : null;
    let o = 0; const nm = new THREE.Matrix3();
    for (let i = 0; i < parts.length; i++) {
      const p = parts[i], g = p.g, e = p.m.elements;
      const pa = g.attributes.position.array;
      const na = g.attributes.normal ? g.attributes.normal.array : null;
      const ua = g.attributes.uv ? g.attributes.uv.array : null;
      nm.getNormalMatrix(p.m); const ne = nm.elements;
      for (let k = 0; k < p.count; k++) {
        const x = pa[k * 3], y = pa[k * 3 + 1], z = pa[k * 3 + 2];
        posArr[o * 3] = e[0] * x + e[4] * y + e[8] * z + e[12];
        posArr[o * 3 + 1] = e[1] * x + e[5] * y + e[9] * z + e[13];
        posArr[o * 3 + 2] = e[2] * x + e[6] * y + e[10] * z + e[14];
        if (na) {
          const nx = na[k * 3], ny = na[k * 3 + 1], nz = na[k * 3 + 2];
          let tx = ne[0] * nx + ne[3] * ny + ne[6] * nz, ty = ne[1] * nx + ne[4] * ny + ne[7] * nz, tz = ne[2] * nx + ne[5] * ny + ne[8] * nz;
          const l = Math.sqrt(tx * tx + ty * ty + tz * tz) || 1;
          norArr[o * 3] = tx / l; norArr[o * 3 + 1] = ty / l; norArr[o * 3 + 2] = tz / l;
        } else { norArr[o * 3 + 1] = 1; }
        if (ua) { uvArr[o * 2] = ua[k * 2]; uvArr[o * 2 + 1] = ua[k * 2 + 1]; }
        if (withColor) { const c = p.color; colArr[o * 3] = c[0]; colArr[o * 3 + 1] = c[1]; colArr[o * 3 + 2] = c[2]; }
        o++;
      }
    }
    const out = new THREE.BufferGeometry();
    out.setAttribute('position', new THREE.BufferAttribute(posArr, 3));
    out.setAttribute('normal', new THREE.BufferAttribute(norArr, 3));
    out.setAttribute('uv', new THREE.BufferAttribute(uvArr, 2));
    if (withColor) out.setAttribute('color', new THREE.BufferAttribute(colArr, 3));
    out.computeBoundingSphere();
    out.computeBoundingBox();
    return out;
  }

  /* ---------------- Model Builder (MB) ---------------- */
  function H3MB() { this.b = {}; this.anims = []; this.lights = []; this.bbox = { w: 0, h: 0, d: 0 }; }
  H3MB.prototype.push = function (geo, mat, x, y, z, rx, ry, rz, sx, sy, sz) {
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(rx || 0, ry || 0, rz || 0, 'YXZ'));
    const m = new THREE.Matrix4().compose(new THREE.Vector3(x || 0, y || 0, z || 0), q, new THREE.Vector3(sx === undefined ? 1 : sx, sy === undefined ? 1 : sy, sz === undefined ? 1 : sz));
    (this.b[mat] = this.b[mat] || []).push({ geo: geo, m: m });
    return this;
  };
  H3MB.prototype.box = function (mat, w, h, d, r, x, y, z, rx, ry, rz) {
    return this.push(h3RBox(w, h, d, r === undefined ? 0.025 : r), mat, x, y, z, rx, ry, rz);
  };
  H3MB.prototype.cyl = function (mat, rt, rb, h, x, y, z, rx, ry, rz, seg) {
    return this.push(h3Cyl(rt, rb, h, seg || 12), mat, x, y, z, rx, ry, rz);
  };
  H3MB.prototype.sph = function (mat, r, x, y, z, sx, sy, sz) {
    return this.push(h3Sph(r, 12, 9), mat, x, y, z, 0, 0, 0, sx === undefined ? 1 : sx, sy === undefined ? 1 : sy, sz === undefined ? 1 : sz);
  };
  H3MB.prototype.cap = function (mat, r, len, x, y, z, rx, ry, rz, sx, sy, sz) {
    return this.push(h3Cap(r, len, 8), mat, x, y, z, rx, ry, rz, sx, sy, sz);
  };
  H3MB.prototype.tor = function (mat, R, r, x, y, z, rx, ry, rz, arc) {
    return this.push(h3Tor(R, r, arc, 8, 16), mat, x, y, z, rx, ry, rz);
  };
  H3MB.prototype.cone = function (mat, r, h, x, y, z, rx, ry, rz) {
    return this.push(h3Cone(r, h, 10), mat, x, y, z, rx, ry, rz);
  };
  H3MB.prototype.lathe = function (mat, pts, seg, x, y, z, sx, sy, sz, ry) {
    return this.push(h3Lathe(pts, seg || 12), mat, x, y, z, 0, ry || 0, 0, sx === undefined ? 1 : sx, sy === undefined ? 1 : sy, sz === undefined ? 1 : sz);
  };
  H3MB.prototype.plane = function (mat, w, d, x, y, z, ry) {
    return this.push(h3Plane(w, d), mat, x, y, z, 0, ry || 0, 0);
  };
  H3MB.prototype.tube = function (mat, pts, rad, x, y, z, seg) {
    return this.push(h3Tube(pts, rad, seg || 6), mat, x, y, z);
  };
  H3MB.prototype.steam = function (x, y, z, n, spread, scl) {
    this.anims.push({ kind: 'steam', x: x, y: y, z: z, n: n || 3, spread: spread === undefined ? 0.08 : spread, scl: scl || 1 });
    return this;
  };
  H3MB.prototype.flicker = function (x, y, z, scl) {
    this.anims.push({ kind: 'flicker', x: x, y: y, z: z, scl: scl || 1 });
    return this;
  };
  H3MB.prototype.spin = function (x, y, z, scl) {
    this.anims.push({ kind: 'spin', x: x, y: y, z: z, scl: scl || 1 });
    return this;
  };
  H3MB.prototype.sway = function (y, amp) {
    this.anims.push({ kind: 'sway', amp: amp === undefined ? 0.05 : amp, y: y || 0 });
    return this;
  };
  H3MB.prototype.light = function (x, y, z, colorHex, intensity, dist) {
    this.lights.push({ x: x, y: y, z: z, color: colorHex, intensity: intensity === undefined ? 1.2 : intensity, dist: dist || 4.2 });
    return this;
  };
  H3MB.prototype.compile = function () {
    const out = [];
    for (const k in this.b) out.push({ matKey: k, geometry: h3Merge(this.b[k], false) });
    return { buckets: out, anims: this.anims, lights: this.lights };
  };
