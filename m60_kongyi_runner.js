/* M6.0 콩이 3D 베이크 러너 — bake_m3_runner.js 와 같은 Three.js r160·카메라(az45°·el42°)·조명(8.5시)·
 * S=96 px/tile · 투명 WebP 아틀라스 파이프라인으로 「콩이」 8방향(보행/대기) + 8방향(서빙: 돔 열림)을 굽는다.
 *   프레임 키: kong:<d> (d 0..7, 돔 닫힘) · kongs:<d> (d 0..7, 돔 열림 서빙)
 */
(function () {
  var B = window.__HA_BAKE__;
  if (!B) { console.error('[m60 bake] __HA_BAKE__ missing'); return; }
  var K = window.__HA_M60_BAKE__;
  if (!K) { console.error('[m60 bake] __HA_M60_BAKE__ missing'); return; }
  var THREE = B.THREE;
  var S = 96;
  var AZ = Math.PI / 4, EL = 42 * Math.PI / 180;
  var CAZ = Math.cos(AZ), SAZ = Math.sin(AZ), CEL = Math.cos(EL), SEL = Math.sin(EL);
  var V_RIGHT = new THREE.Vector3(CAZ, 0, -SAZ);
  var V_UP = new THREE.Vector3(-SAZ * SEL, CEL, -CAZ * SEL);
  var V_DIR = new THREE.Vector3(SAZ * CEL, SEL, CAZ * CEL);
  var ATLAS_W = 1024, ATLAS_MAXH = 2048;
  var scene, camera, renderer, root;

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
  }

  function computeBounds(obj) {
    obj.updateMatrixWorld(true);
    var box = new THREE.Box3().setFromObject(obj);
    if (box.isEmpty()) return { w: 8, h: 8, ax: 4, ay: 4, rawH: 0, rawW: 0 };
    var minU = 1e9, maxU = -1e9, minV = 1e9, maxV = -1e9;
    for (var i = 0; i < 8; i++) {
      var x = (i & 1) ? box.max.x : box.min.x, y = (i & 2) ? box.max.y : box.min.y, z = (i & 4) ? box.max.z : box.min.z;
      var u = (x * V_RIGHT.x + z * V_RIGHT.z) * S;
      var v = -(x * V_UP.x + y * V_UP.y + z * V_UP.z) * S;
      if (u < minU) minU = u; if (u > maxU) maxU = u; if (v < minV) minV = v; if (v > maxV) maxV = v;
    }
    var pad = 2;
    var u0 = Math.floor(minU) - pad, u1 = Math.ceil(maxU) + pad, v0 = Math.floor(minV) - pad, v1 = Math.ceil(maxV) + pad;
    return { w: Math.max(4, u1 - u0), h: Math.max(4, v1 - v0), ax: -u0, ay: -v0, rawW: Math.round((maxU - minU) * 10) / 10, rawH: Math.round((maxV - minV) * 10) / 10 };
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

  window.__M60_KONG_RUN__ = function (opt) {
    opt = opt || {};
    var SCALE = opt.scale || 0.80;
    setup();
    var jobs = [];
    var dirs = 8;
    function mkGroup(o) {
      var parts = K.kongParts(o);
      var g = B.h3MakeCharGroup(parts, SCALE);
      return g;
    }
    /* 크기 실측: 귀 포함 / 귀 제외(몸통) — 같은 카메라 투영의 픽셀 높이 */
    var gFull = mkGroup({ serve: false });
    var gNoEars = mkGroup({ serve: false, noEars: true });
    var gServe = mkGroup({ serve: true });
    var bFull = computeBounds(gFull), bNo = computeBounds(gNoEars), bSrv = computeBounds(gServe);
    var metrics = {
      scale: SCALE, S: S,
      bodyPx: bNo.rawH, earsPx: bFull.rawH,
      bodyV: Math.round(bNo.rawH / S * 1000) / 1000, earsV: Math.round(bFull.rawH / S * 1000) / 1000,
      bodyAy: bNo.ay, earsAy: bFull.ay, serveH: bSrv.rawH, serveW: bSrv.rawW,
      fullW: bFull.rawW, fullH: bFull.rawH
    };
    for (var d = 0; d < dirs; d++) {
      var g1 = mkGroup({ serve: false });
      jobs.push({ name: 'kong:' + d, obj: g1, rotY: d * Math.PI / 4 });
      var g2 = mkGroup({ serve: true });
      jobs.push({ name: 'kongs:' + d, obj: g2, rotY: d * Math.PI / 4 });
    }
    var frames = [];
    var anchors = {};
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
    for (var i = 0; i < jobs.length; i++) {
      var job = jobs[i];
      if (job.rotY !== undefined) job.obj.rotation.y = job.rotY;
      var b = computeBounds(job.obj);
      job.frame = { name: job.name, w: b.w, h: b.h, ax: b.ax, ay: b.ay };
      frames.push(job.frame);
      anchors[job.name] = topAnchor(job.obj);   /* [u px, 귀 끝 높이 px] 실제 정점 기준 */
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
    var outMeta = { S: S, az: AZ, el: EL, atlases: [], frames: {}, anchors: anchors, metrics: metrics };
    for (var ai = 0; ai < atlases.length; ai++) outMeta.atlases.push({ file: 'm60_kong_atlas.webp', w: atlases[ai].w, h: atlases[ai].h });
    var dataUrls = [];
    for (var d2 = 0; d2 < atlasCanvases.length; d2++) dataUrls[d2] = atlasCanvases[d2].cv.toDataURL('image/png');
    for (var fi = 0; fi < frames.length; fi++) {
      var f2 = frames[fi];
      outMeta.frames[f2.name] = [f2.a, f2.x, f2.y, f2.w, f2.h, Math.round(f2.ax * 10) / 10, Math.round(f2.ay * 10) / 10];
    }
    outMeta.ms = Math.round(performance.now() - t0);
    outMeta.count = frames.length;
    console.log('[m60 bake] done', frames.length, 'frames', outMeta.atlases.length, 'atlas', outMeta.ms, 'ms', JSON.stringify(metrics));
    return { meta: outMeta, atlasDataUrls: dataUrls };
  };
})();
