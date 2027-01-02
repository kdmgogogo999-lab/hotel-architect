/* M6.7.15 스파 테라피스트 3D 아틀라스 베이크 러너
 *  - bake_m662_anthro.py 와 같은 Three.js r160 · 직교 아이소 카메라(az45°·el42°) · 8.5시 조명 · S=96 px/tile
 *  - 한 명(크림 카피바라 스파 테라피스트) × 8방향 × 9포즈 = 72프레임
 *      spt:<d>            idle (서 있기 · 호흡/눈맞춤)
 *      spt:<d>:w0 / w1    걷기 2프레임 (다리·팔 교차 스윙 + 머리 바운스)
 *      spt:<d>:c0..c5     스파 케어 6프레임 (수건·대야 들어 건네기 · 고개 끄덕임)
 *  - 112px 3/4 상반신 포트레이트 1장도 함께 렌더해 반환
 */
(function () {
  var B = window.__HA_BAKE__;
  if (!B) { console.error('[m6715 bake] __HA_BAKE__ missing'); return; }
  var A = window.__HA_M6715_BAKE__;
  if (!A) { console.error('[m6715 bake] therapist builder missing'); return; }
  var THREE = B.THREE;
  var S = 96;
  var AZ = Math.PI / 4, EL = 42 * Math.PI / 180;
  var CAZ = Math.cos(AZ), SAZ = Math.sin(AZ), CEL = Math.cos(EL), SEL = Math.sin(EL);
  var V_RIGHT = new THREE.Vector3(CAZ, 0, -SAZ);
  var V_UP = new THREE.Vector3(-SAZ * SEL, CEL, -CAZ * SEL);
  var V_DIR = new THREE.Vector3(SAZ * CEL, SEL, CAZ * CEL);
  var ATLAS_W = 1024, ATLAS_MAXH = 2048;
  var TARGET_H = 96;
  var scene, camera, renderer, root;
  var PORTRAIT_META = { label: '카피바라', role: '스파 테라피스트', bg: '#EAF7F2', bg2: '#CFEDE2' };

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
    var fill = new THREE.DirectionalLight(L.fillCol, 0.24 + 0.27 * (1 - L.night));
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
  }

  function makeGroup(pose, scale) {
    var parts = A.build();
    var g = B.h3MakeCharGroup(parts, scale === undefined ? 1 : scale);
    if (A.applyPose) A.applyPose(g, pose || 'idle');
    return g;
  }

  function computeBounds(obj, skipTail) {
    obj.updateMatrixWorld(true);
    var box = new THREE.Box3();
    var empty = true;
    obj.traverse(function (m) {
      if (!m.isMesh || !m.geometry) return;
      if (skipTail && m.userData && m.userData.partName === 'tail') return;
      m.geometry.computeBoundingBox();
      var b = m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld);
      box.union(b); empty = false;
    });
    if (empty) return { w: 8, h: 8, ax: 4, ay: 4, rawH: 0, rawW: 0, box: box };
    var minU = 1e9, maxU = -1e9, minV = 1e9, maxV = -1e9;
    for (var i = 0; i < 8; i++) {
      var x = (i & 1) ? box.max.x : box.min.x, y = (i & 2) ? box.max.y : box.min.y, z = (i & 4) ? box.max.z : box.min.z;
      var u = (x * V_RIGHT.x + z * V_RIGHT.z) * S;
      var v = -(x * V_UP.x + y * V_UP.y + z * V_UP.z) * S;
      if (u < minU) minU = u; if (u > maxU) maxU = u;
      if (v < minV) minV = v; if (v > maxV) maxV = v;
    }
    var pad = 2;
    var u0 = Math.floor(minU) - pad, u1 = Math.ceil(maxU) + pad, v0 = Math.floor(minV) - pad, v1 = Math.ceil(maxV) + pad;
    return { w: Math.max(4, u1 - u0), h: Math.max(4, v1 - v0), ax: -u0, ay: -v0,
      rawW: Math.round((maxU - minU) * 10) / 10, rawH: Math.round((maxV - minV) * 10) / 10, box: box };
  }

  function shelfPack(frames) {
    var order = frames.slice().sort(function (a, b) { return b.h - a.h || b.w - a.w; });
    var atlases = [];
    var x = 0, y = 0, shelfH = 0;
    var cur = null;
    for (var i = 0; i < order.length; i++) {
      var f = order[i];
      if (f.w > ATLAS_W) throw new Error('frame too wide ' + f.name + ' ' + f.w);
      if (!cur || x + f.w > ATLAS_W) { x = 0; y += shelfH; shelfH = 0; }
      if (!cur || y + f.h > ATLAS_MAXH) { cur = { w: ATLAS_W, h: 0 }; atlases.push(cur); x = 0; y = 0; shelfH = 0; }
      f.a = atlases.length - 1; f.x = x; f.y = y;
      x += f.w; if (f.h > shelfH) shelfH = f.h;
      cur.h = y + shelfH;
    }
    return atlases;
  }

  function topAnchor(obj) {
    obj.updateMatrixWorld(true);
    var minV = 1e9, minU = 0;
    obj.traverse(function (m) {
      if (!m.isMesh || !m.geometry || !m.geometry.attributes || !m.geometry.attributes.position) return;
      var pos = m.geometry.attributes.position;
      var v = new THREE.Vector3();
      for (var vi = 0; vi < pos.count; vi++) {
        v.fromBufferAttribute(pos, vi).applyMatrix4(m.matrixWorld);
        var u = (v.x * V_RIGHT.x + v.z * V_RIGHT.z) * S;
        var vv = -(v.x * V_UP.x + v.y * V_UP.y + v.z * V_UP.z) * S;
        if (vv < minV) { minV = vv; minU = u; }
      }
    });
    return [Math.round(minU * 10) / 10, Math.round(-minV * 10) / 10];
  }

  function renderPortrait(scaleHint) {
    var OUT = 112, SS = 3;
    var g = makeGroup('idle', scaleHint);
    g.rotation.y = -0.50;
    while (root.children.length) root.remove(root.children[0]);
    root.add(g);
    g.updateMatrixWorld(true);
    var box = new THREE.Box3().setFromObject(g);
    var top = box.max.y;
    var span = Math.max(0.62, Math.min(1.05, top - 0.10));
    var frameH = span * 1.08;
    var frameW = frameH;
    var cy = top - frameH * 0.50 + 0.035;
    var cx = (box.min.x + box.max.x) * 0.5 * 0.55;
    camera.left = -frameW / 2; camera.right = frameW / 2;
    camera.top = frameH / 2; camera.bottom = -frameH / 2;
    camera.near = 0.1; camera.far = 100; camera.updateProjectionMatrix();
    var C = new THREE.Vector3(cx, cy, 0);
    camera.position.set(cx, cy + frameH * 0.16, 8);
    camera.lookAt(C);
    renderer.setSize(OUT * SS, OUT * SS, false);
    renderer.clear();
    renderer.render(scene, camera);
    var meta = PORTRAIT_META;
    var cv = document.createElement('canvas'); cv.width = OUT; cv.height = OUT;
    var c = cv.getContext('2d');
    function rr(x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
    var bgGrad = c.createLinearGradient(0, 0, 0, OUT);
    bgGrad.addColorStop(0, meta.bg); bgGrad.addColorStop(1, meta.bg2);
    c.save(); rr(3, 3, OUT - 6, OUT - 6, 26); c.clip();
    c.fillStyle = bgGrad; c.fillRect(0, 0, OUT, OUT);
    var rg = c.createRadialGradient(OUT * 0.50, OUT * 0.46, 4, OUT * 0.50, OUT * 0.50, OUT * 0.62);
    rg.addColorStop(0, 'rgba(255,252,240,0.95)');
    rg.addColorStop(0.55, 'rgba(255,244,224,0.55)');
    rg.addColorStop(1, 'rgba(255,236,208,0.0)');
    c.fillStyle = rg; c.beginPath(); c.arc(OUT * 0.5, OUT * 0.5, OUT * 0.56, 0, Math.PI * 2); c.fill();
    c.strokeStyle = 'rgba(255,255,255,0.75)'; c.lineWidth = 2.2;
    c.beginPath(); c.arc(OUT * 0.5, OUT * 0.50, OUT * 0.42, 0, Math.PI * 2); c.stroke();
    c.fillStyle = 'rgba(255,255,255,0.9)';
    c.beginPath(); c.arc(OUT * 0.80, OUT * 0.20, 2.2, 0, Math.PI * 2); c.fill();
    c.beginPath(); c.arc(OUT * 0.17, OUT * 0.28, 1.7, 0, Math.PI * 2); c.fill();
    c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high';
    c.drawImage(renderer.domElement, 0, 0, OUT, OUT);
    var fade = c.createLinearGradient(0, OUT * 0.80, 0, OUT);
    fade.addColorStop(0, 'rgba(240,252,247,0)'); fade.addColorStop(1, 'rgba(240,252,247,0.85)');
    c.fillStyle = fade; c.fillRect(0, OUT * 0.78, OUT, OUT * 0.22);
    c.restore();
    c.save(); rr(2.5, 2.5, OUT - 5, OUT - 5, 26.5);
    c.strokeStyle = 'rgba(120,180,160,0.55)'; c.lineWidth = 2.4; c.stroke(); c.restore();
    return cv.toDataURL('image/webp', 0.86);
  }

  window.__M6715_BAKE_RUN__ = function () {
    setup();
    var jobs = [], frames = [], anchors = {}, metrics = { S: S, roles: {}, poses: {} };
    /* 스케일 정규화(idle 기준 · 꼬리 제외 몸통+머리+수건 높이 = TARGET_H) */
    var g0 = makeGroup('idle', 1);
    var b0 = computeBounds(g0, true);
    var scale = Math.round((TARGET_H / Math.max(1, b0.rawH)) * 1000) / 1000;
    if (scale > 1.35) scale = 1.35; if (scale < 0.55) scale = 0.55;
    var gFull = makeGroup('idle', scale);
    var bFull = computeBounds(gFull, false);
    var bBody = computeBounds(gFull, true);
    metrics.roles.spatherapist = { scale: scale, bodyPx: bBody.rawH, fullPx: bFull.rawH, bodyV: Math.round(bBody.rawH / S * 1000) / 1000, fullV: Math.round(bFull.rawH / S * 1000) / 1000, bodyAy: bBody.ay };
    var POSEN = ['idle', 'w0', 'w1', 'c0', 'c1', 'c2', 'c3', 'c4', 'c5'];
    for (var d = 0; d < 8; d++) {
      var rotY = d * Math.PI / 4;
      for (var pi = 0; pi < POSEN.length; pi++) {
        var pn = POSEN[pi];
        var nm = 'spt:' + d + (pn === 'idle' ? '' : (':' + pn));
        var gj = makeGroup(pn, scale);
        gj.rotation.y = rotY;
        jobs.push({ name: nm, obj: gj, pose: pn, dir: d, rotY: rotY });
      }
    }
    for (var i = 0; i < jobs.length; i++) {
      var job = jobs[i];
      var b = computeBounds(job.obj, false);
      job.frame = { name: job.name, w: b.w, h: b.h, ax: b.ax, ay: b.ay };
      frames.push(job.frame);
      anchors[job.name] = topAnchor(job.obj);
      metrics.poses[job.pose] = metrics.poses[job.pose] || { n: 0, w: 0, h: 0 };
      metrics.poses[job.pose].n++; metrics.poses[job.pose].w = b.w; metrics.poses[job.pose].h = b.h;
    }
    var atlases = shelfPack(frames);
    var atlasCanvases = [];
    for (var a = 0; a < atlases.length; a++) {
      var cv = document.createElement('canvas');
      cv.width = atlases[a].w; cv.height = atlases[a].h;
      atlasCanvases.push({ cv: cv, ctx: cv.getContext('2d') });
    }
    var t0 = performance.now();
    var lastSize = '';
    for (var k = 0; k < jobs.length; k++) {
      var j = jobs[k];
      var fr = j.frame;
      while (root.children.length) root.remove(root.children[0]);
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
    var portrait = null;
    try { portrait = renderPortrait(scale); } catch (eP) { console.error('[m6715 bake] portrait fail', eP); }
    var outMeta = { S: S, az: AZ, el: EL, atlases: [], frames: {}, anchors: anchors, metrics: metrics };
    for (var ai = 0; ai < atlases.length; ai++) outMeta.atlases.push({ file: 'm6715_spa_therapist.webp', w: atlases[ai].w, h: atlases[ai].h });
    var dataUrls = [];
    for (var d2 = 0; d2 < atlasCanvases.length; d2++) dataUrls[d2] = atlasCanvases[d2].cv.toDataURL('image/png');
    for (var fi = 0; fi < frames.length; fi++) {
      var f2 = frames[fi];
      outMeta.frames[f2.name] = [f2.a, f2.x, f2.y, f2.w, f2.h, Math.round(f2.ax * 10) / 10, Math.round(f2.ay * 10) / 10];
    }
    outMeta.ms = Math.round(performance.now() - t0);
    outMeta.count = frames.length;
    console.log('[m6715 bake] done', frames.length, 'frames', outMeta.atlases.length, 'atlas', outMeta.ms, 'ms');
    return { meta: outMeta, atlasDataUrls: dataUrls, portrait: portrait };
  };
})();
