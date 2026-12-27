if (!HEADLESS) {
  if (typeof CanvasRenderingContext2D !== 'undefined' && !CanvasRenderingContext2D.prototype.roundRect) {
    CanvasRenderingContext2D.prototype.roundRect = function (x, y, w, h, r) {
      let rad = (typeof r === 'number') ? r : ((r && r[0]) || 0);
      rad = Math.min(rad, w / 2, h / 2);
      this.moveTo(x + rad, y);
      this.arcTo(x + w, y, x + w, y + h, rad);
      this.arcTo(x + w, y + h, x, y + h, rad);
      this.arcTo(x, y + h, x, y, rad);
      this.arcTo(x, y, x + w, y, rad);
      this.closePath();
      return this;
    };
  }

  const canvas = document.getElementById('mapCanvas');
  const ctx = canvas.getContext('2d');
  const viewport = document.getElementById('viewport');
  const modalBg = document.getElementById('modalBg');
  const modalTitle = document.getElementById('modalTitle');
  const modalBody = document.getElementById('modalBody');
  const inspectPanel = document.getElementById('inspectPanel');
  const inspectBody = document.getElementById('inspectBody');

  let mode = 'build';
  let tool = 'pan';
  let speed = 1;
  let hoverTile = null;
  let selected = null;
  let itemFilter = 'all';
  let itemRot = 0;
  let inspectorOpen = false;
  let dragStartTile = null, dragCurTile = null;
  let lastPaintKey = '';
  let pointers = new Map();
  let panLast = null, downScreen = null, movedDist = 0;
  let pinchStart = null;
  let lastGoalShown = -1;
  let panOverride = false;
  let camVX = 0, camVY = 0;
  let gestureWasPinch = false;
  let paintStarted = false;
  let lastMoveAt = 0;
  let curLight = { hour: 12, r: 255, g: 250, b: 236, a: 0.02, glow: 0, night: 0 };
  let frameLights = [];
  let overlayDraws = [];
  let frameNow = 0;

  const MUTE_KEY = 'ha_m1_mute';
  const GUIDE_KEY = 'ha_m1_guide';
  const ART_SCALE = 2;
  const ART_PAD_TOP = 24;
  const ART_PAD_SIDE = 6;
  const ART_PAD_BOTTOM = 8;

  /* ------------------------------------------------------------------
   * 11-A. 색 · 캔버스 유틸
   * ------------------------------------------------------------------ */
  function hexA(hex, a) {
    if (!hex || hex[0] !== '#') return hex;
    const n = parseInt(hex.slice(1), 16);
    return 'rgba(' + ((n >> 16) & 255) + ',' + ((n >> 8) & 255) + ',' + (n & 255) + ',' + a + ')';
  }
  function hexRgb(hex) {
    if (!hex || hex[0] !== '#') return [200, 200, 200];
    const n = parseInt(hex.slice(1), 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  }
  function tint(hex, amt) {
    const p = hexRgb(hex);
    return 'rgb(' + clamp(p[0] + amt, 0, 255) + ',' + clamp(p[1] + amt, 0, 255) + ',' + clamp(p[2] + amt, 0, 255) + ')';
  }
  function mixHex(h1, h2, t) {
    const a = hexRgb(h1), b = hexRgb(h2);
    return 'rgb(' + Math.round(a[0] + (b[0] - a[0]) * t) + ',' + Math.round(a[1] + (b[1] - a[1]) * t) + ',' + Math.round(a[2] + (b[2] - a[2]) * t) + ')';
  }
  function lg(c, x0, y0, x1, y1, stops) {
    const g = c.createLinearGradient(x0, y0, x1, y1);
    for (let i = 0; i < stops.length; i++) g.addColorStop(stops[i][0], stops[i][1]);
    return g;
  }
  function rg(c, cx, cy, r0, r1, stops) {
    const g = c.createRadialGradient(cx, cy, r0, cx, cy, r1);
    for (let i = 0; i < stops.length; i++) g.addColorStop(stops[i][0], stops[i][1]);
    return g;
  }
  function rr(c, x, y, w, h, r) { c.beginPath(); c.roundRect(x, y, w, h, r); }
  function fillRR(c, x, y, w, h, r, fill) { c.beginPath(); c.roundRect(x, y, w, h, r); c.fillStyle = fill; c.fill(); }
  function strokeRR(c, x, y, w, h, r, stroke, lw) { c.beginPath(); c.roundRect(x, y, w, h, r); c.strokeStyle = stroke; c.lineWidth = lw || 1; c.stroke(); }
  function ell(c, cx, cy, rx, ry, fill) { c.beginPath(); c.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2); c.fillStyle = fill; c.fill(); }
  function ellStroke(c, cx, cy, rx, ry, stroke, lw) { c.beginPath(); c.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2); c.strokeStyle = stroke; c.lineWidth = lw || 1; c.stroke(); }
  function circ(c, cx, cy, r, fill) { c.beginPath(); c.arc(cx, cy, r, 0, Math.PI * 2); c.fillStyle = fill; c.fill(); }
  function starPath(c, cx, cy, ro, ri, n) {
    c.beginPath();
    for (let i = 0; i < n * 2; i++) {
      const r = i % 2 === 0 ? ro : ri;
      const a = (Math.PI / n) * i - Math.PI / 2;
      if (i === 0) c.moveTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r);
      else c.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r);
    }
    c.closePath();
  }
  function rrectPath(c, x, y, w, h, r) { c.beginPath(); c.roundRect(x, y, w, h, r); }
  function line(c, x0, y0, x1, y1, stroke, lw) { c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.strokeStyle = stroke; c.lineWidth = lw || 1; c.stroke(); }

  // UI 전용 난수 (시뮬레이션 RNG와 분리)
  let fxSeed = 20261225;
  function frand(a, b) {
    fxSeed = (fxSeed * 1664525 + 1013904223) >>> 0;
    return a + (fxSeed / 4294967296) * (b - a);
  }
  function fpick(arr) { return arr[Math.floor(frand(0, arr.length - 0.0001))]; }

  function mkCanvas(w, h) {
    try {
      if (typeof document !== 'undefined' && typeof document.createElement === 'function') {
        const cv = document.createElement('canvas');
        cv.width = Math.max(1, Math.round(w));
        cv.height = Math.max(1, Math.round(h));
        return cv;
      }
    } catch (e) {}
    return null;
  }

  /* ------------------------------------------------------------------
   * 11-B. 절차적 바닥 텍스처 (오프스크린 캔버스 사전 bake + 패턴 캐시)
   * ------------------------------------------------------------------ */
  const TEX_SIZE = TILE * 4; // 192px = 4x4 타일 반복
  const TEX = {};

  function bakeFloorTexture(kind) {
    const cv = mkCanvas(TEX_SIZE, TEX_SIZE);
    if (!cv || !cv.getContext) return null;
    let c = null;
    try { c = cv.getContext('2d'); } catch (e) { return null; }
    if (!c) return null;
    c.save();
    try { PAINT_TEX[kind](c); } catch (e) {}
    c.restore();
    return cv;
  }

  const PAINT_TEX = {
    wood: function (c) {
      const S = TEX_SIZE;
      c.fillStyle = '#ddb98a'; c.fillRect(0, 0, S, S);
      const plankH = 12;
      const rows = S / plankH;
      let seed = 11;
      const prand = function () { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
      const tones = ['#e3c194', '#d9b585', '#e7c79d', '#d3ad7c', '#dfbc8f'];
      for (let r = 0; r < rows; r++) {
        const y = r * plankH;
        const offset = Math.floor(prand() * S);
        let x = 0;
        while (x < S) {
          const len = 48 + Math.floor(prand() * 56);
          const col = tones[Math.floor(prand() * tones.length)];
          c.fillStyle = col; c.fillRect(x, y, len, plankH);
          // 결 방향 그라인딩
          for (let k = 0; k < 3; k++) {
            const gy = y + 2.5 + prand() * (plankH - 5);
            c.strokeStyle = 'rgba(120, 80, 40, ' + (0.08 + prand() * 0.1) + ')';
            c.lineWidth = 0.7;
            c.beginPath(); c.moveTo(x + 2, gy);
            c.quadraticCurveTo(x + len / 2, gy + (prand() * 2 - 1), x + len - 2, gy + (prand() * 1.5 - 0.75)); c.stroke();
          }
          // plank 좌우 이음
          c.fillStyle = 'rgba(112, 76, 42, 0.38)'; c.fillRect(x, y, 1, plankH);
          // highlight
          c.fillStyle = 'rgba(255, 240, 214, 0.30)'; c.fillRect(x + 1, y, len - 1, 1);
          x += len;
        }
        // plank 가로 이음
        c.fillStyle = 'rgba(108, 72, 38, 0.42)'; c.fillRect(0, y + plankH - 1, S, 1.1);
        c.fillStyle = 'rgba(255, 238, 210, 0.26)'; c.fillRect(0, y, S, 0.9);
      }
    },
    carpet: function (c) {
      const S = TEX_SIZE;
      c.fillStyle = '#e2aab2'; c.fillRect(0, 0, S, S);
      let seed = 23;
      const prand = function () { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
      // 벨벳 광택 대각 그라디언트
      const sheen = lg(c, 0, 0, S, S, [[0, 'rgba(255,255,255,0.14)'], [0.35, 'rgba(255,255,255,0.02)'], [0.65, 'rgba(255,255,255,0.10)'], [1, 'rgba(255,255,255,0.0)']]);
      c.fillStyle = sheen; c.fillRect(0, 0, S, S);
      // 다이아몬드 위브
      c.strokeStyle = 'rgba(255,255,255,0.12)'; c.lineWidth = 1;
      for (let d = -S; d < S * 2; d += 12) {
        c.beginPath(); c.moveTo(d, 0); c.lineTo(d + S, S); c.stroke();
        c.beginPath(); c.moveTo(d + S, 0); c.lineTo(d, S); c.stroke();
      }
      c.strokeStyle = 'rgba(140,70,85,0.10)'; c.lineWidth = 1;
      for (let d = -S; d < S * 2; d += 12) {
        c.beginPath(); c.moveTo(d + 6, 0); c.lineTo(d + 6 + S, S); c.stroke();
      }
      // 보송보송한 터프
      for (let i = 0; i < 1600; i++) {
        const x = prand() * S, y = prand() * S;
        c.fillStyle = prand() > 0.5 ? 'rgba(255,240,244,0.22)' : 'rgba(150,80,95,0.16)';
        c.fillRect(x, y, 1.1, 1.1);
      }
    },
    marble: function (c) {
      const S = TEX_SIZE;
      c.fillStyle = '#f1eee7'; c.fillRect(0, 0, S, S);
      const g = lg(c, 0, 0, S, S, [[0, 'rgba(255,255,255,0.5)'], [0.45, 'rgba(230,226,216,0.25)'], [1, 'rgba(210,204,192,0.35)']]);
      c.fillStyle = g; c.fillRect(0, 0, S, S);
      let seed = 37;
      const prand = function () { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
      // 대리석 판 이음 (2x2 판)
      c.strokeStyle = 'rgba(165,155,140,0.35)'; c.lineWidth = 1;
      for (let i = 0; i <= 2; i++) {
        c.beginPath(); c.moveTo(i * 96 + 0.5, 0); c.lineTo(i * 96 + 0.5, S); c.stroke();
        c.beginPath(); c.moveTo(0, i * 96 + 0.5); c.lineTo(S, i * 96 + 0.5); c.stroke();
      }
      // 카라라 베인
      for (let v = 0; v < 16; v++) {
        let x = prand() * S, y = prand() * S;
        const gold = prand() > 0.72;
        c.strokeStyle = gold ? 'rgba(196,164,104,0.30)' : 'rgba(148,144,138,' + (0.22 + prand() * 0.22) + ')';
        c.lineWidth = gold ? 1 : (0.8 + prand() * 1.6);
        c.beginPath(); c.moveTo(x, y);
        const steps = 5 + Math.floor(prand() * 4);
        for (let s = 0; s < steps; s++) {
          const nx = x + (prand() - 0.35) * 34, ny = y + (prand() - 0.45) * 30;
          c.quadraticCurveTo(x + (prand() - 0.5) * 18, y + (prand() - 0.5) * 18, nx, ny);
          x = nx; y = ny;
        }
        c.stroke();
      }
      // 광택 스트릭
      c.fillStyle = 'rgba(255,255,255,0.22)';
      c.beginPath(); c.moveTo(20, 0); c.lineTo(78, 0); c.lineTo(18, S); c.lineTo(-40, S); c.closePath(); c.fill();
      c.fillStyle = 'rgba(255,255,255,0.12)';
      c.beginPath(); c.moveTo(120, 0); c.lineTo(142, 0); c.lineTo(82, S); c.lineTo(60, S); c.closePath(); c.fill();
    },
    spa: function (c) {
      const S = TEX_SIZE;
      c.fillStyle = '#aedddf'; c.fillRect(0, 0, S, S);
      let seed = 41;
      const prand = function () { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
      // 24px 슬레이트 타일 2x2 / 48px 타일
      for (let y = 0; y < S; y += 24) {
        for (let x = 0; x < S; x += 24) {
          const n = prand();
          c.fillStyle = n > 0.66 ? 'rgba(255,255,255,0.16)' : (n > 0.33 ? 'rgba(120,180,186,0.12)' : 'rgba(255,255,255,0.05)');
          c.fillRect(x + 1.5, y + 1.5, 21, 21);
          c.fillStyle = 'rgba(255,255,255,0.28)'; c.fillRect(x + 1.5, y + 1.5, 21, 1);
          c.fillStyle = 'rgba(80,140,148,0.28)'; c.fillRect(x + 1.5, y + 22, 21, 1);
        }
      }
      c.strokeStyle = 'rgba(96,158,166,0.55)'; c.lineWidth = 1.6;
      for (let i = 0; i <= S; i += 24) {
        c.beginPath(); c.moveTo(i, 0); c.lineTo(i, S); c.stroke();
        c.beginPath(); c.moveTo(0, i); c.lineTo(S, i); c.stroke();
      }
      // 물결 코스틱
      for (let i = 0; i < 14; i++) {
        const x = prand() * S, y = prand() * S, r = 8 + prand() * 20;
        c.strokeStyle = 'rgba(255,255,255,' + (0.20 + prand() * 0.20) + ')';
        c.lineWidth = 1.2;
        c.beginPath(); c.arc(x, y, r, prand() * 2, prand() * 2 + 1.8); c.stroke();
        c.beginPath(); c.arc(x + 4, y - 3, r * 0.62, prand() * 2, prand() * 2 + 1.4); c.stroke();
      }
      for (let i = 0; i < 30; i++) {
        c.fillStyle = 'rgba(255,255,255,0.35)';
        c.beginPath(); c.arc(prand() * S, prand() * S, 0.8 + prand() * 1.2, 0, Math.PI * 2); c.fill();
      }
    },
    grass: function (c) {
      const S = TEX_SIZE;
      c.fillStyle = '#a6cc86'; c.fillRect(0, 0, S, S);
      let seed = 53;
      const prand = function () { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
      for (let i = 0; i < 18; i++) {
        const x = prand() * S, y = prand() * S, r = 14 + prand() * 26;
        c.fillStyle = prand() > 0.5 ? 'rgba(190,222,158,0.22)' : 'rgba(130,172,104,0.20)';
        c.beginPath(); c.ellipse(x, y, r, r * 0.7, 0, 0, Math.PI * 2); c.fill();
      }
      const bladeCols = ['#8cba70', '#b9db9c', '#7eab64', '#c5e2ac', '#96c27c'];
      for (let i = 0; i < 1100; i++) {
        const x = prand() * S, y = prand() * S;
        const h = 2.2 + prand() * 3.4;
        c.strokeStyle = bladeCols[Math.floor(prand() * bladeCols.length)];
        c.lineWidth = 0.9; c.globalAlpha = 0.55 + prand() * 0.3;
        c.beginPath(); c.moveTo(x, y); c.lineTo(x + (prand() - 0.5) * 2.4, y - h); c.stroke();
      }
      c.globalAlpha = 1;
      // 데이지 꽃
      for (let i = 0; i < 16; i++) {
        const x = 8 + prand() * (S - 16), y = 8 + prand() * (S - 16);
        const r = 1.6 + prand() * 1.1;
        for (let p = 0; p < 5; p++) {
          const a = (Math.PI * 2 / 5) * p;
          c.fillStyle = 'rgba(255,255,255,0.92)';
          c.beginPath(); c.ellipse(x + Math.cos(a) * r, y + Math.sin(a) * r, r * 0.8, r * 0.52, a, 0, Math.PI * 2); c.fill();
        }
        c.fillStyle = '#f2c84b'; c.beginPath(); c.arc(x, y, r * 0.5, 0, Math.PI * 2); c.fill();
      }
    },
    road: function (c) {
      const S = TEX_SIZE;
      c.fillStyle = '#98958e'; c.fillRect(0, 0, S, S);
      let seed = 67;
      const prand = function () { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
      c.fillStyle = lg(c, 0, 0, 0, S, [[0, 'rgba(255,255,255,0.10)'], [0.5, 'rgba(0,0,0,0.0)'], [1, 'rgba(0,0,0,0.12)']]);
      c.fillRect(0, 0, S, S);
      // 아스팔트 골재
      const agg = ['rgba(210,206,198,0.5)', 'rgba(120,116,110,0.5)', 'rgba(170,166,160,0.45)', 'rgba(80,78,74,0.4)'];
      for (let i = 0; i < 1300; i++) {
        c.fillStyle = agg[Math.floor(prand() * agg.length)];
        const s = 0.7 + prand() * 1.4;
        c.fillRect(prand() * S, prand() * S, s, s);
      }
      // 미세 균열
      c.strokeStyle = 'rgba(70,68,64,0.25)'; c.lineWidth = 0.8;
      for (let i = 0; i < 5; i++) {
        let x = prand() * S, y = prand() * S;
        c.beginPath(); c.moveTo(x, y);
        for (let k = 0; k < 4; k++) { x += (prand() - 0.5) * 26; y += (prand() - 0.5) * 20; c.lineTo(x, y); }
        c.stroke();
      }
    }
  };

  function buildTextures() {
    const kinds = ['wood', 'carpet', 'marble', 'spa', 'grass', 'road'];
    for (let i = 0; i < kinds.length; i++) {
      const k = kinds[i];
      const cv = bakeFloorTexture(k);
      let pat = null;
      if (cv) {
        try { if (typeof ctx.createPattern === 'function') pat = ctx.createPattern(cv, 'repeat'); } catch (e) { pat = null; }
      }
      TEX[k] = { canvas: cv, pattern: pat };
    }
  }
  buildTextures();
  const FLOOR_FALLBACK = { grass: '#a6cc86', road: '#98958e', wood: '#e0bd90', carpet: '#e2aab2', marble: '#f0ece5', spa: '#aedddf' };

  /* ------------------------------------------------------------------
   * 11-C. Web Audio SFX (외부 파일 0, 첫 제스처에서 언락, 음소거 토글)
   * ------------------------------------------------------------------ */
  const AudioFX = (function () {
    let actx = null, master = null;
    let muted = false;
    try { muted = storageGet(MUTE_KEY) === '1'; } catch (e) { muted = false; }
    const lastAt = {};
    function ctxCtor() {
      try {
        if (typeof window === 'undefined') return null;
        return window.AudioContext || window.webkitAudioContext || null;
      } catch (e) { return null; }
    }
    function unlock() {
      if (muted) return null;
      if (!actx) {
        const AC = ctxCtor();
        if (!AC) return null;
        try {
          actx = new AC();
          master = actx.createGain();
          master.gain.value = 0.5;
          master.connect(actx.destination);
        } catch (e) { actx = null; master = null; return null; }
      }
      try { if (actx.state === 'suspended' && actx.resume) actx.resume(); } catch (e) {}
      return actx;
    }
    function nowT() { try { return actx ? actx.currentTime : 0; } catch (e) { return 0; } }
    function tone(freq, dur, type, gain, slideTo, delay) {
      if (!actx) return;
      try {
        const t0 = nowT() + (delay || 0);
        const o = actx.createOscillator(); const g = actx.createGain();
        o.type = type || 'sine';
        o.frequency.setValueAtTime(freq, t0);
        if (slideTo) o.frequency.exponentialRampToValueAtTime(Math.max(20, slideTo), t0 + dur);
        g.gain.setValueAtTime(0.0001, t0);
        g.gain.exponentialRampToValueAtTime(Math.max(0.0003, gain), t0 + 0.008);
        g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
        o.connect(g); g.connect(master);
        o.start(t0); o.stop(t0 + dur + 0.04);
      } catch (e) {}
    }
    function noise(dur, gain, filterType, freq, delay) {
      if (!actx) return;
      try {
        const t0 = nowT() + (delay || 0);
        const len = Math.max(1, Math.floor(actx.sampleRate * dur));
        const buf = actx.createBuffer(1, len, actx.sampleRate);
        const d = buf.getChannelData(0);
        for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / len);
        const src = actx.createBufferSource(); src.buffer = buf;
        const f = actx.createBiquadFilter(); f.type = filterType || 'bandpass'; f.frequency.value = freq || 900; f.Q.value = 1.1;
        const g = actx.createGain();
        g.gain.setValueAtTime(gain, t0);
        g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
        src.connect(f); f.connect(g); g.connect(master);
        src.start(t0);
      } catch (e) {}
    }
    function play(name) {
      if (muted || !actx) return;
      const pn = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
      if (lastAt[name] && pn - lastAt[name] < 60) return;
      lastAt[name] = pn;
      if (name === 'place') { tone(150, 0.11, 'sine', 0.20, 82); noise(0.05, 0.05, 'lowpass', 520); }
      else if (name === 'tile') { tone(230, 0.05, 'triangle', 0.08, 160); }
      else if (name === 'thud') { tone(105, 0.15, 'sine', 0.20, 58); noise(0.09, 0.07, 'lowpass', 360); }
      else if (name === 'chime') { tone(523.25, 0.20, 'sine', 0.13, null, 0); tone(659.25, 0.24, 'sine', 0.11, null, 0.07); tone(783.99, 0.30, 'sine', 0.09, null, 0.14); }
      else if (name === 'bell') { tone(987.77, 0.28, 'sine', 0.09, null, 0); tone(1318.51, 0.32, 'sine', 0.055, null, 0.05); }
      else if (name === 'goal') {
        const notes = [523.25, 659.25, 783.99, 1046.5];
        for (let i = 0; i < notes.length; i++) { tone(notes[i], 0.34, 'sine', 0.13, null, i * 0.09); tone(notes[i] / 2, 0.30, 'triangle', 0.045, null, i * 0.09); }
      }
      else if (name === 'coin') { tone(1567.98, 0.06, 'triangle', 0.085, null, 0); tone(2093.0, 0.11, 'triangle', 0.07, null, 0.045); }
      else if (name === 'brush') { noise(0.15, 0.09, 'bandpass', 1500); noise(0.11, 0.05, 'bandpass', 2600, 0.09); }
      else if (name === 'wrench') { tone(1320, 0.05, 'square', 0.045, 900); tone(1760, 0.08, 'triangle', 0.06, null, 0.05); noise(0.04, 0.04, 'highpass', 2400); }
      else if (name === 'build') { tone(180, 0.07, 'square', 0.06, 115); noise(0.06, 0.07, 'bandpass', 700); }
      else if (name === 'serve') { tone(880, 0.13, 'sine', 0.08, null, 0); }
      else if (name === 'pop') { tone(420, 0.08, 'sine', 0.09, 700); }
      else if (name === 'tap') { tone(680, 0.035, 'sine', 0.045, null, 0); }
      else if (name === 'error') { tone(220, 0.09, 'triangle', 0.07, 180); }
    }
    function setMuted(m) {
      muted = !!m;
      try { storageSet(MUTE_KEY, muted ? '1' : '0'); } catch (e) {}
    }
    function toggle() {
      setMuted(!muted);
      if (!muted) unlock();
      return muted;
    }
    return { unlock: unlock, play: play, setMuted: setMuted, toggle: toggle, isMuted: function () { return muted; } };
  })();

  /* ------------------------------------------------------------------
   * 11-D. 파티클 · 앰비언트 FX
   * ------------------------------------------------------------------ */
  const particles = [];
  const emitT = new Map();
  const staffFxT = new Map();
  const doorAnim = new Map();
  const STEAM_ITEMS = { room_016: 0.62, room_025: 0.46, room_018: 0.5, SPA02: 0.46, SPA03: 0.42, SPA04: 0.95, RES03: 0.5, RES04: 0.55, RES06: 0.52, room_021: 0.0, room_024: 0.0 };
  const WATER_ITEMS = { SPA02: 1, bed_026: 1 };
  const LIGHT_ITEMS = { LOB07: [1, 255, 196, 110, 92], BAR05: [1, 255, 90, 190, 60], BAR08: [1, 190, 130, 255, 84], room_011: [1, 255, 200, 120, 54], room_018: [1, 255, 140, 70, 50], room_026: [1, 150, 170, 255, 60], RES04: [1, 255, 150, 70, 34], LOB04: [0.42, 160, 210, 255, 26], room_022: [0.5, 150, 200, 255, 34], COM04: [0.6, 170, 230, 255, 30], COM05: [0.5, 150, 220, 255, 28], COM01: [0.4, 200, 220, 255, 20], room_027: [0.0, 0, 0, 0, 0] };

  function addParticle(kind, x, y, opt) {
    if (particles.length > 200) return;
    opt = opt || {};
    particles.push({
      kind: kind, x: x, y: y, vx: opt.vx || 0, vy: opt.vy || 0,
      life: opt.life || 1, max: opt.life || 1, size: opt.size || 4,
      rot: opt.rot || 0, vr: opt.vr || 0, g: opt.g || 0, hue: opt.hue || 0
    });
  }
  function burst(kind, wx, wy) {
    if (typeof wx !== 'number' || !isFinite(wx)) return;
    const n = kind === 'coin' ? 5 : kind === 'heart' ? 4 : 7;
    for (let i = 0; i < n; i++) {
      const a = frand(-Math.PI * 0.88, -Math.PI * 0.12);
      const sp = frand(16, 46);
      addParticle(kind, wx + frand(-8, 8), wy + frand(-5, 4), {
        vx: Math.cos(a) * sp, vy: Math.sin(a) * sp,
        life: frand(0.7, 1.25), size: kind === 'star' ? frand(4, 7) : frand(3.4, 5.6),
        rot: frand(0, 6), vr: frand(-3, 3), g: 58
      });
    }
  }
  function spawnSteam(inst) {
    const sz = instSize(inst);
    const x = (inst.x + sz.w / 2) * TILE + frand(-sz.w * 10, sz.w * 10);
    const y = (inst.y + sz.h * 0.45) * TILE - 4;
    addParticle('steam', x, y, { vx: frand(-4, 4), vy: frand(-17, -28), life: frand(1.1, 2.1), size: frand(2.6, 4.6) });
  }
  function spawnSparkle(inst) {
    const sz = instSize(inst);
    addParticle('sparkle', (inst.x + frand(0.15, sz.w - 0.15)) * TILE, (inst.y + frand(0.05, sz.h * 0.7)) * TILE, { vx: frand(-3, 3), vy: frand(-8, 2), life: frand(0.6, 1.05), size: frand(2.6, 4.4) });
  }
  function spawnDust(inst) {
    const sz = instSize(inst);
    addParticle('dust', (inst.x + frand(0.1, sz.w - 0.1)) * TILE, (inst.y + frand(0.1, sz.h - 0.1)) * TILE, { vx: frand(-10, 10), vy: frand(-14, -4), life: frand(0.45, 0.85), size: frand(2.6, 5.2) });
  }

  function updateParticles(dt) {
    for (let i = particles.length - 1; i >= 0; i--) {
      const p = particles[i];
      p.life -= dt;
      if (p.life <= 0) { particles.splice(i, 1); continue; }
      p.x += p.vx * dt; p.y += p.vy * dt; p.vy += p.g * dt;
      p.rot += p.vr * dt;
      if (p.kind === 'steam') { p.size += dt * 5.5; p.vx += Math.sin((p.life + p.x * 0.02) * 4.5) * 5 * dt; }
    }
  }

  function updateEmitters(dt, now) {
    if (!G) return;
    for (let i = 0; i < G.instances.length; i++) {
      const inst = G.instances[i];
      const def = ITEM_BY_ID[inst.itemId];
      let t = (emitT.get(inst.uid) || 0) - dt;
      if (inst.state === 'building') {
        if (t <= 0) { t = frand(0.18, 0.32); spawnDust(inst); }
        emitT.set(inst.uid, t);
        continue;
      }
      if (inst.state !== 'ready' && inst.state !== 'in_use') { emitT.set(inst.uid, 0.15); continue; }
      const stEm = STEAM_ITEMS[inst.itemId];
      if (stEm !== undefined && stEm > 0 && t <= 0) { t = stEm * frand(0.75, 1.35); spawnSteam(inst); }
      if (def.tier >= 4 && t <= 0 && particles.length < 150) { t = frand(0.55, 1.25); spawnSparkle(inst); }
      if (t < 0) t = 0.04;
      emitT.set(inst.uid, t);
    }
    for (let i = 0; i < G.staff.length; i++) {
      const s = G.staff[i];
      if (s.state !== 'working') { staffFxT.delete(s.id); continue; }
      let t = (staffFxT.get(s.id) || 0) - dt;
      if (t <= 0) {
        const px = (s.x + 0.5) * TILE, py = (s.y + 0.4) * TILE;
        if (s.role === 'builder') { t = frand(0.12, 0.22); addParticle('spark', px + frand(4, 16), py - frand(2, 12), { vx: frand(-16, 22), vy: frand(-30, -8), life: frand(0.25, 0.5), size: frand(2.4, 4.2), g: 90 }); }
        else if (s.role === 'cleaner') { t = frand(0.09, 0.17); addParticle('sparkle', px + frand(-18, 18), py + frand(0, 12), { vx: frand(-4, 4), vy: frand(-12, -2), life: frand(0.4, 0.8), size: frand(2, 3.6) }); }
        else if (s.role === 'repair') { t = frand(0.2, 0.36); addParticle('spark', px + frand(4, 14), py - frand(0, 10), { vx: frand(-14, 18), vy: frand(-26, -6), life: frand(0.22, 0.42), size: frand(2.2, 3.8), g: 90 }); }
        else t = 0.5;
      }
      staffFxT.set(s.id, t);
    }
  }

  function updateDoors(dt) {
    if (!G) return;
    const active = new Set();
    const ents = [];
    for (let i = 0; i < G.guests.length; i++) ents.push(G.guests[i]);
    for (let i = 0; i < G.staff.length; i++) ents.push(G.staff[i]);
    for (let y = 0; y < G.rows; y++) {
      for (let x = 0; x < G.cols; x++) {
        if (!G.tiles[y][x].door) continue;
        const k = x + ',' + y;
        active.add(k);
        let target = 0;
        for (let i = 0; i < ents.length; i++) {
          const e = ents[i];
          if (Math.abs(e.x - x) < 1.25 && Math.abs(e.y - y) < 1.25) { target = 1; break; }
        }
        let st = doorAnim.get(k);
        if (!st) { st = { open: 0 }; doorAnim.set(k, st); }
        const sp = target > st.open ? 9 : 5.5;
        st.open += (target - st.open) * Math.min(1, dt * sp);
        if (st.open < 0.01 && target === 0) st.open = 0;
      }
    }
    doorAnim.forEach(function (v, k) { if (!active.has(k)) doorAnim.delete(k); });
  }

  function updateFx(dt, now) {
    frameNow = now;
    updateParticles(dt);
    updateEmitters(dt, now);
    updateDoors(dt);
    // 카메라 관성
    if (Math.abs(camVX) > 0.05 || Math.abs(camVY) > 0.05) {
      camX += camVX; camY += camVY;
      camVX *= 0.90; camVY *= 0.90;
      clampCam();
    } else { camVX = 0; camVY = 0; }
  }

  /* ------------------------------------------------------------------
   * 11-E. 시간대(낮/노을/밤) 조명
   * ------------------------------------------------------------------ */
  const DAY_KEYS = [
    [0.0, 22, 30, 82, 0.44, 1.0],
    [4.5, 24, 32, 86, 0.42, 1.0],
    [6.0, 255, 176, 120, 0.15, 0.55],
    [8.0, 255, 214, 150, 0.09, 0.18],
    [10.0, 255, 248, 228, 0.02, 0.0],
    [15.5, 255, 250, 236, 0.02, 0.0],
    [17.5, 255, 148, 74, 0.15, 0.42],
    [19.5, 28, 32, 88, 0.40, 0.95],
    [24.0, 22, 30, 82, 0.44, 1.0]
  ];
  function getDayLight() {
    const hour = ((G.gameTime % DAY_SECONDS) / DAY_SECONDS) * 24;
    let a = DAY_KEYS[0], b = DAY_KEYS[DAY_KEYS.length - 1];
    for (let i = 0; i < DAY_KEYS.length - 1; i++) {
      if (hour >= DAY_KEYS[i][0] && hour <= DAY_KEYS[i + 1][0]) { a = DAY_KEYS[i]; b = DAY_KEYS[i + 1]; break; }
    }
    const span = Math.max(0.001, b[0] - a[0]);
    const k = clamp((hour - a[0]) / span, 0, 1);
    const L = function (i) { return a[i] + (b[i] - a[i]) * k; };
    return { hour: hour, r: Math.round(L(1)), g: Math.round(L(2)), b: Math.round(L(3)), a: L(4), glow: L(5) };
  }

  /* ------------------------------------------------------------------
   * 11-F. 카메라 · 좌표 유틸
   * ------------------------------------------------------------------ */
  function resize() {
    const dpr = Math.min(2, (typeof window !== 'undefined' && window.devicePixelRatio) || 1);
    const w = viewport.clientWidth || 1, h = viewport.clientHeight || 1;
    canvas.width = Math.max(1, Math.floor(w * dpr));
    canvas.height = Math.max(1, Math.floor(h * dpr));
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  function clampCam() {
    const vw = viewport.clientWidth || 1, vh = viewport.clientHeight || 1;
    const mapW = G.cols * TILE * zoom, mapH = G.rows * TILE * zoom;
    const mx = Math.min(150, vw * 0.34), my = Math.min(150, vh * 0.34);
    camX = clamp(camX, mx - mapW, vw - mx);
    camY = clamp(camY, my - mapH, vh - my);
  }
  function centerCamera() {
    const w = viewport.clientWidth || 1, h = viewport.clientHeight || 1;
    camX = w / 2 - 7.5 * TILE * zoom;
    camY = h / 2 - 9.5 * TILE * zoom;
    camVX = 0; camVY = 0;
    clampCam();
  }
  function centerOnTile(tx, ty) {
    const w = viewport.clientWidth || 1, h = viewport.clientHeight || 1;
    camX = w / 2 - (tx + 0.5) * TILE * zoom;
    camY = h / 2 - (ty + 0.5) * TILE * zoom;
    camVX = 0; camVY = 0;
    clampCam();
  }
  function zoomAt(sx, sy, nz) {
    nz = clamp(nz, 0.45, 1.8);
    const wx = (sx - camX) / zoom, wy = (sy - camY) / zoom;
    zoom = nz;
    camX = sx - wx * zoom; camY = sy - wy * zoom;
    clampCam();
  }
  function screenToTile(sx, sy) {
    const wx = (sx - camX) / zoom, wy = (sy - camY) / zoom;
    const tx = Math.floor(wx / TILE), ty = Math.floor(wy / TILE);
    if (tx < 0 || ty < 0 || tx >= G.cols || ty >= G.rows) return null;
    return { x: tx, y: ty };
  }

  /* ------------------------------------------------------------------
   * 11-G. 토스트 · 제스처 팁 · 가이드 필
   * ------------------------------------------------------------------ */
  function showToast(msg) {
    const el = document.getElementById('toast');
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(showToast._t);
    showToast._t = setTimeout(function () { el.classList.remove('show'); }, 2000);
  }
  let gestureTipT = null;
  function showGestureTip(msg) {
    const el = document.getElementById('gestureTip');
    if (!el) return;
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(gestureTipT);
    gestureTipT = setTimeout(function () { el.classList.remove('show'); }, 2400);
  }
  function gestureTipForCurrent() {
    if (singlePointerPans()) return '✋ 한 손가락 이동 · 두 손가락 확대/이동';
    if (tool.indexOf('zone:') === 0) return '🟩 한 손가락 드래그로 구역 칠하기 · 두 손가락 이동/확대';
    if (tool === 'zoneerase') return '🧽 탭해서 구역 삭제 · 한 손가락 드래그 이동';
    if (tool.indexOf('item:') === 0) return '🛋️ 탭해서 배치 · 한 손가락 드래그 이동 · 두 손가락 확대';
    if (isPaintTool()) return '🖌 한 손가락으로 칠하기 · 두 손가락으로 이동/확대 · ✋ 버튼으로 이동 모드';
    return '✋ 한 손가락 이동 · 두 손가락 확대/이동';
  }
  let guideEnabled = true;
  try { guideEnabled = storageGet(GUIDE_KEY) !== '0'; } catch (e) { guideEnabled = true; }
  function updateGuidePill() {
    const pill = document.getElementById('guidePill');
    const txt = document.getElementById('guideText');
    const go = document.getElementById('guideGo');
    if (!pill || !txt) return;
    if (!guideEnabled || !G || G.goals.completed >= 5) { pill.classList.remove('show'); return; }
    const i = Math.min(G.goals.completed, 4);
    const gp = goalProgress(i);
    let next = null;
    for (let k = 0; k < gp.items.length; k++) if (!gp.items[k].ok) { next = gp.items[k]; break; }
    if (i === 0) {
      txt.textContent = next ? ('🎯 목표 1 「소박한 시작」 · ' + next.label + ' ' + next.cur + '/' + next.need) : '🎯 목표 1 「소박한 시작」 달성 직전!';
      if (go) go.textContent = '로비 보기';
    } else {
      txt.textContent = '🎯 목표 ' + (i + 1) + ' ' + GOAL_COPY[i].title + (next ? ' · ' + next.label + ' ' + next.cur + '/' + next.need : '');
      if (go) go.textContent = '목표 보기';
    }
    pill.classList.add('show');
  }
  function refreshMuteBtn() {
    const b = document.getElementById('muteBtn');
    if (b) b.textContent = AudioFX.isMuted() ? '🔇' : '🔊';
  }
  function refreshPanBtn() {
    const b = document.getElementById('panModeBtn');
    if (b) b.classList.toggle('active', singlePointerPans());
    if (viewport && viewport.classList) {
      viewport.classList.toggle('panning', singlePointerPans());
      viewport.classList.toggle('painting', !singlePointerPans());
    }
  }

  // UI 훅 연결 (헤드리스에서는 null 유지 → 시뮬레이션 로직 무변경)
  hookToast = showToast;
  hookSfx = function (name) { AudioFX.play(name); };
  hookBurst = function (kind, wx, wy) { burst(kind, wx, wy); };
