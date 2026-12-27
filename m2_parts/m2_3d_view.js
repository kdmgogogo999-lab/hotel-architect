
  /* ==================================================================
   * M2 · 3D VIEW — Three.js scene, day/night lighting, meadow diorama,
   * world/instance/character sync, screen-space overlay, camera & gestures
   * ================================================================== */
  const H3_MODEL_CACHE = {};
  let h3ViewBooted = false;
  let H3_LAST_ERR = '';   // M2.1: last 3D init/render error (shown in the diag pill on 2D fallback)
  let H3_DIAG_MSG = '';

  // ---- M2.2 diagnostic recorder (shared with the M2.2 badge: window.__HA_DIAG__ / #haDiagBadge) ----
  // Safe to call from the headless QuickJS tests where window/document are minimal mocks.
  function h3DiagObj() {
    try {
      if (typeof window === 'undefined') return null;
      if (!window.__HA_DIAG__) {
        window.__HA_DIAG__ = { build: 'M2.2', s1: 'JS_OK', three: 'PENDING', gl: 'PENDING', render: 'PENDING', rect: 'PENDING', mode: 'PENDING', errors: [], glProbes: [], glAttempts: [] };
      }
      return window.__HA_DIAG__;
    } catch (e) { return null; }
  }
  function h3DiagRefresh() {
    try { if (typeof window !== 'undefined' && typeof window.__HA_DIAG_REFRESH__ === 'function') window.__HA_DIAG_REFRESH__(); } catch (e) {}
  }
  function h3DiagSet(k, v) {
    try {
      const d = h3DiagObj(); if (!d) return;
      if (k === 'error') { if (!d.errors) d.errors = []; if (d.errors.length < 12) d.errors.push(String(v)); }
      else d[k] = v;
      h3DiagRefresh();
    } catch (e) {}
  }
  function h3DiagPush(listKey, item) {
    try {
      const d = h3DiagObj(); if (!d) return;
      if (!d[listKey]) d[listKey] = [];
      d[listKey].push(item);
      h3DiagRefresh();
    } catch (e) {}
  }
  function h3ErrMsg(e) { return (e && e.message) ? e.message : String(e); }

  // M2.1: honest diagnostic pill — if 3D cannot start (or dies at runtime) we never silently
  // show flat 2D rectangles without saying why. Bottom-left corner, above the guide pill.
  function h3ShowDiag(msg) {
    H3_DIAG_MSG = String(msg || '');
    try { const d = h3DiagObj(); if (d) { d.mode = '2D'; d.diagMsg = H3_DIAG_MSG; } } catch (e0) {}
    h3DiagRefresh();
    // M2.2: when the top diagnostic badge exists it carries the full reason — don't duplicate it
    // with the M2.1 bottom-left pill.
    try { if (typeof document !== 'undefined' && document.getElementById && document.getElementById('haDiagBadge')) return; } catch (e00) {}
    try {
      if (typeof document === 'undefined' || !document.getElementById) return;
      const vp = document.getElementById('viewport');
      if (!vp || !vp.appendChild || typeof document.createElement !== 'function') return;
      let el = document.getElementById('ha3dDiag');
      if (!el) {
        el = document.createElement('div');
        el.id = 'ha3dDiag';
        el.className = 'ha3d-diag';
        vp.appendChild(el);
      }
      el.textContent = msg;
      el.style.display = 'block';
    } catch (e) {}
  }
  function h3HideDiag() {
    try {
      if (typeof document === 'undefined' || !document.getElementById) return;
      const el = document.getElementById('ha3dDiag');
      if (el && el.style) el.style.display = 'none';
    } catch (e) {}
  }
  function h3Teardown3D() {
    try {
      const gc = document.getElementById('ha3dCanvas');
      if (gc && gc.parentNode) gc.parentNode.removeChild(gc);
      const oc = document.getElementById('ha3dOverlay');
      if (oc && oc.parentNode) oc.parentNode.removeChild(oc);
      const mc = document.getElementById('mapCanvas');
      if (mc && mc.style) mc.style.display = '';
    } catch (e) {}
  }

  function h3FootprintSize(def) {
    let w = 1, h = 1;
    for (let i = 0; i < def.footprint.length; i++) { if (def.footprint[i][0] + 1 > w) w = def.footprint[i][0] + 1; if (def.footprint[i][1] + 1 > h) h = def.footprint[i][1] + 1; }
    return { w: w, h: h };
  }
  function h3GetModel(itemId) {
    if (H3_MODEL_CACHE[itemId]) return H3_MODEL_CACHE[itemId];
    const def = ITEM_BY_ID[itemId];
    if (!def) return null;
    const sz = h3FootprintSize(def);
    const B = new H3MB();
    h3BuildItem(itemId, def, B, sz.w, sz.h);
    const compiled = B.compile();
    compiled.w = sz.w; compiled.h = sz.h;
    let maxY = 0.4;
    for (let i = 0; i < compiled.buckets.length; i++) {
      const bb = compiled.buckets[i].geometry.boundingBox;
      if (bb && bb.max.y > maxY) maxY = bb.max.y;
    }
    compiled.maxY = maxY;
    H3_MODEL_CACHE[itemId] = compiled;
    return compiled;
  }
  function h3GetScaffold(w, h) {
    const key = 'scaffold_' + w + 'x' + h;
    if (H3_MODEL_CACHE[key]) return H3_MODEL_CACHE[key];
    const B = new H3MB();
    const x0 = -w / 2 + 0.1, x1 = w / 2 - 0.1, z0 = -h / 2 + 0.1, z1 = h / 2 - 0.1;
    const cs = [[x0, z0], [x1, z0], [x0, z1], [x1, z1]];
    for (let i = 0; i < 4; i++) B.box('woodLight', 0.055, 0.62, 0.055, 0.02, cs[i][0], 0.33, cs[i][1]);
    B.box('woodLight', 0.05, 0.05, h - 0.2, 0.02, x0, 0.5, 0);
    B.box('woodLight', 0.05, 0.05, h - 0.2, 0.02, x1, 0.5, 0);
    B.box('woodLight', w - 0.2, 0.05, 0.05, 0.02, 0, 0.5, z0);
    B.box('woodLight', w - 0.2, 0.05, 0.05, 0.02, 0, 0.5, z1);
    B.box('rugGold', w - 0.2, 0.05, 0.07, 0.02, 0, 0.68, z1, 0, 0, 0);
    B.box('dyn:fabric:2c2a30:0.8:', w - 0.2, 0.035, 0.04, 0.015, 0, 0.16, z1);
    const out = B.compile();
    H3_MODEL_CACHE[key] = out;
    return out;
  }

  // M2.2: probe webgl2 / webgl / experimental-webgl on a FRESH throwaway canvas each, capture
  // webglcontextcreationerror.statusMessage, then release the test context via WEBGL_lose_context.
  // The WebGLRenderer is later created on a separate new canvas (never the probed one).
  function h3ProbeGLApi() {
    const kinds = ['webgl2', 'webgl', 'experimental-webgl'];
    const probeOpts = { failIfMajorPerformanceCaveat: false, stencil: false, preserveDrawingBuffer: false, antialias: false, alpha: false, depth: true };
    const res = { ok: false, kind: null, probes: [] };
    for (let i = 0; i < kinds.length; i++) {
      const kind = kinds[i];
      const rec = { kind: kind, ok: false, status: 'null', msg: '' };
      try {
        const pc = document.createElement('canvas');
        pc.width = 8; pc.height = 8;
        let creationErr = '';
        const onCreationErr = function (ev) { try { creationErr = (ev && ev.statusMessage) ? String(ev.statusMessage) : 'webglcontextcreationerror'; } catch (e0) {} };
        try { pc.addEventListener('webglcontextcreationerror', onCreationErr, false); } catch (e0) {}
        let gl = null;
        try { gl = pc.getContext(kind, probeOpts); } catch (e1) { creationErr = creationErr || h3ErrMsg(e1); }
        if (gl) {
          rec.ok = true; rec.status = 'OK';
          try {
            rec.renderer = String(gl.getParameter(gl.RENDERER) || '');
            rec.vendor = String(gl.getParameter(gl.VENDOR) || '');
            rec.version = String(gl.getParameter(gl.VERSION) || '');
            rec.maxTex = Number(gl.getParameter(gl.MAX_TEXTURE_SIZE) || 0);
          } catch (e2) {}
          try { const lose = gl.getExtension('WEBGL_lose_context'); if (lose) lose.loseContext(); } catch (e3) {}
          if (!res.ok) { res.ok = true; res.kind = kind; }
        } else {
          rec.status = creationErr ? ('null(' + creationErr + ')') : 'null';
          rec.msg = creationErr;
        }
        try { pc.removeEventListener('webglcontextcreationerror', onCreationErr, false); } catch (e4) {}
      } catch (e) {
        rec.status = 'ERR:' + h3ErrMsg(e); rec.msg = h3ErrMsg(e);
      }
      res.probes.push(rec);
    }
    return res;
  }

  function h3CreateView() {
    H3_LAST_ERR = '';
    if (typeof THREE === 'undefined') { H3_LAST_ERR = 'THREE 미로드'; h3DiagSet('gl', 'null'); h3DiagSet('error', 'THREE 미로드'); return null; }
    if (typeof document === 'undefined' || !document.createElement) { H3_LAST_ERR = 'document 없음'; h3DiagSet('gl', 'null'); return null; }
    if (typeof viewport === 'undefined' || !viewport || !viewport.insertBefore) { H3_LAST_ERR = 'viewport 없음'; h3DiagSet('gl', 'null'); return null; }

    // ---- M2.2 WebGL probe + hardened renderer init ----
    // Step A: probe each WebGL API flavour on its own throwaway canvas (released right away).
    let probe = { ok: false, kind: null, probes: [] };
    try { probe = h3ProbeGLApi(); } catch (eP) { h3DiagPush('glProbes', { kind: 'probe', ok: false, status: 'ERR:' + h3ErrMsg(eP) }); }
    try { const d0 = h3DiagObj(); if (d0) { d0.glProbes = probe.probes; d0.glAttempts = []; d0.glProbeOk = probe.ok ? probe.kind : 'none'; } } catch (eP2) {}
    h3DiagRefresh();
    // Step B: WebGLRenderer on its OWN fresh canvas (never reuses the probed canvas).
    // Required M2.2 opts: failIfMajorPerformanceCaveat:false, stencil:false, preserveDrawingBuffer:false, antialias:false, alpha:false.
    let glCanvas = null, renderer = null;
    const glAttempts = [
      { antialias: false, alpha: false, stencil: false, preserveDrawingBuffer: false, failIfMajorPerformanceCaveat: false, depth: true, powerPreference: 'default' },
      { antialias: false, alpha: false, stencil: false, preserveDrawingBuffer: false, failIfMajorPerformanceCaveat: false, depth: true }
    ];
    for (let ai = 0; ai < glAttempts.length && !renderer; ai++) {
      let c = null, creationErr = '';
      try {
        c = document.createElement('canvas');
        c.id = 'ha3dCanvas';
        c.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;display:block;outline:none;';
        const onErr = function (ev) { try { creationErr = (ev && ev.statusMessage) ? String(ev.statusMessage) : 'webglcontextcreationerror'; } catch (e0) {} };
        try { c.addEventListener('webglcontextcreationerror', onErr, false); } catch (e0) {}
        const opts = {};
        for (const k in glAttempts[ai]) opts[k] = glAttempts[ai][k];
        opts.canvas = c;
        const r = new THREE.WebGLRenderer(opts);
        if (!r.getContext || !r.getContext()) { try { if (r.dispose) r.dispose(); } catch (e0) {} throw new Error('no gl context' + (creationErr ? ' (' + creationErr + ')' : '')); }
        try { c.removeEventListener('webglcontextcreationerror', onErr, false); } catch (e4) {}
        glCanvas = c; renderer = r;
        h3DiagPush('glAttempts', { attempt: ai + 1, ok: true, err: '' });
      } catch (e) {
        const em = h3ErrMsg(e) + (creationErr && creationErr.indexOf(h3ErrMsg(e)) === -1 ? ' / ' + creationErr : '');
        H3_LAST_ERR = em;
        h3DiagPush('glAttempts', { attempt: ai + 1, ok: false, err: em });
        try { if (c && c.parentNode) c.parentNode.removeChild(c); } catch (e2) {}
      }
    }
    if (!renderer) {
      if (!H3_LAST_ERR) H3_LAST_ERR = 'WebGL context 생성 실패';
      h3DiagSet('gl', 'null');
      h3DiagSet('error', 'GL: ' + H3_LAST_ERR);
      try { console.error('[HA3D] WebGLRenderer init failed:', H3_LAST_ERR); } catch (e3) {}
      return null;
    }
    // Step B result: which context flavour did the renderer actually get?
    let h3GlKind = probe.kind || 'webgl';
    try {
      const g2 = renderer.getContext();
      const isGL2 = (typeof WebGL2RenderingContext !== 'undefined' && g2 && (g2 instanceof WebGL2RenderingContext)) || !!(renderer.capabilities && renderer.capabilities.isWebGL2);
      h3GlKind = isGL2 ? 'webgl2' : 'webgl';
    } catch (eGK) {}
    h3DiagSet('gl', h3GlKind);
    try { const d1 = h3DiagObj(); if (d1) d1.glCanvasId = glCanvas.id; } catch (eG1) {}
    const owCanvas = document.createElement('canvas');
    owCanvas.id = 'ha3dOverlay';
    owCanvas.style.cssText = 'position:absolute;left:0;top:0;width:100%;height:100%;display:block;pointer-events:none;';
    viewport.insertBefore(glCanvas, canvas);
    viewport.insertBefore(owCanvas, canvas);
    canvas.style.display = 'none';

    let W = Math.max(1, viewport.clientWidth || 390), H = Math.max(1, viewport.clientHeight || 560);
    let dpr = Math.min(H3_PERF.maxPixelRatio, (typeof window !== 'undefined' && window.devicePixelRatio) || 1);
    let curDpr = dpr;
    let contextLost = false;
    try {
      glCanvas.addEventListener('webglcontextlost', function (ev) {
        if (ev && ev.preventDefault) ev.preventDefault();
        contextLost = true;
        try { if (typeof showToast === 'function') showToast('👀 그래픽 복구 중… 게임 상태는 그대로예요'); } catch (e) {}
      }, false);
      glCanvas.addEventListener('webglcontextrestored', function () { contextLost = false; lastNight = -1; }, false);
    } catch (e) {}
    renderer.setPixelRatio(curDpr);
    renderer.setSize(W, H, false);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.02;

    h3Aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy ? renderer.capabilities.getMaxAnisotropy() : 4);
    if (!H3TEX.wood) h3BuildTextures();

    const octx = owCanvas.getContext('2d');
    const scene = new THREE.Scene();
    scene.fog = new THREE.Fog(0xdcefdc, H3_PERF.fogNear, H3_PERF.fogFar);
    const camera = new THREE.PerspectiveCamera(36, W / H, 0.15, 240);

    // ---- sky dome ----
    const skyMat = new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, fog: false,
      uniforms: { cTop: { value: new THREE.Color(0x77b7ef) }, cBot: { value: new THREE.Color(0xe8f5ea) } },
      vertexShader: 'varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: 'uniform vec3 cTop; uniform vec3 cBot; varying vec3 vP; void main(){ float t = clamp(normalize(vP).y * 1.18 + 0.14, 0.0, 1.0); vec3 c = mix(cBot, cTop, pow(t, 0.85)); gl_FragColor = vec4(c, 1.0); }'
    });
    const sky = new THREE.Mesh(new THREE.SphereGeometry(120, 24, 12), skyMat);
    sky.frustumCulled = false;
    scene.add(sky);

    // ---- lights ----
    const hemi = new THREE.HemisphereLight(0xe4f3ff, 0xa9c98a, 1.0);
    scene.add(hemi);
    const sun = new THREE.DirectionalLight(0xfff4dc, 2.3);
    sun.castShadow = true;
    const shadowSize = W <= 520 ? H3_PERF.shadowMapSize : H3_PERF.shadowMapSizeWide;
    sun.shadow.mapSize.set(shadowSize, shadowSize);
    sun.shadow.camera.near = 1; sun.shadow.camera.far = 75;
    sun.shadow.camera.left = -14; sun.shadow.camera.right = 14; sun.shadow.camera.top = 14; sun.shadow.camera.bottom = -14;
    sun.shadow.bias = -0.0005;
    sun.shadow.normalBias = 0.03;
    sun.shadow.radius = H3_PERF.shadowRadius;
    scene.add(sun); scene.add(sun.target);
    const fillLight = new THREE.DirectionalLight(0xbfd8ff, 0.35);
    scene.add(fillLight);
    const pls = [];
    for (let i = 0; i < H3_PERF.maxPointLights; i++) {
      const p = new THREE.PointLight(0xffc070, 0, 5, 2);
      p.castShadow = false;
      scene.add(p); pls.push(p);
    }
    const glowMats = [];
    for (const k in H3_MAT) if (H3_MAT[k].glow) { const m = h3Mat(k); if (glowMats.indexOf(m) === -1) glowMats.push(m); }

    // ---- world groups ----
    const worldGroup = new THREE.Group(); scene.add(worldGroup);       // floors, walls, doors, meadow decor
    const zoneGroup = new THREE.Group(); scene.add(zoneGroup);
    const instGroup = new THREE.Group(); scene.add(instGroup);
    const charGroup = new THREE.Group(); scene.add(charGroup);
    const fxGroup = new THREE.Group(); scene.add(fxGroup);
    const previewGroup = new THREE.Group(); scene.add(previewGroup);
    let groundSub = new THREE.Group(); worldGroup.add(groundSub);
    const doorRecs = [];
    const cloudRecs = [];
    const fireflyMat = new THREE.PointsMaterial({ color: 0xffe9a0, size: 0.11, transparent: true, opacity: 0.0, depthWrite: false, sizeAttenuation: true });
    let fireflies = null;

    // ---- camera state ----
    const cam = { tx: 10, ty: 0.4, tz: 8, gx: 10, gz: 8, dist: 20, distT: 20, az: 0.62, azT: 0.62, el: 0.92, elT: 0.92 };
    function clampTarget() {
      cam.gx = clamp(cam.gx, -2, G.cols + 2); cam.gz = clamp(cam.gz, -2, G.rows + 2);
    }
    // M2.2 · alert-chip jump target highlight + close-up wall softening (Muse #298 items 3/4)
    let focusFx = null;               // { x, z, r, born } — pulsing ring drawn on the 3D overlay
    let wallNodes = [];               // slim wall + door-frame nodes (tagged userData.wall in rebuildGround)
    let wallScaleY = 1, wallScaleApplied = 1;
    function focusTile(cx, cz, r) {
      cam.gx = cx; cam.gz = cz; clampTarget();
      if (cam.distT > 18) cam.distT = 14;      // step in a little so the problem is readable
      focusFx = { x: cx, z: cz, r: (r > 0 ? r : 1), born: performance.now() / 1000 };
    }
    const v3 = new THREE.Vector3();
    const v3b = new THREE.Vector3();
    const raycaster = new THREE.Raycaster();
    const ndc = new THREE.Vector2();
    const tmpColA = new THREE.Color();
    const tmpColB = new THREE.Color();
    const shadowDir = new THREE.Vector3(), shadowRight = new THREE.Vector3(), shadowUp = new THREE.Vector3();

    function groundAt(sx, sy) {
      ndc.x = (sx / W) * 2 - 1; ndc.y = -(sy / H) * 2 + 1;
      raycaster.setFromCamera(ndc, camera);
      const o = raycaster.ray.origin, d = raycaster.ray.direction;
      if (Math.abs(d.y) < 0.0001) return null;
      const t = -o.y / d.y;
      if (t < 0) return null;
      return { x: o.x + d.x * t, z: o.z + d.z * t };
    }
    function screenToTile(sx, sy) {
      const p = groundAt(sx, sy); if (!p) return null;
      const tx = Math.floor(p.x), ty = Math.floor(p.z);
      if (tx < 0 || ty < 0 || tx >= G.cols || ty >= G.rows) return null;
      return { x: tx, y: ty };
    }
    function projectPoint(wx, wy, wz) {
      v3.set(wx, wy, wz).project(camera);
      if (v3.z > 1.05 || v3.z < -1.05) return null;
      return { x: (v3.x * 0.5 + 0.5) * W, y: (-v3.y * 0.5 + 0.5) * H };
    }

    function dprForTier() {
      // M2.1: manual resizes (Android WebView size settling / rotation) keep the adaptive tier
      const base = Math.min(H3_PERF.maxPixelRatio, Math.max(1, (typeof window !== 'undefined' && window.devicePixelRatio) || 1));
      if (perfTier >= 2) return Math.min(base, H3_PERF.minPixelRatio);
      if (perfTier === 1) return Math.min(base, H3_PERF.mediumPixelRatio);
      return base;
    }
    function resize() {
      const cw = viewport.clientWidth, ch = viewport.clientHeight;
      W = Math.max(1, cw > 0 ? cw : 390); H = Math.max(1, ch > 0 ? ch : 560);
      dpr = dprForTier();
      curDpr = dpr;
      renderer.setPixelRatio(curDpr);
      renderer.setSize(W, H, false);
      camera.aspect = W / H; camera.updateProjectionMatrix();
      const od = Math.min(2, Math.max(1, (typeof window !== 'undefined' && window.devicePixelRatio) || 1));
      owCanvas.width = Math.max(1, Math.floor(W * od)); owCanvas.height = Math.max(1, Math.floor(H * od));
      octx.setTransform(od, 0, 0, od, 0, 0);
    }
    function centerCamera() {
      cam.gx = G.cols / 2 - 1.6; cam.gz = G.rows / 2 + 1.2;
      cam.distT = clamp(Math.max(G.cols, G.rows) * 1.24, 19, 36);
      cam.azT = 0.62; cam.elT = 0.92;
    }
    function centerOnTile(tx, ty) { cam.gx = tx; cam.gz = ty; clampTarget(); }
    function zoomStep(f) { cam.distT = clamp(cam.distT * f, 8, 48); }
    function rotateCam(dir) { cam.azT += dir * Math.PI / 4; }

    function updateCamera(dt) {
      const k = Math.min(1, dt * 9), kz = Math.min(1, dt * 7);
      cam.tx += (cam.gx - cam.tx) * k; cam.tz += (cam.gz - cam.tz) * k;
      cam.az += (cam.azT - cam.az) * k; cam.el += (cam.elT - cam.el) * k;
      cam.dist += (cam.distT - cam.dist) * kz;
      cam.ty = 0.4;
      const ce = Math.cos(cam.el);
      camera.position.set(cam.tx + Math.sin(cam.az) * ce * cam.dist, Math.sin(cam.el) * cam.dist, cam.tz + Math.cos(cam.az) * ce * cam.dist);
      camera.lookAt(cam.tx, cam.ty, cam.tz);
      sky.position.set(cam.tx, 0, cam.tz);
    }

    // ---- day/night lighting ----
    let lastNight = -1;
    function applyLighting(hour) {
      let a = H3_LIGHT_KEYS[0], b = H3_LIGHT_KEYS[H3_LIGHT_KEYS.length - 1];
      for (let i = 0; i < H3_LIGHT_KEYS.length - 1; i++) {
        if (hour >= H3_LIGHT_KEYS[i].h && hour <= H3_LIGHT_KEYS[i + 1].h) { a = H3_LIGHT_KEYS[i]; b = H3_LIGHT_KEYS[i + 1]; break; }
      }
      const t = b.h === a.h ? 0 : h3Clamp((hour - a.h) / (b.h - a.h), 0, 1);
      tmpColA.set(a.skyTop); tmpColB.set(b.skyTop); skyMat.uniforms.cTop.value.copy(tmpColA).lerp(tmpColB, t);
      tmpColA.set(a.skyBot); tmpColB.set(b.skyBot); skyMat.uniforms.cBot.value.copy(tmpColA).lerp(tmpColB, t);
      tmpColA.set(a.fog); tmpColB.set(b.fog); scene.fog.color.copy(tmpColA).lerp(tmpColB, t);
      tmpColA.set(a.hemiSky); tmpColB.set(b.hemiSky); hemi.color.copy(tmpColA).lerp(tmpColB, t);
      tmpColA.set(a.hemiGnd); tmpColB.set(b.hemiGnd); hemi.groundColor.copy(tmpColA).lerp(tmpColB, t);
      hemi.intensity = h3Lerp(a.hemi, b.hemi, t);
      tmpColA.set(a.sunCol); tmpColB.set(b.sunCol); sun.color.copy(tmpColA).lerp(tmpColB, t);
      sun.intensity = h3Lerp(a.sunI, b.sunI, t);
      const night = h3Lerp(a.night, b.night, t);
      renderer.toneMappingExposure = h3Lerp(a.exposure, b.exposure, t);
      const sunEl = h3Lerp(a.sunEl, b.sunEl, t), sunAz = h3Lerp(a.sunAz, b.sunAz, t);
      // sun direction + tight shadow frustum with texel snapping (no shimmer while panning)
      shadowDir.set(Math.cos(sunEl) * Math.sin(sunAz), Math.max(0.1, Math.sin(sunEl)), Math.cos(sunEl) * Math.cos(sunAz)).normalize();
      shadowRight.set(0, 1, 0).cross(shadowDir);
      if (shadowRight.lengthSq() < 1e-4) shadowRight.set(1, 0, 0);
      shadowRight.normalize();
      shadowUp.copy(shadowDir).cross(shadowRight).normalize();
      const half = clamp(cam.dist * 0.58, 7.5, 24);
      const sc = sun.shadow.camera;
      if (Math.abs(sc.right - half) > 0.6) {
        sc.left = -half; sc.right = half; sc.top = half; sc.bottom = -half; sc.updateProjectionMatrix();
      }
      const texel = (2 * half) / shadowSize;
      let sr = cam.tx * shadowRight.x + cam.tz * shadowRight.z;
      let su = cam.tx * shadowUp.x + cam.tz * shadowUp.z;
      sr = Math.round(sr / texel) * texel; su = Math.round(su / texel) * texel;
      sun.target.position.set(shadowRight.x * sr + shadowUp.x * su, shadowRight.y * sr + shadowUp.y * su, shadowRight.z * sr + shadowUp.z * su);
      sun.position.copy(sun.target.position).addScaledVector(shadowDir, 30);
      fillLight.position.set(cam.tx - Math.sin(sunAz) * 18, 12, cam.tz - Math.cos(sunAz) * 18);
      fillLight.intensity = 0.22 + 0.25 * (1 - night);
      tmpColA.set(a.hemiSky); tmpColB.set(b.hemiSky); fillLight.color.copy(tmpColA).lerp(tmpColB, t);
      if (Math.abs(night - lastNight) > 0.008) {
        lastNight = night;
        for (let i = 0; i < glowMats.length; i++) {
          const m = glowMats[i];
          m.emissiveIntensity = m.userData.baseEmissive * (0.5 + night * 2.25);
        }
        if (fireflyMat) fireflyMat.opacity = Math.max(0, night - 0.35) * 0.95;
      }
      return night;
    }

    // ---- floor materials ----
    const floorMatCache = {};
    function floorMat(type) {
      if (floorMatCache[type]) return floorMatCache[type];
      const spec = {
        grass:  { color: 0xffffff, tex: 'grass',  rough: 0.92, bump: 0.05, y: -0.02 },
        road:   { color: 0xffffff, tex: 'road',   rough: 0.88, bump: 0.08, y: -0.016 },
        wood:   { color: 0xd9a86b, tex: 'wood',   rough: 0.70, bump: 0.03, y: 0.0 },
        carpet: { color: 0xe8b6bd, tex: 'carpet', rough: 0.94, bump: 0.05, y: 0.004 },
        marble: { color: 0xf7f4ef, tex: 'marble', rough: 0.34, bump: 0.01, y: 0.0 },
        spa:    { color: 0xcfeef0, tex: 'tile',   rough: 0.28, bump: 0.03, y: 0.0 }
      }[type] || { color: 0xffffff, tex: 'grass', rough: 0.9, bump: 0.04, y: -0.02 };
      const m = new THREE.MeshStandardMaterial({ color: spec.color, roughness: spec.rough, metalness: 0.0 });
      const tx = H3TEX[spec.tex];
      if (tx) {
        m.map = tx.map;
        if (tx.bumpMap) { m.bumpMap = tx.bumpMap; m.bumpScale = spec.bump; }
        if (tx.roughnessMap) m.roughnessMap = tx.roughnessMap;
      }
      m.userData.floorY = spec.y;
      floorMatCache[type] = m;
      return m;
    }
    const FLOOR_TYPES = ['grass', 'road', 'wood', 'carpet', 'marble', 'spa'];
    const floorPlaneGeo = new THREE.PlaneGeometry(1.004, 1.004); floorPlaneGeo.rotateX(-Math.PI / 2);

    // ---- world signature ----
    let lastG = null, lastTileSig = '', lastZoneSig = '';
    let pendingGround = false, sigAt = 0;
    function computeTileSig() {
      let h = (G.cols * 73856093) ^ (G.rows * 19349663) ^ ((G.entry.x + 3) * 83492791) ^ ((G.entry.y + 5) * 297121507);
      for (let y = 0; y < G.rows; y++) {
        const row = G.tiles[y];
        for (let x = 0; x < G.cols; x++) {
          const t = row[x];
          h = (Math.imul(h, 31) + t.floor.charCodeAt(0) + (t.wall ? 7 : 0) + (t.door ? 13 : 0)) | 0;
        }
      }
      return G.cols + 'x' + G.rows + '|' + h;
    }
    function computeZoneSig() {
      let s = '';
      for (let i = 0; i < G.zones.length; i++) { const z = G.zones[i]; s += z.id + ':' + z.type + ':' + z.x1 + ',' + z.y1 + ',' + z.x2 + ',' + z.y2 + ':' + z.status + ';'; }
      return s;
    }
    function clearGroup(g) {
      for (let i = g.children.length - 1; i >= 0; i--) {
        const c = g.children[i];
        g.remove(c);
        if (c.geometry && c.userData.ownGeo) { try { c.geometry.dispose(); } catch (e) {} }
      }
    }

    // ---- procedural meadow decorations (merged, vertex-colored) ----
    function buildMeadowDecor(originX, originZ, maxX, maxZ, cols, rows, entry) {
      const cv = new H3CB();
      // simple seeded rng for deterministic ring
      let sd = 20261225;
      const rnd = function () { sd = (Math.imul(sd, 1664525) + 1013904223) | 0; return ((sd >>> 0) / 4294967296); };
      const green = ['#8fcf8a', '#7cc47f', '#a6db98', '#6fba78'];
      const blossom = ['#f6b8cc', '#f9c9d8', '#f3a7c0'];
      // fence around the lot (bottom side leaves entry gap)
      const fx0 = -0.42, fx1 = cols + 0.42, fz0 = -0.42, fz1 = rows + 0.42;
      const gapL = entry.x - 1.55, gapR = entry.x + 2.55;
      const picket = function (x, z, ry) {
        const post = function (px, pz) {
          cv.box('decor', '#d9b98c', 0.085, 0.36, 0.085, 0.03, px, 0.18, pz);
          cv.cone('decor', '#e7c89c', 0.06, 0.07, px, 0.4, pz);
        };
        post(x, z);
      };
      for (let x = Math.floor(fx0) + 0.5; x < fx1; x += 0.5) {
        // top edge
        cv.box('decor', '#fbf1de', 0.05, 0.26, 0.035, 0.015, x, 0.19, fz0);
        cv.cone('decor', '#fbf1de', 0.035, 0.06, x, 0.35, fz0);
        if (Math.round(x * 2) % 4 === 0) picket(x, fz0, 0);
        // bottom edge with gate gap
        if (x < gapL || x > gapR) {
          cv.box('decor', '#fbf1de', 0.05, 0.26, 0.035, 0.015, x, 0.19, fz1);
          cv.cone('decor', '#fbf1de', 0.035, 0.06, x, 0.35, fz1);
          if (Math.round(x * 2) % 4 === 0) picket(x, fz1, 0);
        }
      }
      for (let z = Math.floor(fz0) + 0.5; z < fz1; z += 0.5) {
        cv.box('decor', '#fbf1de', 0.035, 0.26, 0.05, 0.015, fx0, 0.19, z);
        cv.cone('decor', '#fbf1de', 0.035, 0.06, fx0, 0.35, z);
        cv.box('decor', '#fbf1de', 0.035, 0.26, 0.05, 0.015, fx1, 0.19, z);
        cv.cone('decor', '#fbf1de', 0.035, 0.06, fx1, 0.35, z);
        if (Math.round(z * 2) % 4 === 0) { picket(fx0, z, 0); picket(fx1, z, 0); }
      }
      // rails
      cv.box('decor', '#ead9bd', cols + 0.84, 0.04, 0.03, 0.012, cols / 2, 0.2, fz0);
      cv.box('decor', '#ead9bd', 0.03, 0.04, rows + 0.84, 0.012, fx0, 0.2, rows / 2);
      cv.box('decor', '#ead9bd', 0.03, 0.04, rows + 0.84, 0.012, fx1, 0.2, rows / 2);
      if (gapL > fx0) cv.box('decor', '#ead9bd', gapL - fx0, 0.04, 0.03, 0.012, (fx0 + gapL) / 2, 0.2, fz1);
      if (fx1 > gapR) cv.box('decor', '#ead9bd', fx1 - gapR, 0.04, 0.03, 0.012, (fx1 + gapR) / 2, 0.2, fz1);

      // trees, bushes, flowers around the fence
      const placeTree = function (x, z, s) {
        const tc = ['#8a5a3c', '#7a4d35'][Math.floor(rnd() * 2)];
        cv.cyl('decor', tc, 0.09 * s, 0.14 * s, 0.7 * s, x, 0.35 * s, z, 0, 0, 0, 8);
        const pal = rnd() < 0.22 ? blossom : green;
        const n = 3 + Math.floor(rnd() * 2);
        for (let i = 0; i < n; i++) {
          const a = rnd() * 6.28, rr = rnd() * 0.28 * s;
          const col = pal[Math.floor(rnd() * pal.length)];
          cv.sphMd('decor', col, (0.42 + rnd() * 0.2) * s, x + Math.cos(a) * rr, (0.88 + rnd() * 0.34) * s, z + Math.sin(a) * rr, 1, 0.82, 1);
        }
        cv.sphMd('decor', pal[0], 0.3 * s, x + 0.1 * s, 1.16 * s, z - 0.05 * s, 1, 0.8, 1);
      };
      const placeBush = function (x, z, s) {
        const col = green[Math.floor(rnd() * green.length)];
        cv.sphMd('decor', col, 0.3 * s, x, 0.2 * s, z, 1.25, 0.8, 1.15);
        cv.sphMd('decor', col, 0.22 * s, x + 0.26 * s, 0.16 * s, z + 0.08 * s, 1.1, 0.8, 1.1);
        cv.sphMd('decor', col, 0.18 * s, x - 0.24 * s, 0.14 * s, z - 0.06 * s, 1.1, 0.8, 1.1);
      };
      const placeFlowers = function (x, z) {
        const cols2 = ['#fffdf2', '#ffe680', '#ffc5d9', '#e3d3ff', '#ff9fc0'];
        const n = 3 + Math.floor(rnd() * 4);
        for (let i = 0; i < n; i++) {
          const fx = x + (rnd() - 0.5) * 0.5, fz = z + (rnd() - 0.5) * 0.5;
          cv.cyl('decor', '#5f9e5c', 0.012, 0.014, 0.16 + rnd() * 0.08, fx, 0.09, fz, 0, 0, 0, 5);
          const col = cols2[Math.floor(rnd() * cols2.length)];
          const fy = 0.19 + rnd() * 0.07;
          for (let p = 0; p < 4; p++) {
            const a = p * Math.PI / 2 + rnd();
            cv.sphLo('decor', col, 0.035, fx + Math.cos(a) * 0.035, fy, fz + Math.sin(a) * 0.035, 1, 0.6, 1);
          }
          cv.sphLo('decor', '#f2b23a', 0.025, fx, fy + 0.015, fz, 1, 0.7, 1);
        }
      };
      // top & sides & bottom rings
      for (let x = -1.6; x <= cols + 1.6; x += 2.0 + rnd() * 0.9) {
        if (rnd() < 0.82) placeTree(x + (rnd() - 0.5) * 0.6, -1.7 - rnd() * 1.8, 0.85 + rnd() * 0.5);
        if (rnd() < 0.7) placeBush(x + (rnd() - 0.5) * 0.8, -1.05 - rnd() * 0.4, 0.8 + rnd() * 0.4);
        if (rnd() < 0.75) placeFlowers(x + (rnd() - 0.5) * 1.2, -1.05 - rnd() * 0.5, 1);
      }
      for (let z = -0.6; z <= rows + 0.6; z += 2.1 + rnd() * 0.9) {
        if (rnd() < 0.8) placeTree(-1.7 - rnd() * 1.8, z + (rnd() - 0.5) * 0.6, 0.85 + rnd() * 0.5);
        if (rnd() < 0.8) placeTree(cols + 1.7 + rnd() * 1.8, z + (rnd() - 0.5) * 0.6, 0.85 + rnd() * 0.5);
        if (rnd() < 0.65) placeBush(-1.0 - rnd() * 0.4, z + (rnd() - 0.5) * 0.7, 0.75 + rnd() * 0.4);
        if (rnd() < 0.65) placeBush(cols + 1.0 + rnd() * 0.4, z + (rnd() - 0.5) * 0.7, 0.75 + rnd() * 0.4);
        if (rnd() < 0.7) placeFlowers(-1.0 - rnd() * 0.5, z + (rnd() - 0.5) * 0.9, 1);
        if (rnd() < 0.7) placeFlowers(cols + 1.0 + rnd() * 0.5, z + (rnd() - 0.5) * 0.9, 1);
      }
      for (let x = -1.4; x <= cols + 1.4; x += 2.1 + rnd() * 0.9) {
        if (x > gapL - 1.2 && x < gapR + 1.2) { if (rnd() < 0.5) placeFlowers(x, rows + 1.1); continue; }
        if (rnd() < 0.78) placeTree(x + (rnd() - 0.5) * 0.6, rows + 1.7 + rnd() * 1.8, 0.82 + rnd() * 0.5);
        if (rnd() < 0.7) placeBush(x + (rnd() - 0.5) * 0.8, rows + 1.05 + rnd() * 0.4, 0.8 + rnd() * 0.4);
        if (rnd() < 0.7) placeFlowers(x + (rnd() - 0.5) * 1.2, rows + 1.1 + rnd() * 0.5, 1);
      }
      // stepping stones from the entry down into the meadow
      for (let i = 0; i < 5; i++) {
        const sx = entry.x + 0.5 + (i % 2 ? 0.1 : -0.12), sz = rows + 0.72 + i * 0.62;
        cv.cyl('decor', '#cfc6b6', 0.27 - i * 0.012, 0.3 - i * 0.012, 0.05, sx, -0.015, sz, 0, 0, 0, 12);
      }
      // two lantern posts by the entry
      const lanterns = [];
      for (let i = 0; i < 2; i++) {
        const lx = entry.x + (i === 0 ? -0.55 : 1.55), lz = rows + 0.32;
        cv.cyl('decor', '#6b4f3a', 0.035, 0.045, 0.86, lx, 0.43, lz, 0, 0, 0, 8);
        cv.box('decor', '#7a5b42', 0.15, 0.05, 0.15, 0.02, lx, 0.88, lz);
        lanterns.push([lx, 0.86, lz]);
      }
      void originX; void originZ; void maxX; void maxZ;
      return { geo: cv.build().decor, lanterns: lanterns };
    }
    let decoMat = null;
    function getDecoMat() {
      if (decoMat) return decoMat;
      decoMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.86, metalness: 0.0 });
      return decoMat;
    }
    let lanternMat = null;
    function getLanternMat() {
      if (lanternMat) return lanternMat;
      lanternMat = new THREE.MeshStandardMaterial({ color: 0xfff0c8, roughness: 0.4, metalness: 0, emissive: 0xffc766, emissiveIntensity: 0.6 });
      return lanternMat;
    }

    // ---- ground / walls / doors / decorations rebuild ----
    let outerMeadow = null;
    function rebuildGround() {
      // remove old
      worldGroup.remove(groundSub); groundSub = new THREE.Group(); worldGroup.add(groundSub);
      doorRecs.length = 0;
      for (let i = cloudRecs.length - 1; i >= 0; i--) cloudRecs.length = 0;
      const cols = G.cols, rows = G.rows;

      // outer meadow plane (centered on lot · shared repeat-70 texture, no per-object clone)
      if (!outerMeadow) {
        const m = new THREE.MeshStandardMaterial({ map: H3TEX.grassOut ? H3TEX.grassOut.map : H3TEX.grass.map, color: 0xf2f7e6, roughness: 0.95, metalness: 0 });
        outerMeadow = new THREE.Mesh(new THREE.PlaneGeometry(160, 160), m);
        outerMeadow.rotation.x = -Math.PI / 2; outerMeadow.position.y = -0.07; outerMeadow.receiveShadow = true;
        worldGroup.add(outerMeadow);
      }
      outerMeadow.position.x = cols / 2; outerMeadow.position.z = rows / 2;

      // floor instanced meshes per type
      // M2.1: slim walls expose the floor under wall/door tiles, so wall & door tiles inherit the
      // nearest indoor floor material (wood/marble/carpet/spa) instead of showing grass inside rooms.
      const INDOOR_FT = { wood: 1, carpet: 1, marble: 1, spa: 1 };
      const indoorNear = function (x0, y0) {
        let frontier = [[x0, y0, 0]];
        const seen = {}; seen[x0 + ',' + y0] = 1;
        while (frontier.length) {
          const next = [];
          for (let i = 0; i < frontier.length; i++) {
            const fx = frontier[i][0], fy = frontier[i][1], d = frontier[i][2];
            if (d > 0) {
              const tt = G.tiles[fy] && G.tiles[fy][fx];
              if (tt && INDOOR_FT[tt.floor] && !tt.wall && !tt.door) return tt.floor;
            }
            if (d >= 4) continue;
            const dirs = [[0, -1], [0, 1], [-1, 0], [1, 0]];
            for (let k = 0; k < 4; k++) {
              const nx = fx + dirs[k][0], ny = fy + dirs[k][1];
              if (nx < 0 || ny < 0 || nx >= cols || ny >= rows) continue;
              const kk = nx + ',' + ny;
              if (seen[kk]) continue;
              seen[kk] = 1; next.push([nx, ny, d + 1]);
            }
          }
          frontier = next;
        }
        return '';
      };
      const buckets = {};
      for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) {
        const t = G.tiles[y][x];
        let ft = t.floor || 'grass';
        if ((t.wall || t.door) && !INDOOR_FT[ft]) {
          const inh = indoorNear(x, y);
          if (inh) ft = inh;
        }
        (buckets[ft] = buckets[ft] || []).push([x, y]);
      }
      const dummy = new THREE.Object3D();
      for (let ti = 0; ti < FLOOR_TYPES.length; ti++) {
        const type = FLOOR_TYPES[ti];
        const list = buckets[type]; if (!list || !list.length) continue;
        const mat = floorMat(type);
        const im = new THREE.InstancedMesh(floorPlaneGeo, mat, list.length);
        im.receiveShadow = true;
        im.castShadow = false;
        const fy = mat.userData.floorY;
        for (let i = 0; i < list.length; i++) {
          const x = list[i][0], y = list[i][1];
          const r = Math.floor(h3Hash2(x, y, 7) * 4);
          dummy.position.set(x + 0.5, fy, y + 0.5);
          dummy.rotation.set(0, r * Math.PI / 2, 0);
          dummy.scale.set(1, 1, 1);
          dummy.updateMatrix();
          im.setMatrixAt(i, dummy.matrix);
        }
        im.instanceMatrix.needsUpdate = true;
        im.frustumCulled = false;
        groundSub.add(im);
      }

      // ---- M2.1 slim architectural walls (merged: body / cream cap / walnut baseboard) ----
      // Thickness 0.42 (was 0.94 full-tile blocks). Connected segments run along adjacent
      // walls/doors; corners, T-joints and ends get slightly wider pillars (WT < WT_P hides joints).
      const wb = new H3MB();
      const WT = H3_PERF.wallThickness || 0.42;
      const WT_P = WT + 0.02;
      const WHO = WT / 2;
      const WH = H3_PERF.wallHeight || 0.56;
      const wallLink = function (ax, ay) { return ax >= 0 && ay >= 0 && ax < cols && ay < rows && !!(G.tiles[ay][ax] && (G.tiles[ay][ax].wall || G.tiles[ay][ax].door)); };
      const addWallCap = function (cx, cz, w, d) { wb.box('plasterWarm', w + 0.08, 0.065, d + 0.08, 0.028, cx, 0.58 + 0.0325, cz); };
      const addWallBase = function (cx, cz, w, d) { wb.box('woodWalnut', w + 0.04, 0.085, d + 0.04, 0.02, cx, 0.055, cz); };
      const addWallPillar = function (cx, cz) {
        wb.box('plaster', WT_P, WH, WT_P, 0.04, cx, 0.02 + WH / 2, cz);
        addWallCap(cx, cz, WT_P, WT_P);
        addWallBase(cx, cz, WT_P, WT_P);
      };
      const addWallRun = function (cx, cz, horiz, len) {
        if (horiz) { wb.box('plaster', len, WH, WT, 0.035, cx, 0.02 + WH / 2, cz); addWallCap(cx, cz, len, WT); addWallBase(cx, cz, len, WT); }
        else { wb.box('plaster', WT, WH, len, 0.035, cx, 0.02 + WH / 2, cz); addWallCap(cx, cz, WT, len); addWallBase(cx, cz, WT, len); }
      };
      for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) {
        const t = G.tiles[y][x];
        if (!t.wall || t.door) continue;
        const cx = x + 0.5, cz = y + 0.5;
        const lN = wallLink(x, y - 1), lS = wallLink(x, y + 1), lW = wallLink(x - 1, y), lE = wallLink(x + 1, y);
        const dE = lE && G.tiles[y][x + 1].door ? 0.04 : 0;   // reach into the door frame
        const dW = lW && G.tiles[y][x - 1].door ? 0.04 : 0;
        const dN = lN && G.tiles[y - 1][x].door ? 0.04 : 0;
        const dS = lS && G.tiles[y + 1][x].door ? 0.04 : 0;
        const nLink = (lN ? 1 : 0) + (lS ? 1 : 0) + (lW ? 1 : 0) + (lE ? 1 : 0);
        if (nLink === 2 && ((lW && lE) || (lN && lS))) {
          // straight run through the tile: one long piece (butts flush against neighbours)
          if (lW && lE) addWallRun(cx + (dE - dW) / 2, cz, true, 1.0 + dE + dW);
          else addWallRun(cx, cz + (dS - dN) / 2, false, 1.0 + dS + dN);
        } else if (nLink === 0) {
          addWallPillar(cx, cz);
        } else {
          addWallPillar(cx, cz);
          const ph = WT_P / 2 - 0.02;
          if (lE) addWallRun(cx + (ph + 0.5 + dE) / 2, cz, true, 0.5 - ph + dE);
          if (lW) addWallRun(cx - (ph + 0.5 + dW) / 2, cz, true, 0.5 - ph + dW);
          if (lS) addWallRun(cx, cz + (ph + 0.5 + dS) / 2, false, 0.5 - ph + dS);
          if (lN) addWallRun(cx, cz - (ph + 0.5 + dN) / 2, false, 0.5 - ph + dN);
        }
        // small cozy windows on exposed wall faces (glow at dusk/night) — seated on the slim face
        const nb = y + 1 < rows ? G.tiles[y + 1][x] : null;
        const nb2 = y - 1 >= 0 ? G.tiles[y - 1][x] : null;
        const openS = (!nb || (!nb.wall && !nb.door));
        const openN = (!nb2 || (!nb2.wall && !nb2.door));
        const nearDoor = (x > 0 && G.tiles[y][x - 1].door) || (x + 1 < cols && G.tiles[y][x + 1].door);
        if ((openS || openN) && !nearDoor && ((x + y * 2) % 3 === 0)) {
          const f0 = WHO + 0.005, f1 = WHO + 0.03, f2 = WHO + 0.05;
          if (openS) {
            wb.box('darkWood', 0.52, 0.4, 0.05, 0.02, cx, 0.4, cz + f0);
            wb.box('windowGlow', 0.42, 0.3, 0.035, 0.012, cx, 0.4, cz + f1);
            wb.box('woodLight', 0.045, 0.3, 0.04, 0.01, cx, 0.4, cz + f2);
            wb.box('woodLight', 0.42, 0.04, 0.04, 0.01, cx, 0.4, cz + f2);
          }
          if (openN) {
            wb.box('darkWood', 0.52, 0.4, 0.05, 0.02, cx, 0.4, cz - f0);
            wb.box('windowGlow', 0.42, 0.3, 0.035, 0.012, cx, 0.4, cz - f1);
            wb.box('woodLight', 0.045, 0.3, 0.04, 0.01, cx, 0.4, cz - f2);
            wb.box('woodLight', 0.42, 0.04, 0.04, 0.01, cx, 0.4, cz - f2);
          }
        }
      }
      const wcomp = wb.compile();
      wallNodes = [];
      for (let i = 0; i < wcomp.buckets.length; i++) {
        const m = new THREE.Mesh(wcomp.buckets[i].geometry, h3Mat(wcomp.buckets[i].matKey));
        m.castShadow = true; m.receiveShadow = true; m.userData.ownGeo = true; m.userData.wall = true;
        m.scale.y = wallScaleY;
        wallNodes.push(m);
        groundSub.add(m);
      }

      // doors (per-tile groups with swinging leaf)
      for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) {
        const t = G.tiles[y][x];
        if (!t.door) continue;
        const leftW = x > 0 && G.tiles[y][x - 1].wall, rightW = x < cols - 1 && G.tiles[y][x + 1].wall;
        const upW = y > 0 && G.tiles[y - 1][x].wall, dnW = y < rows - 1 && G.tiles[y + 1][x].wall;
        const horiz = (leftW || rightW) && !(upW && dnW) ? true : ((upW || dnW) && !(leftW && rightW) ? false : true);
        const dg = new THREE.Group();
        dg.position.set(x + 0.5, 0, y + 0.5);
        const frameB = new H3MB();
        frameB.box('woodWalnut', 0.09, 0.66, 0.24, 0.025, -0.44, 0.33, 0);
        frameB.box('woodWalnut', 0.09, 0.66, 0.24, 0.025, 0.44, 0.33, 0);
        frameB.box('woodWalnut', 1.02, 0.09, 0.24, 0.03, 0, 0.66, 0);
        const fc = frameB.compile();
        for (let i = 0; i < fc.buckets.length; i++) { const fm = new THREE.Mesh(fc.buckets[i].geometry, h3Mat(fc.buckets[i].matKey)); fm.castShadow = true; fm.receiveShadow = true; fm.userData.ownGeo = true; dg.add(fm); }
        const pivot = new THREE.Group();
        pivot.position.set(-0.39, 0, 0);
        const leafB = new H3MB();
        leafB.box('woodOak', 0.78, 0.56, 0.055, 0.025, 0.39, 0.36, 0);
        leafB.box('woodLight', 0.6, 0.2, 0.065, 0.02, 0.39, 0.46, 0);
        leafB.box('woodLight', 0.6, 0.2, 0.065, 0.02, 0.39, 0.25, 0);
        leafB.sph('brass', 0.035, 0.7, 0.36, 0.045, 1, 1, 0.6);
        const lc = leafB.compile();
        for (let i = 0; i < lc.buckets.length; i++) { const lm = new THREE.Mesh(lc.buckets[i].geometry, h3Mat(lc.buckets[i].matKey)); lm.castShadow = true; lm.receiveShadow = true; lm.userData.ownGeo = true; pivot.add(lm); }
        dg.add(pivot);
        if (!horiz) dg.rotation.y = Math.PI / 2;
        dg.userData.wall = true; dg.scale.y = wallScaleY;
        wallNodes.push(dg);
        groundSub.add(dg);
        doorRecs.push({ x: x, z: y, pivot: pivot, ang: 0, open: false });
        // M2.1: slim wooden door saddle (wall-thickness deep). The tile floor underneath now inherits
        // the nearest indoor floor material in the floor pass, so no grass peeks around the door.
        const th = new THREE.Mesh(horiz ? h3Plane(0.98, WT + 0.12) : h3Plane(WT + 0.12, 0.98), floorMat('wood'));
        th.position.set(x + 0.5, 0.018, y + 0.5); th.receiveShadow = true; groundSub.add(th);
      }

      // meadow decorations
      const dec = buildMeadowDecor(0, 0, cols, rows, cols, rows, G.entry);
      if (dec.geo) {
        const dm = new THREE.Mesh(dec.geo, getDecoMat());
        dm.castShadow = true; dm.receiveShadow = true; dm.userData.ownGeo = true;
        groundSub.add(dm);
      }
      // lantern glows (emissive spheres)
      for (let i = 0; i < dec.lanterns.length; i++) {
        const L = dec.lanterns[i];
        const sm = new THREE.Mesh(h3Sph(0.085, 10, 8), getLanternMat());
        sm.position.set(L[0], L[1], L[2]);
        groundSub.add(sm);
        lampAnchors.push({ x: L[0], y: L[1], z: L[2], color: 0xffc070, intensity: 1.15, dist: 4.6, flicker: false });
      }

      // entry arch sign
      const eb = new H3MB();
      const ex = G.entry.x + 0.5, ez = G.entry.y + 0.5;
      eb.box('woodWalnut', 0.09, 1.2, 0.09, 0.03, -0.62, 0.6, 0);
      eb.box('woodWalnut', 0.09, 1.2, 0.09, 0.03, 0.62, 0.6, 0);
      eb.box('woodWalnut', 1.42, 0.08, 0.1, 0.03, 0, 1.2, 0);
      eb.plane('signMat', 1.16, 0.36, 0, 0.98, 0.05, 0);
      eb.box('woodWalnut', 1.22, 0.42, 0.04, 0.02, 0, 0.98, 0.01);
      eb.sph('brass', 0.055, -0.62, 1.26, 0); eb.sph('brass', 0.055, 0.62, 1.26, 0);
      const ec = eb.compile();
      const entrarArch = new THREE.Group();
      entrarArch.position.set(ex, 0, ez);
      for (let i = 0; i < ec.buckets.length; i++) { const m = new THREE.Mesh(ec.buckets[i].geometry, h3Mat(ec.buckets[i].matKey)); m.castShadow = true; m.userData.ownGeo = true; entrarArch.add(m); }
      groundSub.add(entrarArch);

      // stepping stones already in decor geo
      pendingGround = false;
    }

    // ---- clouds (a few drifting puffs far above) ----
    (function buildClouds() {
      const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, metalness: 0, transparent: true, opacity: 0.92, fog: false });
      for (let i = 0; i < 5; i++) {
        const g = new THREE.Group();
        const n = 4 + (i % 2);
        for (let k = 0; k < n; k++) {
          const sm = new THREE.Mesh(h3Sph(1.0, 10, 7), mat);
          sm.scale.set(1.2 + (k % 2) * 0.4, 0.62, 0.9);
          sm.position.set((k - n / 2) * 1.1, (k % 2) * 0.3, (k % 3 - 1) * 0.5);
          g.add(sm);
        }
        g.scale.setScalar(1.25 + (i % 3) * 0.4);
        g.position.set(-10 + i * 12, 9 + (i % 2) * 2.2, -12 - (i % 3) * 5);
        scene.add(g);
        cloudRecs.push({ g: g, vx: 0.12 + (i % 3) * 0.05, baseY: g.position.y, ph: i * 1.7 });
      }
    })();

    // ---- zones ----
    let zoneRecs = new Map();
    function rebuildZones() {
      zoneRecs.forEach(function (rec) { zoneGroup.remove(rec.g); });
      zoneRecs = new Map();
      for (let zi = 0; zi < G.zones.length; zi++) {
        const z = G.zones[zi];
        const zt = ZONE_TYPES[z.type];
        const g = new THREE.Group();
        const w = z.x2 - z.x1 + 1, h = z.y2 - z.y1 + 1;
        const col = new THREE.Color(zt.color);
        const valid = z.status === 'valid';
        const fillM = new THREE.MeshBasicMaterial({ color: valid ? col : new THREE.Color(0xc94c38), transparent: true, opacity: valid ? 0.13 : 0.07, depthWrite: false });
        const fill = new THREE.Mesh(h3Plane(w - 0.06, h - 0.06), fillM);
        fill.position.set(z.x1 + w / 2, 0.02, z.y1 + h / 2);
        fill.renderOrder = 2;
        g.add(fill);
        // border strips
        const bMat = new THREE.MeshBasicMaterial({ color: valid ? col : new THREE.Color(0xc94c38), transparent: true, opacity: valid ? 0.9 : 0.85 });
        const strips = [[w, 0.055, 0, 0.055 / 2], [w, 0.055, 0, h - 0.055 / 2], [0.055, h, 0.055 / 2, 0], [0.055, h, w - 0.055 / 2, 0]];
        for (let i = 0; i < 4; i++) {
          const st = strips[i];
          const sm = new THREE.Mesh(h3Plane(st[0], st[1]), bMat);
          sm.position.set(z.x1 + st[2], 0.035, z.y1 + st[3]);
          sm.renderOrder = 3;
          g.add(sm);
        }
        // corner posts
        const cs = [[0, 0], [w, 0], [0, h], [w, h]];
        for (let i = 0; i < 4; i++) {
          const cm = new THREE.Mesh(h3Cyl(0.05, 0.05, 0.06, 8), bMat);
          cm.position.set(z.x1 + cs[i][0], 0.04, z.y1 + cs[i][1]);
          g.add(cm);
        }
        zoneGroup.add(g);
        zoneRecs.set(z.id, { g: g, fillM: fillM, bMat: bMat });
      }
    }

    // ---- instances ----
    const instRecs = new Map();
    let lampAnchors = [];
    let ghostBlueMat = null, ghostRedMat = null, ghostMat = null;
    function getGhostMat() {
      if (ghostMat) return ghostMat;
      ghostMat = new THREE.MeshStandardMaterial({ color: 0x3d9fd6, transparent: true, opacity: 0.36, roughness: 0.6, metalness: 0, depthWrite: false, emissive: 0x2a6fb0, emissiveIntensity: 0.4 });
      return ghostMat;
    }
    function getGhostRedMat() {
      if (ghostRedMat) return ghostRedMat;
      ghostRedMat = new THREE.MeshStandardMaterial({ color: 0xd65545, transparent: true, opacity: 0.4, roughness: 0.6, metalness: 0, depthWrite: false, emissive: 0xa03225, emissiveIntensity: 0.4 });
      return ghostRedMat;
    }
    let blobMat = null;
    function getBlobMat() {
      if (blobMat) return blobMat;
      blobMat = new THREE.MeshBasicMaterial({ map: H3TEX.blob.map, transparent: true, opacity: 0.9, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1 });
      return blobMat;
    }
    let ringMatCache = null;
    function getRingMat() {
      if (ringMatCache) return ringMatCache;
      ringMatCache = new THREE.MeshBasicMaterial({ map: H3TEX.ring.map, color: 0x5fd0a8, transparent: true, opacity: 0.75, depthWrite: false });
      return ringMatCache;
    }
    let dirtMat = null;
    function getDirtMat() {
      if (dirtMat) return dirtMat;
      dirtMat = new THREE.MeshBasicMaterial({ color: 0x7a5a34, transparent: true, opacity: 0.42, depthWrite: false });
      return dirtMat;
    }
    let steamMatCache = null;
    function getSteamMat() { if (!steamMatCache) steamMatCache = h3Mat('steamMat'); return steamMatCache; }

    function buildInstanceGroup(inst) {
      const def = ITEM_BY_ID[inst.itemId];
      const model = h3GetModel(inst.itemId);
      const sz = instSize(inst);
      const g = new THREE.Group();
      const full = new THREE.Group();
      const ghost = new THREE.Group();
      for (let i = 0; i < model.buckets.length; i++) {
        const bk = model.buckets[i];
        const mat = h3Mat(bk.matKey);
        const mesh = new THREE.Mesh(bk.geometry, mat);
        const transp = !!(H3_MAT[bk.matKey] && H3_MAT[bk.matKey].transparent);
        mesh.castShadow = !transp; mesh.receiveShadow = true;
        full.add(mesh);
        const gm = new THREE.Mesh(bk.geometry, getGhostMat());
        gm.visible = false;
        ghost.add(gm);
      }
      g.add(full); g.add(ghost);
      // contact shadow blob
      const blob = new THREE.Mesh(h3Plane(1, 1), getBlobMat());
      blob.scale.set((model.w || sz.w) * 1.42, 1, (model.h || sz.h) * 1.42);
      blob.position.y = 0.012;
      blob.renderOrder = 1;
      g.add(blob);
      // scaffold
      const sc = h3GetScaffold(model.w || sz.w, model.h || sz.h);
      const scaffold = new THREE.Group();
      for (let i = 0; i < sc.buckets.length; i++) { const m = new THREE.Mesh(sc.buckets[i].geometry, h3Mat(sc.buckets[i].matKey)); m.castShadow = true; scaffold.add(m); }
      scaffold.visible = false;
      g.add(scaffold);
      // dirty decals
      const dirt = new THREE.Group();
      for (let i = 0; i < 3; i++) {
        const d = new THREE.Mesh(h3Plane(0.34, 0.26), getDirtMat());
        d.position.set(((i % 2) ? 1 : -1) * 0.18, 0.5 + i * 0.06, -0.1 + i * 0.17);
        d.rotation.y = i * 0.7;
        dirt.add(d);
      }
      const dust = new THREE.Mesh(h3Sph(0.09, 8, 6), getSteamMat());
      dust.position.set(0.15, 0.5, 0.15); dust.scale.set(1, 0.6, 1);
      dirt.add(dust);
      dirt.visible = false;
      g.add(dirt);
      // in-use ring
      const ring = new THREE.Mesh(h3Plane(1, 1), getRingMat());
      ring.scale.set((model.w || sz.w) * 0.95, 1, (model.h || sz.h) * 0.95);
      ring.position.y = 0.03; ring.visible = false; ring.renderOrder = 4;
      g.add(ring);
      // animated steam puffs
      const puffs = [];
      if (model.anims) {
        for (let i = 0; i < model.anims.length; i++) {
          const an = model.anims[i];
          if (an.kind === 'steam') {
            for (let k = 0; k < an.n; k++) {
              const pm = new THREE.Mesh(h3Sph(0.075 * an.scl, 8, 6), getSteamMat());
              pm.position.set(an.x + (k % 2 ? 1 : -1) * an.spread * 0.4, an.y, an.z + (k % 3 - 1) * an.spread * 0.4);
              pm.userData.base = { x: pm.position.x, y: an.y, z: pm.position.z, s: 0.7 + (k % 3) * 0.25 };
              g.add(pm); puffs.push(pm);
            }
          }
        }
      }
      // lamp anchors in local coords
      const lights = [];
      if (model.lights) for (let i = 0; i < model.lights.length; i++) lights.push(model.lights[i]);
      // sway origin
      let sway = 0;
      if (model.anims) for (let i = 0; i < model.anims.length; i++) if (model.anims[i].kind === 'sway') sway = model.anims[i].amp || 0.04;

      g.position.set(inst.x + sz.w / 2, 0, inst.y + sz.h / 2);
      let rOpt = inst.rot || 0;
      if (def.placement === 'wall') {
        // snap wall-mounted item to the adjacent wall face & face into the room
        const wN = inst.y > 0 && G.tiles[inst.y - 1][inst.x] && G.tiles[inst.y - 1][inst.x].wall;
        const wE = inst.x + sz.w < G.cols && G.tiles[inst.y][inst.x + sz.w] && G.tiles[inst.y][inst.x + sz.w].wall;
        const wS = inst.y + sz.h < G.rows && G.tiles[inst.y + sz.h][inst.x] && G.tiles[inst.y + sz.h][inst.x].wall;
        const wW = inst.x > 0 && G.tiles[inst.y][inst.x - 1] && G.tiles[inst.y][inst.x - 1].wall;
        if (wN) g.position.z -= 0.42;
        else if (wE) { g.position.x += 0.42; rOpt += 1; }
        else if (wS) { g.position.z += 0.42; rOpt += 2; }
        else if (wW) { g.position.x -= 0.42; rOpt += 3; }
        rOpt = ((rOpt % 4) + 4) % 4;
      }
      g.rotation.y = -Math.PI / 2 * rOpt;
      g.userData = { full: full, ghost: ghost, scaffold: scaffold, dirt: dirt, ring: ring, puffs: puffs, lights: lights, sway: sway, state: '', kind: iterKindCount };
      const rec = { g: g, uid: inst.uid, itemId: inst.itemId, rot: inst.rot || 0, x: inst.x, y: inst.y, state: '', lights: lights, model: model, def: def, puffs: puffs, sway: sway, phase: Math.random() * 6.28 };
      // world-space lamp anchors
      const ang = g.rotation.y, ca = Math.cos(ang), sa = Math.sin(ang);
      for (let i = 0; i < lights.length; i++) {
        const L = lights[i];
        const wx = g.position.x + L.x * ca + L.z * sa;
        const wz = g.position.z - L.x * sa + L.z * ca;
        lampAnchors.push({ x: wx, y: L.y, z: wz, color: L.color, intensity: L.intensity, dist: L.dist, flicker: false });
      }
      return rec;
    }
    let iterKindCount = 0;

    function syncInstances(dt, t) {
      const seen = {};
      // collect current anchors fresh from recs so lamp list matches live instances
      lampAnchors = [];
      for (let i = 0; i < G.instances.length; i++) {
        const inst = G.instances[i];
        seen[inst.uid] = 1;
        let rec = instRecs.get(inst.uid);
        if (rec && (rec.itemId !== inst.itemId || rec.rot !== (inst.rot || 0) || rec.x !== inst.x || rec.y !== inst.y)) {
          instGroup.remove(rec.g);
          instRecs.delete(inst.uid);
          rec = null;
        }
        if (!rec) {
          rec = buildInstanceGroup(inst);
          instRecs.set(inst.uid, rec);
          instGroup.add(rec.g);
        }
        // live lamp anchors
        if (rec.lights.length) {
          const ang = rec.g.rotation.y, ca = Math.cos(ang), sa = Math.sin(ang);
          for (let k = 0; k < rec.lights.length; k++) {
            const L = rec.lights[k];
            lampAnchors.push({ x: rec.g.position.x + L.x * ca + L.z * sa, y: L.y, z: rec.g.position.z - L.x * sa + L.z * ca, color: L.color, intensity: L.intensity, dist: L.dist, flicker: false });
          }
        }
        applyInstState(rec, inst, t, dt);
      }
      instRecs.forEach(function (rec, uid) {
        if (!seen[uid]) { instGroup.remove(rec.g); instRecs.delete(uid); }
      });
    }
    function applyInstState(rec, inst, t, dt) {
      const ud = rec.g.userData;
      if (rec.state !== inst.state) {
        rec.state = inst.state;
        const st = inst.state;
        const build = st === 'pending_build' || st === 'building';
        ud.full.visible = !build;
        ud.ghost.visible = build;
        ud.scaffold.visible = st === 'building';
        ud.dirt.visible = st === 'dirty';
        ud.ring.visible = st === 'in_use';
        if (st === 'ready' && rec.prevState && (rec.prevState === 'building' || rec.prevState === 'pending_build')) {
          if (typeof AudioFX !== 'undefined') AudioFX.play('buildDone');
          spawnBurst(rec.g.position.x, 0.8, rec.g.position.z, '✨', 6);
        }
        rec.prevState = st;
      }
      if (ud.scaffold.visible) {
        const j = G.jobs.find(function (x) { return x.targetUid === inst.uid && x.kind === 'build'; });
        rec.buildProgress = j ? clamp(j.progress / j.totalTicks, 0, 1) : 0;
        ud.scaffold.rotation.y = 0;
      }
      if (rec.sway) rec.g.rotation.z = Math.sin(t * 1.3 + rec.phase) * rec.sway * 0.5;
      if (inst.state === 'broken') rec.g.rotation.z = Math.sin(t * 9 + rec.phase) * 0.035;
      else if (!rec.sway && rec.g.rotation.z !== 0) rec.g.rotation.z = 0;
      if (ud.ring.visible) { ud.ring.material.opacity = 0.5 + 0.25 * Math.sin(t * 3 + rec.phase); }
      // steam puffs
      if (rec.puffs.length) {
        for (let i = 0; i < rec.puffs.length; i++) {
          const pm = rec.puffs[i], b = pm.userData.base;
          const cyc = ((t * 0.42 + i * 0.37 + rec.phase) % 1);
          pm.position.set(b.x + Math.sin(t * 1.5 + i) * 0.05, b.y + cyc * 0.5, b.z + Math.cos(t * 1.2 + i) * 0.04);
          const s = b.s * (0.5 + cyc * 0.9) * (1 - cyc * 0.55);
          pm.scale.set(s, s, s);
          pm.visible = cyc < 0.92;
        }
      }
      if (ud.dirt.visible) {
        for (let i = 0; i < ud.dirt.children.length; i++) {
          const c = ud.dirt.children[i];
          if (i === ud.dirt.children.length - 1) c.position.y = 0.5 + Math.sin(t * 2 + i) * 0.05;
        }
      }
    }

    // ---- characters ----
    const charRecs = new Map();
    const guestPartsCache = {};
    const staffPartsCache = {};
    function syncChars(dt, t) {
      const seen = {};
      for (let i = 0; i < G.guests.length; i++) {
        const g = G.guests[i];
        seen[g.id] = 1;
        let rec = charRecs.get(g.id);
        if (!rec) {
          const key = g.kind.id;
          if (!guestPartsCache[key]) {
            const parts = h3GuestModel(g.kind);
            guestPartsCache[key] = h3MakeCharGroup(parts, 0.84);
          }
          const grp = guestPartsCache[key].clone(true);
          // clone(true) shares geometries/materials; userData.parts needs re-map by child index
          const map = {};
          for (let c = 0; c < grp.children.length; c++) { const ch = grp.children[c]; map[ch.userData.partName || ''] = ch; }
          // we set partName during make: fallback by order
          grp.userData.parts = {};
          charGroup.add(grp);
          rec = { g: grp, parts: grp.userData.parts, kind: 'guest', px: g.x, pz: g.y, yaw: 0, phase: Math.random() * 6.28, ref: g };
          const spd = H3_SPECIES3D[g.kind.sp.sp] || {};
          rec.waddle = spd.extras && spd.extras.indexOf('waddle') !== -1;
          const orig = guestPartsCache[key];
          for (let c = 0; c < grp.children.length; c++) {
            const nm = orig.children[c] && orig.children[c].userData.partName;
            if (nm) rec.parts[nm] = grp.children[c];
          }
          charRecs.set(g.id, rec);
        }
        const dx = g.x - rec.px, dz = g.y - rec.pz;
        rec.px = g.x; rec.pz = g.y;
        const moved = Math.hypot(dx, dz);
        rec.g.position.x = g.x + 0.5; rec.g.position.z = g.y + 0.5;
        if (moved > 0.004) rec.yawTarget = Math.atan2(dx, dz);
        animateChar(rec, dt, t, moved > 0.004, false, g.state === 'using' || g.state === 'inRoom' || g.state === 'checkin' || g.state === 'waitFront');
      }
      for (let i = 0; i < G.staff.length; i++) {
        const s = G.staff[i];
        seen[s.id] = 1;
        let rec = charRecs.get(s.id);
        if (!rec) {
          const key = s.role + '|' + (s.profile ? (s.profile.skin + s.profile.hair + s.profile.style) : '') + '|' + (s.name || '');
          if (!staffPartsCache[key]) {
            const parts = h3StaffModel(s);
            staffPartsCache[key] = h3MakeCharGroup(parts, 0.9);
          }
          const grp = staffPartsCache[key].clone(true);
          charGroup.add(grp);
          rec = { g: grp, parts: {}, kind: 'staff', role: s.role, px: s.x, pz: s.y, yaw: 0, phase: Math.random() * 6.28, ref: s };
          const orig = staffPartsCache[key];
          for (let c = 0; c < grp.children.length; c++) {
            const nm = orig.children[c] && orig.children[c].userData.partName;
            if (nm) rec.parts[nm] = grp.children[c];
          }
          charRecs.set(s.id, rec);
        }
        const dx = s.x - rec.px, dz = s.y - rec.pz;
        rec.px = s.x; rec.pz = s.y;
        const moved = Math.hypot(dx, dz);
        rec.g.position.x = s.x + 0.5; rec.g.position.z = s.y + 0.5;
        if (moved > 0.004) rec.yawTarget = Math.atan2(dx, dz);
        else if (s.state === 'working') {
          const j = s.jobId ? jobById(s.jobId) : null;
          const inst = j ? instByUid(j.targetUid) : null;
          if (inst) rec.yawTarget = Math.atan2((inst.x + 0.5) - (s.x + 0.5), (inst.y + 0.5) - (s.y + 0.5));
        }
        animateChar(rec, dt, t, moved > 0.004, s.state === 'working', false);
      }
      charRecs.forEach(function (rec, id) {
        if (!seen[id]) { charGroup.remove(rec.g); charRecs.delete(id); }
      });
    }
    function animateChar(rec, dt, t, moving, working, resting) {
      if (rec.yawTarget === undefined) rec.yawTarget = rec.yaw;
      let d = rec.yawTarget - rec.yaw; d = Math.atan2(Math.sin(d), Math.cos(d));
      rec.yaw += d * Math.min(1, dt * 9);
      rec.g.rotation.y = rec.yaw;
      if (moving) rec.phase += dt * (rec.role === 'server' ? 13.5 : 11.5); else rec.phase += dt * (resting ? 1.4 : 2.4);
      const ph = rec.phase;
      const bob = moving ? Math.abs(Math.sin(ph)) * 0.055 : Math.sin(ph) * 0.008;
      rec.g.position.y = 0.02 + bob;
      const P = rec.parts;
      // penguin 5° waddle
      rec.g.rotation.z = (rec.waddle && moving) ? Math.sin(ph) * 0.09 : 0;
      if (moving) {
        if (P.legL) P.legL.rotation.x = Math.sin(ph) * 0.8;
        if (P.legR) P.legR.rotation.x = -Math.sin(ph) * 0.8;
        if (P.armL) P.armL.rotation.x = -Math.sin(ph) * 0.65;
        if (P.armR) P.armR.rotation.x = Math.sin(ph) * 0.65;
      } else if (working) {
        if (P.legL) P.legL.rotation.x = 0; if (P.legR) P.legR.rotation.x = 0;
        if (rec.role === 'builder') {
          // 3-tap hammer + head tilt
          const tap = Math.abs(Math.sin(ph * 2.6));
          if (P.armR) P.armR.rotation.x = -1.15 + tap * 0.75;
          if (P.armL) P.armL.rotation.x = -0.15;
        } else if (rec.role === 'cleaner') {
          // 2-beat sweep
          if (P.armR) P.armR.rotation.x = -0.7 + Math.sin(ph * 2.0) * 0.55;
          if (P.armL) P.armL.rotation.x = -0.4 + Math.sin(ph * 2.0 + 0.5) * 0.25;
        } else if (rec.role === 'repair') {
          if (P.armR) { P.armR.rotation.x = -0.85 + Math.sin(ph * 4) * 0.35; P.armR.rotation.z = Math.sin(ph * 4) * 0.25; }
          if (P.armL) P.armL.rotation.x = -0.3;
        } else if (rec.role === 'server') {
          if (P.armL) P.armL.rotation.x = -1.15;
          if (P.armR) P.armR.rotation.x = -0.6 + Math.sin(ph * 2) * 0.4;
        } else {
          if (P.armL) P.armL.rotation.x = Math.sin(ph * 0.6) * 0.1;
          if (P.armR) P.armR.rotation.x = -1.05 + Math.sin(ph * 3.4) * 0.75;
        }
      } else {
        if (P.legL) P.legL.rotation.x = 0; if (P.legR) P.legR.rotation.x = 0;
        if (P.armL) P.armL.rotation.x = (rec.role === 'server' ? -1.15 : Math.sin(ph * 0.8) * 0.08);
        if (P.armR) P.armR.rotation.x = -Math.sin(ph * 0.8) * 0.08;
        if (P.armR) P.armR.rotation.z = 0;
      }
      if (P.head) {
        P.head.rotation.z = Math.sin(ph * 0.7) * 0.045 + (working && rec.role === 'builder' ? Math.sin(ph * 1.1) * 0.14 : 0);
        P.head.rotation.x = (rec.role === 'reception' && !moving) ? Math.sin(ph * 2.2) * 0.1 : 0;
      }
      if (P.tail) {
        P.tail.rotation.y = Math.sin(ph * (moving ? 3.2 : 1.6)) * (moving ? 0.45 : 0.22);
      }
    }

    // ---- bursts (screen-space particle text) ----
    const bursts = [];
    function spawnBurst(wx, wy, wz, text, n) {
      const p = projectPoint(wx, wy, wz); if (!p) return;
      for (let i = 0; i < (n || 5); i++) {
        const a = (i / (n || 5)) * Math.PI * 2 + Math.random();
        bursts.push({ x: p.x, y: p.y, vx: Math.cos(a) * (26 + Math.random() * 30), vy: -38 - Math.random() * 30, life: 0.9 + Math.random() * 0.4, text: text || '✨', size: 12 + Math.random() * 5 });
      }
    }

    // ---- previews ----
    const ghostGroup = new THREE.Group(); previewGroup.add(ghostGroup);
    let ghostItemId = '';
    const ghostMeshes = [];
    const zonePrev = new THREE.Group();
    const zpFill = new THREE.Mesh(h3Plane(1, 1), new THREE.MeshBasicMaterial({ color: 0x3f9a6c, transparent: true, opacity: 0.32, depthWrite: false }));
    const zpEdgeMat = new THREE.MeshBasicMaterial({ color: 0x2e8f72, transparent: true, opacity: 0.9 });
    zonePrev.add(zpFill);
    const zpEdges = [];
    for (let i = 0; i < 4; i++) { const sm = new THREE.Mesh(h3Plane(1, 0.06), zpEdgeMat); zonePrev.add(sm); zpEdges.push(sm); }
    zonePrev.visible = false; previewGroup.add(zonePrev);
    const cellCur = new THREE.Mesh(h3Plane(1, 1), new THREE.MeshBasicMaterial({ color: 0x3fa081, transparent: true, opacity: 0.30, depthWrite: false }));
    cellCur.visible = false; cellCur.position.y = 0.05; previewGroup.add(cellCur);

    function updatePreviews() {
      // item ghost
      const isItem = tool.indexOf('item:') === 0;
      if (isItem && hoverTile && ITEM_BY_ID[tool.slice(5)]) {
        const id = tool.slice(5);
        if (ghostItemId !== id) {
          for (let i = 0; i < ghostMeshes.length; i++) ghostGroup.remove(ghostMeshes[i]);
          ghostMeshes.length = 0;
          const model = h3GetModel(id);
          for (let i = 0; i < model.buckets.length; i++) { const gm = new THREE.Mesh(model.buckets[i].geometry, getGhostMat()); ghostGroup.add(gm); ghostMeshes.push(gm); }
          ghostItemId = id;
        }
        const def = ITEM_BY_ID[id];
        const fp = footprintWorld(def, itemRot, hoverTile.x, hoverTile.y);
        let ok = true;
        for (let i = 0; i < fp.length; i++) {
          const c = fp[i];
          if (!inBounds(c[0], c[1])) { ok = false; break; }
          const st = G.tiles[c[1]][c[0]];
          if (st.wall || st.door || st.floor === 'road' || INST_AT.has(key2(c[0], c[1]))) { ok = false; break; }
        }
        if (ok && def.allowedZones[0] !== '*') { const zz = zoneAt(hoverTile.x, hoverTile.y); if (!zz || def.allowedZones.indexOf(zz.type) === -1) ok = false; }
        const sz = instSize({ itemId: id, rot: itemRot, x: hoverTile.x, y: hoverTile.y });
        ghostGroup.position.set(hoverTile.x + sz.w / 2, 0.02, hoverTile.y + sz.h / 2);
        ghostGroup.rotation.y = -Math.PI / 2 * itemRot;
        ghostGroup.visible = true;
        for (let i = 0; i < ghostMeshes.length; i++) ghostMeshes[i].material = ok ? getGhostMat() : getGhostRedMat();
      } else ghostGroup.visible = false;

      // zone drag preview
      if (dragStartTile && dragCurTile && tool.indexOf('zone:') === 0) {
        const x1 = Math.min(dragStartTile.x, dragCurTile.x), x2 = Math.max(dragStartTile.x, dragCurTile.x);
        const y1 = Math.min(dragStartTile.y, dragCurTile.y), y2 = Math.max(dragStartTile.y, dragCurTile.y);
        const w = x2 - x1 + 1, h = y2 - y1 + 1;
        const zt = ZONE_TYPES[tool.slice(5)];
        const col = new THREE.Color(zt.color);
        zpFill.material.color.copy(col); zpEdgeMat.color.copy(col);
        zpFill.scale.set(w, 1, h); zpFill.position.set(x1 + w / 2, 0.055, y1 + h / 2);
        const es = [[w, 0.07, 0, 0.035], [w, 0.07, 0, h - 0.035], [0.07, h, 0.035, 0], [0.07, h, w - 0.035, 0]];
        for (let i = 0; i < 4; i++) { zpEdges[i].scale.set(es[i][0], 1, es[i][1]); zpEdges[i].position.set(x1 + es[i][2], 0.06, y1 + es[i][3]); }
        zonePrev.visible = true;
      } else zonePrev.visible = false;

      // single tile hover cursor for paint tools
      if (hoverTile && isPaintTool() && tool !== 'demolish') {
        cellCur.visible = true; cellCur.position.set(hoverTile.x + 0.5, 0.05, hoverTile.y + 0.5);
      } else cellCur.visible = false;
    }

    // ---- selection outline (item bounding box) ----
    const selLine = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(1, 1, 1)), new THREE.LineBasicMaterial({ color: 0xe86b58 }));
    selLine.visible = false; selLine.renderOrder = 6;
    scene.add(selLine);

    // ---- door opening ----
    function updateDoors(dt) {
      const actors = [];
      for (let i = 0; i < G.guests.length; i++) actors.push(G.guests[i]);
      for (let i = 0; i < G.staff.length; i++) actors.push(G.staff[i]);
      for (let i = 0; i < doorRecs.length; i++) {
        const d = doorRecs[i];
        let near = false;
        for (let a = 0; a < actors.length; a++) {
          if (Math.abs(actors[a].x - d.x) < 1.1 && Math.abs(actors[a].y - d.z) < 1.1) { near = true; break; }
        }
        const target = near ? -1.35 : 0;
        d.ang += (target - d.ang) * Math.min(1, dt * 9);
        d.pivot.rotation.y = d.ang;
      }
    }

    // ---- point lights at night ----
    function updatePointLights(night, t) {
      const n = pls.length;
      for (let i = 0; i < n; i++) pls[i].intensity = 0;
      if (night < 0.08 || !lampAnchors.length) return;
      // pick nearest to camera target
      const arr = lampAnchors.slice();
      const tx = cam.tx, tz = cam.tz;
      arr.sort(function (a, b) { const da = (a.x - tx) * (a.x - tx) + (a.z - tz) * (a.z - tz); const db = (b.x - tx) * (b.x - tx) + (b.z - tz) * (b.z - tz); return da - db; });
      const k = Math.min(n, arr.length);
      for (let i = 0; i < k; i++) {
        const A = arr[i], p = pls[i];
        p.position.set(A.x, Math.max(0.35, A.y), A.z);
        p.color.set(A.color);
        p.distance = A.dist;
        p.intensity = A.intensity * night * 6.2 * (0.94 + 0.06 * Math.sin(t * 5 + i));
      }
    }

    // ---- overlay ----
    function pill(text, x, y, opts) {
      opts = opts || {};
      const size = opts.size || 10.5;
      octx.font = 'bold ' + size + 'px Pretendard, sans-serif';
      const tw = octx.measureText(text).width + (opts.pad === undefined ? 12 : opts.pad);
      const hh = size + 7;
      const px = x - tw / 2, py = y - hh / 2;
      octx.fillStyle = opts.bg || 'rgba(255,253,247,0.94)';
      octx.beginPath();
      if (octx.roundRect) octx.roundRect(px, py, tw, hh, hh / 2); else octx.rect(px, py, tw, hh);
      octx.fill();
      if (opts.border) { octx.strokeStyle = opts.border; octx.lineWidth = 1.2; octx.stroke(); }
      octx.fillStyle = opts.fg || '#3a2a20';
      octx.textAlign = 'center'; octx.textBaseline = 'middle';
      octx.fillText(text, x, y + 0.5);
      return tw;
    }
    function drawOverlay(t, dt) {
      octx.clearRect(0, 0, W, H);
      const showGrid = (mode === 'build' || mode === 'zone') && cam.dist < 36;
      if (showGrid) {
        octx.strokeStyle = (mode === 'build' || mode === 'zone') ? 'rgba(70,52,34,0.17)' : 'rgba(70,52,34,0.08)';
        octx.lineWidth = 1;
        octx.beginPath();
        for (let x = 0; x <= G.cols; x++) {
          const p1 = projectPoint(x, 0.01, 0), p2 = projectPoint(x, 0.01, G.rows);
          if (p1 && p2) { octx.moveTo(p1.x, p1.y); octx.lineTo(p2.x, p2.y); }
        }
        for (let y = 0; y <= G.rows; y++) {
          const p1 = projectPoint(0, 0.01, y), p2 = projectPoint(G.cols, 0.01, y);
          if (p1 && p2) { octx.moveTo(p1.x, p1.y); octx.lineTo(p2.x, p2.y); }
        }
        octx.stroke();
      }
      // zones
      const measureW = function (text, size, pad) { octx.font = 'bold ' + (size || 10.5) + 'px Pretendard, sans-serif'; return octx.measureText(text).width + (pad === undefined ? 12 : pad); };
      for (let i = 0; i < G.zones.length; i++) {
        const z = G.zones[i]; const zt = ZONE_TYPES[z.type];
        const p = projectPoint(z.x1 + 0.12, 0.08, z.y1 + 0.12);
        if (!p) continue;
        const label = zt.emoji + ' ' + z.name + (z.type === 'room' && z.status === 'valid' ? ' ' + '★'.repeat(z.grade) : '');
        const isSel = selected && selected.kind === 'zone' && selected.id === z.id;
        const lw = measureW(label, 10.5, 12);
        pill(label, p.x + 2 + lw / 2, p.y - 2, { bg: z.status === 'valid' ? 'rgba(255,253,247,0.93)' : 'rgba(255,240,236,0.95)', border: isSel ? '#e86b58' : (z.status === 'valid' ? zt.color : '#c94c38'), fg: '#3a2a20', size: 10.5 });
        if (z.status !== 'valid') {
          const txt = '⚠ ' + z.reasonCodes.map(function (r) { return REASON_LABEL[r]; }).join(' · ');
          const tw2 = measureW(txt, 9.5, 12);
          pill(txt, p.x + 2 + tw2 / 2, p.y + 16, { bg: '#c94c38', fg: '#fff', size: 9.5 });
        }
      }
      // entry label
      const pe = projectPoint(G.entry.x + 0.5, 1.42, G.entry.y + 0.5);
      if (pe) pill('입구', pe.x, pe.y, { bg: 'rgba(232,107,88,0.92)', fg: '#fff', size: 10 });
      // item badges
      const blocked = {};
      for (let j = 0; j < G.jobs.length; j++) if (G.jobs[j].state === 'blocked') blocked[G.jobs[j].targetUid] = 1;
      instRecs.forEach(function (rec, uid) {
        const inst = instByUid(uid); if (!inst) return;
        const sz = instSize(inst);
        const topY = Math.min(1.5, Math.max(0.55, rec.model.maxY + 0.16));
        const p = projectPoint(inst.x + sz.w / 2, topY, inst.y + sz.h / 2);
        if (!p) return;
        if (inst.state === 'pending_build') pill('📐', p.x, p.y - 4, { pad: 8, size: 11, border: 'rgba(61,127,208,0.6)' });
        else if (inst.state === 'building') {
          pill('🚧', p.x, p.y - 6, { pad: 8, size: 11, border: 'rgba(61,127,208,0.6)' });
          const bw = 42, pr = rec.buildProgress || 0;
          octx.fillStyle = 'rgba(255,255,255,0.88)'; octx.beginPath(); octx.roundRect(p.x - bw / 2, p.y + 4, bw, 7, 3.5); octx.fill();
          octx.fillStyle = '#3d7fd0'; octx.beginPath(); octx.roundRect(p.x - bw / 2 + 1, p.y + 5, (bw - 2) * pr, 5, 2.5); octx.fill();
        } else if (inst.state === 'dirty') pill('🧹', p.x, p.y - 4, { pad: 8, size: 11, bg: 'rgba(255,246,225,0.96)', border: '#c98a2a' });
        else if (inst.state === 'broken') pill('🔧', p.x, p.y - 4, { pad: 8, size: 11, bg: 'rgba(255,236,232,0.96)', border: '#c94c38' });
        if (blocked[uid]) pill('🚫 막힘', p.x, p.y + 14, { bg: '#c94c38', fg: '#fff', size: 9 });
        if (selected && selected.kind === 'inst' && selected.id === uid) {
          pill(rec.def.name, p.x, p.y - 24, { border: '#e86b58', size: 10 });
        }
      });
      // guests: bubbles + selection ring
      for (let i = 0; i < G.guests.length; i++) {
        const g = G.guests[i];
        const p = projectPoint(g.x + 0.5, 0.98, g.y + 0.5);
        if (!p) continue;
        if (g.bubbleT > 0 && g.bubble) {
          const txt = g.bubble;
          pill(txt, p.x, p.y - 8, { bg: 'rgba(255,255,255,0.96)', border: g.kind.isCritic ? '#8865d6' : 'rgba(232,107,88,0.55)', size: 10 });
        }
        if (selected && selected.kind === 'guest' && selected.id === g.id) {
          const gp = projectPoint(g.x + 0.5, 0.02, g.y + 0.5), gr = projectPoint(g.x + 0.5 + 0.32, 0.02, g.y + 0.5);
          if (gp && gr) {
            const rx = Math.abs(gr.x - gp.x) * 1.15, ry = Math.max(4, rx * 0.42);
            octx.strokeStyle = '#e86b58'; octx.lineWidth = 2.4;
            octx.beginPath(); octx.ellipse(gp.x, gp.y, rx, ry, 0, 0, Math.PI * 2); octx.stroke();
          }
        }
      }
      // staff name tags + bubbles
      for (let i = 0; i < G.staff.length; i++) {
        const s = G.staff[i];
        const pf = projectPoint(s.x + 0.5, 0.02, s.y + 0.5);
        if (pf) pill(s.name, pf.x, pf.y + 14, { bg: 'rgba(255,253,247,0.86)', fg: '#4a3a2e', size: 9, pad: 10 });
        if (s.bubble && s.bubbleT > 0) {
          const p = projectPoint(s.x + 0.5, 1.0, s.y + 0.5);
          if (p) pill(s.bubble, p.x, p.y - 8, { bg: 'rgba(235,250,246,0.96)', border: 'rgba(47,158,127,0.5)', fg: '#1f5a4a', size: 9.5 });
        }
        if (selected && selected.kind === 'staff' && selected.id === s.id) {
          const gp = projectPoint(s.x + 0.5, 0.02, s.y + 0.5), gr = projectPoint(s.x + 0.5 + 0.34, 0.02, s.y + 0.5);
          if (gp && gr) {
            const rx = Math.abs(gr.x - gp.x) * 1.15, ry = Math.max(4, rx * 0.42);
            octx.strokeStyle = '#e86b58'; octx.lineWidth = 2.4;
            octx.beginPath(); octx.ellipse(gp.x, gp.y, rx, ry, 0, 0, Math.PI * 2); octx.stroke();
          }
        }
      }
      // zone drag preview size label
      if (dragStartTile && dragCurTile && tool.indexOf('zone:') === 0) {
        const x1 = Math.min(dragStartTile.x, dragCurTile.x), y1 = Math.min(dragStartTile.y, dragCurTile.y);
        const x2 = Math.max(dragStartTile.x, dragCurTile.x), y2 = Math.max(dragStartTile.y, dragCurTile.y);
        const p = projectPoint(x1 + 0.5, 0.6, y1 + 0.5);
        if (p) pill((x2 - x1 + 1) + '×' + (y2 - y1 + 1) + ' · ' + ((x2 - x1 + 1) * (y2 - y1 + 1)) + '칸', p.x, p.y - 10, { bg: 'rgba(58,42,32,0.86)', fg: '#fff', size: 10 });
      }
      // floating texts from core (px in legacy 2D space → tiles)
      for (let i = 0; i < floats.length; i++) {
        const f = floats[i];
        const p = projectPoint(f.x / TILE, 0.8, f.y / TILE);
        if (!p) continue;
        octx.globalAlpha = Math.max(0, Math.min(1, f.life));
        octx.font = 'bold 13px Pretendard, sans-serif';
        octx.textAlign = 'center'; octx.textBaseline = 'alphabetic';
        octx.lineWidth = 3; octx.strokeStyle = 'rgba(255,255,255,0.94)';
        octx.strokeText(f.text, p.x, p.y);
        octx.fillStyle = f.color || '#d9931c';
        octx.fillText(f.text, p.x, p.y);
        octx.globalAlpha = 1;
      }
      // bursts
      for (let i = bursts.length - 1; i >= 0; i--) {
        const b = bursts[i];
        b.life -= dt; if (b.life <= 0) { bursts.splice(i, 1); continue; }
        b.x += b.vx * dt; b.y += b.vy * dt; b.vy += 70 * dt;
        octx.globalAlpha = Math.max(0, Math.min(1, b.life * 1.6));
        octx.font = 'bold ' + b.size + 'px Pretendard, sans-serif';
        octx.textAlign = 'center'; octx.textBaseline = 'middle';
        octx.fillText(b.text, b.x, b.y);
        octx.globalAlpha = 1;
      }
      // selection box for items
      if (selected && selected.kind === 'inst') {
        const inst = instByUid(selected.id);
        if (inst) {
          const rec = instRecs.get(inst.uid);
          const sz = instSize(inst);
          const hh = Math.max(0.45, rec ? Math.min(1.7, rec.model.maxY + 0.08) : 0.6);
          selLine.visible = true;
          selLine.position.set(inst.x + sz.w / 2, hh / 2, inst.y + sz.h / 2);
          selLine.scale.set(sz.w + 0.1, hh, sz.h + 0.1);
        } else selLine.visible = false;
      } else selLine.visible = false;
      // selected zone corners
      if (selected && selected.kind === 'zone') {
        const z = zoneById(selected.id);
        if (z) {
          const pts = [[z.x1, z.y1], [z.x2 + 1, z.y1], [z.x2 + 1, z.y2 + 1], [z.x1, z.y2 + 1]];
          octx.strokeStyle = 'rgba(255,255,255,0.95)'; octx.lineWidth = 2; octx.setLineDash([5, 4]);
          octx.beginPath();
          let started = false;
          for (let i = 0; i < 4; i++) { const p = projectPoint(pts[i][0], 0.12, pts[i][1]); if (p) { if (!started) { octx.moveTo(p.x, p.y); started = true; } else octx.lineTo(p.x, p.y); } }
          octx.closePath(); octx.stroke(); octx.setLineDash([]);
        }
      }
      // M2.2 · focus ring (alert chip jump): pulsing ring around the problem tile, fades after ~4s
      if (focusFx) {
        const age = t - focusFx.born;
        if (age < -1 || age > 4.4) focusFx = null;
        else {
          const fade = age < 0.2 ? Math.max(0, age / 0.2) : (age > 3.6 ? Math.max(0, 1 - (age - 3.6) / 0.8) : 1);
          const R = focusFx.r * (1 + 0.08 * Math.sin(t * 6.5));
          const N = 28;
          octx.beginPath();
          let st = false;
          for (let i = 0; i <= N; i++) {
            const a = (i / N) * Math.PI * 2;
            const p = projectPoint(focusFx.x + Math.cos(a) * R, 0.08, focusFx.z + Math.sin(a) * R);
            if (p) { if (!st) { octx.moveTo(p.x, p.y); st = true; } else octx.lineTo(p.x, p.y); }
          }
          if (st) {
            octx.closePath();
            octx.fillStyle = 'rgba(232,107,88,' + (0.13 * fade) + ')';
            octx.fill();
            octx.strokeStyle = 'rgba(232,107,88,' + (0.95 * fade) + ')';
            octx.lineWidth = 3;
            octx.stroke();
          }
        }
      }
    }

    // ---- main render ----
    let hourOverride = -1;
    let lastHour = 0;
    let lastCash = null, lastGuestsN = 0, lastGoalDone = 0, lastCoinAt = 0, lastRevN = 0;
    let perfAcc = 0, perfN = 0, perfTier = 0, lastFps = 0, slowStreak = 0;
    function render(dt) {
      if (!dt || dt <= 0) dt = 0.016;
      if (contextLost) return;
      // Android WebView can report 0 / stale viewport size on the first frames → re-measure
      const cwNow = viewport.clientWidth || 0, chNow = viewport.clientHeight || 0;
      if (cwNow > 0 && chNow > 0 && (cwNow !== W || chNow !== H)) resize();
      const t = performance.now() / 1000;
      const frac = (G.gameTime % DAY_SECONDS) / DAY_SECONDS;
      // M2.1: visual morning offset — a new game opens at ~08:30 warm daylight (sim clock untouched)
      const hour = hourOverride >= 0 ? hourOverride : ((frac * 24) + H3_START_HOUR) % 24;
      lastHour = hour;
      const night = applyLighting(hour);
      updateCamera(dt);
      // M2.2 (Muse #298 item 4, light touch): zoomed-in views gently lower the slim walls/door frames
      // so the rooms behind them stay readable; the wide overview keeps the full-height silhouette.
      const wallTargetY = cam.dist < 15 ? 0.7 : 1;
      wallScaleY += (wallTargetY - wallScaleY) * Math.min(1, dt * 6);
      if (Math.abs(wallScaleY - wallScaleApplied) > 0.004 || (wallScaleY === 1 && wallScaleApplied !== 1)) {
        for (let i = 0; i < wallNodes.length; i++) wallNodes[i].scale.y = wallScaleY;
        wallScaleApplied = wallScaleY;
      }

      // world signature check
      if (G !== lastG || G.cols + 'x' + G.rows !== lastTileSig.split('|')[0]) { lastG = G; lastTileSig = ''; lastZoneSig = ''; instRecs.forEach(function (r) { instGroup.remove(r.g); }); instRecs.clear(); charRecs.forEach(function (r) { charGroup.remove(r.g); }); charRecs.clear(); centerCamera(); cam.tx = cam.gx; cam.tz = cam.gz; lastRevN = G.reviews.length; }
      const ts = computeTileSig();
      const nowMs = performance.now();
      if (ts !== lastTileSig) { lastTileSig = ts; pendingGround = true; sigAt = nowMs; }
      if (pendingGround && nowMs - sigAt > 70) rebuildGround();
      const zs = computeZoneSig();
      if (zs !== lastZoneSig) { lastZoneSig = zs; rebuildZones(); }

      syncInstances(dt, t);
      syncChars(dt, t);
      updatePreviews();
      updateDoors(dt);

      // water shimmer
      if (H3TEX.water) {
        H3TEX.water.map.offset.x = (H3TEX.water.map.offset.x + dt * 0.018) % 1;
        H3TEX.water.map.offset.y = (H3TEX.water.map.offset.y + dt * 0.011) % 1;
        if (H3TEX.water.bumpMap) { H3TEX.water.bumpMap.offset.x = H3TEX.water.map.offset.x; H3TEX.water.bumpMap.offset.y = H3TEX.water.map.offset.y; }
      }
      // flame flicker on shared flame material
      const flame = h3Mat('flame');
      flame.emissiveIntensity = (0.45 + night * 1.55) * (1.25 + 0.22 * Math.sin(t * 13) + 0.1 * Math.sin(t * 29));
      updatePointLights(night, t);
      // clouds drift
      for (let i = 0; i < cloudRecs.length; i++) {
        const c = cloudRecs[i];
        c.g.position.x += c.vx * dt;
        if (c.g.position.x > G.cols + 26) c.g.position.x = -22;
        c.g.position.y = c.baseY + Math.sin(t * 0.25 + c.ph) * 0.35;
      }
      // fireflies
      if (!fireflies) {
        const n = 46; const pos = new Float32Array(n * 3);
        for (let i = 0; i < n; i++) { pos[i * 3] = (Math.random() - 0.5) * 40; pos[i * 3 + 1] = 0.3 + Math.random() * 1.6; pos[i * 3 + 2] = (Math.random() - 0.5) * 34; }
        const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
        fireflies = new THREE.Points(g, fireflyMat); fireflies.frustumCulled = false; scene.add(fireflies);
      }
      fireflies.position.set(cam.tx, 0, cam.tz);
      if (fireflyMat.opacity > 0.01) fireflies.rotation.y = t * 0.02;

      // sound hooks
      if (lastCash === null) { lastCash = G.cash; }
      if (G.cash < lastCash - 0.5 && t - lastCoinAt > 0.25) { lastCoinAt = t; if (typeof AudioFX !== 'undefined') AudioFX.play('place'); }
      lastCash = G.cash;
      if (G.guests.length > lastGuestsN && typeof AudioFX !== 'undefined') AudioFX.play('ding');
      lastGuestsN = G.guests.length;
      if (G.goals.completed > lastGoalDone) { lastGoalDone = G.goals.completed; }
      if (G.reviews.length > lastRevN) {
        lastRevN = G.reviews.length;
        const rv = G.reviews[G.reviews.length - 1];
        const zz = rv && rv.zoneId ? zoneById(rv.zoneId) : null;
        if (zz) spawnBurst((zz.x1 + zz.x2 + 1) / 2, 0.95, (zz.y1 + zz.y2 + 1) / 2, rv.stars >= 4 ? '💛' : '✨', 5);
      }

      renderer.render(scene, camera);
      drawOverlay(t, dt);

      // adaptive quality (GPT #295 mobile WebView contract: p95 budget 20ms → step pixelRatio down)
      perfAcc += dt; perfN++;
      if (perfN >= 90) {
        const avg = perfAcc / perfN; perfAcc = 0; perfN = 0;
        lastFps = avg > 0 ? 1 / avg : 0;
        if (avg * 1000 > H3_PERF.slowFrameMs) slowStreak++; else slowStreak = 0;
        if (slowStreak >= H3_PERF.slowStreakWindows && perfTier < 2) {
          slowStreak = 0; perfTier++;
          const nd = perfTier === 1 ? Math.min(curDpr, H3_PERF.mediumPixelRatio) : 1;
          if (nd < curDpr) { curDpr = nd; renderer.setPixelRatio(curDpr); renderer.setSize(W, H, false); }
        }
      }
    }

    // ---- gestures ----
    const ptrs = new Map();
    let drag = null, pinch = null;
    function ignorePointerTarget(e) {
      // M2.1: taps/drags that start on HUD controls inside the viewport (camera buttons, alert strip,
      // inspector, guide pill) must not also orbit the camera or select a tile under the button.
      const t = e && e.target;
      if (!t || t === viewport || t === glCanvas || t === owCanvas || t === canvas) return false;
      try { if (t.closest) return !!t.closest('button, .inspect-panel, .alert-strip, .guide-pill, .toast, .ha3d-diag'); } catch (er) {}
      return false;
    }
    function localXY(e) { const r = viewport.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; }
    function pointerDown(e) {
      if (ignorePointerTarget(e)) return;
      const p = localXY(e);
      ptrs.set(e.pointerId, { x: p.x, y: p.y, id: e.pointerId });
      try { if (viewport.setPointerCapture) viewport.setPointerCapture(e.pointerId); } catch (er) {}
      if (ptrs.size === 2) {
        const arr = Array.from(ptrs.values());
        const mx = (arr[0].x + arr[1].x) / 2, my = (arr[0].y + arr[1].y) / 2;
        pinch = { d: Math.max(24, Math.hypot(arr[0].x - arr[1].x, arr[0].y - arr[1].y)), distT: cam.distT, ground: groundAt(mx, my) };
        drag = null; dragStartTile = null; dragCurTile = null;
        return;
      }
      if (ptrs.size > 2) return;
      hoverTile = screenToTile(p.x, p.y);
      lastPaintKey = '';
      drag = { sx: p.x, sy: p.y, lx: p.x, ly: p.y, dist: 0, moved: false, action: 'none', startTile: hoverTile };
      if (tool === 'pan') drag.action = 'orbit';
      else if (isPaintTool()) { drag.action = 'paint'; lastPaintKey = ''; if (hoverTile) paintAt(hoverTile.x, hoverTile.y); }
      else if (tool.indexOf('zone:') === 0 || tool === 'zoneerase') { drag.action = 'zone'; dragStartTile = hoverTile; dragCurTile = hoverTile; }
      else if (tool.indexOf('item:') === 0) drag.action = 'place';
    }
    function pointerMove(e) {
      const p = localXY(e);
      const cur = ptrs.get(e.pointerId);
      if (!cur) {
        if (e.pointerType === 'mouse') hoverTile = screenToTile(p.x, p.y);
        return;
      }
      const dx = p.x - cur.x, dy = p.y - cur.y;
      cur.x = p.x; cur.y = p.y;
      if (ptrs.size === 2 && pinch) {
        const arr = Array.from(ptrs.values());
        const d = Math.max(1, Math.hypot(arr[0].x - arr[1].x, arr[0].y - arr[1].y));
        cam.distT = clamp(pinch.distT * (pinch.d / d), 8, 48);
        cam.dist += (cam.distT - cam.dist) * 0.5;
        const mx = (arr[0].x + arr[1].x) / 2, my = (arr[0].y + arr[1].y) / 2;
        const gnow = groundAt(mx, my);
        if (gnow && pinch.ground) {
          cam.gx = clamp(cam.gx + (pinch.ground.x - gnow.x), -2, G.cols + 2);
          cam.gz = clamp(cam.gz + (pinch.ground.z - gnow.z), -2, G.rows + 2);
          cam.tx = cam.gx; cam.tz = cam.gz;
        }
        return;
      }
      if (!drag) return;
      drag.dist += Math.hypot(dx, dy);
      if (drag.dist > 7) drag.moved = true;
      hoverTile = screenToTile(p.x, p.y);
      if (drag.action === 'orbit') {
        cam.azT -= dx * 0.0065;
        cam.elT = clamp(cam.elT - dy * 0.0055, 0.5, 1.36);
      } else if (drag.action === 'paint') {
        if (hoverTile) paintAt(hoverTile.x, hoverTile.y);
      } else if (drag.action === 'zone') {
        if (hoverTile) dragCurTile = hoverTile;
      } else if (drag.action === 'place') {
        // ghost follows finger
      }
    }
    function tapSelect3D(sx, sy) {
      let hit = null, best = 30;
      for (let i = 0; i < G.guests.length; i++) {
        const g = G.guests[i];
        const p = projectPoint(g.x + 0.5, 0.4, g.y + 0.5);
        if (p) { const d = Math.hypot(p.x - sx, p.y - sy); if (d < best) { best = d; hit = { kind: 'guest', id: g.id }; } }
      }
      for (let i = 0; i < G.staff.length; i++) {
        const s = G.staff[i];
        const p = projectPoint(s.x + 0.5, 0.48, s.y + 0.5);
        if (p) { const d = Math.hypot(p.x - sx, p.y - sy); if (d < best) { best = d; hit = { kind: 'staff', id: s.id }; } }
      }
      const tt = screenToTile(sx, sy);
      if (!hit && tt) {
        const inst = itemAt(tt.x, tt.y);
        const z = zoneAt(tt.x, tt.y);
        if (inst) hit = { kind: 'inst', id: inst.uid };
        else if (z) hit = { kind: 'zone', id: z.id };
      }
      selected = hit;
      if (selected && !inspectorOpen) { inspectorOpen = true; inspectPanel.classList.add('show'); }
      updateInspector();
      if (typeof AudioFX !== 'undefined') AudioFX.play('tap');
    }
    function pointerUp(e) {
      const p = localXY(e);
      ptrs.delete(e.pointerId);
      if (ptrs.size < 2) pinch = null;
      if (!drag) return;
      const d = drag; drag = null;
      const tt = screenToTile(p.x, p.y);
      if (d.action === 'orbit' && !d.moved) { tapSelect3D(p.x, p.y); }
      else if (d.action === 'zone') {
        if (tool.indexOf('zone:') === 0 && dragStartTile && tt) {
          const z = paintZone(tool.slice(5), dragStartTile.x, dragStartTile.y, tt.x, tt.y);
          if (z) showToast('🟩 ' + z.name + ' 구역 지정');
          renderStrip();
        } else if (tool === 'zoneerase' && !d.moved && tt) {
          const z = zoneAt(tt.x, tt.y);
          if (z) { eraseZone(z.id); showToast('🧽 ' + z.name + ' 구역 삭제'); selected = null; }
        }
        dragStartTile = null; dragCurTile = null;
      } else if (d.action === 'place' && tt) {
        const inst = tryPlaceItem(tool.slice(5), tt.x, tt.y, itemRot);
        if (inst) addFloat((tt.x + 0.5) * TILE, tt.y * TILE, '📐 주문!', '#3d7fd0');
      }
      hoverTile = tt;
      updateHud();
    }
    function pointerCancel(e) { ptrs.delete(e.pointerId); if (ptrs.size < 2) pinch = null; drag = null; dragStartTile = null; dragCurTile = null; }
    function pointerLeave(e) { if (e && e.pointerType === 'mouse' && !ptrs.size) hoverTile = null; }
    function wheel(e) { if (e && e.preventDefault) e.preventDefault(); cam.distT = clamp(cam.distT * Math.exp((e.deltaY || 0) * 0.0012), 8, 48); }

    resize();
    centerCamera();
    cam.tx = cam.gx; cam.tz = cam.gz; cam.az = cam.azT; cam.el = cam.elT; cam.dist = cam.distT;

    return {
      is3D: true,
      resize: resize, centerCamera: centerCamera, centerOnTile: centerOnTile, focusTile: focusTile, screenToTile: screenToTile,
      zoomStep: zoomStep, rotateCam: rotateCam, project: projectPoint,
      pointerDown: pointerDown, pointerMove: pointerMove, pointerUp: pointerUp, pointerCancel: pointerCancel, pointerLeave: pointerLeave, wheel: wheel,
      render: render,
      setHourOverride: function (h) { hourOverride = h; },
      buildAllModels: function () {
        const out = { ok: 0, fail: [], tris: 0, maxTris: 0, maxId: '' };
        for (let i = 0; i < CATALOG.length; i++) {
          try {
            const m = h3GetModel(CATALOG[i].id);
            let t = 0;
            for (let k = 0; k < m.buckets.length; k++) t += m.buckets[k].geometry.attributes.position.count / 3;
            out.ok++; out.tris += t; if (t > out.maxTris) { out.maxTris = t; out.maxId = CATALOG[i].id; }
          } catch (e) { out.fail.push(CATALOG[i].id + ': ' + (e && e.message)); }
        }
        return out;
      },
      modelInfo: function (id) {
        const m = h3GetModel(id);
        if (!m) return null;
        const mats = {};
        for (let i = 0; i < m.buckets.length; i++) mats[m.buckets[i].matKey] = m.buckets[i].geometry.attributes.position.count;
        return { mats: mats, maxY: m.maxY, w: m.w, h: m.h };
      },
      debug: function () {
        return { mode: '3d', build: 'M2.2', gl: h3GlKind, three: (typeof THREE !== 'undefined' && THREE.REVISION) ? String(THREE.REVISION) : '', calls: renderer.info.render.calls, tris: renderer.info.render.triangles, geos: renderer.info.memory.geometries, tex: renderer.info.memory.textures, dist: cam.dist, az: cam.az, el: cam.el, tx: cam.tx, tz: cam.tz, models: Object.keys(H3_MODEL_CACHE).length, insts: instRecs.size, chars: charRecs.size, pixelRatio: curDpr, fps: Math.round(lastFps), shadowMap: shadowSize, contextLost: contextLost, viewW: W, viewH: H, hour: Math.round(lastHour * 100) / 100, initError: H3_LAST_ERR || '' };
      }
    };
  }
