
  /* ==================================================================
   * M2 · 3D CHARACTERS — clay-toy animal guests (12 species × 10 archetypes)
   * + uniformed staff (5 roles). Vertex-colored merged parts:
   * torso · head · armL · armR · legL · legR  (pivoted for animation)
   * ================================================================== */
  function h3Col3(hex) {
    const c = new THREE.Color(hex || '#ffffff');
    return [c.r, c.g, c.b];
  }
  function H3CB() { this.p = {}; }
  H3CB.prototype.add = function (part, geo, hex, x, y, z, rx, ry, rz, sx, sy, sz) {
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(rx || 0, ry || 0, rz || 0, 'YXZ'));
    const m = new THREE.Matrix4().compose(new THREE.Vector3(x || 0, y || 0, z || 0), q, new THREE.Vector3(sx === undefined ? 1 : sx, sy === undefined ? 1 : sy, sz === undefined ? 1 : sz));
    (this.p[part] = this.p[part] || []).push({ geo: geo, m: m, color: h3Col3(hex) });
    return this;
  };
  H3CB.prototype.box = function (part, hex, w, h, d, r, x, y, z, rx, ry, rz) { return this.add(part, h3RBox(w, h, d, r === undefined ? 0.03 : r), hex, x, y, z, rx, ry, rz); };
  H3CB.prototype.cyl = function (part, hex, rt, rb, h, x, y, z, rx, ry, rz, seg) { return this.add(part, h3Cyl(rt, rb, h, seg || 10), hex, x, y, z, rx, ry, rz); };
  H3CB.prototype.sph = function (part, hex, r, x, y, z, sx, sy, sz) { return this.add(part, h3Sph(r, 12, 9), hex, x, y, z, 0, 0, 0, sx === undefined ? 1 : sx, sy === undefined ? 1 : sy, sz === undefined ? 1 : sz); };
  H3CB.prototype.sphMd = function (part, hex, r, x, y, z, sx, sy, sz) { return this.add(part, h3Sph(r, 10, 7), hex, x, y, z, 0, 0, 0, sx === undefined ? 1 : sx, sy === undefined ? 1 : sy, sz === undefined ? 1 : sz); };
  H3CB.prototype.sphLo = function (part, hex, r, x, y, z, sx, sy, sz) { return this.add(part, h3Sph(r, 8, 6), hex, x, y, z, 0, 0, 0, sx === undefined ? 1 : sx, sy === undefined ? 1 : sy, sz === undefined ? 1 : sz); };
  H3CB.prototype.cap = function (part, hex, r, len, x, y, z, rx, ry, rz, sx, sy, sz) { return this.add(part, h3Cap(r, len, 8), hex, x, y, z, rx, ry, rz, sx, sy, sz); };
  H3CB.prototype.cone = function (part, hex, r, h, x, y, z, rx, ry, rz) { return this.add(part, h3Cone(r, h, 10), hex, x, y, z, rx, ry, rz); };
  H3CB.prototype.tor = function (part, hex, R, r, x, y, z, rx, ry, rz, arc) { return this.add(part, h3Tor(R, r, arc, 8, 16), hex, x, y, z, rx, ry, rz); };
  H3CB.prototype.build = function () {
    const out = {};
    for (const k in this.p) out[k] = h3Merge(this.p[k], true);
    return out;
  };

  function h3ShadeHex(hex, f) {
    const c = new THREE.Color(hex || '#ffffff');
    c.r = h3Clamp(c.r * f, 0, 1); c.g = h3Clamp(c.g * f, 0, 1); c.b = h3Clamp(c.b * f, 0, 1);
    return '#' + c.getHexString();
  }
  function h3MixHex(a, b, t) {
    const ca = new THREE.Color(a), cb = new THREE.Color(b);
    ca.lerp(cb, t);
    return '#' + ca.getHexString();
  }

  /* ---------- Guest model builder ---------- */
  function h3GuestModel(kind) {
    const sp = kind.sp, ar = kind.ar;
    const sd = H3_SPECIES3D[sp.sp] || H3_SPECIES3D.bear;
    const bodyC = sp.body, earC = sp.ear, innerC = sd.earInner || '#ffd6c2';
    const bellyC = sd.belly || '#ffffff';
    const outfitC = ar.outfit || '#5a94c9';
    const pantsC = h3ShadeHex(outfitC, 0.62);
    const shoeC = '#4a3a33';
    const skinC = '#ffdcbe';
    const B = new H3CB();
    const short = bodyC;

    // ---- legs (pivot at hip y=0.16) ----
    for (let i = 0; i < 2; i++) {
      const part = i === 0 ? 'legL' : 'legR';
      B.cap(part, pantsC, 0.048, 0.07, 0, -0.06, 0);
      B.sph(part, shoeC, 0.058, 0, -0.135, 0.018, 1.05, 0.62, 1.25);
    }
    // ---- arms (pivot at shoulder y=0.40, x=±0.2) ----
    for (let i = 0; i < 2; i++) {
      const part = i === 0 ? 'armL' : 'armR';
      const sgn = i === 0 ? -1 : 1;
      B.cap(part, outfitC, 0.046, 0.1, 0, -0.085, 0);
      B.sph(part, skinC, 0.048, 0, -0.175, 0);
      if (ar.acc === 'scarf') {}
      void sgn;
    }
    // ---- torso ----
    B.cap('torso', outfitC, 0.15, 0.08, 0, 0.27, 0, 0, 0, 0, 1.02, 1, 0.88);
    B.sph('torso', bellyC, 0.11, 0, 0.27, 0.095, 1, 1.05, 0.5);
    B.sph('torso', h3ShadeHex(outfitC, 0.85), 0.03, -0.05, 0.33, 0.14);
    B.sph('torso', h3ShadeHex(outfitC, 0.85), 0.03, -0.05, 0.25, 0.145);
    // collar / scarf
    if (ar.acc === 'scarf') {
      B.tor('torso', '#e86b58', 0.125, 0.042, 0, 0.4, 0, Math.PI / 2, 0, 0);
      B.box('torso', '#e86b58', 0.07, 0.16, 0.035, 0.025, 0.11, 0.33, 0.13, 0.1, 0, -0.15);
    } else {
      B.tor('torso', h3ShadeHex(outfitC, 1.15), 0.12, 0.022, 0, 0.4, 0, Math.PI / 2, 0, 0);
    }
    // ---- tail (own pivoted part for wagging) ----
    const tail = sd.tail;
    if (tail === 'puff') {
      B.sph('tail', bellyC, 0.06, 0, -0.02, -0.02, 1, 1, 1.1);
    } else if (tail === 'long') {
      B.cap('tail', sp.ear, 0.04, 0.14, 0, -0.04, -0.09, 1.15, 0, 0);
      B.sph('tail', bellyC, 0.045, 0, -0.09, -0.17);
    } else if (tail === 'bushy') {
      B.sph('tail', sp.ear, 0.085, 0, -0.02, -0.07, 1, 1, 1.5);
      B.sph('tail', bellyC, 0.05, 0, 0.0, -0.18);
    } else if (tail === 'curly') {
      B.sph('tail', sp.ear, 0.09, 0, 0.04, -0.07, 1, 1.25, 1.1);
      B.sph('tail', sp.ear, 0.065, 0, 0.18, -0.11, 1, 1, 1);
      B.sph('tail', bellyC, 0.045, 0, 0.26, -0.09);
    } else if (tail === 'short') {
      B.sph('tail', sp.ear, 0.05, 0, -0.03, -0.02);
      if (sd.extras.indexOf('wag') !== -1) B.sph('tail', sp.ear, 0.035, 0, 0.02, -0.05);
    }
    if (sd.extras.indexOf('wings') !== -1) {
      B.sph('torso', h3ShadeHex(bodyC, 0.86), 0.08, -0.19, 0.28, -0.02, 0.4, 1, 1.25, 0, 0, 0.35);
      B.sph('torso', h3ShadeHex(bodyC, 0.86), 0.08, 0.19, 0.28, -0.02, 0.4, 1, 1.25, 0, 0, -0.35);
    }

    // ---- head (pivot at head center y=0.54) ----
    const H = 'head';
    const faceZ = 0.135;
    B.sph(H, bodyC, 0.165, 0, 0, 0, 1.03, 0.96, 0.98);
    // face disc / eye patches / muzzle
    if (sd.extras.indexOf('faceDisc') !== -1) {
      B.sph(H, h3MixHex(bodyC, '#fff6ec', 0.65), 0.12, -0.06, 0.0, 0.11, 1, 1.05, 0.42);
      B.sph(H, h3MixHex(bodyC, '#fff6ec', 0.65), 0.12, 0.06, 0.0, 0.11, 1, 1.05, 0.42);
    }
    if (sd.extras.indexOf('eyepatch') !== -1) {
      B.sph(H, '#3a3a3a', 0.05, -0.062, 0.02, 0.13, 1.9, 1.3, 0.5);
      B.sph(H, '#3a3a3a', 0.05, 0.062, 0.02, 0.13, 1.9, 1.3, 0.5);
    }
    const snout = sd.snout;
    if (snout === 'muzzle' || snout === 'whisker' || snout === 'snoutW' || snout === 'none') {
      const mcol = h3MixHex(bodyC, '#ffffff', 0.72);
      if (snout !== 'none') {
        B.sph(H, mcol, 0.062, 0, -0.045, 0.14, 1.22, 0.8, 0.72);
        B.sph(H, '#3a2c26', 0.021, 0, -0.022, 0.19, 1.25, 0.85, 0.8);
      }
      if (snout === 'whisker') {
        B.cyl(H, '#f5ead8', 0.004, 0.004, 0.09, -0.075, -0.06, 0.17, 0, 0, 1.35, 4);
        B.cyl(H, '#f5ead8', 0.004, 0.004, 0.09, 0.075, -0.06, 0.17, 0, 0, -1.35, 4);
        B.cone(H, earC, 0.03, 0.06, -0.13, 0.1, 0.06, 0, 0, 0.35);
        B.cone(H, earC, 0.03, 0.06, 0.13, 0.1, 0.06, 0, 0, -0.35);
      }
      if (snout === 'snoutW') {
        B.sph(H, '#fff6ec', 0.045, 0, -0.045, 0.175, 1.35, 0.72, 0.7);
      }
    } else if (snout === 'beak') {
      B.cone(H, '#f0a63c', 0.05, 0.11, 0, -0.035, 0.175, Math.PI / 2, 0, 0);
      B.cone(H, '#d98a2a', 0.035, 0.07, 0, -0.055, 0.16, Math.PI / 2, 0, 0);
    } else if (snout === 'bill') {
      B.sph(H, '#f5b23c', 0.07, 0, -0.04, 0.155, 1.25, 0.36, 0.9);
      B.sph(H, '#e69a2a', 0.055, 0, -0.07, 0.15, 1.1, 0.25, 0.75);
    } else if (snout === 'bigNose') {
      B.sph(H, '#3f3b44', 0.05, 0, -0.01, 0.16, 1.15, 1.25, 0.9);
    }
    // eyes (mood)
    let eyeScaleY = ar.mood === 'sleepy' ? 0.35 : 1;
    if (sd.extras.indexOf('sleepy') !== -1 && eyeScaleY === 1) eyeScaleY = 0.6;
    for (let i = 0; i < 2; i++) {
      const ex = i === 0 ? -0.063 : 0.063;
      if (ar.mood === 'happy') {
        B.sph(H, '#2d221c', 0.024, ex, 0.02, faceZ + 0.015, 1.15, 0.75, 0.6);
      } else {
        B.sph(H, '#2d221c', 0.028, ex, 0.02, faceZ + 0.01, 1, eyeScaleY, 0.7);
        if (eyeScaleY >= 1) B.sph(H, '#ffffff', 0.011, ex - 0.008, 0.032, faceZ + 0.028);
      }
    }
    // cheeks
    B.sph(H, '#ff9fb4', 0.03, -0.105, -0.03, 0.115, 1.1, 0.7, 0.45);
    B.sph(H, '#ff9fb4', 0.03, 0.105, -0.03, 0.115, 1.1, 0.7, 0.45);
    // ears
    const ears = sd.ears;
    for (let i = 0; i < 2; i++) {
      const sgn = i === 0 ? -1 : 1;
      if (ears === 'long') {
        const folded = sd.extras.indexOf('foldEar') !== -1 && i === 1;
        if (folded) {
          B.cap(H, bodyC, 0.042, 0.17, sgn * 0.07, 0.175, -0.01, 0, 0, sgn * -1.35);
          B.cap(H, innerC, 0.024, 0.14, sgn * 0.065, 0.165, 0.015, 0, 0, sgn * -1.35);
        } else {
          B.cap(H, bodyC, 0.042, 0.17, sgn * 0.07, 0.2, -0.01, 0, 0, sgn * -0.12);
          B.cap(H, innerC, 0.024, 0.14, sgn * 0.068, 0.2, 0.02, 0, 0, sgn * -0.12);
        }
      } else if (ears === 'round') {
        B.sph(H, earC, 0.058, sgn * 0.12, 0.135, -0.01, 1, 1, 0.7);
        B.sph(H, innerC, 0.032, sgn * 0.115, 0.13, 0.025, 1, 1, 0.5);
      } else if (ears === 'pointy') {
        B.cone(H, earC, 0.058, 0.14, sgn * 0.1, 0.165, 0, 0, 0, sgn * -0.18);
        B.cone(H, innerC, 0.03, 0.09, sgn * 0.097, 0.155, 0.018, 0, 0, sgn * -0.18);
        if (sd.extras.indexOf('tipEar') !== -1) B.sph(H, '#4a3a30', 0.03, sgn * 0.115, 0.235, 0);
      } else if (ears === 'floppy') {
        const len = i === 0 ? 0.15 : 0.11;
        B.cap(H, earC, 0.042, len, sgn * 0.17, 0.04, 0, 0, 0, sgn * -0.55, 1, 1, 0.7);
        B.sph(H, earC, 0.045, sgn * (i === 0 ? 0.215 : 0.2), -0.01, 0, 1, 1.1, 0.75);
      } else if (ears === 'biground') {
        B.sph(H, earC, 0.088, sgn * 0.16, 0.1, -0.01, 1, 1, 0.55);
        B.sph(H, innerC, 0.055, sgn * 0.16, 0.1, 0.02, 1, 1, 0.45);
      } else if (ears === 'tuft') {
        B.cone(H, earC, 0.03, 0.075, sgn * 0.05, 0.185, 0, 0, 0, sgn * -0.2);
      }
    }
    if (sd.extras.indexOf('buck') !== -1) {
      B.box(H, '#ffffff', 0.035, 0.045, 0.02, 0.008, 0, -0.06, 0.175);
      B.box(H, '#ffffff', 0.035, 0.045, 0.02, 0.008, 0, -0.075, 0.172);
    }
    if (sd.extras.indexOf('tuftTop') !== -1) {
      B.cone(H, earC, 0.03, 0.08, 0, 0.2, -0.03); B.cone(H, earC, 0.025, 0.06, 0.035, 0.19, -0.05, 0, 0, -0.3);
    }
    if (sd.extras.indexOf('eyeStalk') !== -1) {
      B.sph(H, bodyC, 0.06, -0.075, 0.19, 0.02, 1, 1, 1); B.sph(H, bodyC, 0.06, 0.075, 0.19, 0.02, 1, 1, 1);
      B.sph(H, '#2d221c', 0.025, -0.075, 0.2, 0.07); B.sph(H, '#2d221c', 0.025, 0.075, 0.2, 0.07);
      B.sph(H, '#6a9a5c', 0.07, 0, -0.06, 0.13, 1.6, 0.25, 0.4);
    }
    if (sd.extras.indexOf('antler') !== -1) {
      for (let i = 0; i < 2; i++) {
        const sgn = i === 0 ? -1 : 1;
        B.cyl(H, '#b08a5c', 0.016, 0.02, 0.12, sgn * 0.08, 0.2, 0, 0, 0, sgn * -0.25, 6);
        B.cyl(H, '#b08a5c', 0.012, 0.012, 0.07, sgn * 0.115, 0.25, 0.0, 0, 0, sgn * 0.5, 5);
      }
    }
    if (sd.extras.indexOf('cheekFur') !== -1) {
      B.cone(H, bodyC, 0.05, 0.09, -0.15, -0.04, 0.0, 0, 0, 1.4, 6); B.cone(H, bodyC, 0.05, 0.09, 0.15, -0.04, 0.0, 0, 0, -1.4, 6);
    }
    if (sd.extras.indexOf('owlGlasses') !== -1 || sd.prop === 'glasses') {
      B.tor(H, '#6b5a44', 0.056, 0.011, -0.063, 0.02, 0.168, 0, 0, 0);
      B.tor(H, '#6b5a44', 0.056, 0.011, 0.063, 0.02, 0.168, 0, 0, 0);
      B.box(H, '#6b5a44', 0.04, 0.012, 0.012, 0.004, 0, 0.02, 0.17);
    }

    // ---- Muse signature species prop ----
    if (sd.prop === 'honey') { // bear honey jar bag
      B.sph('torso', '#f2b23c', 0.075, 0.19, 0.24, 0.04, 1, 0.92, 0.85);
      B.cyl('torso', '#c98a2a', 0.05, 0.055, 0.03, 0.19, 0.305, 0.04, 0, 0, 0, 10);
      B.box('torso', '#f5e6c8', 0.09, 0.035, 0.02, 0.008, 0.19, 0.26, 0.1);
      B.sph('torso', '#8a5a2a', 0.018, 0.19, 0.2, 0.11, 1.2, 0.8, 0.5);
    } else if (sd.prop === 'bell') { // cat bell collar
      B.tor('torso', '#d94848', 0.125, 0.022, 0, 0.405, 0, Math.PI / 2, 0, 0);
      B.sph('torso', '#f2c14e', 0.042, 0, 0.36, 0.135);
      B.box('torso', '#8a5a2a', 0.03, 0.01, 0.01, 0.004, 0, 0.352, 0.165);
    } else if (sd.prop === 'scarf') { // dog scarf
      B.tor('torso', '#e86b58', 0.125, 0.04, 0, 0.4, 0, Math.PI / 2, 0, 0);
      B.box('torso', '#e86b58', 0.075, 0.17, 0.035, 0.025, 0.1, 0.32, 0.13, 0.1, 0, -0.15);
    } else if (sd.prop === 'acorn') { // squirrel acorn cap
      B.cyl(H, '#8a5a3c', 0.11, 0.12, 0.06, 0, 0.175, 0, 0, 0, 0, 12);
      B.sph(H, '#a86a3c', 0.09, 0, 0.2, 0, 1, 0.75, 1);
      B.cyl(H, '#6b4428', 0.012, 0.012, 0.045, 0, 0.265, 0, 0, 0, 0.2, 5);
    } else if (sd.prop === 'bamboo') { // panda bamboo leaf
      B.cyl(H, '#5f9e5c', 0.012, 0.015, 0.16, 0.06, 0.17, -0.02, 0, 0, -0.5, 6);
      B.sph(H, '#6cbb66', 0.055, 0.11, 0.24, -0.02, 1.6, 0.35, 0.8, 0, 0, -0.5);
      B.sph(H, '#6cbb66', 0.045, 0.05, 0.265, -0.03, 1.5, 0.32, 0.8, 0, 0, -0.2);
    } else if (sd.prop === 'carrot') { // rabbit carrot bag
      B.cone('torso', '#f28c3a', 0.055, 0.18, 0.2, 0.22, 0.06, 3.2, 0, 0.5);
      B.sph('torso', '#5fae62', 0.035, 0.235, 0.31, 0.085, 1, 1.3, 0.8);
      B.box('torso', '#e8d8b8', 0.02, 0.26, 0.02, 0.008, 0.14, 0.34, 0.06, 0, 0, -0.45);
    } else if (sd.prop === 'umbrella') { // frog leaf umbrella
      B.cyl('armR', '#6b8a4c', 0.012, 0.012, 0.4, 0.03, -0.28, 0.08, 1.0, 0, 0, 6);
      B.sph('armR', '#6cbb66', 0.2, 0.03, -0.5, 0.3, 1.15, 0.28, 1.0);
      B.tor('armR', '#4f9a54', 0.14, 0.015, 0.03, -0.51, 0.3, 0.2, 0, 0);
    } else if (sd.prop === 'crown') { // deer flower crown
      for (let i = 0; i < 6; i++) {
        const a = -0.9 + i * 0.36;
        B.sph(H, ['#ffc5d9', '#fff3b0', '#e3d3ff'][i % 3], 0.036, Math.sin(a) * 0.135, 0.135 + Math.cos(a) * 0.06, Math.cos(a) * 0.095 - 0.02, 1, 0.7, 1);
      }
      B.tor(H, '#7cc47f', 0.14, 0.016, 0, 0.125, 0, 0, 0, 0);
    } else if (sd.prop === 'muffler') { // wolf plaid muffler (check pattern bands)
      B.tor('torso', '#7d8fb8', 0.128, 0.05, 0, 0.4, 0, Math.PI / 2, 0, 0);
      B.box('torso', '#7d8fb8', 0.09, 0.18, 0.04, 0.028, 0.1, 0.31, 0.13, 0.08, 0, -0.12);
      B.box('torso', '#c9583f', 0.02, 0.18, 0.045, 0.01, 0.06, 0.31, 0.132, 0.08, 0, -0.12);
      B.box('torso', '#f0e2c8', 0.09, 0.02, 0.045, 0.01, 0.1, 0.26, 0.133, 0.08, 0, -0.12);
    } else if (sd.prop === 'knit') { // penguin knit hat + pom
      B.sph(H, '#e86b58', 0.14, 0, 0.14, -0.01, 1, 0.72, 1);
      B.tor(H, '#f6e6c8', 0.145, 0.03, 0, 0.1, 0, 0, 0, 0);
      B.sph(H, '#f6e6c8', 0.055, 0, 0.265, -0.02);
    }

    // ---- archetype hats / accessories ----
    const hat = ar.hat;
    if (hat === 'cap') {
      B.cyl(H, '#3d79b5', 0.13, 0.145, 0.07, 0, 0.145, 0, 0, 0, 0, 14);
      B.box(H, '#35689c', 0.2, 0.022, 0.12, 0.01, 0, 0.12, 0.15, 0.12, 0, 0);
      B.sph(H, '#f2c14e', 0.018, 0, 0.175, 0.125);
    } else if (hat === 'beret') {
      B.sph(H, '#b93f4c', 0.145, 0.012, 0.155, -0.02, 1, 0.42, 1, 0, 0, 0.14);
      B.cyl(H, '#8f2a36', 0.012, 0.012, 0.05, 0.02, 0.215, -0.02, 0.2, 0, 0.10, 6);
    } else if (hat === 'sleep') {
      B.cone(H, '#9f87c9', 0.12, 0.24, 0.03, 0.22, -0.05, -0.5, 0, 0.55);
      B.sph(H, '#f5f0ff', 0.04, 0.15, 0.29, -0.06);
    } else if (hat === 'bucket') {
      B.cyl(H, '#6f9c74', 0.11, 0.14, 0.1, 0, 0.16, 0, 0, 0, 0, 14);
      B.cyl(H, '#5f8a64', 0.175, 0.175, 0.028, 0, 0.115, 0, 0, 0, 0, 16);
    } else if (hat === 'towel') {
      B.cap(H, '#ffffff', 0.05, 0.18, 0, 0.185, -0.01, 0, 0, Math.PI / 2, 1, 1, 0.8);
      B.box(H, '#f4e8d8', 0.12, 0.03, 0.11, 0.01, 0, 0.21, -0.01);
    } else if (hat === 'phones') {
      B.tor(H, '#e86b58', 0.155, 0.018, 0, 0.03, 0, 0, 0, 0, Math.PI);
      B.sph(H, '#e86b58', 0.06, -0.17, 0.02, 0, 0.55, 1, 1);
      B.sph(H, '#e86b58', 0.06, 0.17, 0.02, 0, 0.55, 1, 1);
      B.sph(H, '#3a3a44', 0.04, -0.185, 0.02, 0, 0.45, 1, 1);
      B.sph(H, '#3a3a44', 0.04, 0.185, 0.02, 0, 0.45, 1, 1);
    } else if (hat === 'crown') {
      B.cyl(H, '#f5bf36', 0.115, 0.12, 0.06, 0, 0.17, 0, 0, 0, 0, 14);
      for (let i = 0; i < 5; i++) {
        const a = i * Math.PI * 2 / 5;
        B.cone(H, '#f5bf36', 0.032, 0.085, Math.cos(a) * 0.095, 0.235, Math.sin(a) * 0.095);
      }
      B.sph(H, '#e65a6a', 0.02, 0, 0.19, 0.12);
    } else if (hat === 'tophat') {
      B.cyl(H, '#2e263b', 0.1, 0.105, 0.17, 0, 0.22, 0, 0, 0, 0, 14);
      B.cyl(H, '#2e263b', 0.165, 0.165, 0.022, 0, 0.14, 0, 0, 0, 0, 16);
      B.cyl(H, '#d9a429', 0.107, 0.107, 0.025, 0, 0.165, 0, 0, 0, 0, 14);
    }
    const acc = ar.acc;
    if (acc === 'glasses' || acc === 'roundg') {
      B.tor(H, '#3b2e26', 0.048, 0.011, -0.063, 0.02, 0.166, 0, 0, 0);
      B.tor(H, '#3b2e26', 0.048, 0.011, 0.063, 0.02, 0.166, 0, 0, 0);
      B.box(H, '#3b2e26', 0.036, 0.012, 0.012, 0.004, 0, 0.02, 0.168);
      B.box(H, '#3b2e26', 0.012, 0.012, 0.13, 0.004, -0.115, 0.025, 0.08, 0, 0.35, 0);
      B.box(H, '#3b2e26', 0.012, 0.012, 0.13, 0.004, 0.115, 0.025, 0.08, 0, -0.35, 0);
    } else if (acc === 'sun') {
      B.box(H, '#23232c', 0.09, 0.05, 0.022, 0.012, -0.063, 0.022, 0.166);
      B.box(H, '#23232c', 0.09, 0.05, 0.022, 0.012, 0.063, 0.022, 0.166);
      B.box(H, '#23232c', 0.04, 0.014, 0.014, 0.004, 0, 0.03, 0.17);
      B.box(H, '#23232c', 0.012, 0.012, 0.13, 0.004, -0.115, 0.03, 0.08, 0, 0.35, 0);
      B.box(H, '#23232c', 0.012, 0.012, 0.13, 0.004, 0.115, 0.03, 0.08, 0, -0.35, 0);
    } else if (acc === 'mono') {
      B.tor(H, '#d4a028', 0.048, 0.011, 0.063, 0.02, 0.17, 0, 0, 0);
      B.cyl(H, '#d4a028', 0.005, 0.005, 0.12, 0.1, -0.06, 0.12, 0.2, 0, 0.4, 4);
    }
    return B.build();
  }

  /* ---------- Staff model builder ---------- */
  const H3_UNIFORM = {
    reception: { body: '#25395c', pants: '#1d2c47', accent: '#ffffff', tie: '#d94848', hat: '#25395c' },
    cleaner:   { body: '#4fb5a6', pants: '#2f7d73', accent: '#e8fbf8', tie: '#f78fa7', hat: '#4fb5a6' },
    builder:   { body: '#f08a2e', pants: '#7a5a3c', accent: '#ffe45c', tie: '#ffe45c', hat: '#ffd23f' },
    repair:    { body: '#3b6fb5', pants: '#2c4f85', accent: '#d9a429', tie: '#d9a429', hat: '#2f3d55' },
    server:    { body: '#2c2a35', pants: '#33313c', accent: '#ffffff', tie: '#e9b44c', hat: '#2c2a35' }
  };
  function h3StaffModel(staff) {
    const role = staff.role;
    const uni = H3_UNIFORM[role] || H3_UNIFORM.server;
    const pf = staff.profile || { skin: '#ffe2c6', hair: '#3b2a22', style: 'short' };
    const skinC = pf.skin, hairC = pf.hair;
    const B = new H3CB();
    const shirtC = (role === 'server' || role === 'reception') ? '#ffffff' : uni.body;

    // legs (pivot y=0.16)
    for (let i = 0; i < 2; i++) {
      const part = i === 0 ? 'legL' : 'legR';
      B.cap(part, uni.pants, 0.048, 0.07, 0, -0.06, 0);
      B.sph(part, '#4a3a33', 0.058, 0, -0.135, 0.018, 1.05, 0.62, 1.25);
    }
    // arms (pivot shoulder y=0.40)
    for (let i = 0; i < 2; i++) {
      const part = i === 0 ? 'armL' : 'armR';
      B.cap(part, role === 'server' || role === 'reception' ? '#ffffff' : uni.body, 0.046, 0.1, 0, -0.085, 0);
      B.sph(part, skinC, 0.048, 0, -0.175, 0);
    }
    // reception: blazer + white shirt + bow tie + badge
    if (role === 'reception') {
      B.box('torso', uni.accent, 0.09, 0.14, 0.03, 0.015, 0, 0.34, 0.125, 0.05, 0, 0);
      B.cone('torso', uni.tie, 0.032, 0.06, -0.036, 0.405, 0.145, 0.25, 0, Math.PI / 2 + 0.25);
      B.cone('torso', uni.tie, 0.032, 0.06, 0.036, 0.405, 0.145, 0.25, 0, -Math.PI / 2 + 0.25);
      B.sph('torso', uni.tie, 0.022, 0, 0.405, 0.155);
      B.sph('torso', '#f2c14e', 0.026, 0.08, 0.34, 0.14, 1, 1, 0.4);
    } else if (role === 'cleaner') {
      B.box('torso', uni.accent, 0.22, 0.26, 0.03, 0.025, 0, 0.28, 0.13);
      B.box('torso', uni.accent, 0.05, 0.1, 0.03, 0.015, -0.09, 0.375, 0.1, 0, 0, 0.5);
      B.box('torso', uni.accent, 0.05, 0.1, 0.03, 0.015, 0.09, 0.375, 0.1, 0, 0, -0.5);
      B.sph('torso', uni.tie, 0.06, 0, 0.3, 0.15, 1, 1, 0.3);
    } else if (role === 'builder') {
      B.box('torso', uni.accent, 0.26, 0.2, 0.035, 0.03, 0, 0.3, 0.125);
      B.box('torso', uni.accent, 0.28, 0.045, 0.16, 0.02, 0, 0.3, 0.05, 0, 0, 0);
      B.tor('torso', '#7a5230', 0.155, 0.035, 0, 0.2, 0, Math.PI / 2, 0, 0);
      B.box('torso', '#7a5230', 0.1, 0.1, 0.07, 0.02, 0.12, 0.19, 0.12);
    } else if (role === 'repair') {
      B.box('torso', '#2c4f85', 0.14, 0.2, 0.03, 0.02, 0, 0.3, 0.125);
      B.box('torso', '#2c4f85', 0.035, 0.1, 0.03, 0.012, -0.07, 0.39, 0.115);
      B.box('torso', '#2c4f85', 0.035, 0.1, 0.03, 0.012, 0.07, 0.39, 0.115);
      B.tor('torso', '#d9a429', 0.155, 0.038, 0, 0.2, 0, Math.PI / 2, 0, 0);
      B.box('torso', '#8a5a3c', 0.08, 0.12, 0.08, 0.02, -0.13, 0.19, 0.11);
      B.box('torso', '#8a5a3c', 0.08, 0.1, 0.07, 0.02, 0.14, 0.19, 0.1);
    } else if (role === 'server') {
      B.box('torso', '#ffffff', 0.085, 0.15, 0.03, 0.015, 0, 0.34, 0.125, 0.05, 0, 0);
      B.cone('torso', uni.tie, 0.03, 0.055, -0.034, 0.405, 0.145, 0.25, 0, Math.PI / 2 + 0.25);
      B.cone('torso', uni.tie, 0.03, 0.055, 0.034, 0.405, 0.145, 0.25, 0, -Math.PI / 2 + 0.25);
      B.sph('torso', uni.tie, 0.02, 0, 0.405, 0.155);
      B.box('torso', '#1e1c26', 0.2, 0.18, 0.028, 0.02, 0, 0.23, 0.13);
    }
    // torso base
    B.cap('torso', role === 'reception' || role === 'server' ? uni.body : uni.body, 0.148, 0.08, 0, 0.27, 0, 0, 0, 0, 1.02, 1, 0.88);

    // head (pivot y=0.54)
    const H = 'head';
    B.sph(H, skinC, 0.16, 0, 0, 0, 1, 0.98, 0.98);
    // hair
    B.sph(H, hairC, 0.165, 0, 0.035, -0.02, 1.02, 0.82, 1.0);
    B.sph(H, hairC, 0.16, 0, -0.02, -0.04, 1.0, 0.85, 0.75);
    if (pf.style === 'bun') { B.sph(H, hairC, 0.06, 0, 0.15, -0.14); }
    else if (pf.style === 'bob') { B.sph(H, hairC, 0.08, -0.13, -0.02, -0.02, 0.7, 1.25, 0.9); B.sph(H, hairC, 0.08, 0.13, -0.02, -0.02, 0.7, 1.25, 0.9); }
    else if (pf.style === 'spiky') { for (let i = 0; i < 3; i++) B.cone(H, hairC, 0.045, 0.1, -0.07 + i * 0.07, 0.175, -0.03, -0.15, 0, (i - 1) * 0.25); }
    // want hair not to cover the face: add fringe sphere pushed up
    B.sph(H, hairC, 0.1, 0, 0.1, 0.08, 1.25, 0.5, 0.85);
    // eyes
    B.sph(H, '#2d221c', 0.026, -0.06, 0.02, 0.148, 1, 1, 0.7);
    B.sph(H, '#2d221c', 0.026, 0.06, 0.02, 0.148, 1, 1, 0.7);
    B.sph(H, '#ffffff', 0.01, -0.068, 0.03, 0.162);
    B.sph(H, '#ffffff', 0.01, 0.052, 0.03, 0.162);
    B.sph(H, '#ff9fb4', 0.028, -0.1, -0.028, 0.125, 1.1, 0.7, 0.45);
    B.sph(H, '#ff9fb4', 0.028, 0.1, -0.028, 0.125, 1.1, 0.7, 0.45);
    B.sph(H, '#c96a5a', 0.02, 0, -0.05, 0.155, 1.5, 0.5, 0.7);
    if (role === 'reception') {
      B.cyl(H, uni.hat, 0.125, 0.145, 0.085, 0, 0.14, 0, 0, 0, 0, 14);
      B.box(H, uni.hat, 0.2, 0.022, 0.1, 0.01, 0, 0.105, 0.15, 0.12, 0, 0);
      B.cyl(H, '#f2c14e', 0.146, 0.146, 0.02, 0, 0.105, 0, 0, 0, 0, 14);
      B.sph(H, '#f2c14e', 0.022, 0, 0.155, 0.125, 1, 1, 0.5);
    } else if (role === 'cleaner') {
      B.tor(H, uni.hat, 0.15, 0.026, 0, 0.075, 0, 0, 0, 0.08, Math.PI * 2);
      B.sph(H, uni.tie, 0.04, 0.12, 0.09, 0.07, 1, 0.8, 0.7);
      B.sph(H, '#ffffff', 0.06, 0, 0.12, 0.045, 1.4, 0.7, 1.1);
      B.sph(H, '#ffffff', 0.045, -0.06, 0.115, 0.08, 1.1, 0.7, 1);
      B.sph(H, '#ffffff', 0.045, 0.06, 0.115, 0.08, 1.1, 0.7, 1);
    } else if (role === 'builder') {
      B.sph(H, '#ffd23f', 0.175, 0, 0.095, -0.005, 1, 0.72, 1.02);
      B.cyl(H, '#ffd23f', 0.2, 0.2, 0.028, 0, 0.095, 0.03, 0, 0, 0, 18);
      B.box(H, '#e6b52e', 0.035, 0.04, 0.34, 0.014, 0, 0.19, 0);
    } else if (role === 'repair') {
      B.tor(H, '#2f3d55', 0.052, 0.014, -0.06, 0.075, 0.14, 0, 0, 0);
      B.tor(H, '#2f3d55', 0.052, 0.014, 0.06, 0.075, 0.14, 0, 0, 0);
      B.box(H, '#2f3d55', 0.036, 0.014, 0.016, 0.004, 0, 0.075, 0.145);
      B.tor(H, '#2f3d55', 0.15, 0.022, 0, 0.075, 0, 0, 0, 0, Math.PI * 2);
    } else if (role === 'server') {
      B.cyl(H, '#2c2a35', 0.13, 0.14, 0.06, 0, 0.15, 0, 0, 0, 0, 14);
      B.cyl(H, '#e9b44c', 0.14, 0.14, 0.015, 0, 0.125, 0, 0, 0, 0, 14);
    }
    // role props attached to hands
    if (role === 'cleaner') {
      B.cyl('armR', '#9c6844', 0.014, 0.016, 0.7, 0.02, -0.15, 0.12, 0.75, 0, 0, 6);
      B.box('armR', '#f2cf66', 0.16, 0.12, 0.05, 0.025, 0.02, -0.46, 0.33, 0.75, 0, 0);
      B.box('armR', '#e2b84a', 0.17, 0.03, 0.06, 0.012, 0.02, -0.52, 0.36, 0.75, 0, 0);
    } else if (role === 'builder') {
      B.cyl('armR', '#8a5a3c', 0.016, 0.018, 0.34, 0.01, -0.24, 0.06, 1.2, 0, 0, 6);
      B.box('armR', '#9aa3b0', 0.14, 0.07, 0.07, 0.02, 0.01, -0.39, 0.16, 1.2, 0, 0);
      B.box('armR', '#7c8794', 0.05, 0.02, 0.07, 0.008, 0.01, -0.435, 0.18, 1.2, 0, 0);
    } else if (role === 'repair') {
      B.cyl('armR', '#8f99a8', 0.015, 0.018, 0.34, 0.01, -0.24, 0.06, 1.15, 0, 0, 6);
      B.tor('armR', '#8f99a8', 0.045, 0.016, 0.01, -0.42, 0.16, 1.15, 0, 0, Math.PI * 1.45);
    } else if (role === 'server') {
      B.cyl('armL', '#e8e2d8', 0.16, 0.16, 0.022, -0.06, -0.2, 0.06, 0, 0, 0, 16);
      B.cyl('armL', '#ffffff', 0.04, 0.032, 0.07, -0.07, -0.16, 0.06, 0, 0, 0, 10);
      B.cyl('armL', '#6b4a32', 0.035, 0.035, 0.07, -0.01, -0.16, 0.06, 0, 0, 0, 10);
    } else if (role === 'reception') {
      B.box('armL', '#25395c', 0.12, 0.1, 0.03, 0.012, -0.02, -0.17, 0.04, 0, 0, 0);
      B.sph('armL', '#f2c14e', 0.02, -0.02, -0.165, 0.06);
    }
    return B.build();
  }

  function h3MakeCharGroup(parts, scale) {
    const g = new THREE.Group();
    const mat = h3CharMat();
    const order = ['legL', 'legR', 'tail', 'torso', 'armL', 'armR', 'head'];
    const pivots = { legL: [-0.075, 0.16, 0], legR: [0.075, 0.16, 0], tail: [0, 0.22, -0.15], torso: [0, 0, 0], armL: [-0.205, 0.4, 0], armR: [0.205, 0.4, 0], head: [0, 0.54, 0] };
    const meshes = {};
    for (let i = 0; i < order.length; i++) {
      const k = order[i];
      if (!parts[k]) continue;
      const mesh = new THREE.Mesh(parts[k], mat);
      mesh.castShadow = true; mesh.receiveShadow = false;
      mesh.userData.partName = k;
      const pv = pivots[k];
      mesh.position.set(pv[0], pv[1], pv[2]);
      g.add(mesh);
      meshes[k] = mesh;
    }
    g.scale.setScalar(scale || 1);
    g.userData.parts = meshes;
    return g;
  }
  let h3CharMatCache = null;
  function h3CharMat() {
    if (h3CharMatCache) return h3CharMatCache;
    h3CharMatCache = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.74, metalness: 0.02 });
    return h3CharMatCache;
  }
