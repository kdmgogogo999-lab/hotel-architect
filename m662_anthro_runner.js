/* M6.6.2 수인 3D 직원 아틀라스 + 인재 시장 초상화 베이크 러너
 *  - bake_m3_runner.js / m60_kongyi_runner.js 와 같은 Three.js r160·직교 아이소 카메라(az45°·el42°)·
 *    8.5시 조명·S=96 px/tile·투명 WebP 아틀라스 파이프라인.
 *  - 9종 수인(role: front/clean/chef/repair/build/bartender/gymkeeper/dj/loungemgr) × 8방향 프레임
 *      키: anthro:<role>:<d>   (d 0..7)
 *  - 인재 시장 초상화: 9종 수인 + 기존 「콩이」(serve) = 10종 정면 3/4 상반신샷 112px WebP data-URI
 *    (따뜻한 파스텔 배경 타일 위에 합성해 바로 <img> 로 쓸 수 있게 반환)
 */
(function () {
  var B = window.__HA_BAKE__;
  if (!B) { console.error('[m662 bake] __HA_BAKE__ missing'); return; }
  var A = window.__HA_M662_BAKE__;
  var K = window.__HA_M60_BAKE__;
  if (!A || !K) { console.error('[m662 bake] anthro/kong builder missing'); return; }
  var THREE = B.THREE;
  var S = 96;
  var AZ = Math.PI / 4, EL = 42 * Math.PI / 180;
  var CAZ = Math.cos(AZ), SAZ = Math.sin(AZ), CEL = Math.cos(EL), SEL = Math.sin(EL);
  var V_RIGHT = new THREE.Vector3(CAZ, 0, -SAZ);
  var V_UP = new THREE.Vector3(-SAZ * SEL, CEL, -CAZ * SEL);
  var V_DIR = new THREE.Vector3(SAZ * CEL, SEL, CAZ * CEL);
  var ATLAS_W = 1024, ATLAS_MAXH = 2048;
  var TARGET_H = 96;           /* 몸통+머리+귀/모자(꼬리 제외) 목표 투영 높이(px) — 콩이(≈98)와 같은 체급 */
  var scene, camera, renderer, root;

  var ROLES = A.roles.slice();   /* 9종 */
  var ALL_ROLES = ROLES.concat(['serve']);
  var PORTRAIT_META = {
    front: { label: '롭이어 토끼', role: '프런트', bg: '#FDEFF2', bg2: '#FFE0E8' },
    clean: { label: '구름양', role: '청소', bg: '#EFF7FF', bg2: '#D8EEFF' },
    chef: { label: '레서판다', role: '요리사', bg: '#FFF3DC', bg2: '#FFE2BC' },
    serve: { label: '토끼 셰프 콩이', role: '서빙', bg: '#FFF1E4', bg2: '#FFDCC4' },
    repair: { label: '비버', role: '수리공', bg: '#F5EFE4', bg2: '#E8D8BE' },
    build: { label: '북극곰', role: '인부·벨보이', bg: '#FBEEF0', bg2: '#F2D6DC' },
    bartender: { label: '아기 여우', role: '바텐더', bg: '#FFEFE4', bg2: '#FFD8C2' },
    gymkeeper: { label: '펭귄', role: '헬스장 관리', bg: '#E8F3FF', bg2: '#CBE4FA' },
    dj: { label: '치즈 고양이', role: 'DJ 호스트', bg: '#FFF7DC', bg2: '#FFE8A8' },
    loungemgr: { label: '시바', role: '라운지 매니저', bg: '#F6EEF6', bg2: '#E6CFE8' }
  };
  var PORTRAIT_ORDER = ['front', 'clean', 'chef', 'serve', 'repair', 'build', 'bartender', 'gymkeeper', 'dj', 'loungemgr'];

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

  function makeGroup(role, scale) {
    var parts = (role === 'serve') ? K.kongParts({ serve: false }) : A.anthroParts(role);
    return B.h3MakeCharGroup(parts, scale === undefined ? 1 : scale);
  }

  /* 바운딩(꼬리 제외 옵션) — 콩이 러너와 같은 투영 기준 */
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
      if (u < minU) minU = u; if (u > maxU) maxU = u; if (v < minV) minV = v; if (v > maxV) maxV = v;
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

  /* ---------- 112px 3/4 상반신 포트레이트 ---------- */
  function renderPortrait(role, scaleHint) {
    var OUT = 112, SS = 3;   /* 336px 로 렌더 후 112px 다운샘플 */
    var g = makeGroup(role, scaleHint);
    g.rotation.y = -0.50;        /* 정면에서 살짝 3/4 로 돌린 구도 */
    while (root.children.length) root.remove(root.children[0]);
    root.add(g);
    g.updateMatrixWorld(true);
    var box = new THREE.Box3().setFromObject(g);
    var top = box.max.y;
    var span = Math.max(0.62, Math.min(1.05, top - 0.10));
    var frameH = span * 1.08;                 /* 상반신: 머리 꼭대기 + 약간 여유 ~ 가슴/허리 */
    var frameW = frameH;
    var cy = top - frameH * 0.50 + 0.035;
    var cx = (box.min.x + box.max.x) * 0.5 * 0.55;
    /* 직교 카메라 · 살짝 위에서 내려다보는 구도 */
    camera.left = -frameW / 2; camera.right = frameW / 2;
    camera.top = frameH / 2; camera.bottom = -frameH / 2;
    camera.near = 0.1; camera.far = 100; camera.updateProjectionMatrix();
    var C = new THREE.Vector3(cx, cy, 0);
    camera.position.set(cx, cy + frameH * 0.16, 8);
    camera.lookAt(C);
    renderer.setSize(OUT * SS, OUT * SS, false);
    renderer.clear();
    renderer.render(scene, camera);

    /* 합성 캔버스: 따뜻한 파스텔 배경 타일 + 원형 하이라이트 + 캐릭터 */
    var meta = PORTRAIT_META[role] || PORTRAIT_META.front;
    var cv = document.createElement('canvas'); cv.width = OUT; cv.height = OUT;
    var c = cv.getContext('2d');
    function rr(x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
    var bgGrad = c.createLinearGradient(0, 0, 0, OUT);
    bgGrad.addColorStop(0, meta.bg); bgGrad.addColorStop(1, meta.bg2);
    c.save(); rr(3, 3, OUT - 6, OUT - 6, 26); c.clip();
    c.fillStyle = bgGrad; c.fillRect(0, 0, OUT, OUT);
    /* 따뜻한 원형 무대 */
    var rg = c.createRadialGradient(OUT * 0.50, OUT * 0.46, 4, OUT * 0.50, OUT * 0.50, OUT * 0.62);
    rg.addColorStop(0, 'rgba(255,252,240,0.95)');
    rg.addColorStop(0.55, 'rgba(255,244,224,0.55)');
    rg.addColorStop(1, 'rgba(255,236,208,0.0)');
    c.fillStyle = rg; c.beginPath(); c.arc(OUT * 0.5, OUT * 0.5, OUT * 0.56, 0, Math.PI * 2); c.fill();
    c.strokeStyle = 'rgba(255,255,255,0.75)'; c.lineWidth = 2.2;
    c.beginPath(); c.arc(OUT * 0.5, OUT * 0.50, OUT * 0.42, 0, Math.PI * 2); c.stroke();
    /* 반짝이 점 2개 */
    c.fillStyle = 'rgba(255,255,255,0.9)';
    c.beginPath(); c.arc(OUT * 0.80, OUT * 0.20, 2.2, 0, Math.PI * 2); c.fill();
    c.beginPath(); c.arc(OUT * 0.17, OUT * 0.28, 1.7, 0, Math.PI * 2); c.fill();
    /* 캐릭터 */
    c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high';
    c.drawImage(renderer.domElement, 0, 0, OUT, OUT);
    /* 하단 부드러운 페이드 */
    var fade = c.createLinearGradient(0, OUT * 0.80, 0, OUT);
    fade.addColorStop(0, 'rgba(255,248,236,0)'); fade.addColorStop(1, 'rgba(255,248,236,0.85)');
    c.fillStyle = fade; c.fillRect(0, OUT * 0.78, OUT, OUT * 0.22);
    c.restore();
    /* 테두리 */
    c.save(); rr(2.5, 2.5, OUT - 5, OUT - 5, 26.5);
    c.strokeStyle = 'rgba(214,170,100,0.55)'; c.lineWidth = 2.4; c.stroke(); c.restore();
    return cv.toDataURL('image/webp', 0.86);
  }

  window.__M662_ANTHRO_RUN__ = function (opt) {
    opt = opt || {};
    setup();
    var jobs = [], frames = [], anchors = {}, metrics = { S: S, roles: {}, portraits: {} };
    var dirs = 8;
    /* 1) 9종 수인 × 8방향 — 직종별로 몸통+귀/모자(꼬리 제외) 높이가 TARGET_H 로 같아지게 스케일 정규화 */
    for (var ri = 0; ri < ROLES.length; ri++) {
      var role = ROLES[ri];
      var g0 = makeGroup(role, 1);
      var b0 = computeBounds(g0, true);
      var scale = Math.round((TARGET_H / Math.max(1, b0.rawH)) * 1000) / 1000;
      if (scale > 1.35) scale = 1.35; if (scale < 0.55) scale = 0.55;
      var gFull = makeGroup(role, scale);
      var bFull = computeBounds(gFull, false);
      var bBody = computeBounds(gFull, true);
      metrics.roles[role] = { scale: scale, bodyPx: bBody.rawH, fullPx: bFull.rawH, bodyV: Math.round(bBody.rawH / S * 1000) / 1000, fullV: Math.round(bFull.rawH / S * 1000) / 1000, bodyAy: bBody.ay };
      for (var d = 0; d < dirs; d++) {
        var gj = makeGroup(role, scale);
        jobs.push({ name: 'anthro:' + role + ':' + d, obj: gj, rotY: d * Math.PI / 4 });
      }
      /* 초상화(정면 3/4 상반신) — 같은 스케일 사용 */
      try { metrics.portraits[role] = { scale: scale }; } catch (e0) {}
    }
    for (var i = 0; i < jobs.length; i++) {
      var job = jobs[i];
      if (job.rotY !== undefined) job.obj.rotation.y = job.rotY;
      var b = computeBounds(job.obj, false);
      job.frame = { name: job.name, w: b.w, h: b.h, ax: b.ax, ay: b.ay };
      frames.push(job.frame);
      anchors[job.name] = topAnchor(job.obj);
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
    /* 2) 10종 포트레이트 (9종 수인 + 콩이) */
    var portraits = {};
    for (var pi = 0; pi < PORTRAIT_ORDER.length; pi++) {
      var pr = PORTRAIT_ORDER[pi];
      try {
        var sc = (metrics.roles[pr] && metrics.roles[pr].scale);
        if (pr === 'serve') {
          /* 콩이는 기존 m60 지표(≈98px)에 맞춰 같은 체급으로 */
          var kg0 = makeGroup('serve', 1);
          var kb = computeBounds(kg0, true);
          sc = Math.round((TARGET_H / Math.max(1, kb.rawH)) * 1000) / 1000;
        }
        portraits[pr] = renderPortrait(pr, sc || 0.95);
      } catch (eP) { console.error('[m662 bake] portrait fail', pr, eP); }
    }
    var outMeta = { S: S, az: AZ, el: EL, atlases: [], frames: {}, anchors: anchors, metrics: metrics, portraitOrder: PORTRAIT_ORDER, portraitMeta: PORTRAIT_META };
    for (var ai = 0; ai < atlases.length; ai++) outMeta.atlases.push({ file: 'm662_anthro_atlas.webp', w: atlases[ai].w, h: atlases[ai].h });
    var dataUrls = [];
    for (var d2 = 0; d2 < atlasCanvases.length; d2++) dataUrls[d2] = atlasCanvases[d2].cv.toDataURL('image/png');
    for (var fi = 0; fi < frames.length; fi++) {
      var f2 = frames[fi];
      outMeta.frames[f2.name] = [f2.a, f2.x, f2.y, f2.w, f2.h, Math.round(f2.ax * 10) / 10, Math.round(f2.ay * 10) / 10];
    }
    outMeta.ms = Math.round(performance.now() - t0);
    outMeta.count = frames.length;
    console.log('[m662 bake] done', frames.length, 'frames', outMeta.atlases.length, 'atlas', outMeta.ms, 'ms', 'portraits', Object.keys(portraits).length);
    return { meta: outMeta, atlasDataUrls: dataUrls, portraits: portraits };
  };
})();
