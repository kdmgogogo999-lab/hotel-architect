/* M3 bake runner — runs inside Chromium (WebGL via SwiftShader) against the M2.2 builders.
 * Renders true Three.js r160 PBR models with an Orthographic isometric camera (az 45°, el 42°)
 * into transparent sprite frames, packs them into 2048-wide atlases and returns PNG data URLs + meta.
 */
(function () {
  var B = window.__HA_BAKE__;
  if (!B) { console.error('[bake] __HA_BAKE__ missing'); return; }
  var THREE = B.THREE;
  var S = 96;                                  // bake pixels per world unit
  var AZ = Math.PI / 4, EL = 42 * Math.PI / 180;
  var CAZ = Math.cos(AZ), SAZ = Math.sin(AZ), CEL = Math.cos(EL), SEL = Math.sin(EL);
  var V_RIGHT = new THREE.Vector3(CAZ, 0, -SAZ);
  var V_UP = new THREE.Vector3(-SAZ * SEL, CEL, -CAZ * SEL);
  var V_DIR = new THREE.Vector3(SAZ * CEL, SEL, CAZ * CEL);
  var ATLAS_W = 2048, ATLAS_MAXH = 2048;
  var scene, camera, renderer, root, decoMat;

  function lightAt(hour) {
    var keys = B.H3_LIGHT_KEYS;
    var a = keys[0], b = keys[keys.length - 1];
    for (var i = 0; i < keys.length - 1; i++) {
      if (hour >= keys[i].h && hour <= keys[i + 1].h) { a = keys[i]; b = keys[i + 1]; break; }
    }
    var t = b.h === a.h ? 0 : (hour - a.h) / (b.h - a.h);
    var cA = new THREE.Color(a.hemiSky), cB = new THREE.Color(b.hemiSky);
    var fA = new THREE.Color(a.sunCol), fB = new THREE.Color(b.sunCol);
    return {
      hemiSky: cA.clone().lerp(cB, t).getHex(),
      hemiGnd: new THREE.Color(a.hemiGnd).lerp(new THREE.Color(b.hemiGnd), t).getHex(),
      fillCol: cA.clone().lerp(cB, t).getHex(),
      sunCol: fA.clone().lerp(fB, t).getHex(),
      hemi: a.hemi + (b.hemi - a.hemi) * t,
      sunI: a.sunI + (b.sunI - a.sunI) * t,
      sunEl: a.sunEl + (b.sunEl - a.sunEl) * t,
      sunAz: a.sunAz + (b.sunAz - a.sunAz) * t,
      night: a.night + (b.night - a.night) * t,
      exposure: a.exposure + (b.exposure - a.exposure) * t
    };
  }

  function setup() {
    scene = new THREE.Scene();
    scene.background = null;
    var L = lightAt(8.5);
    scene.add(new THREE.HemisphereLight(L.hemiSky, L.hemiGnd, L.hemi));
    var sun = new THREE.DirectionalLight(L.sunCol, L.sunI);
    sun.position.set(Math.cos(L.sunEl) * Math.sin(L.sunAz), Math.max(0.1, Math.sin(L.sunEl)), Math.cos(L.sunEl) * Math.cos(L.sunAz)).multiplyScalar(30);
    scene.add(sun); scene.add(sun.target);
    var fill = new THREE.DirectionalLight(L.fillCol, 0.22 + 0.25 * (1 - L.night));
    fill.position.set(-Math.sin(L.sunAz) * 18, 12, -Math.cos(L.sunAz) * 18);
    scene.add(fill);
    root = new THREE.Group();
    scene.add(root);
    renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true, premultipliedAlpha: true });
    renderer.setPixelRatio(1);
    renderer.setClearColor(0x000000, 0);
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = L.exposure;
    renderer.shadowMap.enabled = false;
    camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 250);
    camera.up.set(0, 1, 0);
    decoMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.86, metalness: 0.0 });
  }

  /* ---------------- builders ---------------- */
  var FLOOR_SPEC = {
    grass:  { color: 0xffffff, tex: 'grass',  rough: 0.92, bump: 0.05, y: -0.02 },
    road:   { color: 0xffffff, tex: 'road',   rough: 0.88, bump: 0.08, y: -0.016 },
    wood:   { color: 0xd9a86b, tex: 'wood',   rough: 0.70, bump: 0.03, y: 0.0 },
    carpet: { color: 0xe8b6bd, tex: 'carpet', rough: 0.94, bump: 0.05, y: 0.004 },
    marble: { color: 0xf7f4ef, tex: 'marble', rough: 0.34, bump: 0.01, y: 0.0 },
    spa:    { color: 0xcfeef0, tex: 'tile',   rough: 0.28, bump: 0.03, y: 0.0 }
  };
  var floorMatCache = {};
  function floorMat(type) {
    if (floorMatCache[type]) return floorMatCache[type];
    var spec = FLOOR_SPEC[type] || FLOOR_SPEC.grass;
    var m = new THREE.MeshStandardMaterial({ color: spec.color, roughness: spec.rough, metalness: 0.0 });
    var tx = B.H3TEX[spec.tex];
    if (tx) {
      m.map = tx.map;
      if (tx.bumpMap) { m.bumpMap = tx.bumpMap; m.bumpScale = spec.bump; }
      if (tx.roughnessMap) m.roughnessMap = tx.roughnessMap;
    }
    floorMatCache[type] = m;
    return m;
  }

  function buildWallGroup(mask, win) {
    var wb = new B.H3MB();
    var WT = 0.42, WT_P = WT + 0.02, WHO = WT / 2, WH = 0.56;
    var lN = !!(mask & 1), lE = !!(mask & 2), lS = !!(mask & 4), lW = !!(mask & 8);
    var addWallCap = function (cx, cz, w, d) { wb.box('plasterWarm', w + 0.08, 0.065, d + 0.08, 0.028, cx, 0.58 + 0.0325, cz); };
    var addWallBase = function (cx, cz, w, d) { wb.box('woodWalnut', w + 0.04, 0.085, d + 0.04, 0.02, cx, 0.055, cz); };
    var addWallPillar = function (cx, cz) {
      wb.box('plaster', WT_P, WH, WT_P, 0.04, cx, 0.02 + WH / 2, cz);
      addWallCap(cx, cz, WT_P, WT_P);
      addWallBase(cx, cz, WT_P, WT_P);
    };
    var addWallRun = function (cx, cz, horiz, len) {
      if (horiz) { wb.box('plaster', len, WH, WT, 0.035, cx, 0.02 + WH / 2, cz); addWallCap(cx, cz, len, WT); addWallBase(cx, cz, len, WT); }
      else { wb.box('plaster', WT, WH, len, 0.035, cx, 0.02 + WH / 2, cz); addWallCap(cx, cz, WT, len); addWallBase(cx, cz, WT, len); }
    };
    var nLink = (lN ? 1 : 0) + (lS ? 1 : 0) + (lW ? 1 : 0) + (lE ? 1 : 0);
    if (nLink === 2 && ((lW && lE) || (lN && lS))) {
      if (lW && lE) addWallRun(0, 0, true, 1.0); else addWallRun(0, 0, false, 1.0);
    } else if (nLink === 0) {
      addWallPillar(0, 0);
    } else {
      addWallPillar(0, 0);
      var ph = WT_P / 2 - 0.02;
      if (lE) addWallRun((ph + 0.5) / 2, 0, true, 0.5 - ph);
      if (lW) addWallRun(-(ph + 0.5) / 2, 0, true, 0.5 - ph);
      if (lS) addWallRun(0, (ph + 0.5) / 2, false, 0.5 - ph);
      if (lN) addWallRun(0, -(ph + 0.5) / 2, false, 0.5 - ph);
    }
    var addWin = function (sgn) {
      var f0 = WHO + 0.005, f1 = WHO + 0.03, f2 = WHO + 0.05;
      wb.box('darkWood', 0.52, 0.4, 0.05, 0.02, 0, 0.4, sgn * f0);
      wb.box('windowGlow', 0.42, 0.3, 0.035, 0.012, 0, 0.4, sgn * f1);
      wb.box('woodLight', 0.045, 0.3, 0.04, 0.01, 0, 0.4, sgn * f2);
      wb.box('woodLight', 0.42, 0.04, 0.04, 0.01, 0, 0.4, sgn * f2);
    };
    if (win & 1) addWin(1);
    if (win & 2) addWin(-1);
    var comp = wb.compile();
    var g = new THREE.Group();
    for (var i = 0; i < comp.buckets.length; i++) {
      g.add(new THREE.Mesh(comp.buckets[i].geometry, B.h3Mat(comp.buckets[i].matKey)));
    }
    return g;
  }

  function buildDoor(horiz, ang) {
    var dg = new THREE.Group();
    var frameB = new B.H3MB();
    frameB.box('woodWalnut', 0.09, 0.66, 0.24, 0.025, -0.44, 0.33, 0);
    frameB.box('woodWalnut', 0.09, 0.66, 0.24, 0.025, 0.44, 0.33, 0);
    frameB.box('woodWalnut', 1.02, 0.09, 0.24, 0.03, 0, 0.66, 0);
    var fc = frameB.compile();
    for (var i = 0; i < fc.buckets.length; i++) dg.add(new THREE.Mesh(fc.buckets[i].geometry, B.h3Mat(fc.buckets[i].matKey)));
    var pivot = new THREE.Group();
    pivot.position.set(-0.39, 0, 0);
    var leafB = new B.H3MB();
    leafB.box('woodOak', 0.78, 0.56, 0.055, 0.025, 0.39, 0.36, 0);
    leafB.box('woodLight', 0.6, 0.2, 0.065, 0.02, 0.39, 0.46, 0);
    leafB.box('woodLight', 0.6, 0.2, 0.065, 0.02, 0.39, 0.25, 0);
    leafB.sph('brass', 0.035, 0.7, 0.36, 0.045, 1, 1, 0.6);
    var lc = leafB.compile();
    for (var j = 0; j < lc.buckets.length; j++) pivot.add(new THREE.Mesh(lc.buckets[j].geometry, B.h3Mat(lc.buckets[j].matKey)));
    pivot.rotation.y = ang;
    dg.add(pivot);
    if (!horiz) dg.rotation.y = Math.PI / 2;
    return dg;
  }

  function buildArch() {
    var eb = new B.H3MB();
    eb.box('woodWalnut', 0.09, 1.2, 0.09, 0.03, -0.62, 0.6, 0);
    eb.box('woodWalnut', 0.09, 1.2, 0.09, 0.03, 0.62, 0.6, 0);
    eb.box('woodWalnut', 1.42, 0.08, 0.1, 0.03, 0, 1.2, 0);
    eb.plane('signMat', 1.16, 0.36, 0, 0.98, 0.05, 0);
    eb.box('woodWalnut', 1.22, 0.42, 0.04, 0.02, 0, 0.98, 0.01);
    eb.sph('brass', 0.055, -0.62, 1.26, 0); eb.sph('brass', 0.055, 0.62, 1.26, 0);
    var ec = eb.compile();
    var g = new THREE.Group();
    for (var i = 0; i < ec.buckets.length; i++) g.add(new THREE.Mesh(ec.buckets[i].geometry, B.h3Mat(ec.buckets[i].matKey)));
    return g;
  }

  function seeded(seed) { var s = seed >>> 0; return function () { s = (Math.imul(s, 1664525) + 1013904223) | 0; return ((s >>> 0) / 4294967296); }; }

  function buildDecor(kind, seed) {
    var cv = new B.H3CB();
    var rnd = seeded(seed);
    var green = ['#8fcf8a', '#7cc47f', '#a6db98', '#6fba78'];
    var blossom = ['#f6b8cc', '#f9c9d8', '#f3a7c0'];
    if (kind === 'tree' || kind === 'treeBlossom') {
      var s = 1.0;
      var tc = ['#8a5a3c', '#7a4d35'][Math.floor(rnd() * 2)];
      cv.cyl('decor', tc, 0.09 * s, 0.14 * s, 0.7 * s, 0, 0.35 * s, 0, 0, 0, 0, 8);
      var pal = kind === 'treeBlossom' ? blossom : green;
      var n = 3 + Math.floor(rnd() * 2);
      for (var i = 0; i < n; i++) {
        var a = rnd() * 6.28, rr = rnd() * 0.28 * s;
        var col = pal[Math.floor(rnd() * pal.length)];
        cv.sphMd('decor', col, (0.42 + rnd() * 0.2) * s, Math.cos(a) * rr, (0.88 + rnd() * 0.34) * s, Math.sin(a) * rr, 1, 0.82, 1);
      }
      cv.sphMd('decor', pal[0], 0.3 * s, 0.1 * s, 1.16 * s, -0.05 * s, 1, 0.8, 1);
    } else if (kind === 'bush') {
      var sb = 1.0;
      var c = green[Math.floor(rnd() * green.length)];
      cv.sphMd('decor', c, 0.3 * sb, 0, 0.2 * sb, 0, 1.25, 0.8, 1.15);
      cv.sphMd('decor', c, 0.22 * sb, 0.26 * sb, 0.16 * sb, 0.08 * sb, 1.1, 0.8, 1.1);
      cv.sphMd('decor', c, 0.18 * sb, -0.24 * sb, 0.14 * sb, -0.06 * sb, 1.1, 0.8, 1.1);
    } else if (kind === 'flowers') {
      var cols2 = ['#fffdf2', '#ffe680', '#ffc5d9', '#e3d3ff', '#ff9fc0'];
      var nf = 3 + Math.floor(rnd() * 4);
      for (var k = 0; k < nf; k++) {
        var fx = (rnd() - 0.5) * 0.5, fz = (rnd() - 0.5) * 0.5;
        cv.cyl('decor', '#5f9e5c', 0.012, 0.014, 0.16 + rnd() * 0.08, fx, 0.09, fz, 0, 0, 0, 5);
        var cc = cols2[Math.floor(rnd() * cols2.length)];
        var fy = 0.19 + rnd() * 0.07;
        for (var p = 0; p < 4; p++) {
          var aa = p * Math.PI / 2 + rnd();
          cv.sphLo('decor', cc, 0.035, fx + Math.cos(aa) * 0.035, fy, fz + Math.sin(aa) * 0.035, 1, 0.6, 1);
        }
        cv.sphLo('decor', '#f2b23a', 0.025, fx, fy + 0.015, fz, 1, 0.7, 1);
      }
    } else if (kind === 'fence') {
      for (var q = 0; q < 4; q++) {
        var px = -0.75 + q * 0.5;
        cv.box('decor', '#fbf1de', 0.05, 0.26, 0.035, 0.015, px, 0.19, 0);
        cv.cone('decor', '#fbf1de', 0.035, 0.06, px, 0.35, 0);
      }
      cv.box('decor', '#ead9bd', 2.0, 0.04, 0.03, 0.012, 0, 0.2, 0);
      var posts = [-1, 0, 1];
      for (var pi = 0; pi < posts.length; pi++) {
        cv.box('decor', '#d9b98c', 0.085, 0.36, 0.085, 0.03, posts[pi], 0.18, 0);
        cv.cone('decor', '#e7c89c', 0.06, 0.07, posts[pi], 0.4, 0);
      }
    } else if (kind === 'stone') {
      cv.cyl('decor', '#cfc6b6', 0.27, 0.3, 0.05, 0, -0.015, 0, 0, 0, 0, 12);
    }
    var built = cv.build();
    var geo = built.decor;
    var mesh = new THREE.Mesh(geo, decoMat);
    return mesh;
  }

  /* ---------------- job list ---------------- */
  var jobs = [];
  function addJob(name, obj, opt) { var j = opt || {}; j.name = name; j.obj = obj; jobs.push(j); }

  function buildAll() {
    // M4.7 — Muse #352 3D upgrade override (window.__HA_M47_BAKE__) when present
    var M47 = (typeof window !== 'undefined') ? window.__HA_M47_BAKE__ : null;
    if (M47) console.log('[bake] M47 3D override active:', M47.version || '?');
    // floors
    for (var ft in FLOOR_SPEC) {
      for (var r = 0; r < 4; r++) {
        var geo = new THREE.PlaneGeometry(1.004, 1.004); geo.rotateX(-Math.PI / 2);
        var m = new THREE.Mesh(geo, floorMat(ft));
        m.rotation.y = r * Math.PI / 2; m.position.y = FLOOR_SPEC[ft].y;
        addJob('fl:' + ft + ':' + r, m);
      }
    }
    // walls 16 masks × window states
    for (var mask = 0; mask < 16; mask++) {
      for (var win = 0; win < 4; win++) {
        if (win !== 0) {
          // window only shows on exposed faces; keep both variants but skip impossible combos (N+S both exposed is fine)
        }
        addJob('wall:' + mask + ':' + win, buildWallGroup(mask, win));
      }
    }
    // doors: 2 orientations × 5 angles
    var angs = [0, -0.35, -0.7, -1.05, -1.35];
    for (var hi = 0; hi < 2; hi++) {
      for (var ai = 0; ai < angs.length; ai++) {
        addJob('door:' + (hi ? 'h' : 'v') + ':' + ai, buildDoor(hi === 1, angs[ai]));
      }
    }
    // furniture 108 × 4 rotations
    var cat = B.CATALOG;
    var itemMeta = {};
    var fpSizes = {};
    for (var ci = 0; ci < cat.length; ci++) {
      var def = cat[ci];
      var model;
      try { model = (M47 && M47.item) ? M47.item(def.id) : B.h3GetModel(def.id); } catch (e) { console.error('[bake] model fail', def.id, e); continue; }
      var g = new THREE.Group();
      for (var bi = 0; bi < model.buckets.length; bi++) g.add(new THREE.Mesh(model.buckets[bi].geometry, B.h3Mat(model.buckets[bi].matKey)));
      for (var rot = 0; rot < 4; rot++) addJob('item:' + def.id + ':' + rot, g, { rotY: -Math.PI / 2 * rot });
      var lights = [];
      if (model.lights) for (var li = 0; li < model.lights.length; li++) {
        var L = model.lights[li];
        lights.push({ x: L.x, y: L.y, z: L.z, c: L.color, i: L.intensity, d: L.dist });
      }
      itemMeta[def.id] = { w: model.w || 1, h: model.h || 1, maxY: Math.round((model.maxY || 0.6) * 1000) / 1000, lights: lights };
      fpSizes[(model.w || 1) + 'x' + (model.h || 1)] = 1;
    }
    // scaffolds for each footprint size
    for (var szk in fpSizes) {
      var parts = szk.split('x'); var sw = parseInt(parts[0], 10), sh = parseInt(parts[1], 10);
      var sc = B.h3GetScaffold(sw, sh);
      var sg = new THREE.Group();
      for (var si = 0; si < sc.buckets.length; si++) sg.add(new THREE.Mesh(sc.buckets[si].geometry, B.h3Mat(sc.buckets[si].matKey)));
      addJob('scaf:' + szk, sg);
    }
    // M3.5 — characters baked in 8 facing directions around Y (d*45°, front = +z at d=0).
    // Frame keys: guest:<i>:<d> · staff:<role>:<style>:<d>  (d 0..7)
    var CHAR_DIRS = 8;
    // guests 120 × 8 directions
    for (var gi = 0; gi < B.GUEST_ROSTER.length; gi++) {
      var gparts = (M47 && M47.guest) ? M47.guest(B.GUEST_ROSTER[gi]) : B.h3GuestModel(B.GUEST_ROSTER[gi]);
      var gg = B.h3MakeCharGroup(gparts, 0.84);
      for (var gd = 0; gd < CHAR_DIRS; gd++) addJob('guest:' + gi + ':' + gd, gg, { rotY: gd * Math.PI / 4 });
    }
    // staff 5 roles × 4 hair styles × 8 directions
    var styles = ['short', 'bun', 'bob', 'spiky'];
    var roles = ['reception', 'cleaner', 'builder', 'repair', 'server'];
    for (var ri = 0; ri < roles.length; ri++) {
      for (var sti = 0; sti < styles.length; sti++) {
        var staffArg = { role: roles[ri], profile: { skin: '#ffe2c6', hair: '#3b2a22', style: styles[sti] } };
        var sparts = (M47 && M47.staff) ? M47.staff(staffArg) : B.h3StaffModel(staffArg);
        var sg2 = B.h3MakeCharGroup(sparts, 0.9);
        for (var sd = 0; sd < CHAR_DIRS; sd++) addJob('staff:' + roles[ri] + ':' + sti + ':' + sd, sg2, { rotY: sd * Math.PI / 4 });
      }
    }
    // decor
    addJob('tree:0', buildDecor('tree', 101));
    addJob('tree:1', buildDecor('tree', 202));
    addJob('treeB:0', buildDecor('treeBlossom', 303));
    addJob('bush:0', buildDecor('bush', 404));
    addJob('bush:1', buildDecor('bush', 505));
    addJob('flowers:0', buildDecor('flowers', 606));
    addJob('flowers:1', buildDecor('flowers', 707));
    addJob('fence', buildDecor('fence', 1));
    addJob('stone', buildDecor('stone', 1));
    addJob('arch', buildArch());
    return itemMeta;
  }

  /* ---------------- measure / pack / render ---------------- */
  function computeBounds(obj) {
    obj.updateMatrixWorld(true);
    var box = new THREE.Box3().setFromObject(obj);
    if (box.isEmpty()) return { w: 8, h: 8, ax: 4, ay: 4 };
    var minU = 1e9, maxU = -1e9, minV = 1e9, maxV = -1e9;
    for (var i = 0; i < 8; i++) {
      var x = (i & 1) ? box.max.x : box.min.x, y = (i & 2) ? box.max.y : box.min.y, z = (i & 4) ? box.max.z : box.min.z;
      var u = (x * V_RIGHT.x + z * V_RIGHT.z) * S;
      var v = -(x * V_UP.x + y * V_UP.y + z * V_UP.z) * S;
      if (u < minU) minU = u; if (u > maxU) maxU = u; if (v < minV) minV = v; if (v > maxV) maxV = v;
    }
    var pad = 2;
    var u0 = Math.floor(minU) - pad, u1 = Math.ceil(maxU) + pad, v0 = Math.floor(minV) - pad, v1 = Math.ceil(maxV) + pad;
    return { w: Math.max(4, u1 - u0), h: Math.max(4, v1 - v0), ax: -u0, ay: -v0 };
  }

  function shelfPack(frames) {
    // frames: [{name,w,h,...}]
    var order = frames.slice().sort(function (a, b) { return b.h - a.h || b.w - a.w; });
    var atlases = [];
    var x = 0, y = 0, shelfH = 0;
    var cur = null;
    for (var i = 0; i < order.length; i++) {
      var f = order[i];
      if (f.w > ATLAS_W) throw new Error('frame too wide ' + f.name + ' ' + f.w);
      if (!cur || x + f.w > ATLAS_W) {
        x = 0; y += shelfH; shelfH = 0;
      }
      if (!cur || y + f.h > ATLAS_MAXH) {
        cur = { w: ATLAS_W, h: 0 };
        atlases.push(cur);
        x = 0; y = 0; shelfH = 0;
      }
      f.a = atlases.length - 1; f.x = x; f.y = y;
      x += f.w; if (f.h > shelfH) shelfH = f.h;
      cur.h = y + shelfH;
    }
    return atlases;
  }

  window.__M3_BAKE_RUN__ = function () {
    setup();
    var itemMeta = buildAll();
    var frames = [];
    for (var i = 0; i < jobs.length; i++) {
      var job = jobs[i];
      if (job.rotY !== undefined) job.obj.rotation.y = job.rotY;
      var b = computeBounds(job.obj);
      job.frame = { name: job.name, w: b.w, h: b.h, ax: b.ax, ay: b.ay };
      frames.push(job.frame);
    }
    var atlases = shelfPack(frames);
    var atlasCanvases = [];
    for (var a = 0; a < atlases.length; a++) {
      var cv = document.createElement('canvas');
      cv.width = atlases[a].w; cv.height = atlases[a].h;
      var c2 = cv.getContext('2d');
      atlasCanvases.push({ cv: cv, ctx: c2 });
    }
    // render
    var t0 = performance.now();
    var lastSize = '';
    for (var k = 0; k < jobs.length; k++) {
      var j = jobs[k];
      var fr = j.frame;
      while (root.children.length) root.remove(root.children[0]);
      if (j.rotY !== undefined) j.obj.rotation.y = j.rotY;
      root.add(j.obj);
      if (fr.w + 'x' + fr.h !== lastSize) { renderer.setSize(fr.w, fr.h, false); lastSize = fr.w + 'x' + fr.h; }
      var cxw = (fr.w / 2 - fr.ax) / S, cyw = (fr.ay - fr.h / 2) / S;
      var C = new THREE.Vector3(
        V_RIGHT.x * cxw + V_UP.x * cyw,
        V_RIGHT.y * cxw + V_UP.y * cyw,
        V_RIGHT.z * cxw + V_UP.z * cyw
      );
      camera.left = -fr.w / (2 * S); camera.right = fr.w / (2 * S);
      camera.top = fr.h / (2 * S); camera.bottom = -fr.h / (2 * S);
      camera.near = 0.1; camera.far = 300; camera.updateProjectionMatrix();
      camera.position.copy(C).addScaledVector(V_DIR, 80);
      camera.lookAt(C);
      renderer.clear();
      renderer.render(scene, camera);
      atlasCanvases[fr.a].ctx.drawImage(renderer.domElement, fr.x, fr.y);
    }
    // soft contact-shadow sprite (procedural 2D canvas)
    var shW = 128, shH = 76;
    var scv = document.createElement('canvas'); scv.width = shW; scv.height = shH;
    var sctx = scv.getContext('2d');
    sctx.save(); sctx.translate(shW / 2, shH / 2); sctx.scale(1, shH / shW);
    var grd = sctx.createRadialGradient(0, 0, 0, 0, 0, shW / 2);
    grd.addColorStop(0, 'rgba(28,22,16,0.26)');
    grd.addColorStop(0.55, 'rgba(28,22,16,0.14)');
    grd.addColorStop(1, 'rgba(28,22,16,0)');
    sctx.fillStyle = grd; sctx.beginPath(); sctx.arc(0, 0, shW / 2, 0, Math.PI * 2); sctx.fill();
    sctx.restore();
    // append shadow frame to atlas 0 at bottom-left via a tiny extra strip — simpler: own separate image handled in meta.frames.shadow via atlas index -1? Instead attach to first atlas.
    // find a free slot: we don't have free-space tracking; append new shelf in a fresh atlas
    var shAtlasIdx = atlasCanvases.length;
    var shCv = document.createElement('canvas'); shCv.width = shW; shCv.height = shH;
    shCv.getContext('2d').drawImage(scv, 0, 0);
    var shFrame = { name: 'shadow', w: shW, h: shH, ax: shW / 2, ay: shH / 2, a: shAtlasIdx, x: 0, y: 0 };
    frames.push(shFrame);

    var outMeta = {
      S: S, az: AZ, el: EL,
      atlases: [],
      frames: {}
    };
    for (var ai2 = 0; ai2 < atlases.length; ai2++) outMeta.atlases.push({ file: 'm3/atlas_' + ai2 + '.webp', w: atlases[ai2].w, h: atlases[ai2].h });
    var dataUrls = [];
    // append shadow atlas canvas last (as its own small image)
    atlasCanvases.push({ cv: shCv, ctx: null });
    outMeta.atlases.push({ file: 'm3/atlas_shadow.webp', w: shW, h: shH });
    for (var d = 0; d < atlasCanvases.length; d++) dataUrls[d] = atlasCanvases[d].cv.toDataURL('image/png');
    for (var fi = 0; fi < frames.length; fi++) {
      var f2 = frames[fi];
      outMeta.frames[f2.name] = [f2.a, f2.x, f2.y, f2.w, f2.h, Math.round(f2.ax * 10) / 10, Math.round(f2.ay * 10) / 10];
    }
    outMeta.items = itemMeta;
    outMeta.ms = Math.round(performance.now() - t0);
    outMeta.count = frames.length;
    console.log('[bake] done', frames.length, 'frames', outMeta.atlases.length, 'atlases', outMeta.ms, 'ms');
    return { meta: outMeta, atlasDataUrls: dataUrls };
  };
})();
