
  /* ==================================================================
   * M2 · 3D ITEM BUILDERS A — BEDS (30) + ROOM PROPS (30)
   * Local space: origin = center of rot-0 footprint, +x right, +z front/south.
   * ================================================================== */
  function h3Pillow(B, mat, x, y, z, pw, ph, pd, ry) {
    B.push(h3RBox(pw, ph, pd, Math.min(ph * 0.48, 0.055)), mat, x, y, z, 0, ry || 0, 0);
  }
  function h3Legs4(B, mat, bw, bl, legH, th) {
    const t = th || 0.06;
    const xx = bw / 2 - 0.03, zz = bl / 2 - 0.03;
    B.box(mat, t, legH, t, 0.02, -xx, legH / 2, -zz);
    B.box(mat, t, legH, t, 0.02, xx, legH / 2, -zz);
    B.box(mat, t, legH, t, 0.02, -xx, legH / 2, zz);
    B.box(mat, t, legH, t, 0.02, xx, legH / 2, zz);
  }
  function h3Book(B, x, y, z, ry, cover, w, h, d) {
    w = w || 0.14; h = h || 0.035; d = d || 0.1;
    B.box(cover, w, h, d, 0.008, x, y, z, 0, ry || 0, 0);
    B.box('fabricWhite', w * 0.86, h * 0.62, d * 0.9, 0.004, x, y, z + 0.002, 0, ry || 0, 0);
  }
  function h3BookStack(B, x, y, z, n, seed) {
    const cols = ['rugRose', 'rugBlue', 'rugSage', 'rugGold', 'rugPlum'];
    for (let i = 0; i < n; i++) {
      B.box(cols[(seed + i) % cols.length], 0.16 - i * 0.012, 0.03, 0.11, 0.008, x + (i % 2 ? 0.01 : -0.006), y + i * 0.032, z, 0, (i - 1) * 0.22, 0);
    }
  }
  function h3Bottle(B, x, y, z, mat, h, r) {
    h = h || 0.16; r = r || 0.028;
    B.cyl(mat, r, r * 0.92, h, x, y + h / 2, z, 0, 0, 0, 8);
    B.cyl(mat, r * 0.4, r * 0.62, h * 0.34, x, y + h + h * 0.16, z, 0, 0, 0, 8);
    B.cyl('woodOak', r * 0.42, r * 0.42, 0.025, x, y + h + h * 0.35, z, 0, 0, 0, 8);
  }
  function h3Plant(B, x, y, z, s, potMat, leafMat) {
    s = s || 1;
    const pm = potMat || 'terracotta';
    const lm = leafMat || 'leaf';
    B.lathe(pm, [[0.05 * s, 0], [0.11 * s, 0.005 * s], [0.15 * s, 0.12 * s], [0.14 * s, 0.17 * s], [0.1 * s, 0.185 * s], [0.095 * s, 0.16 * s]], 10, x, y, z);
    B.sph('soil', 0.095 * s, x, y + 0.16 * s, z, 1, 0.32, 1);
    // stem + layered leaves
    B.cyl('leafDark', 0.012 * s, 0.018 * s, 0.22 * s, x, y + 0.28 * s, z, 0, 0, 0, 6);
    for (let i = 0; i < 7; i++) {
      const a = i * 0.9 + 0.4, rr = (0.11 + (i % 3) * 0.03) * s, hh = (0.28 + (i % 4) * 0.055) * s;
      B.sph(lm, 0.085 * s, x + Math.cos(a) * rr, y + hh, z + Math.sin(a) * rr, 1.35, 0.42, 0.8, 0, -a, 0.05 * ((i % 3) - 1));
    }
    B.sph(lm, 0.075 * s, x, y + 0.42 * s, z, 1.0, 0.75, 1.0);
  }
  function h3Candle(B, x, y, z, h) {
    h = h || 0.09;
    B.cyl('fabricCream', 0.035, 0.038, h, x, y + h / 2, z, 0, 0, 0, 10);
    B.sph('bulbWarm', 0.018, x, y + h + 0.015, z, 0.7, 1.3, 0.7);
    B.light(x, y + h + 0.1, z, 0xffc070, 0.7, 2.0);
  }
  function h3GlassCup(B, x, y, z, s, mat) {
    s = s || 1;
    B.cyl(mat || 'glass', 0.042 * s, 0.03 * s, 0.085 * s, x, y + 0.045 * s, z, 0, 0, 0, 10);
  }
  function h3Plate(B, x, y, z, r) {
    r = r || 0.09;
    B.cyl('ceramic', r, r * 0.86, 0.018, x, y + 0.01, z, 0, 0, 0, 14);
  }
  function h3HangerCloth(B, x, y, z, colMat, len) {
    // simple hanging garment shape
    len = len || 0.28;
    B.box(colMat, 0.16, len, 0.05, 0.035, x, y - len / 2, z);
    B.box(colMat, 0.07, 0.06, 0.05, 0.03, x - 0.1, y - len * 0.32, z, 0, 0, 0.5);
    B.box(colMat, 0.07, 0.06, 0.05, 0.03, x + 0.1, y - len * 0.32, z, 0, 0, -0.5);
  }
  function h3StandardBed(B, w, h, o) {
    o = o || {};
    const bw = w - 0.14, bl = h - 0.16;
    const legH = o.legH === undefined ? 0.08 : o.legH;
    const frame = o.frame || 'woodOak';
    const head = o.head || frame;
    const sheetM = o.sheet || 'fabricWhite';
    const duvet = o.duvet || 'fabricCream';
    const headH = o.headH === undefined ? 0.42 : o.headH;
    h3Legs4(B, frame, bw, bl, legH, 0.07);
    B.box(frame, bw, 0.12, bl, 0.045, 0, legH + 0.06, 0);
    B.box(head, bw + 0.03, headH, 0.09, 0.05, 0, legH + 0.1 + headH / 2, -bl / 2 - 0.015);
    if (o.headCap) B.box(o.headCap, bw + 0.06, 0.06, 0.12, 0.03, 0, legH + 0.12 + headH, -bl / 2 - 0.015);
    const mTop = legH + 0.12;
    B.box(sheetM, bw - 0.05, 0.14, bl - 0.1, 0.065, 0, mTop + 0.07, 0.01);
    const dTop = mTop + 0.14;
    const dLen = bl * (o.duvetLen || 0.64);
    const dZ = (bl / 2 - 0.07) - dLen / 2;
    B.box(duvet, bw - 0.02, 0.075, dLen, 0.036, 0, dTop + 0.028, dZ);
    if (o.fold) B.box(o.fold, bw - 0.0, 0.05, 0.13, 0.025, 0, dTop + 0.07, dZ - dLen / 2 + 0.055);
    if (o.throwM) B.box(o.throwM, bw - 0.01, 0.045, 0.2, 0.025, 0, dTop + 0.065, dZ + dLen / 2 - 0.12);
    const pn = o.pillows === undefined ? (w >= 2 ? 2 : 1) : o.pillows;
    for (let i = 0; i < pn; i++) {
      const px = pn === 1 ? 0 : (i === 0 ? -bw * 0.225 : bw * 0.225);
      h3Pillow(B, o.pillowM || sheetM, px, mTop + 0.22, -bl / 2 + 0.2, pn === 1 ? bw * 0.62 : bw * 0.4, 0.085, 0.27, pn === 1 ? 0 : (i === 0 ? -0.06 : 0.16));
    }
    if (o.nightstands) {
      for (let i = 0; i < 2; i++) {
        const nx = i === 0 ? -bw / 2 - 0.02 : bw / 2 + 0.02;
        B.box('woodOak', 0.26, 0.3, 0.3, 0.03, nx, 0.15, -bl / 2 + 0.18);
        B.box('woodOak', 0.28, 0.03, 0.32, 0.02, nx, 0.31, -bl / 2 + 0.18);
        B.sph('brass', 0.018, nx, 0.19, -bl / 2 + 0.335, 1, 1, 0.6);
        // mini mushroom lamp (Muse: 버섯 갓 + warm gold glow at night)
        B.cyl('fabricCream', 0.02, 0.055, 0.085, nx, 0.37, -bl / 2 + 0.18, 0, 0, 0, 8);
        B.push(h3Sph(0.09, 12, 9), 'shadeWarm', nx, 0.455, -bl / 2 + 0.18, 0, 0, 0, 1, 0.62, 1);
        B.sph('fabricCream', 0.022, nx, 0.51, -bl / 2 + 0.18, 1, 0.6, 1);
        B.light(nx, 0.5, -bl / 2 + 0.18, 0xffc070, 0.8, 2.6);
      }
    }
    return { bw: bw, bl: bl, legH: legH, mTop: mTop, dTop: dTop, dZ: dZ, dLen: dLen };
  }
  function h3Canopy(B, w, h, o) {
    o = o || {};
    const bw = w - 0.18, bl = h - 0.18;
    const postM = o.post || 'woodOak';
    const H = o.h || 1.02;
    const xs = [-bw / 2 + 0.02, bw / 2 - 0.02], zs = [-bl / 2 - 0.02, bl / 2 - 0.03];
    for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
      B.box(postM, 0.055, H, 0.055, 0.022, xs[i], H / 2, zs[j]);
      if (o.finial) B.sph(o.finial, 0.045, xs[i], H + 0.03, zs[j]);
    }
    B.box(postM, bw, 0.045, 0.05, 0.02, 0, H - 0.03, zs[0]);
    B.box(postM, bw, 0.045, 0.05, 0.02, 0, H - 0.03, zs[1]);
    B.box(postM, 0.05, 0.045, bl, 0.02, xs[0], H - 0.03, 0);
    B.box(postM, 0.05, 0.045, bl, 0.02, xs[1], H - 0.03, 0);
    if (o.drape) {
      for (let i = 0; i < 2; i++) {
        B.box('glassFabric', 0.035, H - 0.34, bl * 0.42, 0.02, xs[i] + (i === 0 ? 0.035 : -0.035), H - 0.38, -bl * 0.28);
        B.box('glassFabric', 0.035, 0.34, bl * 0.3, 0.02, xs[i] + (i === 0 ? 0.04 : -0.04), H - 0.25, -bl * 0.22);
      }
      B.box('glassFabric', bw * 0.78, 0.035, 0.03, 0.02, 0, H - 0.2, zs[0]);
    }
    if (o.topDrape) B.box('glassFabric', bw * 0.9, 0.03, bl * 0.5, 0.02, 0, H - 0.07, -bl * 0.12);
  }

  function h3BuildBed(id, def, B, w, h) {
    const n = parseInt(id.slice(4), 10);
    const duvet = h3Tint(def.color, 'fabric', 0.88, 0.9);
    const duvetL = h3Tint(def.color, 'fabric', 0.88, 1.08);
    const frameWood = (n === 8 || n === 21 && false) ? 'iron' : ((def.tier >= 4) ? 'woodWalnut' : (n % 2 ? 'woodOak' : 'woodLight'));
    const bw = w - 0.14, bl = h - 0.16;

    if (n === 1) { // 간이 매트
      B.box(duvet, 0.64, 0.075, 1.46, 0.035, 0, 0.045, 0.02);
      B.box('fabricWhite', 0.5, 0.06, 0.3, 0.028, 0, 0.1, -0.5);
      B.box(duvetL, 0.6, 0.05, 0.34, 0.025, 0, 0.105, 0.42);
      B.box('fabricCream', 0.64, 0.03, 0.2, 0.015, 0, 0.09, 0.2, 0, 0, 0.0);
      return;
    }
    if (n === 2) { // 접이식 간이침대
      const fm = 'iron';
      for (let i = 0; i < 2; i++) {
        const zz = i === 0 ? -0.52 : 0.52;
        B.box(fm, 0.04, 0.5, 0.04, 0.012, -0.26, 0.2, zz, 0.45, 0, 0);
        B.box(fm, 0.04, 0.5, 0.04, 0.012, -0.26, 0.2, zz, -0.45, 0, 0);
        B.box(fm, 0.04, 0.5, 0.04, 0.012, 0.26, 0.2, zz, 0.45, 0, 0);
        B.box(fm, 0.04, 0.5, 0.04, 0.012, 0.26, 0.2, zz, -0.45, 0, 0);
      }
      B.box(fm, 0.6, 0.035, 1.3, 0.02, 0, 0.32, 0);
      B.box(duvet, 0.56, 0.09, 1.24, 0.045, 0, 0.39, 0.0, -0.06, 0, 0);
      h3Pillow(B, 'fabricWhite', 0, 0.47, -0.44, 0.42, 0.07, 0.22);
      return;
    }
    if (n === 3 || n === 27) { // 해먹 침대 / 공중 해먹 스위트
      const pm = n === 27 ? 'brass' : 'woodOak';
      const postZ = n === 27 ? 0.92 : 0.82;
      B.cyl(pm, 0.035, 0.045, 0.78, -0.3, 0.39, -postZ, 0, 0, 0, 10);
      B.cyl(pm, 0.035, 0.045, 0.78, -0.3, 0.39, postZ, 0, 0, 0, 10);
      B.cyl(pm, 0.035, 0.045, 0.78, 0.3, 0.39, -postZ, 0, 0, 0, 10);
      B.cyl(pm, 0.035, 0.045, 0.78, 0.3, 0.39, postZ, 0, 0, 0, 10);
      B.box(pm, 0.7, 0.04, 0.08, 0.02, 0, 0.76, -postZ);
      B.box(pm, 0.7, 0.04, 0.08, 0.02, 0, 0.76, postZ);
      // sagging hammock: 5 segments
      for (let i = 0; i < 5; i++) {
        const t = (i - 2) / 2; // -1..1
        const zz = t * (postZ - 0.16);
        const yy = 0.66 - (1 - t * t) * 0.2;
        B.box(duvet, 0.6, 0.055, 0.36, 0.03, 0, yy, zz, t * 0.34, 0, 0);
        if (i % 2 === 0) B.box('fabricCream', 0.62, 0.03, 0.1, 0.015, 0, yy + 0.035, zz, t * 0.34, 0, 0);
      }
      h3Pillow(B, 'fabricWhite', 0, 0.56, -postZ + 0.34, 0.4, 0.07, 0.24);
      if (n === 27) {
        B.cyl('brass', 0.12, 0.16, 0.05, -0.3, 0.02, -postZ, 0, 0, 0, 12);
        B.cyl('brass', 0.12, 0.16, 0.05, 0.3, 0.02, postZ, 0, 0, 0, 12);
        B.box('brass', 0.62, 0.03, 0.05, 0.015, 0, 0.8, -postZ);
        B.cyl('brass', 0.012, 0.012, 0.3, -0.3, 0.86, -postZ, 0, 0, 0.5, 6);
        h3Pillow(B, duvetL, 0, 0.585, 0.25, 0.34, 0.06, 0.2);
      }
      return;
    }
    if (n === 4) { // 다락 벙커침대
      const pm = 'woodOak';
      for (let i = 0; i < 4; i++) {
        const xx = i < 2 ? -0.42 : 0.42, zz = (i % 2 === 0) ? -0.92 : 0.92;
        B.box(pm, 0.07, 1.12, 0.07, 0.025, xx, 0.56, zz);
      }
      B.box(pm, 0.9, 0.06, 1.88, 0.03, 0, 0.14, 0);   // lower frame
      B.box(pm, 0.9, 0.06, 1.88, 0.03, 0, 0.66, 0);   // upper frame
      B.box(duvet, 0.8, 0.12, 1.72, 0.055, 0, 0.23, 0);
      h3Pillow(B, 'fabricWhite', 0, 0.31, -0.62, 0.58, 0.075, 0.26);
      B.box('fabricCream', 0.8, 0.11, 1.72, 0.05, 0, 0.75, 0);
      h3Pillow(B, duvetL, 0, 0.83, -0.62, 0.58, 0.075, 0.26);
      // rail
      B.box(pm, 0.05, 0.05, 1.86, 0.02, -0.44, 0.86, 0);
      B.box(pm, 0.05, 0.3, 0.05, 0.02, -0.44, 0.76, -0.92);
      B.box(pm, 0.05, 0.3, 0.05, 0.02, -0.44, 0.76, 0.92);
      // ladder
      B.box(pm, 0.04, 0.82, 0.04, 0.015, 0.5, 0.42, 0.55);
      B.box(pm, 0.04, 0.82, 0.04, 0.015, 0.5, 0.42, 0.85);
      for (let s = 0; s < 3; s++) B.box(pm, 0.035, 0.035, 0.32, 0.012, 0.5, 0.2 + s * 0.24, 0.7);
      return;
    }
    if (n === 5) { // 캠핑 에어베드
      B.box(duvet, 0.72, 0.2, 1.66, 0.095, 0, 0.11, 0);
      for (let i = 0; i < 4; i++) B.cyl(duvetL, 0.02, 0.02, 0.7, 0, 0.205, -0.52 + i * 0.35, 0, 0, Math.PI / 2, 8);
      B.cyl('black', 0.035, 0.035, 0.05, 0.3, 0.14, 0.75, 0, 0, 0, 8);
      h3Pillow(B, 'fabricWhite', 0, 0.25, -0.55, 0.5, 0.09, 0.26);
      B.box('fabricCream', 0.7, 0.06, 0.3, 0.03, 0, 0.235, 0.42);
      return;
    }
    if (n === 6) { // 온돌 요 세트
      B.box('woodOak', 0.86, 0.045, 1.84, 0.02, 0, 0.025, 0);
      B.box('fabricWhite', 0.76, 0.13, 1.66, 0.06, 0, 0.115, 0);
      B.box(duvet, 0.78, 0.07, 1.02, 0.035, 0, 0.21, 0.3);
      B.box(duvetL, 0.74, 0.05, 0.2, 0.025, 0, 0.245, 0.74);
      B.cyl('fabricCream', 0.085, 0.085, 0.52, 0, 0.225, -0.62, 0, 0, Math.PI / 2, 12);
      return;
    }
    if (n === 10) { // 소파베드
      h3StandardBed(B, w, h, { frame: 'woodOak', duvet: duvet, head: 'woodOak', headH: 0.46, legH: 0.09, fold: duvetL });
      B.box(duvet, 0.84, 0.3, 0.14, 0.06, 0, 0.5, -0.76);
      h3Pillow(B, duvetL, -0.2, 0.52, -0.6, 0.34, 0.12, 0.3, 0.2);
      h3Pillow(B, 'fabricWhite', 0.2, 0.52, -0.6, 0.34, 0.12, 0.3, -0.2);
      B.box('woodOak', 0.08, 0.36, 1.7, 0.035, -0.42, 0.3, 0.02);
      B.box('woodOak', 0.08, 0.36, 1.7, 0.035, 0.42, 0.3, 0.02);
      return;
    }
    if (n === 11) { // 라탄 데이베드
      B.box('rattan', 0.86, 0.1, 1.72, 0.045, 0, 0.2, 0);
      h3Legs4(B, 'rattan', 0.8, 1.64, 0.15, 0.07);
      B.box(duvet, 0.8, 0.14, 1.6, 0.065, 0, 0.32, 0);
      B.tor('rattan', 0.42, 0.035, 0, 0.52, -0.78, 0, 0, 0, Math.PI);
      B.tor('rattan', 0.38, 0.022, 0, 0.52, -0.76, 0, 0, 0, Math.PI);
      B.cyl('rattan', 0.03, 0.03, 0.62, -0.42, 0.31, -0.78, 0, 0, 0, 8);
      B.cyl('rattan', 0.03, 0.03, 0.62, 0.42, 0.31, -0.78, 0, 0, 0, 8);
      h3Pillow(B, 'fabricWhite', -0.2, 0.44, -0.44, 0.36, 0.11, 0.3, 0.15);
      h3Pillow(B, 'fabricCream', 0.2, 0.44, -0.42, 0.34, 0.11, 0.3, -0.12);
      return;
    }
    if (n === 12) { // 구름 토퍼 침대
      B.box('white', 0.78, 0.14, 1.7, 0.07, 0, 0.1, 0);
      const puffs = [[-0.25, -0.55], [0.2, -0.42], [-0.2, -0.1], [0.24, 0.05], [-0.18, 0.36], [0.2, 0.55], [0, 0.72]];
      for (let i = 0; i < puffs.length; i++) B.sph(i % 2 ? 'fabricWhite' : duvetL, 0.23, puffs[i][0], 0.24 + (i % 3) * 0.015, puffs[i][1], 1.15, 0.62, 1.05);
      B.box(duvet, 0.66, 0.06, 0.8, 0.03, 0, 0.25, 0.28);
      h3Pillow(B, duvetL, 0, 0.38, -0.56, 0.5, 0.12, 0.26);
      h3Pillow(B, 'fabricWhite', -0.16, 0.37, -0.32, 0.26, 0.1, 0.2, 0.2);
      return;
    }
    if (n === 15 || n === 19 || n === 25) { // 캐노피 / 킹 캐노피 / 황실 천개
      const gold = n !== 15;
      const o = { frame: gold ? 'gold' : 'woodOak', head: gold ? 'gold' : 'woodLight', duvet: n === 25 ? 'rugPlum' : duvet, headH: gold ? 0.56 : 0.48, nightstands: w >= 2, fold: duvetL, pillows: 2, headCap: gold ? 'gold' : null };
      if (n === 25) o.duvet = 'dyn:fabric:8a2f4a:0.86:';
      if (n === 21) {}
      h3StandardBed(B, w, h, o);
      h3Canopy(B, w, h, { post: gold ? 'gold' : 'woodOak', h: n === 25 ? 1.12 : 1.02, drape: true, topDrape: true, finial: gold ? 'gold' : 'brass' });
      if (n === 25) {
        B.lathe('gold', [[0.02, 0.0], [0.46, 0.02], [0.5, 0.07], [0.3, 0.17], [0.05, 0.22], [0, 0.24]], 12, 0, 1.1, 0);
        B.cone('gold', 0.07, 0.14, 0, 1.42, 0);
        B.tor('gold', 0.2, 0.022, 0, 1.12, 0, Math.PI / 2, 0, 0);
        h3Pillow(B, 'rugGold', 0, 0.5, 0.36, 0.5, 0.1, 0.26);
      } else if (n === 19) {
        B.tor('gold', 0.22, 0.02, 0, 1.06, 0, Math.PI / 2, 0, 0);
      }
      return;
    }
    if (n === 13 || n === 16 || n === 14 || n === 17 || n === 18 || n === 22 || n === 23 || n === 24 || n === 29) {
      if (n === 16) { // 트윈 연결 침대
        for (let i = 0; i < 2; i++) {
          const xx = i === 0 ? -0.45 : 0.45;
          h3Legs4(B, 'woodOak', 0.82, bl, 0.08, 0.06);
          B.box('woodOak', 0.86, 0.12, bl, 0.04, xx, 0.14, 0);
          B.box('woodOak', 0.86, 0.4, 0.08, 0.04, xx, 0.4, -bl / 2 - 0.01);
          B.box('fabricWhite', 0.78, 0.14, bl - 0.08, 0.06, xx, 0.27, 0.01);
          B.box(duvet, 0.8, 0.07, bl * 0.6, 0.035, xx, 0.375, bl * 0.17);
          h3Pillow(B, 'fabricWhite', xx, 0.44, -bl / 2 + 0.22, 0.55, 0.08, 0.24);
        }
        return;
      }
      const o = { frame: frameWood, head: frameWood, duvet: duvet, headH: 0.44, nightsands: false, nightstands: w >= 2, fold: duvetL, pillows: w >= 2 ? 2 : 1 };
      if (n === 14) o.head = h3Tint(def.color, 'fabric', 0.9, 0.95);
      if (n === 14) o.headH = 0.56;
      if (n === 21) { o.head = 'leather'; o.headH = 0.52; }
      if (n === 17) o.headH = 0.4;
      if (n === 24) o.headH = 0.2;
      const info = h3StandardBed(B, w, h, o);
      if (n === 13) { B.box('woodOak', bw * 0.86, 0.2, 0.03, 0.02, 0, 0.52, -bl / 2 - 0.07); }
      if (n === 14) { for (let i = 0; i < 4; i++) B.sph('brass', 0.018, -bw * 0.3 + i * bw * 0.2, 0.56, -bl / 2 - 0.06, 1, 1, 0.5); }
      if (n === 17) { // 리클라이너
        B.box('fabricWhite', bw - 0.1, 0.16, bl * 0.42, 0.07, 0, info.mTop + 0.24, -bl * 0.27, -0.55, 0, 0);
        B.box(duvet, bw - 0.06, 0.07, bl * 0.4, 0.035, 0, info.mTop + 0.32, -bl * 0.25, -0.55, 0, 0);
        B.box('black', 0.16, 0.03, 0.3, 0.012, bw / 2 + 0.2, 0.3, 0.3);
      }
      if (n === 18) { // 별자리 조명
        h3Canopy(B, w, h, { post: 'woodLight', h: 0.98, drape: false, finial: null });
        for (let i = 0; i < 10; i++) {
          const a = i * 0.63, rr = 0.22 + (i % 3) * 0.09;
          B.sph(i % 2 ? 'bulbWarm' : 'bulbCool', 0.022, Math.cos(a) * rr, 0.9 - (i % 4) * 0.06, Math.sin(a) * rr * 1.6 - 0.1);
        }
        B.light(0, 0.8, 0, 0xbfd8ff, 0.8, 3.2);
      }
      if (n === 21) { for (let i = 0; i < 6; i++) B.sph('brass', 0.016, -bw * 0.3 + (i % 3) * bw * 0.3, 0.52 + Math.floor(i / 3) * 0.14, -bl / 2 - 0.075, 1, 1, 0.45); }
      if (n === 22) { B.box('flame', bw - 0.2, 0.03, 0.7, 0.02, 0, info.dTop + 0.07, 0.3); B.tube('brass', [[-bw / 2, 0.2, -0.5], [-bw / 2 - 0.05, 0.2, 0], [-bw / 2, 0.22, 0.6]], 0.02, 0, 0, 0); B.steam(-0.1, info.dTop + 0.12, 0.2, 2, 0.1, 0.7); B.light(0, 0.45, 0.2, 0xff9a5c, 0.7, 2.4); }
      if (n === 23) { // 벚꽃
        for (let i = 0; i < 8; i++) B.sph('leafPink', 0.022, Math.sin(i * 2.1) * 0.3, info.dTop + 0.08 + (i % 2) * 0.015, -0.2 + (i * 0.13) % 0.8, 1, 0.4, 1);
        B.tube('woodWalnut', [[-0.3, 0.5, -bl / 2 - 0.05], [-0.15, 0.66, -bl / 2 - 0.06], [0.05, 0.7, -bl / 2 - 0.07], [0.28, 0.62, -bl / 2 - 0.06]], 0.022, 0, 0, 0);
        for (let i = 0; i < 6; i++) B.sph('leafPink', 0.055, -0.28 + i * 0.11, 0.66 + (i % 2) * 0.05, -bl / 2 - 0.07 - (i % 3) * 0.02, 1, 0.8, 0.8);
      }
      if (n === 24) { // 서재형 — bookshelf headboard
        B.box('woodWalnut', bw, 0.66, 0.16, 0.03, 0, 0.62, -bl / 2 - 0.06);
        const bcols = ['rugRose', 'rugBlue', 'rugSage', 'rugGold', 'rugPlum', 'fabricCream'];
        for (let r = 0; r < 3; r++) {
          B.box('darkWood', bw - 0.06, 0.02, 0.16, 0.008, 0, 0.42 + r * 0.2, -bl / 2 - 0.04);
          for (let i = 0; i < 6; i++) {
            if ((i + r) % 4 === 3) continue;
            B.box(bcols[(i + r * 2) % bcols.length], 0.075, 0.14 - (i % 2) * 0.02, 0.1, 0.01, -bw / 2 + 0.1 + i * (bw - 0.2) / 5.4, 0.5 + r * 0.2, -bl / 2 - 0.02, 0, 0, (i % 2 ? 0.06 : -0.05));
          }
        }
      }
      if (n === 29) { // 온천 히노키
        B.box('hinoki', bw + 0.06, 0.1, bl + 0.06, 0.03, 0, 0.05, 0);
        for (let i = 0; i < 4; i++) B.cyl('hinoki', 0.04, 0.04, 0.55, i < 2 ? -bw / 2 - 0.02 : bw / 2 + 0.02, 0.2, i % 2 ? -bl / 2 + 0.1 : bl / 2 - 0.1, 0, 0, 0, 8);
        B.box('fabricWhite', 0.44, 0.07, 0.3, 0.03, 0.2, info.dTop + 0.08, 0.5);
        B.steam(-0.15, info.dTop + 0.14, 0.1, 3, 0.12, 0.9);
        B.cyl('hinoki', 0.09, 0.075, 0.12, -0.28, info.dTop + 0.1, -0.3, 0, 0, 0, 10);
        B.light(0, 0.5, 0, 0xffb066, 0.55, 2.4);
      }
      return;
    }
    if (n === 20) { // 원형 라운드 침대
      B.cyl('woodOak', 0.82, 0.86, 0.13, 0, 0.075, 0, 0, 0, 0, 20);
      B.cyl('fabricWhite', 0.74, 0.74, 0.15, 0, 0.2, 0, 0, 0, 0, 20);
      B.cyl(duvet, 0.73, 0.74, 0.07, 0, 0.3, 0, 0, 0, 0, 20);
      B.tor('woodOak', 0.76, 0.05, 0, 0.42, -0.7, 0, 0, 0, Math.PI);
      h3Pillow(B, 'fabricWhite', -0.25, 0.42, -0.3, 0.4, 0.1, 0.28, 0.4);
      h3Pillow(B, 'fabricWhite', 0.25, 0.42, -0.3, 0.4, 0.1, 0.28, -0.4);
      B.box(duvetL, 0.36, 0.05, 0.3, 0.02, 0, 0.36, 0.34);
      return;
    }
    if (n === 26) { // 오션뷰 워터베드
      B.box('woodLight', bw, 0.1, bl, 0.04, 0, 0.07, 0);
      h3Legs4(B, 'woodLight', bw, bl, 0.06, 0.07);
      B.box('waterbed', bw - 0.08, 0.24, bl - 0.14, 0.11, 0, 0.26, 0.02);
      B.box('glass', bw - 0.2, 0.035, bl - 0.4, 0.015, 0, 0.39, 0.1);
      B.box('woodLight', bw + 0.02, 0.46, 0.08, 0.04, 0, 0.42, -bl / 2 - 0.01);
      B.box('water', bw * 0.72, 0.06, 0.12, 0.03, 0, 0.56, -bl / 2 - 0.01);
      h3Pillow(B, 'fabricWhite', -bw * 0.22, 0.44, -bl / 2 + 0.22, bw * 0.36, 0.08, 0.24);
      h3Pillow(B, 'fabricWhite', bw * 0.22, 0.44, -bl / 2 + 0.22, bw * 0.36, 0.08, 0.24);
      B.steam(0.1, 0.46, 0.2, 2, 0.1, 0.7);
      return;
    }
    if (n === 28) { // 별빛 돔
      h3StandardBed(B, w, h, { frame: 'woodWalnut', head: 'woodWalnut', duvet: 'dyn:fabric:3b4a8f:0.86:', headH: 0.42, pillows: 2, fold: duvetL });
      B.tor('gold', 0.84, 0.035, 0, 0.34, 0, Math.PI / 2, 0, 0);
      // translucent dome (half sphere)
      B.push(h3Sph(0.8, 18, 10), 'glass', 0, 0.42, 0, 0, 0, 0, 1, 0.9, 1);
      for (let i = 0; i < 14; i++) {
        const a = i * 1.9, rr = 0.3 + (i % 4) * 0.11, yy = 0.62 + (i % 3) * 0.18;
        B.sph(i % 3 === 0 ? 'bulbWarm' : 'bulbCool', 0.025, Math.cos(a) * rr, yy, Math.sin(a) * rr);
      }
      B.light(0, 0.9, 0, 0xa88fff, 1.0, 3.6);
      return;
    }
    if (n === 30) { // 몽글몽글 시그니처 — 구름 궁전
      B.box('gold', bw + 0.04, 0.14, bl + 0.04, 0.05, 0, 0.1, 0);
      h3Legs4(B, 'gold', bw + 0.04, bl + 0.04, 0.1, 0.08);
      B.box('fabricWhite', bw - 0.06, 0.16, bl - 0.08, 0.07, 0, 0.22, 0);
      B.box('dyn:fabric:ffe4a8:0.88:', bw - 0.08, 0.09, bl * 0.62, 0.045, 0, 0.34, 0.3);
      // cloud headboard puffs
      const hx = [-0.5, -0.25, 0, 0.25, 0.5];
      for (let i = 0; i < hx.length; i++) B.sph(i % 2 ? 'fabricWhite' : 'fabricCream', 0.26, hx[i] * (bw / 1.1), 0.56 + (i % 2) * 0.08, -bl / 2 - 0.02, 1.1, 0.9, 0.75);
      B.tor('gold', 0.5, 0.03, 0, 0.92, 0, Math.PI / 2, 0, 0);
      for (let i = 0; i < 4; i++) B.cyl('gold', 0.035, 0.04, 1.0, (i % 2 ? 1 : -1) * (bw / 2 - 0.03), 0.5, (i < 2 ? -1 : 1) * (bl / 2 - 0.04), 0, 0, 0, 8);
      B.box('gold', bw - 0.04, 0.05, 0.05, 0.02, 0, 1.0, -bl / 2 + 0.04);
      B.box('gold', bw - 0.04, 0.05, 0.05, 0.02, 0, 1.0, bl / 2 - 0.04);
      B.box('gold', 0.05, 0.05, bl - 0.08, 0.02, -bw / 2 + 0.03, 1.0, 0);
      B.box('gold', 0.05, 0.05, bl - 0.08, 0.02, bw / 2 - 0.03, 1.0, 0);
      B.cone('gold', 0.09, 0.18, 0, 1.12, 0);
      B.lathe('fabricWhite', [[0.06, 0], [0.34, 0.03], [0.36, 0.1], [0.18, 0.17], [0, 0.2]], 12, 0, 1.06, 0);
      for (let i = 0; i < 8; i++) B.sph(i % 2 ? 'bulbWarm' : 'bulbCool', 0.026, Math.cos(i * 1.7) * 0.32, 0.82 - (i % 3) * 0.07, Math.sin(i * 1.7) * 0.7, 1, 1, 1);
      h3Pillow(B, 'dyn:fabric:ffd9e6:0.88:', -bw * 0.22, 0.44, -bl / 2 + 0.26, bw * 0.36, 0.09, 0.26);
      h3Pillow(B, 'dyn:fabric:cfe4ff:0.88:', bw * 0.22, 0.44, -bl / 2 + 0.26, bw * 0.36, 0.09, 0.26);
      B.steam(0, 0.62, -bl / 2 + 0.2, 3, 0.2, 1.2);
      B.light(0, 0.95, 0, 0xffe2a0, 1.25, 4.6);
      return;
    }
    // default: single bed (bed_007..009 etc.)
    const o = { frame: frameWood, head: frameWood, duvet: duvet, headH: 0.44, fold: duvetL, nightstands: w >= 2, pillows: w >= 2 ? 2 : 1 };
    if (n === 9) o.head = 'woodWalnut';
    const info = h3StandardBed(B, w, h, o);
    if (n === 8) { // 철제 프레임
      B.sph('iron', 0.045, -bw / 2 + 0.02, info.legH + 0.12 + 0.44 + 0.04, -bl / 2 - 0.015);
      B.sph('iron', 0.045, bw / 2 - 0.02, info.legH + 0.12 + 0.44 + 0.04, -bl / 2 - 0.015);
    }
    if (n === 9) { // 수납 서랍 침대
      for (let i = 0; i < 2; i++) {
        B.box('woodWalnut', bw * 0.44, 0.14, 0.04, 0.02, (i === 0 ? -1 : 1) * bw * 0.24, 0.14, bl / 2 + 0.02);
        B.sph('brass', 0.02, (i === 0 ? -1 : 1) * bw * 0.24, 0.14, bl / 2 + 0.05, 1, 1, 0.6);
      }
    }
    if (n === 7) { // 원목 싱글 — slatted headboard
      for (let i = 0; i < 5; i++) B.box('woodOak', 0.045, 0.3, 0.03, 0.012, -bw * 0.36 + i * bw * 0.18, info.legH + 0.44, -bl / 2 + 0.015);
    }
  }

  /* ---------- ROOM PROPS (room_001..030) ---------- */
  function h3BuildRoom(id, def, B, w, h) {
    const n = parseInt(id.slice(7), 10);
    const colM = h3Tint(def.color, 'fabric', 0.84, 0.95);
    const colW = h3Tint(def.color, 'plaster', 0.7, 1.0);
    const wall = def.placement === 'wall';
    const ceil = def.placement === 'ceiling';
    const Y = wall ? 0.0 : 0;

    if (n === 1) { // 벽걸이 옷걸이
      B.box('woodOak', 0.68, 0.09, 0.05, 0.02, 0, 0.48, 0.0);
      B.box('brass', 0.7, 0.025, 0.06, 0.01, 0, 0.455, 0.005);
      for (let i = 0; i < 4; i++) {
        const xx = -0.24 + i * 0.16;
        B.tor('brass', 0.035, 0.011, xx, 0.43, 0.045, 0, 0, 0, Math.PI);
        if (i === 1) h3HangerCloth(B, xx, 0.36, 0.06, 'rugBlue', 0.36);
        if (i === 3) h3HangerCloth(B, xx, 0.36, 0.06, 'rugRose', 0.28);
      }
      B.sph('fabricCream', 0.1, -0.2, 0.58, 0.06, 1.1, 0.5, 0.9);
      return;
    }
    if (n === 2) { // 접이식 러기지랙
      const fm = 'woodWalnut';
      for (let i = 0; i < 2; i++) {
        const xx = i === 0 ? -0.31 : 0.31;
        B.box(fm, 0.035, 0.62, 0.035, 0.012, xx, 0.3, -0.16, 0.5, 0, 0);
        B.box(fm, 0.035, 0.62, 0.035, 0.012, xx, 0.3, -0.16, -0.5, 0, 0);
        B.box(fm, 0.035, 0.62, 0.035, 0.012, xx, 0.3, 0.16, 0.5, 0, 0);
        B.box(fm, 0.035, 0.62, 0.035, 0.012, xx, 0.3, 0.16, -0.5, 0, 0);
      }
      B.box('leather', 0.66, 0.045, 0.24, 0.02, 0, 0.45, -0.04, 0, 0, 0);
      B.box('leatherDark', 0.66, 0.045, 0.24, 0.02, 0, 0.45, 0.12, 0, 0, 0);
      B.box('leather', 0.5, 0.18, 0.34, 0.05, 0, 0.58, 0.02);
      B.box('brass', 0.06, 0.03, 0.05, 0.01, 0, 0.68, 0.02);
      return;
    }
    if (n === 3) { // 플라스틱 수납박스
      const pm = h3Tint(def.color, 'plaster', 0.55, 1.0);
      for (let i = 0; i < 3; i++) {
        const yy = 0.13 + i * 0.21, xx = (i % 2 ? 0.04 : -0.03);
        B.box(pm, 0.42, 0.19, 0.34, 0.035, xx, yy, 0);
        B.box('white', 0.44, 0.035, 0.36, 0.02, xx, yy + 0.11, 0);
        B.box('fabricGray', 0.1, 0.035, 0.02, 0.01, xx, yy + 0.04, 0.175);
      }
      return;
    }
    if (n === 4) { // 스탠드 거울
      B.cyl('brass', 0.15, 0.18, 0.035, 0, 0.02, 0, 0, 0, 0, 14);
      B.cyl('brass', 0.022, 0.028, 0.3, 0, 0.18, 0, 0, 0, 0, 8);
      B.tor('brass', 0.22, 0.028, 0, 0.52, 0, 0, 0, 0);
      B.push(h3Sph(0.21, 16, 12), 'mirror', 0, 0.52, 0.01, 0, 0, 0, 0.82, 1.08, 0.16);
      return;
    }
    if (n === 5) { // 탁상시계
      B.cyl('brass', 0.095, 0.095, 0.045, 0, 0.13, 0, Math.PI / 2, 0, 0, 16);
      B.cyl('ceramic', 0.08, 0.08, 0.01, 0, 0.13, 0.028, Math.PI / 2, 0, 0, 16);
      B.box('black', 0.012, 0.06, 0.006, 0.002, 0, 0.15, 0.035);
      B.box('black', 0.05, 0.012, 0.006, 0.002, 0.02, 0.13, 0.035, 0, 0, 0.3);
      B.sph('brass', 0.04, -0.085, 0.22, 0, 1, 0.8, 0.9);
      B.sph('brass', 0.04, 0.085, 0.22, 0, 1, 0.8, 0.9);
      B.box('brass', 0.03, 0.03, 0.03, 0.01, -0.06, 0.03, 0, 0, 0, 0.3);
      B.box('brass', 0.03, 0.03, 0.03, 0.01, 0.06, 0.03, 0, 0, 0, -0.3);
      return;
    }
    if (n === 6) { // 미니 쓰레기통
      B.lathe('fabricGray', [[0.09, 0], [0.13, 0.01], [0.15, 0.26], [0.155, 0.28], [0.135, 0.29], [0.125, 0.27], [0.13, 0.26]], 12, 0, 0, 0);
      B.tor('steel', 0.152, 0.012, 0, 0.285, 0, Math.PI / 2, 0, 0);
      B.box('white', 0.15, 0.05, 0.02, 0.01, 0, 0.24, 0.15);
      return;
    }
    if (n === 7) { // 원목 옷장 — Muse: round knobs + clothes peeking + travel bag on top
      B.box('woodOak', 0.6, 0.98, 0.44, 0.035, 0, 0.56, 0);
      B.box('woodWalnut', 0.64, 0.05, 0.48, 0.02, 0, 1.07, 0);
      B.box('woodLight', 0.27, 0.86, 0.03, 0.015, -0.145, 0.56, 0.225);
      B.box('woodLight', 0.27, 0.86, 0.03, 0.015, 0.145, 0.56, 0.225);
      B.sph('brass', 0.026, -0.03, 0.58, 0.245, 1, 1, 0.7);
      B.sph('brass', 0.026, 0.03, 0.58, 0.245, 1, 1, 0.7);
      B.box('rugRose', 0.035, 0.62, 0.02, 0.01, 0, 0.5, 0.232);
      B.box('rugBlue', 0.05, 0.3, 0.02, 0.01, 0.0, 0.42, 0.238);
      h3Legs4(B, 'woodWalnut', 0.52, 0.36, 0.08, 0.06);
      B.box('leather', 0.34, 0.16, 0.2, 0.045, 0, 1.17, 0);
      B.tor('brass', 0.07, 0.014, 0, 1.26, 0, 0, 0, Math.PI);
      B.box('brass', 0.08, 0.025, 0.03, 0.008, 0, 1.225, 0.1);
      return;
    }
    if (n === 8) { // 3단 서랍장
      B.box('woodOak', 0.62, 0.64, 0.42, 0.035, 0, 0.36, 0);
      h3Legs4(B, 'woodWalnut', 0.54, 0.34, 0.06, 0.06);
      for (let i = 0; i < 3; i++) {
        B.box('woodLight', 0.54, 0.16, 0.03, 0.02, 0, 0.18 + i * 0.18, 0.215);
        B.sph('brass', 0.024, -0.1, 0.18 + i * 0.18, 0.24, 1, 1, 0.7);
        B.sph('brass', 0.024, 0.1, 0.18 + i * 0.18, 0.24, 1, 1, 0.7);
      }
      h3BookStack(B, -0.16, 0.705, 0, 2, 1);
      B.lathe('terracotta', [[0.03, 0], [0.06, 0.02], [0.07, 0.1], [0.04, 0.14], [0.045, 0.16]], 10, 0.15, 0.68, 0.02);
      B.sph('leaf', 0.06, 0.15, 0.9, 0.02, 1, 1.1, 1);
      return;
    }
    if (n === 9) { // 협탁 — Muse mushroom lamp
      B.box('woodOak', 0.42, 0.36, 0.4, 0.03, 0, 0.22, 0);
      B.box('woodLight', 0.36, 0.13, 0.03, 0.015, 0, 0.23, 0.205);
      B.sph('brass', 0.024, 0, 0.23, 0.23, 1, 1, 0.7);
      h3Legs4(B, 'woodWalnut', 0.34, 0.32, 0.06, 0.05);
      // mushroom lamp
      B.cyl('fabricCream', 0.025, 0.06, 0.11, -0.08, 0.455, -0.05, 0, 0, 0, 10);
      B.push(h3Sph(0.115, 12, 9), 'shadeWarm', -0.08, 0.555, -0.05, 0, 0, 0, 1, 0.66, 1);
      B.sph('fabricCream', 0.032, -0.08, 0.63, -0.05, 1, 0.6, 1);
      B.sph('leafPink', 0.022, -0.13, 0.58, -0.02); B.sph('leafPink', 0.02, 0.06, 0.6, -0.09, 1, 0.4, 1);
      B.light(-0.08, 0.6, -0.05, 0xffc070, 0.85, 2.8);
      h3Book(B, 0.1, 0.425, 0.02, 0.3, 'rugBlue', 0.16, 0.035, 0.11);
      return;
    }
    if (n === 10) { // 전신 거울
      B.box('woodWalnut', 0.44, 0.9, 0.05, 0.03, 0, 0.48, 0, -0.06, 0, 0);
      B.push(h3Sph(0.21, 16, 12), 'mirror', 0, 0.5, 0.02, -0.06, 0, 0, 0.82, 1.85, 0.14);
      B.box('woodWalnut', 0.4, 0.05, 0.26, 0.02, 0, 0.03, 0.02);
      return;
    }
    if (n === 11) { // 스탠드 조명
      B.cyl('brass', 0.14, 0.17, 0.035, 0, 0.02, 0, 0, 0, 0, 14);
      B.cyl('brass', 0.018, 0.022, 0.85, 0, 0.45, 0, 0, 0, 0, 8);
      B.cyl('shadeWarm', 0.16, 0.25, 0.26, 0, 0.93, 0, 0, 0, 0, 14);
      B.cyl('bulbWarm', 0.05, 0.05, 0.06, 0, 0.84, 0, 0, 0, 0, 8);
      B.light(0, 0.9, 0, 0xffc070, 1.15, 3.6);
      return;
    }
    if (n === 12) { // 실내화 거치대
      B.box('woodLight', 0.6, 0.04, 0.3, 0.015, 0, 0.05, 0);
      B.box('woodLight', 0.6, 0.04, 0.3, 0.015, 0, 0.24, 0);
      B.box('woodLight', 0.04, 0.44, 0.04, 0.015, -0.28, 0.24, -0.12);
      B.box('woodLight', 0.04, 0.44, 0.04, 0.015, 0.28, 0.24, -0.12);
      B.box('woodLight', 0.04, 0.44, 0.04, 0.015, -0.28, 0.24, 0.12);
      B.box('woodLight', 0.04, 0.44, 0.04, 0.015, 0.28, 0.24, 0.12);
      const sc = ['rugRose', 'rugBlue', 'rugSage', 'fabricCream'];
      for (let i = 0; i < 4; i++) {
        const xx = -0.21 + (i % 2) * 0.42, zz = i < 2 ? -0.06 : 0.07;
        B.box(sc[i], 0.13, 0.055, 0.24, 0.03, xx, 0.29 + (i < 2 ? 0.19 : 0), zz);
      }
      return;
    }
    if (n === 13) { // 드레스룸 행거 (2x1)
      for (let i = 0; i < 2; i++) {
        B.box('brass', 0.045, 0.95, 0.045, 0.018, i === 0 ? -0.82 : 0.82, 0.48, 0);
        B.box('brass', 0.3, 0.035, 0.3, 0.015, i === 0 ? -0.82 : 0.82, 0.02, 0);
      }
      B.box('brass', 1.68, 0.04, 0.04, 0.018, 0, 0.93, 0);
      const cc = ['rugRose', 'rugBlue', 'rugSage', 'rugGold', 'rugPlum', 'fabricCream', 'leather'];
      for (let i = 0; i < 6; i++) {
        const xx = -0.62 + i * 0.25;
        B.tor('brass', 0.035, 0.01, xx, 0.9, 0, 0, 0, Math.PI);
        h3HangerCloth(B, xx, 0.86, 0, cc[i], 0.44 + (i % 2) * 0.08);
      }
      B.box('woodLight', 1.3, 0.04, 0.34, 0.015, 0, 0.16, 0);
      return;
    }
    if (n === 14) { // 화장대
      B.box('woodLight', 0.72, 0.1, 0.42, 0.03, 0, 0.4, 0);
      B.box('woodOak', 0.7, 0.34, 0.04, 0.02, 0, 0.24, -0.18);
      B.box('woodLight', 0.3, 0.11, 0.03, 0.015, -0.18, 0.36, 0.215);
      B.box('woodLight', 0.3, 0.11, 0.03, 0.015, 0.18, 0.36, 0.215);
      B.sph('brass', 0.018, -0.05, 0.36, 0.24, 1, 1, 0.7);
      B.sph('brass', 0.018, 0.05, 0.36, 0.24, 1, 1, 0.7);
      h3Legs4(B, 'brass', 0.62, 0.32, 0.08, 0.04);
      // round mirror + bulbs
      B.tor('gold', 0.24, 0.028, 0, 0.72, -0.17, 0, 0, 0);
      B.push(h3Sph(0.22, 16, 12), 'mirror', 0, 0.72, -0.15, 0, 0, 0, 1, 1, 0.12);
      for (let i = 0; i < 7; i++) {
        const a = Math.PI * (0.1 + i * 0.13);
        B.sph('bulbWarm', 0.028, Math.cos(a) * 0.27, 0.72 + Math.sin(a) * 0.27, -0.14, 1, 1, 1);
      }
      B.light(0, 0.75, -0.1, 0xffd090, 0.9, 2.8);
      // stool
      B.cyl('rugRose', 0.14, 0.14, 0.07, 0.26, 0.36, 0.34, 0, 0, 0, 12);
      B.cyl('brass', 0.025, 0.03, 0.3, 0.26, 0.18, 0.34, 0, 0, 0, 8);
      B.cyl('brass', 0.1, 0.11, 0.025, 0.26, 0.02, 0.34, 0, 0, 0, 12);
      h3Bottle(B, -0.2, 0.45, 0.04, 'rugRose', 0.1, 0.024);
      h3Bottle(B, -0.13, 0.45, 0.08, 'rugPlum', 0.08, 0.02);
      return;
    }
    if (n === 15) { // 미니 냉장고
      B.box('white', 0.5, 0.62, 0.46, 0.05, 0, 0.36, 0);
      B.box(h3Tint(def.color, 'plaster', 0.4, 1.0), 0.47, 0.56, 0.03, 0.03, 0, 0.36, 0.24);
      B.box('steel', 0.03, 0.22, 0.04, 0.012, -0.18, 0.36, 0.265);
      B.box('bulbCool', 0.34, 0.03, 0.02, 0.01, 0, 0.61, 0.255);
      B.box('rugGold', 0.1, 0.08, 0.008, 0.002, -0.12, 0.44, 0.262);
      B.box('rugBlue', 0.08, 0.06, 0.008, 0.002, -0.11, 0.42, 0.262);
      h3Legs4(B, 'black', 0.42, 0.38, 0.06, 0.05);
      B.light(0, 0.5, 0.3, 0x9fdcff, 0.45, 1.6);
      return;
    }
    if (n === 16) { // 커피머신 세트
      B.box('black', 0.34, 0.4, 0.32, 0.04, 0, 0.24, -0.03);
      B.box('steel', 0.34, 0.06, 0.34, 0.025, 0, 0.47, -0.03);
      B.box('steel', 0.3, 0.05, 0.16, 0.02, 0, 0.09, 0.14);
      B.cyl('steel', 0.035, 0.045, 0.09, -0.09, 0.17, 0.16, 0, 0, 0, 10);
      B.cyl('steel', 0.035, 0.045, 0.09, 0.09, 0.17, 0.16, 0, 0, 0, 10);
      B.cyl('ceramic', 0.045, 0.035, 0.075, -0.09, 0.05, 0.16, 0, 0, 0, 10);
      B.cyl('ceramic', 0.045, 0.035, 0.075, 0.09, 0.05, 0.16, 0, 0, 0, 10);
      B.sph('bulbWarm', 0.02, 0.1, 0.42, 0.13);
      B.steam(-0.09, 0.16, 0.16, 2, 0.05, 0.6);
      B.box('shadeWarm', 0.14, 0.05, 0.05, 0.02, 0, 0.52, 0.0);
      B.light(0.05, 0.5, 0.15, 0xffc070, 0.5, 1.8);
      return;
    }
    if (n === 17) { // 공기청정기
      B.lathe('white', [[0.13, 0], [0.16, 0.02], [0.17, 0.12], [0.17, 0.58], [0.15, 0.62], [0.12, 0.63], [0.11, 0.6]], 14, 0, 0, 0);
      for (let i = 0; i < 6; i++) B.tor('fabricGray', 0.172, 0.008, 0, 0.2 + i * 0.06, 0, Math.PI / 2, 0, 0);
      B.tor('bulbCool', 0.165, 0.014, 0, 0.6, 0, Math.PI / 2, 0, 0);
      B.cyl('fabricGray', 0.11, 0.11, 0.02, 0, 0.64, 0, 0, 0, 0, 12);
      B.sph('leaf', 0.07, 0.02, 0.72, 0.0, 0.9, 1.3, 0.5);
      B.light(0, 0.5, 0, 0xaee6ff, 0.45, 1.8);
      return;
    }
    if (n === 18) { // 벽난로 무드등 (wall) — Muse: round arch + candles + cream oval rug
      B.box('plasterWarm', 0.72, 0.56, 0.12, 0.04, 0, 0.42, 0);
      B.tor('plasterWarm', 0.27, 0.06, 0, 0.42, 0.02, 0, 0, 0, Math.PI);
      B.box('darkWood', 0.54, 0.4, 0.06, 0.025, 0, 0.4, 0.06);
      B.box('black', 0.42, 0.3, 0.05, 0.02, 0, 0.37, 0.075);
      B.box('darkWood', 0.84, 0.06, 0.22, 0.025, 0, 0.16, 0.06);
      B.cyl('woodWalnut', 0.035, 0.035, 0.3, -0.06, 0.26, 0.09, 0, 0, 1.35, 8);
      B.cyl('woodWalnut', 0.035, 0.035, 0.3, 0.07, 0.26, 0.09, 0, 0, -1.25, 8);
      B.sph('flame', 0.075, 0, 0.35, 0.1, 0.9, 1.5, 0.5);
      B.sph('flame', 0.05, -0.07, 0.32, 0.1, 0.9, 1.2, 0.5);
      B.sph('flame', 0.045, 0.08, 0.3, 0.1, 0.9, 1.1, 0.5);
      h3Candle(B, -0.3, 0.19, 0.12, 0.1); h3Candle(B, 0.31, 0.19, 0.12, 0.08);
      B.box('brass', 0.18, 0.22, 0.02, 0.01, 0, 0.56, 0.075);
      B.push(h3Sph(0.3, 16, 8), 'rugCream', 0, 0.012, 0.62, 0, 0, 0, 1.35, 0.02, 0.75);
      B.flicker(0, 0.36, 0.1, 1);
      B.light(0, 0.38, 0.35, 0xff8a3c, 1.25, 3.6);
      return;
    }
    if (n === 19) { // 와인 셀러
      B.box('woodWalnut', 0.52, 0.7, 0.46, 0.035, 0, 0.4, 0);
      B.box('glass', 0.42, 0.56, 0.02, 0.01, 0, 0.42, 0.235);
      B.box('darkWood', 0.46, 0.46, 0.03, 0.01, 0, 0.42, 0.18);
      for (let r = 0; r < 3; r++) {
        B.box('woodOak', 0.44, 0.025, 0.14, 0.008, 0, 0.26 + r * 0.17, 0.14);
        for (let i = 0; i < 4; i++) {
          B.cyl(i % 2 ? 'rugPlum' : 'leafDark', 0.03, 0.03, 0.2, -0.15 + i * 0.1, 0.31 + r * 0.17, 0.13, Math.PI / 2, 0, 0, 8);
        }
      }
      B.box('bulbCool', 0.4, 0.025, 0.03, 0.01, 0, 0.72, 0.14);
      B.light(0, 0.5, 0.35, 0xb9e8ff, 0.6, 2.0);
      return;
    }
    if (n === 20) { // 마사지 체어 (2x1)
      const cm = h3Tint(def.color, 'fabric', 0.85, 0.9);
      B.box('black', 1.2, 0.12, 0.56, 0.04, 0, 0.16, 0);
      B.box(cm, 0.62, 0.16, 0.56, 0.06, 0.2, 0.3, 0);
      B.box(cm, 0.3, 0.5, 0.56, 0.08, -0.38, 0.58, 0, 0, 0, 0.28);
      B.box('black', 0.3, 0.12, 0.52, 0.05, -0.45, 0.86, 0, 0, 0, 0.28);
      B.box(cm, 0.42, 0.1, 0.5, 0.045, 0.64, 0.3, 0, 0, 0, -0.2);
      B.box('black', 0.4, 0.28, 0.18, 0.04, 0.2, 0.16, 0.32);
      B.box('black', 0.4, 0.28, 0.18, 0.04, 0.2, 0.16, -0.32);
      h3Pillow(B, 'fabricCream', -0.44, 0.76, 0, 0.14, 0.2, 0.36, 0);
      B.box('steel', 0.14, 0.03, 0.06, 0.01, -0.25, 0.64, 0.33);
      return;
    }
    if (n === 21) { // 욕실 어메니티 세트
      B.box('woodLight', 0.52, 0.04, 0.34, 0.015, 0, 0.03, 0);
      h3Bottle(B, -0.16, 0.05, -0.05, colM, 0.14, 0.035);
      h3Bottle(B, -0.07, 0.05, 0.02, 'fabricWhite', 0.12, 0.032);
      h3Bottle(B, 0.02, 0.05, -0.03, h3Tint(def.color, 'fabric', 0.85, 0.8), 0.13, 0.03);
      B.box('fabricWhite', 0.16, 0.08, 0.12, 0.03, 0.18, 0.11, 0.04);
      B.cyl('fabricCream', 0.045, 0.045, 0.16, -0.05, 0.1, 0.13, 0, 0, Math.PI / 2, 10);
      B.sph('leafPink', 0.045, 0.22, 0.07, -0.11, 1, 0.6, 1);
      return;
    }
    if (n === 22) { // 스마트 TV 월 (2x1 wall)
      B.box('black', 1.5, 0.62, 0.06, 0.025, 0, 0.42, 0);
      B.box('screen', 1.4, 0.52, 0.02, 0.01, 0, 0.42, 0.04);
      B.box('black', 0.5, 0.06, 0.08, 0.02, 0, 0.07, 0.05);
      B.box('steel', 1.42, 0.025, 0.02, 0.008, 0, 0.42, 0.05);
      B.box('bulbCool', 0.03, 0.03, 0.01, 0.003, 0.68, 0.1, 0.04);
      B.light(0, 0.42, 0.4, 0x8fc2ff, 0.75, 3.2);
      return;
    }
    if (n === 23) { // 레코드 플레이어
      B.box('woodWalnut', 0.52, 0.14, 0.4, 0.03, 0, 0.09, 0);
      h3Legs4(B, 'woodWalnut', 0.44, 0.32, 0.04, 0.05);
      B.cyl('black', 0.16, 0.16, 0.018, -0.07, 0.175, 0, 0, 0, 0, 20);
      B.cyl('rugRose', 0.055, 0.055, 0.02, -0.07, 0.178, 0, 0, 0, 0, 14);
      B.cyl('steel', 0.012, 0.012, 0.015, -0.07, 0.19, 0, 0, 0, 0, 8);
      B.box('steel', 0.02, 0.02, 0.24, 0.008, 0.14, 0.19, -0.07, 0.4, 0.5, 0);
      B.cyl('steel', 0.03, 0.03, 0.04, 0.18, 0.17, -0.15, 0, 0, 0, 8);
      B.box('fabricGray', 0.14, 0.1, 0.02, 0.01, 0.14, 0.16, 0.205);
      for (let i = 0; i < 4; i++) B.box('black', 0.105, 0.008, 0.008, 0.002, 0.14, 0.13 + i * 0.02, 0.215);
      return;
    }
    if (n === 24) { // 향기 디퓨저 컬렉션
      B.box('woodLight', 0.5, 0.035, 0.32, 0.015, 0, 0.02, 0);
      B.lathe('glass', [[0.05, 0], [0.065, 0.01], [0.06, 0.13], [0.02, 0.17], [0.018, 0.2]], 12, -0.14, 0.04, 0);
      for (let i = 0; i < 4; i++) B.cyl('woodOak', 0.006, 0.006, 0.26, -0.14 + (i - 1.5) * 0.018, 0.27, 0, (i - 1.5) * 0.12, 0, (i - 1.5) * 0.1, 5);
      h3Bottle(B, 0.02, 0.04, 0.02, colM, 0.13, 0.035);
      h3Bottle(B, 0.12, 0.04, -0.04, 'rugPlum', 0.1, 0.03);
      h3Candle(B, 0.17, 0.04, 0.09, 0.08);
      B.sph('leaf', 0.05, -0.02, 0.07, -0.1, 1.2, 0.5, 0.9);
      B.steam(0.06, 0.22, 0, 3, 0.1, 0.70);
      return;
    }
    if (n === 25) { // 프라이빗 사우나 부스 (1x2)
      B.box('cedar', 0.86, 0.06, 1.84, 0.02, 0, 0.03, 0);
      B.box('cedar', 0.86, 0.92, 0.08, 0.02, 0, 0.5, -0.88);
      B.box('cedar', 0.08, 0.92, 1.76, 0.02, -0.39, 0.5, 0);
      B.box('cedar', 0.08, 0.92, 1.76, 0.02, 0.39, 0.5, 0);
      B.box('cedar', 0.86, 0.08, 1.84, 0.02, 0, 0.96, 0);
      B.box('glass', 0.68, 0.78, 0.03, 0.01, 0, 0.5, 0.89);
      B.box('woodWalnut', 0.06, 0.82, 0.05, 0.015, 0.34, 0.5, 0.91);
      B.box('woodWalnut', 0.06, 0.82, 0.05, 0.015, -0.34, 0.5, 0.91);
      B.box('woodWalnut', 0.74, 0.05, 0.06, 0.015, 0, 0.92, 0.9);
      B.box('steel', 0.03, 0.2, 0.03, 0.01, 0.29, 0.5, 0.92);
      // benches inside
      B.box('hinoki', 0.6, 0.05, 0.5, 0.015, 0, 0.42, -0.45);
      B.box('hinoki', 0.6, 0.05, 0.4, 0.015, 0, 0.62, -0.35);
      B.box('hinoki', 0.6, 0.05, 0.5, 0.015, 0, 0.22, 0.3);
      B.cyl('woodOak', 0.12, 0.1, 0.16, -0.2, 0.52, -0.5, 0, 0, 0, 10);
      B.steam(0, 0.7, 0.1, 4, 0.16, 1.1);
      B.light(0, 0.8, 0, 0xffb066, 0.55, 2.4);
      return;
    }
    if (n === 26) { // 천장 별빛 프로젝터
      B.cyl('white', 0.14, 0.16, 0.08, 0, 1.42, 0, 0, 0, 0, 14);
      B.cyl('bulbCool', 0.09, 0.09, 0.03, 0, 1.37, 0, 0, 0, 0, 14);
      B.cyl('white', 0.02, 0.02, 0.4, 0, 1.66, 0, 0, 0, 0, 8);
      for (let i = 0; i < 16; i++) {
        const a = i * 1.31, rr = 0.25 + (i % 4) * 0.12, yy = 1.12 - (i % 3) * 0.18;
        B.sph(i % 3 === 0 ? 'bulbWarm' : 'bulbCool', 0.022, Math.cos(a) * rr, yy, Math.sin(a) * rr);
      }
      B.light(0, 1.2, 0, 0x9fc4ff, 1.0, 3.8);
      return;
    }
    if (n === 27) { // 자동 커튼 시스템 (wall)
      B.cyl('brass', 0.02, 0.02, 0.86, 0, 0.72, 0, 0, 0, Math.PI / 2, 8);
      B.box('white', 0.12, 0.09, 0.09, 0.03, 0.36, 0.72, 0.02);
      B.sph('bulbCool', 0.018, 0.36, 0.7, 0.07);
      const cm = h3Tint(def.color, 'fabric', 0.9, 1.0);
      for (let s = 0; s < 2; s++) {
        for (let i = 0; i < 5; i++) {
          B.cyl(cm, 0.035, 0.05, 0.86, (s === 0 ? -0.32 : 0.32) + (i - 2) * 0.05 * (s === 0 ? 1 : 1), 0.3, 0.04 + (i % 2) * 0.02, 0, 0, 0, 8);
        }
      }
      return;
    }
    if (n === 28) { // 샴페인 타워
      B.cyl('marble', 0.3, 0.26, 0.05, 0, 0.44, 0, 0, 0, 0, 16);
      B.cyl('gold', 0.04, 0.05, 0.42, 0, 0.21, 0, 0, 0, 0, 10);
      B.cyl('gold', 0.2, 0.22, 0.04, 0, 0.02, 0, 0, 0, 0, 16);
      const glassRow = function (row, cnt, yy) {
        for (let i = 0; i < cnt; i++) {
          const a = (i / cnt) * Math.PI * 2;
          const gx = Math.cos(a) * (0.07 + row * 0.06), gz = Math.sin(a) * (0.07 + row * 0.06);
          B.cyl('glass', 0.02, 0.045, 0.045, gx, yy + 0.03, gz, 0, 0, 0, 8);
          B.cyl('glass', 0.006, 0.006, 0.07, gx, yy - 0.025, gz, 0, 0, 0, 6);
          B.cyl('glass', 0.025, 0.03, 0.008, gx, yy - 0.065, gz, 0, 0, 0, 8);
        }
      };
      glassRow(0, 6, 0.5); glassRow(0, 3, 0.59); glassRow(1, 5, 0.62); glassRow(1, 2, 0.71); glassRow(2, 1, 0.74);
      h3Bottle(B, 0.1, 0.47, -0.12, 'leafDark', 0.2, 0.04);
      B.sph('gold', 0.05, -0.02, 0.5, -0.16, 1.2, 1.1, 1.2);
      B.spin(0, 0.5, 0, 0.2);
      return;
    }
    if (n === 29) { // 명품 어메니티 금고
      B.box('steel', 0.5, 0.5, 0.44, 0.04, 0, 0.3, 0);
      B.box('iron', 0.44, 0.44, 0.03, 0.02, 0, 0.3, 0.225);
      B.tor('brass', 0.07, 0.018, 0.05, 0.3, 0.245, 0, 0, 0);
      B.cyl('brass', 0.03, 0.03, 0.04, 0.05, 0.3, 0.25, Math.PI / 2, 0, 0, 10);
      B.box('brass', 0.02, 0.14, 0.025, 0.008, -0.14, 0.3, 0.245);
      h3Legs4(B, 'iron', 0.42, 0.36, 0.06, 0.05);
      B.box('gold', 0.2, 0.04, 0.06, 0.015, 0, 0.58, 0);
      return;
    }
    // n === 30: 몽글몽글 시그니처 소품 세트
    B.box('rugCream', 0.84, 0.03, 0.84, 0.035, 0, 0.015, 0);
    // cloud plush
    for (let i = 0; i < 5; i++) B.sph('fabricWhite', 0.11, -0.14 + i * 0.055, 0.16 + (i % 2) * 0.045, -0.08 + (i % 3) * 0.04, 1.2, 0.95, 1.0);
    B.sph('black', 0.014, -0.06, 0.19, 0.075); B.sph('black', 0.014, 0.03, 0.19, 0.075);
    B.sph('leafPink', 0.03, -0.1, 0.155, 0.075); B.sph('leafPink', 0.03, 0.065, 0.155, 0.075);
    B.cone('gold', 0.07, 0.12, -0.12, 0.33, -0.06);
    h3Candle(B, 0.2, 0.03, 0.12, 0.13);
    h3Candle(B, 0.28, 0.03, 0.02, 0.09);
    B.box('rugRose', 0.2, 0.16, 0.2, 0.03, 0.2, 0.1, -0.2);
    B.box('gold', 0.2, 0.02, 0.2, 0.01, 0.2, 0.185, -0.2);
    B.box('gold', 0.04, 0.17, 0.21, 0.01, 0.2, 0.1, -0.2);
    for (let i = 0; i < 5; i++) B.sph('bulbWarm', 0.02, -0.3 + i * 0.15, 0.22 + (i % 2) * 0.05, 0.3, 1, 1, 1);
    B.steam(0.24, 0.2, 0.08, 2, 0.06, 0.6);
    B.light(0.15, 0.35, 0.05, 0xffd08a, 0.7, 2.4);
  }
